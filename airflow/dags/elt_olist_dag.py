import pendulum
import sys
from pathlib import Path
from airflow import DAG
from airflow.operators.python import PythonOperator

# El proyecto completo se monta en /opt/project dentro del contenedor
PROJECT_ROOT = Path("/opt/project")
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


DEFAULT_HOLIDAYS_YEAR = 2017  # tu extract hoy usa 2017 internamente (OK)

with DAG(
    dag_id="elt_olist_pipeline",
    description="ELT Olist (usa src.extract y src.load; cache CSV; SQLite + exports CSV)",
    start_date=pendulum.datetime(2025, 8, 1, tz="America/Bogota"),
    schedule_interval=None,     # manual (si quieres diario: "0 6 * * *")
    catchup=False,
    tags=["etl", "sqlite", "olist"],
) as dag:

    def _extract_task(**context):
        # Si luego tu extract usa un year dinámico, puedes leerlo desde conf:
        # conf = context.get("dag_run").conf or {}
        # holidays_year = conf.get("holidays_year", DEFAULT_HOLIDAYS_YEAR)
        from orchestration.pipeline_runner import extract_to_cache
        extract_to_cache()

    def _load_task(**_):
        from orchestration.pipeline_runner import load_from_cache_to_sqlite
        load_from_cache_to_sqlite()

    def _transform_task(**_):
        from orchestration.pipeline_runner import transform_sql_and_export
        transform_sql_and_export()

    def _summary_task(**_):
        from orchestration.pipeline_runner import summary_metrics
        summary_metrics()

    extract_task   = PythonOperator(task_id="extract_task",   python_callable=_extract_task)
    load_task      = PythonOperator(task_id="load_task",      python_callable=_load_task)
    transform_task = PythonOperator(task_id="transform_task", python_callable=_transform_task)
    summary_task   = PythonOperator(task_id="summary_task",   python_callable=_summary_task)

    extract_task >> load_task >> transform_task
    extract_task >> summary_task
