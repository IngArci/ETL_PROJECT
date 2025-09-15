from pathlib import Path
import sys
import pandas as pd
from sqlalchemy import create_engine, text

# ----- Rutas del proyecto (montado en /opt/project dentro del contenedor) -----
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))  # para importar src.*

DATASET_DIR = PROJECT_ROOT / "dataset"
QUERIES_DIR = PROJECT_ROOT / "queries"
EXPORTS_DIR = PROJECT_ROOT / "exports"
CACHE_DIR = PROJECT_ROOT / ".airflow_cache"
DB_PATH = PROJECT_ROOT / "olist.db"    # DB del negocio (persistente)

# ----- Dependen de tu extract/load reales -----
from src.extract import extract as extract_fn
from src.load import load as load_fn
from orchestration.cache_utils import cache_dfs_as_csv, read_cached_csvs

# Mapeo CSV -> nombre de tabla (ajusta si quieres otros nombres)
CSV_TABLE_MAPPING = {
    "olist_customers_dataset.csv": "customers",
    "olist_geolocation_dataset.csv": "geolocation",
    "olist_order_items_dataset.csv": "order_items",
    "olist_order_payments_dataset.csv": "order_payments",
    "olist_order_reviews_dataset.csv": "order_reviews",
    "olist_orders_dataset.csv": "orders",
    "olist_products_dataset.csv": "products",
    "olist_sellers_dataset.csv": "sellers",
    "product_category_name_translation.csv": "product_category_translation",
}

# Endpoint de festivos que tu get_public_holidays espera (añade /{year}/BR)
PUBLIC_HOLIDAYS_URL = "https://date.nager.at/api/v3/PublicHolidays"

def _engine():
    # En Linux dentro del contenedor, ruta absoluta con 4 slashes tras sqlite:
    uri = "sqlite:////" + DB_PATH.as_posix().lstrip("/")
    return create_engine(uri, future=True)

def extract_to_cache(holidays_year: int | None = None):
    """
    Usa TU extract(csv_folder, csv_table_mapping, public_holidays_url)
    (Tu extract internamente fija year=2017 al llamar get_public_holidays).
    """
    dfs = extract_fn(
        csv_folder=str(DATASET_DIR),
        csv_table_mapping=CSV_TABLE_MAPPING,
        public_holidays_url=PUBLIC_HOLIDAYS_URL,
    )
    # Cachea todos los DataFrames como CSV (evitamos XCom pesados)
    cache_dfs_as_csv(dfs, CACHE_DIR)

def load_from_cache_to_sqlite():
    """
    Re-usa TU load(data_frames: Dict[str, DataFrame], database: Engine)
    """
    dfs = read_cached_csvs(CACHE_DIR)
    eng = _engine()
    with eng.begin() as conn:
        # tu load() recibe Engine, perfecto:
        load_fn(dfs, database=conn.connection.engine)  # Engine real desde la conexión

def transform_sql_and_export():
    """
    Ejecuta TODAS las queries de /queries y exporta a /exports/*.csv
    (además materializa cada resultado como tabla en SQLite)
    """
    EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
    eng = _engine()
    with eng.begin() as conn:
        for sql_file in sorted(QUERIES_DIR.glob("*.sql")):
            sql_text = sql_file.read_text(encoding="utf-8")
            out_name = sql_file.stem
            df = pd.read_sql_query(text(sql_text), conn)
            df.to_sql(out_name, conn, if_exists="replace", index=False)
            df.to_csv(EXPORTS_DIR / f"{out_name}.csv", index=False)

def summary_metrics():
    """Cuenta filas por tabla y lo imprime (útil para logs de Airflow)"""
    eng = _engine()
    rows = {}
    with eng.begin() as conn:
        tables = pd.read_sql_query(
            text("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"),
            conn,
        )["name"].tolist()
        for t in sorted(tables):
            n = pd.read_sql_query(text(f"SELECT COUNT(*) AS n FROM '{t}'"), conn)["n"].iloc[0]
            rows[t] = n
    print("=== SUMMARY ===")
    for t, n in rows.items():
        print(f"{t}: {n} rows")
    return rows
