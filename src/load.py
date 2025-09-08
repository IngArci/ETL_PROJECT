from typing import Dict

from pandas import DataFrame
from sqlalchemy.engine.base import Engine


def load(data_frames: Dict[str, DataFrame], database: Engine):
    """Load the dataframes into the sqlite database.

    Args:
        data_frames (Dict[str, DataFrame]): A dictionary with keys as the table names
        and values as the dataframes.
    """
    # TODO: Implement this function. For each dataframe in the dictionary, you must
    # use pandas.Dataframe.to_sql() to load the dataframe into the database as a
    # table.
    # For the table name use the `data_frames` dict keys.
    for table_name, df in data_frames.items():
        if not isinstance(df, DataFrame):
            raise ValueError(f"El valor para la tabla '{table_name}' no es un DataFrame válido.")
        
        # Guardar el DataFrame en la base, reemplazando si ya existe
        df.to_sql(
            name=table_name,
            con=database,
            if_exists="replace",  # "append" si quieres agregar en lugar de sobrescribir
            index=False           # No guardar el índice de pandas como columna extra
        )
