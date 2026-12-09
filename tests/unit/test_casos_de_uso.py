"""Pruebas unitarias de los casos de uso: sin base de datos, sin red, sin reloj real."""

from datetime import datetime, timedelta

import pytest

from citas_api.aplicacion.citas import CancelarCita, ConsultarHistorial, ReservarCita
from citas_api.dominio.errores import (
    CitaNoEncontrada,
    DatosNoValidos,
    OperacionNoPermitida,
    SinDisponibilidad,
)
from citas_api.dominio.modelos import Cita
from tests.unit.dobles import PROFESIONALES, NotificadorEspia, RelojFijo, RepositorioEnMemoria

AHORA = datetime(2026, 11, 23, 9, 0)  # lunes
LUNES_10 = "2026-11-30T10:00:00"
SANTOS = PROFESIONALES[2]


@pytest.fixture
def repo():
    return RepositorioEnMemoria()


@pytest.fixture
def espia():
    return NotificadorEspia()


@pytest.fixture
def reservar(repo, espia):
    return ReservarCita(repo, espia, RelojFijo(AHORA))


@pytest.fixture
def cancelar(repo, espia):
    return CancelarCita(repo, espia, RelojFijo(AHORA))


def cita_que_empieza(repo, inicio: datetime) -> Cita:
    """Guarda directamente en el fake una cita activa (sin pasar por las reglas de reserva)."""
    return repo.guardar(Cita(None, SANTOS, "Paciente", "600111222", "dermatologia", inicio, inicio))


def test_reserva_asigna_primer_profesional_libre_y_notifica(reservar, espia):
    cita = reservar("Paciente Uno", "600 111 222", "dermatologia", LUNES_10)
    assert (cita.id, cita.profesional.nombre) == (1, "Dr. Pablo Santos")
    assert cita.fin == datetime(2026, 11, 30, 10, 30)
    assert espia.enviados == [
        (
            "600111222",
            "Cita confirmada",
            "ReservaSalud: cita de dermatologia el 30/11/2026 a las 10:00"
            " con Dr. Pablo Santos. Ref. 1",
        )
    ]


def test_segunda_reserva_a_la_misma_hora_va_al_siguiente(reservar):
    reservar("A", "600111222", "dermatologia", LUNES_10)
    assert reservar("B", "600111333", "dermatologia", LUNES_10).profesional.id == 5


def test_sin_profesionales_libres_lanza_sin_disponibilidad_y_no_envia_sms(reservar, espia):
    reservar("A", "600111222", "dermatologia", LUNES_10)
    reservar("B", "600111333", "dermatologia", LUNES_10)

    with pytest.raises(SinDisponibilidad, match="No hay profesionales libres"):
        reservar("C", "600111444", "dermatologia", LUNES_10)

    assert len(espia.enviados) == 2


def test_datos_no_validos_no_guardan_ni_notifican(reservar, repo, espia):
    with pytest.raises(DatosNoValidos, match="La consulta no abre en fin de semana"):
        reservar("A", "600111222", "dermatologia", "2026-11-28T10:00:00")  # sábado

    assert repo.historial("600111222") == []
    assert espia.enviados == []


def test_cancelar_cita_inexistente_lanza_cita_no_encontrada(cancelar):
    with pytest.raises(CitaNoEncontrada, match="La cita no existe"):
        cancelar(99)


def test_cancelar_cita_pasada_se_rechaza(cancelar, repo, espia):
    cita = cita_que_empieza(repo, AHORA - timedelta(hours=1))

    with pytest.raises(OperacionNoPermitida, match="La cita ya ha pasado"):
        cancelar(cita.id)

    assert espia.enviados == []


def test_cancelar_dos_veces_se_rechaza(cancelar, repo):
    cita = cita_que_empieza(repo, AHORA + timedelta(days=7))
    cancelar(cita.id)

    with pytest.raises(OperacionNoPermitida, match="La cita ya estaba cancelada"):
        cancelar(cita.id)


# Regla de las 24 horas con valores límite. La condición es `inicio - ahora < 24 h`:
# con exactamente 24 h la resta NO es menor, así que se permite.
@pytest.mark.parametrize(
    ("antelacion", "se_permite"),
    [
        (timedelta(hours=24, minutes=1), True),
        (timedelta(hours=24), True),
        (timedelta(hours=23, minutes=59), False),
    ],
    ids=["24h-1min", "24h-exactas", "23h-59min"],
)
def test_regla_de_las_24_horas(cancelar, repo, espia, antelacion, se_permite):
    cita = cita_que_empieza(repo, AHORA + antelacion)

    if se_permite:
        cancelar(cita.id)
        assert repo.obtener(cita.id).estado == "cancelada"
        assert espia.enviados[0][1] == "Cita cancelada"
    else:
        with pytest.raises(
            OperacionNoPermitida, match="Solo se puede cancelar con 24 horas de antelación"
        ):
            cancelar(cita.id)
        assert repo.obtener(cita.id).estado == "activa"
        assert espia.enviados == []


def test_historial_normaliza_espacios_del_telefono(reservar, repo):
    reservar("A", "600 111 222", "dermatologia", LUNES_10)

    citas = ConsultarHistorial(repo)("600 111 222")

    assert [c.telefono for c in citas] == ["600111222"]
