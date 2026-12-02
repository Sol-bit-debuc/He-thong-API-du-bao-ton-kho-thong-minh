import pandas as pd
from sqlalchemy import create_engine
import urllib
import os
import random

print(" BẮT ĐẦU KHỞI TẠO DỮ LIỆU...")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
path_products = os.path.join(BASE_DIR, "..", "data", "products.csv")
path_sales = os.path.join(BASE_DIR, "..", "data", "train.csv")

SERVER_NAME = r'localhost\SQLEXPRESS'
params = urllib.parse.quote_plus(
    f'DRIVER={{ODBC Driver 17 for SQL Server}};'
    f'SERVER={SERVER_NAME};'
    f'DATABASE=InventoryDB;'
    f'Trusted_Connection=yes;'
)
engine = create_engine(f"mssql+pyodbc:///?odbc_connect={params}")


try:

    if os.path.exists(path_products):
        print("Đang nạp danh sách sản phẩm...")
        df_p = pd.read_csv(path_products)
        df_p = df_p.rename(columns={'item_id': 'item_id', 'item_name': 'item_name'})
        df_p.to_sql('Products', engine, if_exists='append', index=False)
        print(" Đã nạp xong Products!")
    else:
        print(f" Không tìm thấy file: {path_products}")


    if os.path.exists(path_sales):
        print(" Đang nạp dữ liệu lịch sử bán hàng ")
        df_s = pd.read_csv(path_sales)


        df_s.columns = ['date', 'store_id', 'item_id', 'sales_qty']

        # Bơm dữ liệu
        df_s.to_sql('SalesData', engine, if_exists='append', index=False, chunksize=10000)
        print(f"✅ Đã nạp thành công {len(df_s):,} dòng dữ liệu!")
    else:
        print(f"❌ Không tìm thấy file: {path_sales}")


    print("📦 Đang khởi tạo bảng tồn kho (Inventory) với số lượng ngẫu nhiên...")


    all_item_ids = df_p['item_id'].unique()
    all_store_ids = df_s['store_id'].unique()

    inventory_records = []
    for s_id in all_store_ids:
        for i_id in all_item_ids:

            stock_level = random.randint(5, 150)
            inventory_records.append({
                'store_id': int(s_id),
                'item_id': int(i_id),
                'current_stock': stock_level
            })


    df_inventory = pd.DataFrame(inventory_records)


    df_inventory.to_sql('Inventory', engine, if_exists='append', index=False)
    print(f"✅ Đã nạp xong tồn kho cho {len(df_inventory):,} bản ghi (mỗi món một số khác nhau)!")

except Exception as e:
    print(f"LỖI : {e}")