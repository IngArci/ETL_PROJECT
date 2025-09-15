# Orquestación con Apache Airflow

Este documento explica cómo levantar y ejecutar el pipeline `elt_olist_pipeline` usando Apache Airflow en Docker.

---

## 🚀 Requisitos

- Docker y Docker Compose instalados
- Python 3.11+ (solo si quieres probar scripts fuera de Docker)

---

## 📂 Estructura del proyecto

ETL_PROJECT/
├── airflow/ # Configuración de Airflow + docker-compose.yml
│ ├── docker-compose.yml
│ └── dags/
│ └── elt_olist_dag.py
├── orchestration/ # Código Python del pipeline
│ ├── init.py
│ ├── extract.py
│ ├── load.py
│ └── pipeline_runner.py
├── src/ # Otros módulos del proyecto
└── AIRFLOW_SETUP.md # Este documento


---

## ⚙️ Instalación

1. Entra a la carpeta de Airflow:
   ```bash
   cd airflow

2. Levanta los contenedores:

docker compose up -d

3. Airflow estará disponible en:
👉 http://localhost:8080

Usuario por defecto:

user: airflow
pass: airflow

▶️ Ejecutar el DAG

Entra a la UI de Airflow.

Activa el DAG elt_olist_pipeline.

Haz clic en Trigger DAG ▶️ para lanzarlo.

Sigue los logs de cada tarea (extract_task, load_task, etc.) desde la interfaz.

🐞 Problemas comunes

Error ModuleNotFoundError: No module named 'orchestration'
Asegúrate de que:

Existe orchestration/__init__.py.

En docker-compose.yml está montado el volumen:

- ../:/opt/project


En elt_olist_dag.py se añade:

import sys
from pathlib import Path
PROJECT_ROOT = Path("/opt/project")
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


Error en festivos públicos (API offline)
Verifica que tienes internet o cambia el año/URL en extract.py.

✅ Conclusión

Con esta configuración, cualquier persona del equipo puede:

Clonar el repo.

Ir a airflow/.

Correr docker compose up -d.

Ejecutar el DAG elt_olist_pipeline desde la interfaz web.

