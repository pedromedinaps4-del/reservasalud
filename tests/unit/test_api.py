"""Pruebas de la capa HTTP con dobles: traducción de errores de dominio a códigos HTTP."""

from datetime import datetime

import pytest
from fastapi.testclient import TestClient

from citas_api.api.app import Dependencias, crear_app
from tests.unit.dobles import NotificadorEspia, RelojFijo, RepositorioEnMemoria

AHORA = datetime(2026, 11, 23, 9, 0)  # lunes


@pytest.fixture
def cliente():
    deps = Dependencias(RepositorioEnMemoria(), NotificadorEspia(), RelojFijo(AHORA))
    return TestClient(crear_app(deps))


def test_reserva_valida_devuelve_201(cliente):
    r = cliente.post(
        "/citas",
        json={
            "paciente": "Paciente Uno",
            "telefono": "600111222",
            "especialidad": "cardiologia",
            "inicio": "2026-11-30T09:00:00",
        },
    )

    assert r.status_code == 201
    assert r.json()["fin"] == "2026-11-30T09:45:00"


def test_datos_no_validos_se_traducen_a_422(cliente):
    r = cliente.post(
        "/citas",
        json={
            "paciente": "Paciente Uno",
            "telefono": "600111222",
            "especialidad": "traumatologia",
            "inicio": "2026-11-30T10:00:00",
        },
    )

    assert r.status_code == 422
    assert r.json() == {"detail": "Especialidad desconocida"}


def test_cita_no_encontrada_se_traduce_a_404(cliente):
    r = cliente.delete("/citas/99")

    assert r.status_code == 404
    assert r.json() == {"detail": "La cita no existe"}
