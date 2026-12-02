import pandas as pd
from sqlalchemy import create_engine
import urllib
from config.config import Config

def get_high_stock(threshold=100):
    conn_str = f"DRIVER={{{Config.DB_DRIVER}}};SERVER={Config.DB_SERVER};DATABASE={Config.DB_NAME};Trusted_Connection={Config.DB_TRUSTED};"
    engine = create_engine(f"mssql+pyodbc:///?odbc_connect={urllib.parse.quote_plus(conn_str)}")
    query = f"SELECT i.item_id, p.item_name, i.current_stock FROM Inventory i JOIN Products p ON i.item_id = p.item_id WHERE i.current_stock > {threshold}"
    return pd.read_sql(query, engine).to_dict(orient='records')