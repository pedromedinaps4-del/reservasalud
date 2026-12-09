"""Caracterización de la cancelación, el historial y las especialidades (Paso E.4)."""

from tests.caracterizacion.conftest import dia_laborable, solicitud

# La regla de las 24 horas NO se caracteriza aquí: para probarla, la cita tendría que empezar
# en menos de 24 horas, y eso depende del día y la hora a la que se ejecute la prueba
# (mañana puede ser sábado o ya pueden ser las 20:00). Sería una prueba no determinista.
# Se podrá probar en la Parte G, cuando el reloj sea un puerto que se pueda sustituir.


def test_cancelar_con_antelacion_devuelve_204_y_envia_sms(cliente, buzon_sms):
    inicio = dia_laborable(hora=10)
    cita = cliente.post("/citas", json=solicitud(inicio=inicio.isoformat())).json()
    buzon_sms.limpiar()

    r = cliente.delete(f"/citas/{cita['id']}")

    assert r.status_code == 204
    sms = buzon_sms.mensajes()
    assert len(sms) == 1
    assert sms[0]["para"] == "34600111222@sms.reservasalud.test"
    assert sms[0]["asunto"] == "Cita cancelada"
    assert sms[0]["texto"] == (
        f"ReservaSalud: se ha cancelado su cita de dermatologia del {inicio:%d/%m/%Y}"
        f" a las 10:00. Ref. {cita['id']}"
    )


def test_cancelar_dos_veces_devuelve_409(cliente):
    cita = cliente.post("/citas", json=solicitud()).json()
    cliente.delete(f"/citas/{cita['id']}")

    r = cliente.delete(f"/citas/{cita['id']}")

    assert r.status_code == 409
    assert r.json() == {"detail": "La cita ya estaba cancelada"}


def test_cancelar_cita_inexistente_devuelve_404(cliente):
    r = cliente.delete("/citas/999")

    assert r.status_code == 404
    assert r.json() == {"detail": "La cita no existe"}


def test_cita_cancelada_libera_el_hueco(cliente):
    inicio = dia_laborable(hora=13).isoformat()
    cita = cliente.post("/citas", json=solicitud(inicio=inicio)).json()
    cliente.delete(f"/citas/{cita['id']}")

    r = cliente.post("/citas", json=solicitud(telefono="+34600111333", inicio=inicio))

    assert r.status_code == 201
    assert r.json()["profesional"] == "Dr. Pablo Santos"


def test_historial_ordenado_por_fecha_y_con_estado(cliente):
    tarde = dia_laborable(dias_vista=14, hora=9)
    pronto = dia_laborable(dias_vista=7, hora=9)
    c1 = cliente.post(
        "/citas", json=solicitud(telefono="600111222", inicio=tarde.isoformat())
    ).json()
    c2 = cliente.post(
        "/citas", json=solicitud(telefono="600111222", inicio=pronto.isoformat())
    ).json()
    cliente.delete(f"/citas/{c1['id']}")

    r = cliente.get("/pacientes/600111222/citas")

    assert r.status_code == 200
    assert [(c["id"], c["estado"]) for c in r.json()] == [
        (c2["id"], "activa"),
        (c1["id"], "cancelada"),
    ]
    assert r.json()[0] == {
        "id": c2["id"],
        "profesional": "Dr. Pablo Santos",
        "especialidad": "dermatologia",
        "inicio": pronto.isoformat(),
        "fin": pronto.replace(minute=30).isoformat(),
        "estado": "activa",
    }


def test_paciente_sin_citas_recibe_lista_vacia(cliente):
    r = cliente.get("/pacientes/600999999/citas")

    assert r.status_code == 200
    assert r.json() == []


def test_especialidades_con_su_duracion(cliente):
    r = cliente.get("/especialidades")

    assert r.status_code == 200
    assert r.json() == [
        {"especialidad": "cardiologia", "duracion_min": 45},
        {"especialidad": "dermatologia", "duracion_min": 30},
        {"especialidad": "medicina_general", "duracion_min": 30},
    ]
