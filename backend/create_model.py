import pandas as pd
import joblib
import os
import holidays
import matplotlib.pyplot as plt
from train_model import train_model


print("1. Đang đọc dữ liệu train.csv...")
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
csv_path = os.path.join(BASE_DIR, "..", "data", "train.csv")

df = pd.read_csv(csv_path)
# Đổi tên cột cho đồng bộ với toàn hệ thống
df.columns = ['date', 'store_id', 'item_id', 'sales_qty']
df['date'] = pd.to_datetime(df['date'])

print("2. Đang tạo Ký ức cho AI (Tính toán Quá khứ, Ngày lễ, Cuối tuần)...")
# Phải sắp xếp theo thời gian thì mới lấy doanh số 7 ngày trước chuẩn xác được
df = df.sort_values(['store_id', 'item_id', 'date'])

df['year'] = df['date'].dt.year
df['month'] = df['date'].dt.month
df['day'] = df['date'].dt.day
df['weekday'] = df['date'].dt.dayofweek
df['is_weekend'] = df['weekday'].isin([5, 6]).astype(int)

# Thêm ngày lễ Việt Nam
print(" -> Đang đối chiếu lịch Ngày lễ...")
vn_holidays = holidays.VN()
df['is_holiday'] = df['date'].dt.date.apply(lambda x: 1 if x in vn_holidays else 0)

# Ký ức AI (Lag_7 và Rolling_7)
print(" -> Đang tính toán doanh số 7 ngày trước...")
df['lag_7'] = df.groupby(['store_id', 'item_id'])['sales_qty'].shift(7)
df['rolling_7'] = df.groupby(['store_id', 'item_id'])['sales_qty'].transform(lambda x: x.shift(1).rolling(window=7).mean())

print(" -> Đang dọn dẹp dữ liệu trống...")
# Tính 7 ngày trước sẽ làm 7 ngày đầu tiên bị rỗng (NaN), ta cần xóa đi
df = df.dropna()

print("3. Đang huấn luyện AI (Quá trình này mất khoảng 1-3 phút)...")
# Gọi hàm từ file train_model.py
model = train_model(df)

print("4. Đang lưu bộ não AI thành file rf_model.pkl...")
model_path = os.path.join(BASE_DIR, 'rf_model.pkl')
joblib.dump(model, model_path)

# Gọi hàm huấn luyện mới và nhận thêm dữ liệu test
model, X_test, y_test = train_model(df)

# 4. VẼ BIỂU ĐỒ SO SÁNH (Để cho vào báo cáo)
print("5. Đang vẽ biểu đồ đánh giá...")
y_pred = model.predict(X_test)

plt.figure(figsize=(12, 6))
# Lấy 100 điểm dữ liệu đầu tiên để biểu đồ không bị quá dày
plt.plot(y_test.values[:100], label='Thực tế (Actual)', color='blue', linewidth=2)
plt.plot(y_pred[:100], label='Dự báo (AI Prediction)', color='red', linestyle='--', linewidth=2)

plt.title('So sánh Số lượng Thực tế vs AI Dự báo', fontsize=14)
plt.xlabel('Mẫu thử nghiệm', fontsize=12)
plt.ylabel('Số lượng bán (Qty)', fontsize=12)
plt.legend()
plt.grid(True, alpha=0.3)

# Lưu thành file ảnh
plt.savefig(os.path.join(BASE_DIR, 'evaluation_chart.png'))
print(" Đã lưu biểu đồ tại: evaluation_chart.png")

# 5. Lưu model
joblib.dump(model, os.path.join(BASE_DIR, 'rf_model.pkl'))
print(" Hoàn tất!")