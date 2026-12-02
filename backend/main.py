from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from model_logic import InventorySystem
from pydantic import BaseModel

app = FastAPI(
    title="AI Inventory Management API",
    description="Hệ thống API dự báo tồn kho thông minh",
    version="2.1"
)
class LoginRequest(BaseModel):
    username: str
    password: str
@app.post("/api/login", tags=["Auth"])
def api_login(req: LoginRequest):
    import pandas as pd
    from sqlalchemy import create_engine
    import urllib
    from config.config import Config

    conn_str = f"DRIVER={{{Config.DB_DRIVER}}};SERVER={Config.DB_SERVER};DATABASE={Config.DB_NAME};Trusted_Connection={Config.DB_TRUSTED};"
    engine = create_engine(f"mssql+pyodbc:///?odbc_connect={urllib.parse.quote_plus(conn_str)}")

    # Query kiểm tra user
    query = f"""
        SELECT username, full_name, role, store_id 
        FROM Users 
        WHERE username = '{req.username}' AND password = '{req.password}'
    """

    try:
        df_user = pd.read_sql(query, engine)
        if not df_user.empty:
            user_info = df_user.iloc[0].to_dict()
            # Xử lý store_id nếu là None (NaN trong Pandas)
            if pd.isna(user_info['store_id']):
                user_info['store_id'] = None
            else:
                user_info['store_id'] = int(user_info['store_id'])

            return {"status": "success", "user": user_info}
        else:
            return {"status": "error", "message": "Sai tên đăng nhập hoặc mật khẩu"}
    except Exception as e:
        return {"status": "error", "message": str(e)}
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
print("🚀 Đang khởi động hệ thống AI...")
inventory_system = InventorySystem()

@app.get("/api/products", tags=["Data"])
def get_products():
    """Trả về danh sách sản phẩm: [{'id': 1, 'name': 'Sản phẩm A'}, ...]"""
    if not inventory_system.item_map:
        return []
    # Chuyển từ Dictionary sang List of Dicts để Frontend không bị lỗi string indices
    return [{"id": int(k), "name": str(v)} for k, v in inventory_system.item_map.items()]

@app.get("/api/stores", tags=["Data"])
def get_stores():
    """Trả về danh sách chi nhánh"""
    # Tạo danh sách 10 chi nhánh mặc định
    return [{"id": i, "name": f"Chi nhánh số {i}"} for i in range(1, 11)]

@app.get("/predict", tags=["AI Dự báo"])
def predict_sales(
    store_id: int = Query(...),
    item_id: int = Query(...),
    target_date: str = Query(...)
):
    try:
        result = inventory_system.predict(store_id, item_id, target_date)
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/analytics/top-products", tags=["Analytics"])
def api_top_products(store_id: int = Query(1)):
    from features.top_products import get_top_selling_products
    return get_top_selling_products(store_id=store_id)
@app.get("/api/analytics/sales-trend", tags=["Analytics"])
def api_sales_trend():
    from features.sales_trend import get_sales_trend
    return get_sales_trend()

@app.get("/api/alerts/stock-status", tags=["Alerts"])
def api_stock_alerts(store_id: int = Query(1, description="ID chi nhánh cần xem")):
    from features.stock_alert import get_all_alerts
    return get_all_alerts(store_id=store_id)

@app.get("/api/strategy/restock", tags=["AI Strategy"])
def api_restock_advice(store_id: int = Query(1, description="ID chi nhánh cần tư vấn")):
    from features.restock import get_ai_restock_advice
    # Truyền thêm inventory_system và store_id vào hàm xử lý
    return get_ai_restock_advice(inventory_system, store_id)