import sqlite3
DB_GASTOS = "gastos.db"

def get_db_connection(db_path: str = DB_GASTOS):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn 

def init_db(db_path: str = DB_GASTOS):
    with get_db_connection(db_path) as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS movimientos (
            id INTEGER PRIMARY KEY AUTOINCREMENT, 
            tipo TEXT NOT NULL CHECK(tipo IN ('INGRESO', 'GASTO')),
            monto REAL NOT NULL CHECK(monto > 0),
            fecha TEXT NOT NULL,
            hora TEXT NOT NULL,
            categoria TEXT NOT NULL,
            nombre TEXT NOT NULL
        ) """)
        conn.execute("""
        CREATE TABLE IF NOT EXISTS presupuesto (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            monto_max REAL NOT NULL CHECK(monto_max > 0),
            fecha_inicio TEXT NOT NULL,
            fecha_fin TEXT NOT NULL
        )
        """)


