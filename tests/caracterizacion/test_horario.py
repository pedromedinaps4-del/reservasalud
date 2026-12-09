"""Caracterización del horario (Paso E.3): partición de equivalencia y valores límite."""

from datetime import timedelta

import pytest

from tests.caracterizacion.conftest import dia_laborable, solicitud


@pytest.mark.parametrize(
    ("hora", "minuto", "esperado", "detalle"),
    [
        # Clases de equivalencia (un representante de cada una)
        (12, 0, 201, None),  # dentro del horario, múltiplo de 15
        (10, 10, 422, "Las citas empiezan cada 15 minutos"),  # minuto no múltiplo de 15
        # Límite de apertura (08:00), con paso de 15 minutos
        (7, 45, 422, "Fuera del horario de consulta"),  # justo debajo (antes de abrir)
        (8, 0, 201, None),  # en el límite
        (8, 15, 201, None),  # justo encima
        # Límite del último inicio (19:30), con paso de 15 minutos
        (19, 15, 201, None),  # justo debajo
        (19, 30, 201, None),  # en el límite
        (19, 45, 422, "Fuera del horario de consulta"),  # justo encima (después del último inicio)
    ],
    ids=["12:00", "10:10", "07:45", "08:00", "08:15", "19:15", "19:30", "19:45"],
)
def test_horario_de_consulta(cliente, hora, minuto, esperado, detalle):
    inicio = dia_laborable(hora=hora, minuto=minuto)

    r = cliente.post("/citas", json=solicitud(inicio=inicio.isoformat()))

    assert r.status_code == esperado
    if detalle is not None:
        assert r.json() == {"detail": detalle}


def test_sabado_devuelve_422(cliente):
    d = dia_laborable(dias_vista=14)
    sabado = d + timedelta(days=5 - d.weekday())

    r = cliente.post("/citas", json=solicitud(inicio=sabado.isoformat()))

    assert r.status_code == 422
    assert r.json() == {"detail": "La consulta no abre en fin de semana"}


def test_cardiologia_a_las_19_30_termina_a_las_20_15_y_se_acepta(cliente):
    # Pregunta incómoda: el último inicio permitido es 19:30, pero la regla no mira el fin.
    # Una cita de cardiología (45 min) a las 19:30 termina a las 20:15, fuera del horario,
    # y la API la acepta igualmente.
    inicio = dia_laborable(hora=19, minuto=30)

    r = cliente.post(
        "/citas", json=solicitud(especialidad="cardiologia", inicio=inicio.isoformat())
    )

    assert r.status_code == 201
    assert r.json()["fin"] == inicio.replace(hour=20, minute=15).isoformat()
