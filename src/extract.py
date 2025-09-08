from typing import Dict

import requests
import pandas as pd
from pandas import DataFrame, read_csv, read_json, to_datetime


def get_public_holidays(public_holidays_url: str, year: str) -> DataFrame:
    url = f"{public_holidays_url.rstrip('/')}/{year}/BR"
    try:
        resp = requests.get(url, timeout=30)
        resp.raise_for_status()
    except requests.exceptions.RequestException as e:
        # Cubre errores de red, timeouts y códigos HTTP 4xx/5xx
        raise SystemExit(f"Error solicitando festivos públicos: {e}") from e

    data = resp.json()
    df = pd.DataFrame(data)

    # Eliminar columnas solicitadas si existen
    df = df.drop(columns=[c for c in ("types", "counties") if c in df.columns], errors="ignore")

    # Convertir fecha a datetime (seguro frente a formatos inesperados)
    if "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"], errors="coerce")

    return df


def extract(
    csv_folder: str, csv_table_mapping: Dict[str, str], public_holidays_url: str
) -> Dict[str, DataFrame]:
    """Extract the data from the csv files and load them into the dataframes.
    Args:
        csv_folder (str): The path to the csv's folder.
        csv_table_mapping (Dict[str, str]): The mapping of the csv file names to the
        table names.
        public_holidays_url (str): The url to the public holidays.
    Returns:
        Dict[str, DataFrame]: A dictionary with keys as the table names and values as
        the dataframes.
    """
    dataframes = {
        table_name: read_csv(f"{csv_folder}/{csv_file}")
        for csv_file, table_name in csv_table_mapping.items()
    }

    holidays = get_public_holidays(public_holidays_url, "2017")

    dataframes["public_holidays"] = holidays

    return dataframes
