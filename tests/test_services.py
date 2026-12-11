import pytest
from app.database import init_db
from app.models import Movimiento, Presupuesto
from app.services import (
    evaluar_presupuesto,
    importar_movimientos_csv,
    obtener_movimientos,
    obtener_resumen,
    registrar_movimiento,
    registrar_presupuesto,
)


@pytest.fixture
def db_temporal(tmp_path):
    """Crea una base de datos SQLite temporal e inicializa sus tablas."""
    ruta_db = str(tmp_path / "test_gastos.db")
    init_db(ruta_db)
    return ruta_db


def test_registrar_y_obtener_movimientos(db_temporal):
    mov = Movimiento("gasto", 85.0, "2026-12-10", "15:00", "Comida", "Cafe")
    nuevo_id = registrar_movimiento(mov, db_temporal)

    movimientos = obtener_movimientos(db_path=db_temporal)

    assert nuevo_id == 1
    assert len(movimientos) == 1
    assert movimientos[0]["nombre"] == "Cafe"
    assert movimientos[0]["monto"] == 85.0


def test_obtener_resumen(db_temporal):
    registrar_movimiento(
        Movimiento("ingreso", 1000.0, "2026-12-05", "09:00", "Salario", "Quincena"),
        db_temporal,
    )
    registrar_movimiento(
        Movimiento("gasto", 250.0, "2026-12-06", "14:00", "Comida", "Super"),
        db_temporal,
    )

    resumen = obtener_resumen("2026-12-01", "2026-12-31", db_temporal)

    assert resumen["ingresos"] == 1000.0
    assert resumen["gastos"] == 250.0
    assert resumen["saldo"] == 750.0
    assert resumen["gastos_por_categoria"] == {"Comida": 250.0}


def test_registrar_y_evaluar_presupuesto(db_temporal):
    registrar_movimiento(
        Movimiento("gasto", 300.0, "2026-12-10", "12:00", "Comida", "Cena"),
        db_temporal,
    )
    pres = Presupuesto(500.0, "2026-12-01", "2026-12-31")
    pid = registrar_presupuesto(pres, db_temporal)

    evaluacion = evaluar_presupuesto(pid, db_temporal)

    assert evaluacion["monto_max"] == 500.0
    assert evaluacion["gastado"] == 300.0
    assert evaluacion["disponible"] == 200.0
    assert evaluacion["excedido"] is False


def test_importar_movimientos_csv(db_temporal, tmp_path):
    archivo_csv = tmp_path / "movimientos.csv"
    archivo_csv.write_text(
        "tipo,monto,fecha,hora,categoria,nombre\n"
        "INGRESO,1500.0,2026-12-10,09:00,Salario,Pago\n"
        "GASTO,-50.0,2026-12-10,10:00,Comida,Error\n",
        encoding="utf-8",
    )

    resultado = importar_movimientos_csv(str(archivo_csv), db_temporal)

    assert resultado["importados"] == 1
    assert len(resultado["errores"]) == 1