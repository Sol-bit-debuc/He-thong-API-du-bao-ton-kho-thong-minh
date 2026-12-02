import sys
import os

# Cấp bản đồ: Ép Python lùi ra ngoài 1 bước để nhìn thấy thư mục 'config'
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.append(ROOT_DIR)

import pandas as pd
import joblib
import urllib
import holidays
from sqlalchemy import create_engine
from config.config import Config

# ... (Toàn bộ phần code class InventorySystem ở bên dưới bạn GIỮ NGUYÊN nhé) ...


class InventorySystem:
    def __init__(self):
        BASE_DIR = os.path.dirname(os.path.abspath(__file__))

        # Cấu hình chuỗi kết nối
        conn_str = (
            f"DRIVER={{{Config.DB_DRIVER}}};"
            f"SERVER={Config.DB_SERVER};"
            f"DATABASE={Config.DB_NAME};"
            f"Trusted_Connection={Config.DB_TRUSTED};"
        )
        params = urllib.parse.quote_plus(conn_str)
        self.engine = create_engine(f"mssql+pyodbc:///?odbc_connect={params}")

        self.item_map = {}
        self.vn_holidays = holidays.VN()

        # 1. Load Data từ DB để lấy tên sản phẩm
        try:
            df_p = pd.read_sql("SELECT item_id, item_name FROM Products", self.engine)
            self.item_map = {
                int(row['item_id']): str(row['item_name'])
                for _, row in df_p.iterrows()
            }
            print(" ĐÃ KẾT NỐI SQL SERVER THÀNH CÔNG!")
        except Exception as e:
            print(" Lỗi kết nối DB:", e)

        # 2. Load "Bộ Não" AI
        try:
            model_path = os.path.join(BASE_DIR, "rf_model.pkl")
            self.model = joblib.load(model_path)
            print("ĐÃ NẠP MODEL AI THÀNH CÔNG!")
        except Exception as e:
            print(" Lỗi nạp Model:", e)
            self.model = None

    def get_historical_features(self, store_id, item_id, target_date):
        """Hàm này tự động truy vấn SQL để lấy doanh số 7 ngày gần nhất"""
        query = f"""
            SELECT TOP 7 sales_qty 
            FROM SalesData 
            WHERE store_id = {store_id} AND item_id = {item_id} AND [date] < '{target_date}'
            ORDER BY [date] DESC
        """
        try:
            df_hist = pd.read_sql(query, self.engine)

            if len(df_hist) > 0:
                rolling_7 = df_hist['sales_qty'].mean()
                lag_7 = df_hist['sales_qty'].iloc[-1] if len(df_hist) == 7 else 0
            else:
                rolling_7 = 0
                lag_7 = 0

            return lag_7, rolling_7
        except Exception as e:
            print(f"Lỗi truy vấn lịch sử: {e}")
            return 0, 0

    def predict(self, store_id, item_id, target_date):
        if not self.model:
            return {"error": "Model chưa sẵn sàng, hãy kiểm tra lại file .pkl"}

        dt = pd.to_datetime(target_date)
        is_weekend = 1 if dt.dayofweek in [5, 6] else 0
        is_holiday = 1 if dt.date() in self.vn_holidays else 0
        lag_7, rolling_7 = self.get_historical_features(store_id, item_id, target_date)

        # Lắp ráp Input gửi cho AI (Khớp 100% với lúc Train)
        input_data = pd.DataFrame([{
            'store_id': store_id,
            'item_id': item_id,
            'month': dt.month,
            'day': dt.day,
            'weekday': dt.dayofweek,
            'year': dt.year,
            'is_weekend': is_weekend,
            'is_holiday': is_holiday,
            'lag_7': lag_7,
            'rolling_7': rolling_7
        }])

        try:
            prediction = self.model.predict(input_data)[0]

            return {
                "store_id": store_id,
                "item_id": item_id,
                "item_name": self.item_map.get(item_id, "Unknown"),
                "target_date": target_date,
                "forecast_quantity": max(0, round(prediction)),
                "ai_reasoning": {
                    "is_weekend": bool(is_weekend),
                    "is_holiday": bool(is_holiday),
                    "sales_last_week": float(lag_7),
                    "avg_sales_7_days": round(float(rolling_7), 2)
                }
            }
        except Exception as e:
            return {"error": f"Lỗi trong quá trình dự báo: {str(e)}"}