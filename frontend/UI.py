import streamlit as st
import requests
import pandas as pd
import plotly.express as px
st.set_page_config(page_title="Hệ Thống Kho AI", layout="wide", page_icon="🏢")
API_URL = "http://127.0.0.1:8000"

required_keys = {
    "logged_in": False,
    "username": "",
    "role": "",
    "store_id": None,
    "name": ""
}

for key, default_value in required_keys.items():
    if key not in st.session_state:
        st.session_state[key] = default_value


if not st.session_state["logged_in"]:
    st.markdown("<h1 style='text-align: center;'>🔐 Cổng Đăng Nhập Hệ Thống AI</h1>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        with st.form("login_form"):
            username = st.text_input("Tên đăng nhập")
            password = st.text_input("Mật khẩu", type="password")

            # Đã thay use_container_width=True thành width='stretch' theo bản cập nhật mới
            submitted = st.form_submit_button("Đăng nhập", width='stretch')

            if submitted:
                login_success = False

                try:
                    # Gọi API xuống Backend kiểm tra DB
                    res = requests.post(f"{API_URL}/api/login", json={
                        "username": username,
                        "password": password
                    }).json()

                    if res.get("status") == "success":
                        user_data = res["user"]
                        st.session_state.update({
                            "logged_in": True,
                            "username": user_data["username"],
                            "role": user_data["role"],
                            "store_id": user_data["store_id"],
                            "name": user_data["full_name"]
                        })
                        login_success = True  # Đánh dấu là đã thành công
                    else:
                        st.error(res.get("message", "Sai tài khoản hoặc mật khẩu!"))
                except Exception as e:
                    st.error("Lỗi kết nối Backend! Hãy chắc chắn Uvicorn đang chạy.")
                if login_success:
                    st.success("Đăng nhập thành công!")
                    st.rerun()
    st.stop()
@st.cache_data(ttl=600)
def fetch_metadata(endpoint):
    try:
        response = requests.get(f"{API_URL}/api/{endpoint}")
        data = response.json()
        return data if isinstance(data, list) else []
    except:
        return []
products_raw = fetch_metadata("products")
stores_raw = fetch_metadata("stores")
name_to_id_product = {p['name']: p['id'] for p in products_raw} if products_raw else {}
name_to_id_store = {s['name']: s['id'] for s in stores_raw} if stores_raw else {}


available_stores = []
if name_to_id_store:
    if st.session_state["role"] == "Admin":
        available_stores = list(name_to_id_store.keys())
    else:
        manager_store_id = st.session_state["store_id"]
        manager_store_name = next((name for name, id in name_to_id_store.items() if id == manager_store_id), None)
        available_stores = [manager_store_name] if manager_store_name else []


st.sidebar.title("🏢 Quản Lý Kho AI")
st.sidebar.info(f"👤 **{st.session_state['name']}**\n\n🔑 Quyền: {st.session_state['role']}")

if st.sidebar.button("🚪 Đăng xuất", width='stretch'):
    st.session_state.clear()
    st.rerun()

st.sidebar.divider()

menu = ["📊 Tổng quan", "🔮 Dự báo doanh số", "🚨 Cảnh báo kho", "📦 Gợi ý nhập hàng"]
if "current_tab" not in st.session_state:
    st.session_state.current_tab = menu[0]

st.sidebar.markdown("### 🎛️ Chọn tính năng")

for m in menu:
    btn_type = "primary" if st.session_state.current_tab == m else "secondary"
    if st.sidebar.button(m, type=btn_type, width='stretch'):
        st.session_state.current_tab = m
        st.rerun()

choice = st.session_state.current_tab
# TAB 1: TỔNG QUAN
if choice == "📊 Tổng quan":
    st.title("Phân Tích Hoạt Động Theo Chi Nhánh")

    if name_to_id_store and available_stores:
        selected_store_name = st.selectbox("Xem dữ liệu của chi nhánh:", available_stores, key="sb_overview")
        s_id = name_to_id_store[selected_store_name]

        st.divider()

        col1, col2 = st.columns(2)

        with col1:
            st.subheader(f"Top 5 Sản phẩm bán chạy tại {selected_store_name}")
            try:
                res_top = requests.get(f"{API_URL}/api/analytics/top-products", params={"store_id": s_id}).json()
                if res_top:
                    df_top = pd.DataFrame(res_top)
                    fig = px.bar(df_top, x='item_name', y='total_sold',
                                 labels={'item_name': 'Sản phẩm', 'total_sold': 'Số lượng bán'},
                                 color='total_sold', color_continuous_scale='Reds')
                    st.plotly_chart(fig, width='stretch')
                else:
                    st.write("Chi nhánh này chưa có dữ liệu bán hàng.")
            except:
                st.error("Chưa kết nối được Backend!")

        with col2:
            st.subheader("Xu hướng doanh số toàn hệ thống")
            try:
                res_trend = requests.get(f"{API_URL}/api/analytics/sales-trend").json()
                if res_trend:
                    df_trend = pd.DataFrame(res_trend)
                    st.line_chart(df_trend.set_index('date')['total'])
            except:
                st.error("Chưa kết nối được Backend!")
    else:
        st.warning("Đang tải dữ liệu cửa hàng hoặc bạn không có quyền truy cập!")

# TAB 2: DỰ BÁO
elif choice == "🔮 Dự báo doanh số":
    st.title("🧠 Trí Tuệ Nhân Tạo Dự Báo")

    if name_to_id_store and name_to_id_product and available_stores:
        with st.form("predict_form"):
            st.write(f"**Dự báo tổng thể cho toàn bộ sản phẩm**")

            # Chỉ còn 2 cột: Cửa hàng và Ngày (Bỏ ô chọn sản phẩm)
            c1, c2 = st.columns(2)
            with c1:
                selected_store = st.selectbox("Chọn Chi nhánh", available_stores, key="sb_predict_store")
            with c2:
                target_date = st.date_input("Ngày dự báo")

            submit = st.form_submit_button("🚀 Chạy dự báo toàn bộ mặt hàng", width='stretch')

        if submit:
            s_id = name_to_id_store[selected_store]

            # 1. Tạo thanh tiến trình chạy cho "ngầu"
            progress_text = "AI đang phân tích dữ liệu lịch sử..."
            my_bar = st.progress(0, text=progress_text)

            results = []
            total_items = len(name_to_id_product)

            # 2. Vòng lặp: Gửi từng sản phẩm xuống Backend để AI dự báo
            for i, (p_name, p_id) in enumerate(name_to_id_product.items()):
                # Cập nhật chữ trên thanh tiến trình
                my_bar.progress((i) / total_items, text=f"Đang tính toán cho: {p_name}...")

                try:
                    res = requests.get(f"{API_URL}/predict", params={
                        "store_id": s_id, "item_id": p_id, "target_date": str(target_date)
                    }).json()

                    if "error" not in res:
                        # Gom kết quả thành 1 dòng trong bảng
                        results.append({
                            "Tên sản phẩm": p_name,
                            "Dự báo bán ra": res['forecast_quantity'],
                            "Cơ sở dữ liệu (AI nhận định)": res['ai_reasoning']['sales_last_week']
                        })
                except:
                    pass  # Nếu có lỗi 1 món thì bỏ qua, chạy tiếp món khác

            my_bar.progress(100, text="Hoàn tất!")
            my_bar.empty()

            if results:
                st.success(f"✅ Báo cáo dự báo ngày {target_date} tại {selected_store}")
                df_results = pd.DataFrame(results)


                st.dataframe(
                    df_results.style.background_gradient(subset=['Dự báo bán ra'], cmap='Blues'),
                    hide_index=True,
                    width='stretch'
                )
            else:
                st.error("Lỗi: Không thể lấy dữ liệu dự báo từ hệ thống AI!")
    else:
        st.warning("Đang tải dữ liệu... Hãy chắc chắn Backend đang chạy.")
# TAB 3: CẢNH BÁO KHO
elif choice == "🚨 Cảnh báo kho":
    st.title("🔍 Kiểm Tra Tồn Kho Theo Chi Nhánh")

    if name_to_id_store and available_stores:
        selected_store_name = st.selectbox("Chọn chi nhánh muốn kiểm tra", available_stores, key="sb_alert")
        s_id = name_to_id_store[selected_store_name]

        try:
            res = requests.get(f"{API_URL}/api/alerts/stock-status", params={"store_id": s_id}).json()

            st.divider()

            col_l, col_h = st.columns(2)
            with col_l:
                st.error(f"Sắp hết hàng tại {selected_store_name}")
                if res.get("low_stock"):
                    df_l = pd.DataFrame(res["low_stock"])
                    st.dataframe(df_l[['item_name', 'current_stock']].rename(
                        columns={'item_name': 'Tên sản phẩm', 'current_stock': 'Số lượng tồn'}
                    ), hide_index=True, width='stretch')
                else:
                    st.success("Không có mặt hàng nào sắp hết.")

            with col_h:
                st.warning(f"Tồn nhiều tại {selected_store_name}")
                if res.get("high_stock"):
                    df_h = pd.DataFrame(res["high_stock"])
                    st.dataframe(df_h[['item_name', 'current_stock']].rename(
                        columns={'item_name': 'Tên sản phẩm', 'current_stock': 'Số lượng tồn'}
                    ), hide_index=True, width='stretch')
                else:
                    st.info("Không có hàng tồn kho quá mức.")
        except:
            st.error("Chưa kết nối được Backend!")
    else:
        st.warning("Đang tải dữ liệu...")

# TAB 4: CHIẾN LƯỢC NHẬP HÀNG
elif choice == "📦 Gợi ý nhập hàng":
    st.title("💡 Chiến Lược Nhập Hàng Thông Minh")

    if name_to_id_store and available_stores:
        selected_store_name = st.selectbox("Bạn muốn xem tư vấn nhập hàng cho chi nhánh nào?", available_stores,
                                           key="sb_restock")
        s_id = name_to_id_store[selected_store_name]

        st.info(f"AI đang phân tích dữ liệu tồn kho tại **{selected_store_name}** và dự báo nhu cầu ngày mai...")
        try:
            res = requests.get(f"{API_URL}/api/strategy/restock", params={"store_id": s_id}).json()
            if res:
                df_r = pd.DataFrame(res)
                st.write(f"### Danh sách sản phẩm cần nhập cho {selected_store_name}:")
                st.table(df_r.rename(columns={
                    'item_name': 'Tên sản phẩm',
                    'current_stock': 'Tồn kho hiện tại',
                    'forecast': 'Dự báo bán ngày mai',
                    'suggested_qty': 'Số lượng gợi ý nhập'
                }))
            else:
                st.success(f"✅ Tuyệt vời! Tồn kho tại **{selected_store_name}** vẫn rất đầy đủ cho ngày mai.")
        except:
            st.error("Chưa kết nối được Backend!")
    else:
        st.warning("Đang tải dữ liệu...")