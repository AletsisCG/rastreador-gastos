import os
import tempfile
from fastapi import FastAPI, HTTPException, UploadFile, File
from pydantic import BaseModel
from app.database import init_db
from app.exceptions import GastosError
from app.models import Movimiento, Presupuesto
from app.services import (obtener_movimientos, registrar_movimiento, 
                          evaluar_presupuesto, importar_movimientos_csv, 
                          obtener_resumen, registrar_presupuesto)

app = FastAPI(title="Rastreador de Gastos", version="1.0.0")
init_db()

class MovimientoCreate(BaseModel):
    tipo: str
    monto: float
    fecha: str
    hora: str
    categoria: str
    nombre: str

class PresupuestoCreate(BaseModel):
    monto_max: float
    fecha_inicio: str
    fecha_fin: str
    
    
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


@app.get("/resumen")
def obtener_resumen_mensual(fecha_inicio: str, fecha_fin: str):
    return obtener_resumen(fecha_inicio, fecha_fin)


@app.post("/presupuestos", status_code=201)
def crear_presupuesto(datos: PresupuestoCreate):
    try:
        pres = Presupuesto(**datos.model_dump())
        nuevo_id = registrar_presupuesto(pres)
        return {"id": nuevo_id, "mensaje": "Presupuesto registrado correctamente."}
    except GastosError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/presupuestos/{presupuesto_id}")
def consultar_presupuesto(presupuesto_id: int):
    try:
        return evaluar_presupuesto(presupuesto_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.post("/movimientos/importar-csv")
async def importar_csv(archivo_csv: UploadFile = File(...)):
    if not archivo_csv.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="El archivo debe ser un CSV.")
    
    contenido = await archivo_csv.read()
    with tempfile.NamedTemporaryFile(delete=False, suffix=".csv") as temp_file:
        temp_file.write(contenido)
        temp_file_path = temp_file.name
    try:
        return importar_movimientos_csv(temp_file_path)
    finally:
        os.remove(temp_file_path)