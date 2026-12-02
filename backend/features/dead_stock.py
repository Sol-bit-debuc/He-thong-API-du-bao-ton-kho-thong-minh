import pandas as pd
from sqlalchemy import create_engine
import urllib
from config.config import Config


def get_dead_stock(days_threshold=90):

    conn_str = f"DRIVER={{{Config.DB_DRIVER}}};SERVER={Config.DB_SERVER};DATABASE={Config.DB_NAME};Trusted_Connection={Config.DB_TRUSTED};"
    engine = create_engine(f"mssql+pyodbc:///?odbc_connect={urllib.parse.quote_plus(conn_str)}")


    query = f"""
        SELECT i.item_id, p.item_name, i.current_stock
        FROM Inventory i
        JOIN Products p ON i.item_id = p.item_id
        WHERE i.current_stock > 0 
        AND i.item_id NOT IN (
            SELECT DISTINCT item_id 
            FROM SalesData 
            WHERE [date] >= DATEADD(day, -{days_threshold}, GETDATE())
        )
    """
    df = pd.read_sql(query, engine)
    return df.to_dict(orient='records')