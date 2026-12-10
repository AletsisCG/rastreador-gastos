import csv
from app.exceptions import GastosError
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

def obtener_movimientos(fecha_inicio: str = None, fecha_fin: str = None, db_path: str = DB_GASTOS) -> list[dict]:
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

def obtener_resumen(fecha_inicio: str, fecha_fin: str, db_path: str = DB_GASTOS) -> dict:
    """
    Obtiene el resumen de gastos por categoria.
    
    Args:
        fecha_inicio: Fecha de inicio.
        fecha_fin: Fecha de fin.
        db_path: Ruta de la base de datos.
        
    Returns:
        Diccionario con el resumen de gastos por categoria.
    """
    with get_db_connection(db_path) as conn:
        cursor = conn.execute(
            """
            SELECT tipo, SUM(monto) as total 
            FROM movimientos
            WHERE fecha BETWEEN ? AND ?
            GROUP BY tipo
            """,
            (fecha_inicio, fecha_fin)
        )
        
        filas_tipo = cursor.fetchall()
        totales = {fila["tipo"]: fila["total"] for fila in filas_tipo}
        total_ingresos = totales.get("INGRESO", 0)
        total_gastos = totales.get("GASTO", 0)

        cursor = conn.execute(
            """
            SELECT categoria, SUM(monto) as total
            FROM movimientos
            WHERE tipo = 'GASTO' AND fecha BETWEEN ? AND ?
            GROUP BY categoria
            """,
            (fecha_inicio, fecha_fin)
        )
        filas_cat = cursor.fetchall()

        return {
            'fecha_inicio': fecha_inicio, 
            'fecha_fin': fecha_fin, 
            'ingresos': total_ingresos, 
            'gastos': total_gastos, 
            'saldo': total_ingresos - total_gastos, 
            'gastos_por_categoria': {fila["categoria"]: fila["total"] for fila in filas_cat}
        }
    
        

def registrar_presupuesto(presupuesto: Presupuesto, db_path: str = DB_GASTOS) -> int:
    """
    Registra un presupuesto en la base de datos.
    
    Args:
        presupuesto: Objeto Presupuesto a registrar.
        db_path: Ruta de la base de datos.
        
    Returns:
        ID del presupuesto registrado.
    """
    with get_db_connection(db_path) as conn:
        cursor = conn.execute(
            """
            INSERT INTO presupuesto (monto_max, fecha_inicio, fecha_fin)
            VALUES (?, ?, ?) 
            """,
            (presupuesto.monto_max, 
             presupuesto.fecha_inicio, 
             presupuesto.fecha_fin,
             ),
        )
    return cursor.lastrowid

def evaluar_presupuesto(presupuesto_id: int, db_path: str = DB_GASTOS) -> dict:
    """
    Evalúa el presupuesto.
    
    Args:
        presupuesto_id: ID del presupuesto.
        db_path: Ruta de la base de datos.
        
    Returns:
        Diccionario con el stado actual del presupuesto
    """
    with get_db_connection(db_path) as conn:
        cursor = conn.execute(
            """
            SELECT * FROM presupuesto WHERE id = ?
            """,
            (presupuesto_id,)
        )
        presupuesto = cursor.fetchone()
        if presupuesto is None:
            raise ValueError(f"Presupuesto con ID {presupuesto_id} no encontrado")
        else:
            cursor = conn.execute(
                """
                SELECT COALESCE(SUM(monto), 0) as gastado
                FROM movimientos
                WHERE tipo = 'GASTO' AND fecha BETWEEN ? AND ?
                """,
                (presupuesto["fecha_inicio"], presupuesto["fecha_fin"])
            )
            total_gastado = cursor.fetchone()["gastado"]

        return {
            'id': presupuesto['id'],
            'monto_max': presupuesto['monto_max'],
            'gastado': total_gastado,
            'disponible': presupuesto['monto_max'] - total_gastado,
            'excedido': total_gastado > presupuesto['monto_max']
        }
        
def importar_movimientos_csv(ruta_archivo: str, db_path: str = DB_GASTOS) -> dict:
    """
    Importa movimientos desde un archivo CSV.
    
    Args:
        ruta_archivo: Ruta del archivo CSV.
        db_path: Ruta de la base de datos.
        
    Returns:
        Diccionario con la cantidad de movimientos importados y los errores.
    """
    importados = 0
    errores = []

    with open(ruta_archivo, mode = 'r', encoding = 'utf-8') as file: 
        reader = csv.DictReader(file)

        for linea_num, fila in enumerate(reader, start=2):
            try:
                movimiento = Movimiento(
                    tipo = fila["tipo"].strip(),
                    monto = float(fila["monto"]),
                    fecha = fila["fecha"].strip(),
                    hora = fila["hora"].strip(),
                    categoria = fila["categoria"].strip(),
                    nombre = fila["nombre"].strip()
                )
                registrar_movimiento(movimiento, db_path)
                importados += 1
            except (GastosError, ValueError, KeyError) as e:
                errores.append(f"Línea {linea_num}: {str(e)}")
                
    return {"importados": importados, "errores": errores}