
️ Cài đặt


 2. Cài thư viện
bash
pip install -r requirements.txt

️ Cấu hình (.env)

Tạo file `.env` ở thư mục root và chỉnh sửa:

```env
API_URL=http://127.0.0.1:8000

 Nếu dùng CSV
TRAIN_DATA_PATH=data/train.csv
PRODUCT_DATA_PATH=data/products.csv

 Nếu dùng SQL Server
DB_SERVER=YOUR_SERVER_NAME
DB_NAME=YOUR_DATABASE_NAME
DB_DRIVER=ODBC Driver 17 for SQL Server
DB_TRUSTED=yes
```

---

## 📂 Dữ liệu cần có

Đảm bảo các file sau tồn tại:

```
backend/rf_model.pkl        # Model AI
data/train.csv              # Data train
data/products.csv           # Danh sách sản phẩm
```

---

## ▶️ Cách chạy

### 1. Chạy Backend (API)

```bash
python -m uvicorn backend.main:app --reload
```

👉 Mở trình duyệt:

```
http://127.0.0.1:8000
```

---

### 2. Chạy Frontend (UI)

```bash
streamlit run frontend/UI.py
```

   Test API
bash
http://127.0.0.1:8000/predict?store=1&item=1&date=2025-03-20

   Nếu lỗi không load được model

* Kiểm tra file:

backend/rf_model.pkl

   Nếu lỗi dữ liệu

* Kiểm tra đường dẫn trong `.env`
* Nên dùng path tương đối:

data/train.csv



Nếu lỗi database

* Kiểm tra SQL Server đang chạy
* Hoặc dùng fallback CSV

Nếu lỗi API

* Đảm bảo backend đang chạy trước
* Kiểm tra:


API_URL=http://127.0.0.1:8000





