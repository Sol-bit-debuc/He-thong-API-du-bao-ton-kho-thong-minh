import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Sử dụng giá trị mặc định nếu không tìm thấy trong file .env
    DB_DRIVER = os.getenv("DB_DRIVER", "ODBC Driver 17 for SQL Server")
    DB_SERVER = os.getenv("DB_SERVER", "localhost\SQLEXPRESS")
    DB_NAME = os.getenv("DB_NAME", "InventoryDB")
    DB_TRUSTED = os.getenv("DB_TRUSTED", "yes")