from app.database import (DB_GASTOS, get_db_connection)
from app.models import (Movimiento, Presupuesto)

def registrar_movimiento(movimiento:Movimiento, db_path: str = DB_GASTOS) -> int:
    """
    Registra un movimiento en la base de datos.
    
    Args:
        movimiento: Objeto Movimiento a registrar.
        db_path: Ruta de la base de datos.
        
    Returns:
        ID del movimiento registrado.
    """
    with get_db_connection(db_path) as conn:
        cursor = conn.execute(
            """
            INSERT INTO movimientos (tipo, monto, fecha, hora, categoria, nombre)
            VALUES (?, ?, ?, ?, ?, ?) 
            """,
            (movimiento.tipo, 
             movimiento.monto, 
             movimiento.fecha, 
             movimiento.hora, 
             movimiento.categoria, 
             movimiento.nombre,
             ),
        )
    return cursor.lastrowid

def obtener_movimientos(fecha_inicio: str = None, fecha_fin: str = None, db_path: str = DB_GASTOS) -> list[Movimiento]:
    """
    Obtiene los movimientos de la base de datos.
    
    Args:
        fecha_inicio: Fecha de inicio.
        fecha_fin: Fecha de fin.
        db_path: Ruta de la base de datos.
        
    Returns:
        Lista de movimientos.
    """
    with get_db_connection(db_path) as conn:
        if fecha_inicio and fecha_fin:
            cursor = conn.execute(
                """
                SELECT * FROM movimientos 
                WHERE fecha BETWEEN ? AND ? 
                ORDER BY fecha DESC, hora DESC 
                """,
                (fecha_inicio, fecha_fin)
            )
        else: 
            cursor = conn.execute (
                """
                SELECT * FROM movimientos ORDER BY fecha DESC, hora DESC
                """
            )
        filas = cursor.fetchall()
        return [dict(fila) for fila in filas] 