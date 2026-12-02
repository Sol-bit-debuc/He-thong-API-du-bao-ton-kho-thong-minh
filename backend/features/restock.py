import pandas as pd
from sqlalchemy import create_engine
import urllib
import datetime
from config.config import Config


def get_ai_restock_advice(inventory_system, store_id: int):
    advices = []
    # Lấy ngày mai để dự báo nhu cầu nhập hàng
    tomorrow = (datetime.date.today() + datetime.timedelta(days=1)).strftime('%Y-%m-%d')

    conn_str = f"DRIVER={{{Config.DB_DRIVER}}};SERVER={Config.DB_SERVER};DATABASE={Config.DB_NAME};Trusted_Connection={Config.DB_TRUSTED};"
    engine = create_engine(f"mssql+pyodbc:///?odbc_connect={urllib.parse.quote_plus(conn_str)}")

    # 1. Lấy tồn kho thực tế của chi nhánh hiện tại
    query = f"SELECT item_id, current_stock FROM Inventory WHERE store_id = {store_id}"
    df_inventory = pd.read_sql(query, engine)

    for _, row in df_inventory.iterrows():
        item_id = int(row['item_id'])
        current_stock = int(row['current_stock'])


        prediction = inventory_system.predict(store_id, item_id, tomorrow)
        forecast = prediction.get('forecast_quantity', 0)


        if forecast > current_stock:

            suggested_qty = (forecast * 2) - current_stock

            advices.append({
                "item_name": prediction.get('item_name', f"SP {item_id}"),
                "current_stock": current_stock,
                "forecast": forecast,
                "suggested_qty": int(suggested_qty) if suggested_qty > 0 else 0
            })

    return advices