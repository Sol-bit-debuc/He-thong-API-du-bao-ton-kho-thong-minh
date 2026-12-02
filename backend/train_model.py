from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score


def train_model(df):
    # 1. Danh sách 10 đặc trưng đã xây dựng
    features = [
        "store_id", "item_id", "month", "day", "weekday",
        "year", "is_weekend", "is_holiday", "lag_7", "rolling_7"
    ]
    X = df[features]
    y = df["sales_qty"]

    # 2. Chia 80% để học, 20% để thi thử (Test set)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # 3. Huấn luyện mô hình
    model = RandomForestRegressor(n_estimators=50, random_state=42)
    model.fit(X_train, y_train)

    # 4. Kiểm tra trên tập dữ liệu AI chưa từng thấy
    y_pred = model.predict(X_test)

    # Tính toán các chỉ số
    mae = mean_absolute_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)

    print("\n" + "=" * 40)
    print("📈 KẾT QUẢ ĐÁNH GIÁ MÔ HÌNH:")
    print(f"- Sai số trung bình (MAE): {mae:.2f} sản phẩm")
    print(f"- Độ chính xác (R2 Score): {r2:.4f}")
    print("=" * 40)

    # Trả về model và tập dữ liệu test để vẽ biểu đồ ở file create_model
    return model, X_test, y_test