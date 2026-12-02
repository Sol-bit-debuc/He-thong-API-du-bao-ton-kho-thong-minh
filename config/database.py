from sqlalchemy import create_engine
import urllib
from config.config import Config


def get_engine():
    # Chọn 1 trong 2 cách kết nối tùy theo cấu hình SQL của bạn
    if Config.DB_TRUSTED == "yes":
        conn_str = f"DRIVER={{{Config.DB_DRIVER}}};SERVER={Config.DB_SERVER};DATABASE={Config.DB_NAME};Trusted_Connection=yes;"
    else:
        conn_str = f"DRIVER={{{Config.DB_DRIVER}}};SERVER={Config.DB_SERVER},{Config.DB_PORT};DATABASE={Config.DB_NAME};UID={Config.DB_USER};PWD={Config.DB_PASSWORD};"

    return create_engine(f"mssql+pyodbc:///?odbc_connect={urllib.parse.quote_plus(conn_str)}")