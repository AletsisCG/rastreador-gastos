from datetime import datetime
from app.exceptions import (
    FechaHoraInvalidaError,
    MontoInvalidoError,
    TipoMovInvalidoError,
)

TIPOS_VALIDOS = {"INGRESO", "GASTO"}

class Movimiento:
    """ Clase que representa un movimiento financiero, ya sea un ingreso o un gasto."""
    def __init__(self, tipo: str, monto: float, fecha: str, hora: str, categoria: str, nombre: str, id: int = None):
        tipo = tipo.upper()
        if tipo not in TIPOS_VALIDOS:
           raise TipoMovInvalidoError(f"Tipo de movimiento inválido: {tipo}. Debe ser 'INGRESO' o 'GASTO'.")
        if monto <= 0:
            raise MontoInvalidoError(f"Monto inválido: {monto}. Debe ser un número positivo.")
        try:
            datetime.strptime(fecha, "%Y-%m-%d")  # Validar formato de fecha
            datetime.strptime(hora, "%H:%M")  # Validar formato de hora
        except ValueError:
            raise FechaHoraInvalidaError(f"Formato de fecha o hora inválido: {fecha} {hora}. Debe ser 'YYYY-MM-DD' y 'HH:MM'.")

        self.tipo = tipo
        self.monto = monto
        self.fecha = fecha
        self.hora = hora
        self.categoria = categoria
        self.nombre = nombre 
        self.id = id  # ID opcional, puede ser None si no se proporciona

class Presupuesto:
    """ Clase que representa el presupuesto para un periodo de tiempo. """
    def __init__(self, monto_max: float, fecha_inicio: str, fecha_fin: str, id: int = None):
        if monto_max <= 0:
            raise MontoInvalidoError(f"Monto máximo inválido: {monto_max}. Debe ser un número positivo.")
        try:
            fecha_ini = datetime.strptime(fecha_inicio, "%Y-%m-%d")  # Validar formato de fecha de inicio
            fecha_fin = datetime.strptime(fecha_fin, "%Y-%m-%d")     # Validar formato de fecha de fin
        except ValueError:
            raise FechaHoraInvalidaError(f"Formato de fecha inválido: {fecha_inicio} {fecha_fin}. Debe ser 'YYYY-MM-DD'.")
                                   
        if fecha_ini > fecha_fin: 
            raise FechaHoraInvalidaError(f"La fecha de inicio {fecha_inicio} no puede ser posterior a la fecha de fin {fecha_fin}.")
        
        self.monto_max = monto_max
        self.fecha_inicio = fecha_inicio
        self.fecha_fin = fecha_fin
        self.id = id  # ID opcional, puede ser None si no se proporciona


