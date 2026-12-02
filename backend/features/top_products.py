import pandas as pd
from sqlalchemy import create_engine
import urllib
from config.config import Config


def get_top_selling_products(store_id: int, limit=5):
    conn_str = f"DRIVER={{{Config.DB_DRIVER}}};SERVER={Config.DB_SERVER};DATABASE={Config.DB_NAME};Trusted_Connection={Config.DB_TRUSTED};"
    engine = create_engine(f"mssql+pyodbc:///?odbc_connect={urllib.parse.quote_plus(conn_str)}")

    # SQL JOIN để lấy tên sản phẩm và lọc theo chi nhánh
    query = f"""
        SELECT TOP {limit} p.item_name, SUM(s.sales_qty) as total_sold
        FROM SalesData s
        JOIN Products p ON s.item_id = p.item_id
        WHERE s.store_id = {store_id}
        GROUP BY p.item_name
        ORDER BY total_sold DESC
    """

    return pd.read_sql(query, engine).to_dict(orient='records')