import pandas as pd
from sqlalchemy import create_engine
import urllib
from config.config import Config

def get_sales_trend(days=30):
    conn_str = f"DRIVER={{{Config.DB_DRIVER}}};SERVER={Config.DB_SERVER};DATABASE={Config.DB_NAME};Trusted_Connection={Config.DB_TRUSTED};"
    engine = create_engine(f"mssql+pyodbc:///?odbc_connect={urllib.parse.quote_plus(conn_str)}")
    query = f"SELECT TOP {days} CAST([date] AS DATE) as date, SUM(sales_qty) as total FROM SalesData GROUP BY [date] ORDER BY [date] DESC"
    return pd.read_sql(query, engine).to_dict(orient='records')