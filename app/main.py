from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from app.database import init_db
from app.exceptions import GastosError
from app.models import Movimiento
from app.services import obtener_movimientos, registrar_movimiento

app = FastAPI(title="Rastreador de Gastos", version="1.0.0")
init_db()

class MovimientoCreate(BaseModel):
    tipo: str
    monto: float
    fecha: str
    hora: str
    categoria: str
    nombre: str

@app.post("/movimientos",status_code=201)
def crear_movimiento(datos: MovimientoCreate):
    try:
        mov = Movimiento(**datos.model_dump())
        nuevo_id = registrar_movimiento(mov)
        return {"id": nuevo_id, "mensaje": "Movimiento registrado correctamente."}
    except GastosError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/movimientos")
def listar_movimientos(fecha_inicio: str | None = None, fecha_fin: str | None = None):
    return obtener_movimientos(fecha_inicio, fecha_fin)