import pandas as pd
from sqlalchemy import create_engine
import urllib
from config.config import Config


def get_all_alerts(store_id: int, low_threshold=12, high_threshold=100):
    conn_str = f"DRIVER={{{Config.DB_DRIVER}}};SERVER={Config.DB_SERVER};DATABASE={Config.DB_NAME};Trusted_Connection={Config.DB_TRUSTED};"
    engine = create_engine(f"mssql+pyodbc:///?odbc_connect={urllib.parse.quote_plus(conn_str)}")


    query_base = f"""
        SELECT p.item_name, i.current_stock 
        FROM Inventory i 
        JOIN Products p ON i.item_id = p.item_id 
        WHERE i.store_id = {store_id}
    """


    df_low = pd.read_sql(f"{query_base} AND i.current_stock < {low_threshold}", engine)

    df_high = pd.read_sql(f"{query_base} AND i.current_stock > {high_threshold}", engine)

    return {
        "low_stock": df_low.to_dict(orient='records'),
        "high_stock": df_high.to_dict(orient='records')
    }