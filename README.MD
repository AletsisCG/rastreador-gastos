# Rastreador de Gastos y Presupuesto Personal

API REST creada en Python con **FastAPI** y **SQLite** para gestionar ingresos, gastos, presupuestos por periodo e importación masiva de movimientos desde archivos CSV.

## Características principales

- **Registro y consulta de movimientos:** Soporte para ingresos y gastos con filtrado opcional por rango de fechas, ordenados del más reciente al más antiguo.
- **Resúmenes financieros:** Cálculo automático de ingresos totales, gastos totales, saldo y desglose de gastos por categoría en un periodo determinado.
- **Control de presupuestos:** Creación de límites de gasto por rango de fechas y evaluación en tiempo real (monto gastado, disponible y alerta de exceso).
- **Importación desde CSV:** Carga de archivos `.csv` con procesamiento tolerante a fallos (las filas con errores de validación se reportan sin detener la importación del resto).
- **Validaciones de dominio:** Reglas de negocio centralizadas con excepciones personalizadas y consultas SQL parametrizadas.

## Tecnologías utilizadas

- **Python 3**
- **FastAPI** & **Uvicorn** (API REST y documentación interactiva con Swagger UI)
- **Pydantic** (validación de esquemas de entrada)
- **SQLite3** (persistencia de datos)
- **Pytest** (pruebas unitarias y de servicios con bases de datos temporales)

## Estructura del proyecto

```text
rastreador-gastos/
├── app/
│   ├── database.py      # Conexión SQLite e inicialización de tablas
│   ├── exceptions.py    # Excepciones personalizadas de negocio
│   ├── main.py          # Configuración de FastAPI y endpoints REST
│   ├── models.py        # Modelos de dominio (Movimiento y Presupuesto)
│   └── services.py      # Lógica de negocio, consultas e importación CSV
├── tests/
│   ├── test_models.py   # Pruebas unitarias de validaciones y modelos
│   └── test_services.py # Pruebas de servicios con BD temporal (tmp_path)
├── requirements.txt
└── README.md
```

## Instalación y ejecución

1. Clona el repositorio y entra a la carpeta del proyecto:
   ```bash
   git clone https://github.com/AletsisCG/rastreador-gastos
   cd rastreador-gastos
   ```

2. Crea y activa un entorno virtual:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
   *(En Windows: `venv\Scripts\activate`)*

3. Instala las dependencias:
   ```bash
   pip install -r requirements.txt
   ```

4. Levanta el servidor de desarrollo:
   ```bash
   uvicorn app.main:app --reload
   ```

5. Abre la documentación interactiva en tu navegador:
   `http://127.0.0.1:8000/docs`

## Endpoints disponibles

| Método | Ruta | Descripción |
| :--- | :--- | :--- |
| `POST` | `/movimientos` | Registra un nuevo ingreso o gasto. |
| `GET` | `/movimientos` | Lista movimientos (filtros opcionales: `fecha_inicio`, `fecha_fin`). |
| `GET` | `/resumen` | Devuelve ingresos, gastos, saldo y desglose por categoría en un periodo. |
| `POST` | `/presupuestos` | Registra un presupuesto con monto máximo y rango de fechas. |
| `GET` | `/presupuestos/{presupuesto_id}` | Evalúa el estado de un presupuesto frente a los gastos del periodo. |
| `POST` | `/movimientos/importar-csv` | Importa movimientos desde un archivo `.csv`. |

### Formato esperado para el archivo CSV

```csv
tipo,monto,fecha,hora,categoria,nombre
INGRESO,1500.0,2026-12-10,09:00,Salario,Pago quincenal
GASTO,120.5,2026-12-10,14:15,Transporte,Gasolina
```

## Pruebas

Para ejecutar la suite de pruebas unitarias:

```bash
pytest -v
```