import io
import os
import zipfile
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from data_cleaning import clean

st.set_page_config(
    page_title="Dashboard RFM - Nhóm 07",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


def _read_table_from_bytes(file_bytes: bytes, filename: str) -> pd.DataFrame:
    name = filename.lower()
    if name.endswith(".zip"):
        with zipfile.ZipFile(io.BytesIO(file_bytes)) as zf:
            valid_files = [
                f for f in zf.namelist()
                if not f.startswith("__MACOSX") and f.lower().endswith((".csv", ".xlsx", ".xls"))
            ]
            if not valid_files:
                raise ValueError("File ZIP không chứa file .csv hoặc .xlsx nào bên trong.")
            inner_name = valid_files[0]
            with zf.open(inner_name) as inner_f:
                inner_bytes = inner_f.read()
                if inner_name.lower().endswith((".xlsx", ".xls")):
                    return pd.concat(pd.read_excel(io.BytesIO(inner_bytes), sheet_name=None).values(), ignore_index=True)
                return pd.read_csv(io.BytesIO(inner_bytes))
    elif name.endswith((".xlsx", ".xls")):
        return pd.concat(pd.read_excel(io.BytesIO(file_bytes), sheet_name=None).values(), ignore_index=True)
    else:
        return pd.read_csv(io.BytesIO(file_bytes))


@st.cache_data(show_spinner="Đang đọc và làm sạch dữ liệu Online Retail II (6 bước)...")
def load_and_clean_from_bytes(file_bytes: bytes, filename: str):
    df = _read_table_from_bytes(file_bytes, filename)
    df = df.rename(columns={
        "Invoice": "InvoiceNo",
        "Price": "UnitPrice",
        "Customer ID": "CustomerID",
    })
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
    df["InvoiceNo"] = df["InvoiceNo"].astype(str)
    df["StockCode"] = df["StockCode"].astype(str)

    df_clean, log_df = clean(df)
    log_df["% so với gốc"] = (log_df["Số dòng còn lại"] / len(df) * 100).round(2)
    return len(df), df_clean, log_df


@st.cache_data(show_spinner="Đang tính toán chỉ số RFM và kiểm chứng Năm 1 -> Năm 2...")
def compute_rfm_and_validation(df_clean: pd.DataFrame):
    y1 = df_clean[(df_clean["InvoiceDate"] >= "2009-12-01") & (df_clean["InvoiceDate"] <= "2010-11-30")]
    y2 = df_clean[(df_clean["InvoiceDate"] >= "2010-12-01") & (df_clean["InvoiceDate"] <= "2011-11-30")]

    snapshot_date = y1["InvoiceDate"].max() + pd.Timedelta(days=1)

    rfm = y1.groupby("CustomerID").agg(
        Recency=("InvoiceDate", lambda x: (snapshot_date - x.max()).days),
        Frequency=("InvoiceNo", "nunique"),
        Monetary=("TotalPrice", "sum"),
    ).reset_index()

    rfm["R_Score"] = pd.qcut(rfm["Recency"], 5, labels=[5, 4, 3, 2, 1]).astype(int)
    rfm["F_Score"] = pd.qcut(rfm["Frequency"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    rfm["M_Score"] = pd.qcut(rfm["Monetary"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)

    def assign_segment(row):
        r, f = row["R_Score"], row["F_Score"]
        if r >= 4 and f >= 4:
            return "Champions"
        elif f >= 4 and r == 3:
            return "Loyal Customers"
        elif r >= 4 and f in (2, 3):
            return "Potential Loyalists"
        elif r <= 2 and f >= 3:
            return "At Risk"
        elif r <= 2 and f <= 2:
            return "Lost Customers"
        else:
            return "Others"

    rfm["Segment"] = rfm.apply(assign_segment, axis=1)

    y2_cust = y2.groupby("CustomerID").agg(Y2_Monetary=("TotalPrice", "sum")).reset_index()
    y2_cust["Returned_Y2"] = 1

    val = rfm.merge(y2_cust, on="CustomerID", how="left")
    val["Y2_Monetary"] = val["Y2_Monetary"].fillna(0.0)
    val["Returned_Y2"] = val["Returned_Y2"].fillna(0).astype(int)
    return rfm, val


# ==============================================================================
# THANH MENU BÊN TRÁI (SIDEBAR)
# ==============================================================================
st.sidebar.title("📊 RFM Analytics - Nhóm 07")
st.sidebar.caption("Đồ án Lập trình căn bản Python • HCM-UTE")

page = st.sidebar.radio(
    "Chọn trang hiển thị:",
    [
        "1. Tổng quan & Làm sạch dữ liệu",
        "2. Phân khúc RFM (Năm 1)",
        "3. Kiểm chứng Năm 2 & Chiến lược",
    ],
)

st.sidebar.divider()
st.sidebar.subheader("📂 Nguồn dữ liệu")

uploaded_file = st.sidebar.file_uploader(
    "Tải lên file khác (nếu muốn đổi):",
    type=["csv", "xlsx", "xls", "zip"],
)

raw_rows = df_clean = log_df = None
if uploaded_file is not None:
    raw_rows, df_clean, log_df = load_and_clean_from_bytes(uploaded_file.getvalue(), uploaded_file.name)
    st.sidebar.caption(f"Đang dùng file tải lên: `{uploaded_file.name}`")
else:
    local_candidates = [
        "online_retail_II.csv.zip",
        "online_retail_II.zip",
        "online_retail_II.csv",
        "online_retail_II.xlsx",
    ]
    found_local = next((f for f in local_candidates if os.path.exists(f)), None)
    if found_local:
        with open(found_local, "rb") as fp:
            raw_rows, df_clean, log_df = load_and_clean_from_bytes(fp.read(), found_local)
        st.sidebar.caption(f"Đang dùng file có sẵn: `{found_local}`")

if df_clean is None:
    st.title("📊 Dashboard Phân khúc Khách hàng RFM — Nhóm 07")
    st.info(
        "Chưa tìm thấy file dữ liệu tự động trên server. "
        "Hãy kéo thả file `online_retail_II.csv.zip` (hoặc `.csv` / `.xlsx`) vào ô bên trái để chạy."
    )
    st.stop()

rfm_df, val_df = compute_rfm_and_validation(df_clean)

st.sidebar.success(
    f"Đã tải xong dữ liệu sạch:\n"
    f"• {len(df_clean):,} dòng ({len(df_clean)/raw_rows*100:.1f}%)\n"
    f"• {df_clean['CustomerID'].nunique():,} khách hàng"
)

# ==============================================================================
# TRANG 1: TỔNG QUAN & LÀM SẠCH DỮ LIỆU
# ==============================================================================
if page == "1. Tổng quan & Làm sạch dữ liệu":
    st.title("Tổng quan Hệ thống & Tiền xử lý Dữ liệu")
    st.caption("Bộ dữ liệu Online Retail II (UCI) — Quy trình lọc sạch 6 bước bằng Pandas (data_cleaning.py)")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Dòng dữ liệu sạch", f"{len(df_clean):,}", f"{len(df_clean)/raw_rows*100:.1f}% từ {raw_rows:,} gốc")
    c2.metric("Khách hàng định danh", f"{df_clean['CustomerID'].nunique():,}", f"{df_clean['InvoiceNo'].nunique():,} hóa đơn sạch")
    c3.metric("Tổng doanh thu", f"£{df_clean['TotalPrice'].sum()/1e6:,.2f}M", f"TB £{df_clean.groupby('InvoiceNo')['TotalPrice'].sum().mean():,.0f} / đơn")
    c4.metric("Phạm vi địa lý", f"{df_clean['Country'].nunique()} quốc gia", "12/2009 – 12/2011")

    st.divider()
    col_left, col_right = st.columns([1.2, 1])

    with col_left:
        st.subheader("Phễu làm sạch dữ liệu 6 bước")
        fig, ax = plt.subplots(figsize=(7.5, 4.0))
        nhan = log_df["Bước"][::-1]
        gia_tri = log_df["Số dòng còn lại"][::-1]
        bars = ax.barh(nhan, gia_tri, color="#0F4C5C", height=0.6)
        for bar, v in zip(bars, gia_tri):
            ax.text(v + 12000, bar.get_y() + bar.get_height() / 2, f"{v:,.0f}", va="center", fontsize=8.5)
        ax.set_xlim(0, gia_tri.max() * 1.18)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.set_xticks([])
        plt.tight_layout()
        st.pyplot(fig)

    with col_right:
        st.subheader("Nhật ký kiểm toán từng bước")
        st.dataframe(log_df, use_container_width=True, hide_index=True)

    st.subheader("Xem trước dữ liệu sạch (10 dòng đầu)")
    st.dataframe(df_clean.head(10), use_container_width=True, hide_index=True)

# ==============================================================================
# TRANG 2: PHÂN KHÚC RFM (NĂM 1)
# ==============================================================================
elif page == "2. Phân khúc RFM (Năm 1)":
    st.title("Phân khúc Khách hàng theo Mô hình RFM (Năm 1)")
    st.caption("Tập dữ liệu Năm 1 (12/2009 – 11/2010) — Chấm điểm phân vị 1–5 và chia tự động 5 nhóm mục tiêu")

    seg_order = ["Champions", "Loyal Customers", "Potential Loyalists", "At Risk", "Lost Customers"]
    rfm_5 = rfm_df[rfm_df["Segment"].isin(seg_order)]

    summary = rfm_5.groupby("Segment").agg(
        So_KH=("CustomerID", "count"),
        Recency_TB=("Recency", "mean"),
        Frequency_TB=("Frequency", "mean"),
        Monetary_TB=("Monetary", "mean"),
        Tong_Doanh_Thu=("Monetary", "sum"),
    ).reindex(seg_order).reset_index()

    summary["% KH"] = (summary["So_KH"] / len(rfm_df) * 100).round(1)
    summary["Recency_TB"] = summary["Recency_TB"].round(1)
    summary["Frequency_TB"] = summary["Frequency_TB"].round(1)
    summary["Monetary_TB"] = summary["Monetary_TB"].round(1)
    summary["Tong_Doanh_Thu"] = summary["Tong_Doanh_Thu"].round(1)

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Phân bố số lượng khách hàng theo phân khúc")
        fig1, ax1 = plt.subplots(figsize=(6.2, 3.8))
        ax1.bar(summary["Segment"], summary["So_KH"], color=["#0F4C5C", "#1B7A8A", "#5FA8B5", "#E07A5F", "#C84B31"])
        ax1.set_ylabel("Số khách hàng")
        ax1.tick_params(axis="x", rotation=18, labelsize=8.5)
        ax1.spines["top"].set_visible(False)
        ax1.spines["right"].set_visible(False)
        plt.tight_layout()
        st.pyplot(fig1)

    with c2:
        st.subheader("Bảng thống kê 5 phân khúc RFM")
        st.dataframe(summary, use_container_width=True, hide_index=True)

    st.divider()
    st.subheader("Lọc & Tải danh sách khách hàng theo phân khúc (CSV)")
    selected_seg = st.selectbox("Chọn phân khúc muốn xem & xuất file:", seg_order)
    filtered = rfm_df[rfm_df["Segment"] == selected_seg].sort_values("Monetary", ascending=False)
    st.dataframe(filtered.head(20), use_container_width=True, hide_index=True)

    csv_bytes = filtered.to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig")
    st.download_button(
        label=f"⬇️ Tải danh sách {selected_seg} ({len(filtered):,} KH) dạng CSV",
        data=csv_bytes,
        file_name=f"rfm_{selected_seg.lower().replace(' ', '_')}.csv",
        mime="text/csv",
    )

# ==============================================================================
# TRANG 3: KIỂM CHỨNG NĂM 2 & CHIẾN LƯỢC MARKETING
# ==============================================================================
else:
    st.title("Kiểm chứng Thực nghiệm Năm 1 → Năm 2 & Chiến lược Marketing")
    st.caption("Đối chiếu phân khúc Năm 1 với hành vi mua hàng thực tế ở Năm 2 (12/2010 – 11/2011)")

    seg_order = ["Champions", "Loyal Customers", "Potential Loyalists", "At Risk", "Lost Customers"]
    val_5 = val_df[val_df["Segment"].isin(seg_order)]
    total_y2_rev = val_df["Y2_Monetary"].sum()

    val_sum = val_5.groupby("Segment").agg(
        So_KH_Y1=("CustomerID", "count"),
        Ty_Le_Mua_Lai=("Returned_Y2", lambda x: round(x.mean() * 100, 1)),
        Doanh_Thu_Y2=("Y2_Monetary", "sum"),
    ).reindex(seg_order).reset_index()
    val_sum["% Doanh thu Năm 2"] = (val_sum["Doanh_Thu_Y2"] / total_y2_rev * 100).round(1)

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Tỷ lệ mua lại thực tế ở Năm 2 (%)")
        fig2, ax2 = plt.subplots(figsize=(6.2, 3.8))
        bars = ax2.barh(val_sum["Segment"][::-1], val_sum["Ty_Le_Mua_Lai"][::-1],
                        color=["#C84B31", "#E07A5F", "#5FA8B5", "#1B7A8A", "#0F4C5C"])
        for b, v in zip(bars, val_sum["Ty_Le_Mua_Lai"][::-1]):
            ax2.text(v + 1.5, b.get_y() + b.get_height() / 2, f"{v:.1f}%", va="center", fontweight="bold", fontsize=9)
        ax2.set_xlim(0, 108)
        ax2.spines["top"].set_visible(False)
        ax2.spines["right"].set_visible(False)
        plt.tight_layout()
        st.pyplot(fig2)

    with c2:
        st.subheader("Đóng góp doanh thu Năm 2 (%)")
        fig3, ax3 = plt.subplots(figsize=(6.2, 3.8))
        colors = ["#D97706", "#0F4C5C", "#1B7A8A", "#5FA8B5", "#94A3B8"]
        bars3 = ax3.bar(val_sum["Segment"], val_sum["% Doanh thu Năm 2"], color=colors)
        for b, v in zip(bars3, val_sum["% Doanh thu Năm 2"]):
            ax3.text(b.get_x() + b.get_width() / 2, v + 1.2, f"{v:.1f}%", ha="center", fontweight="bold", fontsize=9)
        ax3.set_ylim(0, 82)
        ax3.tick_params(axis="x", rotation=18, labelsize=8.5)
        ax3.spines["top"].set_visible(False)
        ax3.spines["right"].set_visible(False)
        plt.tight_layout()
        st.pyplot(fig3)

    st.subheader("Bảng tổng hợp kiểm chứng & Đề xuất hành động")
    strategies = {
        "Champions": "Giữ chân VIP, ưu tiên hàng mới, quà tri ân — không giảm giá sâu.",
        "Loyal Customers": "Gợi ý combo bán kèm, tích điểm theo mốc để nâng hạng lên Champions.",
        "Potential Loyalists": "Gửi email chào mừng & voucher có hạn kích thích đơn hàng tiếp theo.",
        "At Risk": "Cảnh báo sớm theo chu kỳ mua riêng, ưu tiên nhóm Monetary cao.",
        "Lost Customers": "Gửi 1 đợt ưu đãi lớn + khảo sát; ngừng gửi nếu im lặng để cắt chi phí.",
    }
    val_sum["Chiến lược Marketing đề xuất"] = val_sum["Segment"].map(strategies)
    st.dataframe(val_sum, use_container_width=True, hide_index=True)
