import pytest
from app.exceptions import GastosError, MontoInvalidoError
from app.models import Movimiento, Presupuesto


def test_crear_movimiento_valido():
    mov = Movimiento("gasto", 150.5, "2026-12-10", "14:00", "Comida", "Tacos")

    assert mov.tipo == "GASTO"
    assert mov.monto == 150.5
    assert mov.fecha == "2026-12-10"
    assert mov.categoria == "Comida"


def test_movimiento_monto_negativo_lanza_error():
    with pytest.raises(MontoInvalidoError):
        Movimiento("gasto", -50.0, "2026-12-10", "14:00", "Comida", "Error")


def test_presupuesto_fechas_invalidas_lanza_error():
    with pytest.raises(GastosError):
        Presupuesto(500.0, "2026-12-31", "2026-12-01")