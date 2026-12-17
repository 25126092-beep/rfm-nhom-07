import io
import os
import zipfile
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from data_cleaning import clean

# ==============================================================================
# CẤU HÌNH TRANG WEB STREAMLIT (NHÓM 07 - DARK-PURPLE PRO EDITION)
# ==============================================================================
st.set_page_config(
    page_title="Dashboard RFM - Nhóm 07",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ==============================================================================
# CSS TÙY CHỈNH: ĐỒNG BỘ TÔNG ĐEN – TÍM & THẺ KPI HIỆN ĐẠI
# ==============================================================================
st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(135deg, #0D0B1E 0%, #161233 55%, #1E1740 100%);
        color: #F1F5F9;
    }
    section[data-testid="stSidebar"] {
        background-color: #0F0C24;
        border-right: 1px solid rgba(168, 85, 247, 0.25);
    }

    /* Banner đầu trang */
    .hero-banner {
        background: linear-gradient(135deg, rgba(124, 58, 237, 0.22) 0%, rgba(56, 189, 248, 0.12) 100%);
        border: 1px solid rgba(168, 85, 247, 0.35);
        border-radius: 16px;
        padding: 20px 26px;
        margin-bottom: 18px;
    }
    .hero-tag {
        color: #C084FC;
        font-size: 0.82rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        margin-bottom: 4px;
    }
    .hero-title {
        background: linear-gradient(90deg, #E9D5FF, #38BDF8);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 1.85rem;
        font-weight: 800;
        margin: 0;
    }
    .hero-sub {
        color: #CBD5E1;
        font-size: 0.92rem;
        margin-top: 6px;
        margin-bottom: 0;
    }

    /* 4 thẻ KPI dạng card */
    div[data-testid="stMetric"] {
        background: rgba(28, 23, 58, 0.78);
        border: 1px solid rgba(168, 85, 247, 0.32);
        border-top: 3px solid #A855F7;
        border-radius: 14px;
        padding: 15px 18px;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.28);
    }
    div[data-testid="stMetricLabel"] {
        color: #CBD5E1 !important;
        font-size: 0.86rem !important;
    }
    div[data-testid="stMetricValue"] {
        color: #FFFFFF !important;
        font-weight: 800 !important;
    }
    div[data-testid="stMetricDelta"] {
        font-size: 0.8rem !important;
    }

    /* Nút tải CSV */
    .stDownloadButton > button {
        background: linear-gradient(90deg, #7C3AED, #A855F7);
        color: #FFFFFF;
        border: none;
        border-radius: 10px;
        font-weight: 600;
        padding: 0.55rem 1.25rem;
        transition: all 0.2s ease;
    }
    .stDownloadButton > button:hover {
        background: linear-gradient(90deg, #6D28D9, #9333EA);
        transform: translateY(-1px);
    }

    /* Tab styling */
    button[data-baseweb="tab"] {
        color: #CBD5E1;
        font-weight: 600;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #C084FC !important;
    }

    footer {visibility: hidden;}
    </style>
    """,
    unsafe_allow_html=True,
)

# Bảng màu Dark-Purple thống nhất cho 5 phân khúc RFM
SEG_ORDER = [
    "Champions",
    "Loyal Customers",
    "Potential Loyalists",
    "At Risk",
    "Lost Customers",
]
SEG_COLORS = {
    "Champions": "#A855F7",            # Tím neon
    "Loyal Customers": "#38BDF8",      # Xanh dương sáng
    "Potential Loyalists": "#2DD4BF",  # Xanh ngọc
    "At Risk": "#F59E0B",              # Vàng cam
    "Lost Customers": "#F43F5E",       # Đỏ hồng
}


# ==============================================================================
# HÀM ĐỌC FILE (CSV / XLSX / ZIP) & CHẠY LÀM SẠCH 6 BƯỚC
# ==============================================================================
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


@st.cache_data(show_spinner="Đang tính toán chỉ số RFM và kiểm chứng Năm 1 → Năm 2...")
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


def _plotly_dark_layout(fig, height=380):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(22, 18, 51, 0.45)",
        font=dict(color="#E2E8F0", size=12),
        height=height,
        margin=dict(l=20, r=20, t=42, b=24),
        hoverlabel=dict(bgcolor="#1E1B4B", font_size=12, font_color="#FFFFFF"),
    )
    return fig


# ==============================================================================
# THANH MENU BÊN TRÁI (SIDEBAR)
# ==============================================================================
st.sidebar.markdown("## 📊 RFM Analytics")
st.sidebar.caption("Nhóm 07 • Lập trình căn bản Python • HCM-UTE")
st.sidebar.divider()

page = st.sidebar.radio(
    "Điều hướng Dashboard:",
    [
        "🏠 1. Tổng quan & Làm sạch",
        "🎯 2. Phân khúc RFM (Năm 1)",
        "🚀 3. Kiểm chứng & Chiến lược",
    ],
)

st.sidebar.divider()
st.sidebar.subheader("📂 Nguồn dữ liệu")

uploaded_file = st.sidebar.file_uploader(
    "Tải lên file dữ liệu (nếu muốn đổi):",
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
    st.markdown(
        """
        <div class="hero-banner">
            <div class="hero-tag">Đồ án Level 3 • Customer Segmentation • Nhóm 07</div>
            <p class="hero-title">Dashboard Phân khúc Khách hàng RFM</p>
            <p class="hero-sub">GVHD: TS. Trần Vũ Hoàng • Ứng dụng Python &amp; Mô hình RFM trên bộ dữ liệu Online Retail II</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.info(
        "Chưa tìm thấy file dữ liệu tự động trên server. "
        "Hãy kéo thả file **`online_retail_II.csv.zip`** (hoặc `.csv` / `.xlsx`) vào ô bên trái để bắt đầu."
    )
    st.stop()

rfm_df, val_df = compute_rfm_and_validation(df_clean)

st.sidebar.success(
    f"Dữ liệu sạch đã sẵn sàng:\n"
    f"• {len(df_clean):,} dòng ({len(df_clean)/raw_rows*100:.1f}%)\n"
    f"• {df_clean['CustomerID'].nunique():,} khách hàng"
)


# ==============================================================================
# TRANG 1: TỔNG QUAN & LÀM SẠCH DỮ LIỆU
# ==============================================================================
if page.startswith("🏠"):
    st.markdown(
        """
        <div class="hero-banner">
            <div class="hero-tag">Phần 1 • Online Retail II (UCI) • data_cleaning.py</div>
            <p class="hero-title">Tổng quan Hệ thống &amp; Tiền xử lý Dữ liệu</p>
            <p class="hero-sub">Quy trình lọc sạch tự động 6 bước bằng Pandas • GVHD: TS. Trần Vũ Hoàng • Nhóm 07</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Dòng dữ liệu sạch", f"{len(df_clean):,}", f"{len(df_clean)/raw_rows*100:.1f}% từ {raw_rows:,} gốc")
    c2.metric("Khách hàng định danh", f"{df_clean['CustomerID'].nunique():,}", f"{df_clean['InvoiceNo'].nunique():,} hóa đơn sạch")
    c3.metric("Tổng doanh thu", f"£{df_clean['TotalPrice'].sum()/1e6:,.2f}M", f"TB £{df_clean.groupby('InvoiceNo')['TotalPrice'].sum().mean():,.0f} / đơn")
    c4.metric("Phạm vi địa lý", f"{df_clean['Country'].nunique()} quốc gia", "12/2009 – 12/2011")

    st.write("")
    tab1, tab2 = st.tabs(["📊 Phễu làm sạch 6 bước", "🗂️ Nhật ký & Dữ liệu mẫu"])

    with tab1:
        col_left, col_right = st.columns([1.25, 1])
        with col_left:
            fig_funnel = go.Figure(
                go.Funnel(
                    y=log_df["Bước"],
                    x=log_df["Số dòng còn lại"],
                    textposition="inside",
                    textinfo="value+percent initial",
                    marker=dict(color=["#7C3AED", "#8B5CF6", "#A855F7", "#6366F1", "#38BDF8", "#2DD4BF", "#10B981"][:len(log_df)]),
                )
            )
            fig_funnel.update_layout(title="Biểu đồ phễu: Số dòng còn lại qua từng bước lọc")
            st.plotly_chart(_plotly_dark_layout(fig_funnel, height=400), use_container_width=True)

        with col_right:
            st.subheader("Bảng kiểm toán làm sạch")
            st.dataframe(log_df, use_container_width=True, hide_index=True)

    with tab2:
        st.subheader("Xem trước dữ liệu sạch (15 dòng đầu)")
        st.dataframe(df_clean.head(15), use_container_width=True, hide_index=True)


# ==============================================================================
# TRANG 2: PHÂN KHÚC RFM (NĂM 1)
# ==============================================================================
elif page.startswith("🎯"):
    st.markdown(
        """
        <div class="hero-banner">
            <div class="hero-tag">Phần 2 • Năm 1 (12/2009 – 11/2010) • rfm_segmentation.py</div>
            <p class="hero-title">Phân khúc Khách hàng theo Mô hình RFM</p>
            <p class="hero-sub">Chấm điểm phân vị 1–5 (R, F, M) và tự động phân loại vào 5 nhóm mục tiêu trọng tâm</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    rfm_5 = rfm_df[rfm_df["Segment"].isin(SEG_ORDER)]
    summary = rfm_5.groupby("Segment").agg(
        So_KH=("CustomerID", "count"),
        Recency_TB=("Recency", "mean"),
        Frequency_TB=("Frequency", "mean"),
        Monetary_TB=("Monetary", "mean"),
        Tong_Doanh_Thu=("Monetary", "sum"),
    ).reindex(SEG_ORDER).reset_index()

    summary["% KH"] = (summary["So_KH"] / len(rfm_df) * 100).round(1)
    summary["Recency_TB"] = summary["Recency_TB"].round(1)
    summary["Frequency_TB"] = summary["Frequency_TB"].round(1)
    summary["Monetary_TB"] = summary["Monetary_TB"].round(1)
    summary["Tong_Doanh_Thu"] = summary["Tong_Doanh_Thu"].round(1)

    tab1, tab2, tab3 = st.tabs(["📈 Biểu đồ phân khúc", "📋 Bảng thống kê RFM", "⬇️ Xuất danh sách CSV"])

    with tab1:
        c1, c2 = st.columns(2)
        with c1:
            fig_cnt = px.bar(
                summary,
                x="Segment",
                y="So_KH",
                color="Segment",
                color_discrete_map=SEG_COLORS,
                text="So_KH",
                title="Số lượng khách hàng theo 5 phân khúc",
            )
            fig_cnt.update_traces(texttemplate="%{text:,}", textposition="outside")
            fig_cnt.update_layout(showlegend=False, xaxis_title="", yaxis_title="Số khách hàng")
            st.plotly_chart(_plotly_dark_layout(fig_cnt, height=380), use_container_width=True)

        with c2:
            fig_pie = px.pie(
                summary,
                names="Segment",
                values="Tong_Doanh_Thu",
                color="Segment",
                color_discrete_map=SEG_COLORS,
                hole=0.48,
                title="Tỷ trọng doanh thu đóng góp theo phân khúc",
            )
            fig_pie.update_traces(textposition="inside", textinfo="percent+label")
            fig_pie.update_layout(showlegend=False)
            st.plotly_chart(_plotly_dark_layout(fig_pie, height=380), use_container_width=True)

    with tab2:
        st.dataframe(summary, use_container_width=True, hide_index=True)

    with tab3:
        selected_seg = st.selectbox("Chọn phân khúc muốn xem & xuất file:", SEG_ORDER)
        filtered = rfm_df[rfm_df["Segment"] == selected_seg].sort_values("Monetary", ascending=False)
        st.dataframe(filtered.head(25), use_container_width=True, hide_index=True)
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
    st.markdown(
        """
        <div class="hero-banner">
            <div class="hero-tag">Phần 3 • Năm 2 (12/2010 – 11/2011) • validation_and_risk.py</div>
            <p class="hero-title">Kiểm chứng Thực nghiệm &amp; Chiến lược Marketing</p>
            <p class="hero-sub">Đối chiếu phân khúc Năm 1 với tỷ lệ mua lại và doanh thu thực tế ở Năm 2</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    val_5 = val_df[val_df["Segment"].isin(SEG_ORDER)]
    total_y2_rev = val_df["Y2_Monetary"].sum()

    val_sum = val_5.groupby("Segment").agg(
        So_KH_Y1=("CustomerID", "count"),
        Ty_Le_Mua_Lai=("Returned_Y2", lambda x: round(x.mean() * 100, 1)),
        Doanh_Thu_Y2=("Y2_Monetary", "sum"),
    ).reindex(SEG_ORDER).reset_index()
    val_sum["% Doanh thu Năm 2"] = (val_sum["Doanh_Thu_Y2"] / total_y2_rev * 100).round(1)

    c1, c2 = st.columns(2)
    with c1:
        fig_ret = px.bar(
            val_sum[::-1],
            x="Ty_Le_Mua_Lai",
            y="Segment",
            orientation="h",
            color="Segment",
            color_discrete_map=SEG_COLORS,
            text="Ty_Le_Mua_Lai",
            title="Tỷ lệ mua lại thực tế ở Năm 2 (%)",
        )
        fig_ret.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
        fig_ret.update_layout(showlegend=False, xaxis_title="% Mua lại", yaxis_title="", xaxis_range=[0, 108])
        st.plotly_chart(_plotly_dark_layout(fig_ret, height=380), use_container_width=True)

    with c2:
        fig_rev = px.bar(
            val_sum,
            x="Segment",
            y="% Doanh thu Năm 2",
            color="Segment",
            color_discrete_map=SEG_COLORS,
            text="% Doanh thu Năm 2",
            title="Đóng góp doanh thu thực tế Năm 2 (%)",
        )
        fig_rev.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
        fig_rev.update_layout(showlegend=False, xaxis_title="", yaxis_title="% Doanh thu", yaxis_range=[0, 88])
        st.plotly_chart(_plotly_dark_layout(fig_rev, height=380), use_container_width=True)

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
