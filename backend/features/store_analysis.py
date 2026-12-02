import pandas as pd
from sqlalchemy import create_engine
import urllib
from config.config import Config

def get_store_performance():
    conn_str = f"DRIVER={{{Config.DB_DRIVER}}};SERVER={Config.DB_SERVER};DATABASE={Config.DB_NAME};Trusted_Connection={Config.DB_TRUSTED};"
    engine = create_engine(f"mssql+pyodbc:///?odbc_connect={urllib.parse.quote_plus(conn_str)}")
    query = "SELECT store_id, SUM(sales_qty) as total_sales FROM SalesData GROUP BY store_id"
    return pd.read_sql(query, engine).to_dict(orient='records')