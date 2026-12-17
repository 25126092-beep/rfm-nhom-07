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
# CẤU HÌNH TRANG WEB STREAMLIT (NHÓM 07 - RFM & PERSONALIZED RECOMMENDATIONS)
# ==============================================================================
st.set_page_config(
    page_title="RFM Analytics & Gợi ý Sản phẩm - Nhóm 07",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ==============================================================================
# CSS TÙY CHỈNH: DARK-PURPLE PRO + THẺ SẢN PHẨM "MAY INTEREST YOU"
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

    /* Hero Banner */
    .hero-banner {
        background: linear-gradient(135deg, rgba(124, 58, 237, 0.25) 0%, rgba(236, 72, 153, 0.14) 50%, rgba(56, 189, 248, 0.12) 100%);
        border: 1px solid rgba(168, 85, 247, 0.4);
        border-radius: 16px;
        padding: 22px 28px;
        margin-bottom: 18px;
    }
    .hero-tag {
        color: #C084FC;
        font-size: 0.8rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        margin-bottom: 4px;
    }
    .hero-title {
        background: linear-gradient(90deg, #E9D5FF, #F472B6, #38BDF8);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 1.9rem;
        font-weight: 800;
        margin: 0;
    }
    .hero-sub {
        color: #CBD5E1;
        font-size: 0.92rem;
        margin-top: 6px;
        margin-bottom: 0;
    }

    /* KPI Card */
    div[data-testid="stMetric"] {
        background: rgba(28, 23, 58, 0.78);
        border: 1px solid rgba(168, 85, 247, 0.32);
        border-top: 3px solid #A855F7;
        border-radius: 14px;
        padding: 15px 18px;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.28);
    }
    div[data-testid="stMetricLabel"] { color: #CBD5E1 !important; font-size: 0.85rem !important; }
    div[data-testid="stMetricValue"] { color: #FFFFFF !important; font-weight: 800 !important; }

    /* Product Recommendation Card ("MAY INTEREST YOU") */
    .rec-section-title {
        font-size: 1.05rem;
        font-weight: 800;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: #E2E8F0;
        border-bottom: 2px solid #A855F7;
        padding-bottom: 6px;
        margin: 18px 0 14px 0;
        display: inline-block;
    }
    .prod-card {
        background: rgba(255, 255, 255, 0.96);
        color: #0F172A;
        border-radius: 14px;
        padding: 16px;
        height: 225px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        border: 1px solid rgba(168, 85, 247, 0.35);
        box-shadow: 0 10px 25px rgba(0, 0, 0, 0.3);
        margin-bottom: 14px;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .prod-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 14px 30px rgba(168, 85, 247, 0.32);
    }
    .prod-badge {
        display: inline-block;
        background: #F3E8FF;
        color: #7E22CE;
        font-size: 0.7rem;
        font-weight: 700;
        padding: 2px 8px;
        border-radius: 99px;
        margin-bottom: 6px;
    }
    .prod-title {
        color: #BE123C;
        font-size: 0.92rem;
        font-weight: 700;
        line-height: 1.3;
        min-height: 38px;
        overflow: hidden;
    }
    .prod-code {
        color: #64748B;
        font-size: 0.78rem;
        font-family: monospace;
        margin-top: 2px;
    }
    .prod-price {
        color: #0F172A;
        font-size: 1.05rem;
        font-weight: 800;
        margin-top: 6px;
    }
    .prod-stars {
        color: #E11D48;
        font-size: 0.9rem;
        letter-spacing: 1px;
    }
    .prod-meta {
        color: #475569;
        font-size: 0.75rem;
        font-weight: 600;
    }

    /* Profile Card */
    .cust-profile {
        background: rgba(28, 23, 58, 0.85);
        border: 1px solid rgba(56, 189, 248, 0.35);
        border-left: 5px solid #EC4899;
        border-radius: 14px;
        padding: 16px 20px;
        margin-bottom: 16px;
    }

    .stDownloadButton > button {
        background: linear-gradient(90deg, #7C3AED, #A855F7);
        color: #FFFFFF;
        border: none;
        border-radius: 10px;
        font-weight: 600;
        padding: 0.55rem 1.25rem;
    }
    footer {visibility: hidden;}
    </style>
    """,
    unsafe_allow_html=True,
)

SEG_ORDER = ["Champions", "Loyal Customers", "Potential Loyalists", "At Risk", "Lost Customers"]
SEG_COLORS = {
    "Champions": "#A855F7",
    "Loyal Customers": "#38BDF8",
    "Potential Loyalists": "#2DD4BF",
    "At Risk": "#F59E0B",
    "Lost Customers": "#F43F5E",
}
STRATEGIES = {
    "Champions": "Giữ chân VIP, ưu tiên hàng mới, quà tri ân — không giảm giá sâu.",
    "Loyal Customers": "Gợi ý combo bán kèm, tích điểm theo mốc để nâng hạng lên Champions.",
    "Potential Loyalists": "Gửi email chào mừng & voucher có hạn kích thích đơn hàng tiếp theo.",
    "At Risk": "Cảnh báo sớm theo chu kỳ mua riêng, ưu tiên nhóm Monetary cao.",
    "Lost Customers": "Gửi 1 đợt ưu đãi lớn + khảo sát; ngừng gửi nếu im lặng để cắt chi phí.",
}


# ==============================================================================
# HÀM ĐỌC FILE & LÀM SẠCH 6 BƯỚC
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


@st.cache_data(show_spinner="Đang tính toán chỉ số RFM & mô hình gợi ý...")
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


@st.cache_data(show_spinner=False)
def get_personalized_recommendations(df_clean: pd.DataFrame, rfm_df: pd.DataFrame, customer_id: str, top_k: int = 8):
    seg_row = rfm_df[rfm_df["CustomerID"] == customer_id]
    if seg_row.empty:
        return pd.DataFrame(), "Others"
    seg = seg_row["Segment"].iloc[0]

    # Tập khách hàng cùng phân khúc
    peer_ids = rfm_df[rfm_df["Segment"] == seg]["CustomerID"]
    peer_tx = df_clean[df_clean["CustomerID"].isin(peer_ids)]

    # Những sản phẩm chính khách này ĐÃ mua để lọc ra sản phẩm MỚI gợi ý
    bought_codes = set(df_clean[df_clean["CustomerID"] == customer_id]["StockCode"].unique())
    cand = peer_tx[~peer_tx["StockCode"].isin(bought_codes)].copy()
    if cand.empty:
        cand = peer_tx.copy()

    prod_stats = (
        cand.groupby(["StockCode", "Description"])
        .agg(
            So_KH_Mua=("CustomerID", "nunique"),
            Tong_SL=("Quantity", "sum"),
            Gia_TB=("UnitPrice", "mean"),
        )
        .reset_index()
        .sort_values(["So_KH_Mua", "Tong_SL"], ascending=[False, False])
        .head(top_k)
    )
    if not prod_stats.empty:
        max_buyers = max(prod_stats["So_KH_Mua"].max(), 1)
        prod_stats["Rating"] = (3.5 + 1.5 * (prod_stats["So_KH_Mua"] / max_buyers)).round(1)
    return prod_stats, seg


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


def _render_stars(rating: float) -> str:
    full = int(round(rating))
    full = max(1, min(5, full))
    return "★" * full + "☆" * (5 - full)


# ==============================================================================
# THANH MENU BÊN TRÁI (SIDEBAR)
# ==============================================================================
st.sidebar.markdown("## 🛍️ RFM Commerce")
st.sidebar.caption("Nhóm 07 • Lập trình căn bản Python • HCM-UTE")
st.sidebar.divider()

page = st.sidebar.radio(
    "Điều hướng Dashboard:",
    [
        "🛍️ 1. Gợi ý Sản phẩm Cá nhân hóa",
        "📊 2. Tổng quan & Làm sạch dữ liệu",
        "🎯 3. Phân khúc RFM (Năm 1)",
        "🚀 4. Kiểm chứng & Chiến lược",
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
            <div class="hero-tag">Đồ án Level 3 • RFM &amp; Personalized Recommendations • Nhóm 07</div>
            <p class="hero-title">RFM Analytics &amp; Gợi ý Sản phẩm Cá nhân hóa</p>
            <p class="hero-sub">GVHD: TS. Trần Vũ Hoàng • Kéo thả file <code>online_retail_II.csv.zip</code> vào thanh bên trái để khởi động</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.stop()

rfm_df, val_df = compute_rfm_and_validation(df_clean)

st.sidebar.success(
    f"Dữ liệu sạch đã sẵn sàng:\n"
    f"• {len(df_clean):,} dòng ({len(df_clean)/raw_rows*100:.1f}%)\n"
    f"• {df_clean['CustomerID'].nunique():,} khách hàng"
)


# ==============================================================================
# TRANG 1: GỢI Ý SẢN PHẨM CÁ NHÂN HÓA ("MAY INTEREST YOU")
# ==============================================================================
if page.startswith("🛍️"):
    st.markdown(
        """
        <div class="hero-banner">
            <div class="hero-tag">Personalized Product Recommendations • Ứng dụng thực tế mô hình RFM</div>
            <p class="hero-title">Gợi ý Sản phẩm Cá nhân hóa theo Khách hàng</p>
            <p class="hero-sub">Chọn một phân khúc &amp; mã khách hàng cụ thể — Hệ thống tự động đề xuất các sản phẩm nhóm đó ưa chuộng nhưng khách chưa từng mua</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_sel1, col_sel2, col_sel3 = st.columns([1.2, 1.3, 1])
    with col_sel1:
        chosen_seg = st.selectbox("1. Chọn phân khúc RFM:", SEG_ORDER, index=0)
    seg_customers = (
        rfm_df[rfm_df["Segment"] == chosen_seg]
        .sort_values("Monetary", ascending=False)["CustomerID"]
        .tolist()
    )
    with col_sel2:
        chosen_cust = st.selectbox("2. Chọn mã khách hàng (CustomerID):", seg_customers[:200])
    with col_sel3:
        top_k = st.slider("3. Số sản phẩm gợi ý:", min_value=4, max_value=8, value=4, step=4)

    cust_row = rfm_df[rfm_df["CustomerID"] == chosen_cust].iloc[0]
    seg_color = SEG_COLORS.get(chosen_seg, "#A855F7")

    st.markdown(
        f"""
        <div class="cust-profile" style="border-left-color:{seg_color};">
            <div style="display:flex; justify-content:space-between; flex-wrap:wrap; gap:12px; align-items:center;">
                <div>
                    <span style="background:{seg_color}; color:#FFF; padding:3px 10px; border-radius:99px; font-size:0.78rem; font-weight:700;">{chosen_seg}</span>
                    <span style="font-size:1.15rem; font-weight:800; margin-left:10px; color:#FFFFFF;">Khách hàng #{chosen_cust}</span>
                    <div style="color:#CBD5E1; font-size:0.86rem; margin-top:6px;">
                        Chiến lược đề xuất: <b>{STRATEGIES.get(chosen_seg, '')}</b>
                    </div>
                </div>
                <div style="display:flex; gap:20px; text-align:center;">
                    <div><div style="color:#94A3B8; font-size:0.75rem;">Recency</div><div style="font-weight:800; font-size:1.05rem;">{int(cust_row['Recency'])} ngày</div></div>
                    <div><div style="color:#94A3B8; font-size:0.75rem;">Frequency</div><div style="font-weight:800; font-size:1.05rem;">{int(cust_row['Frequency'])} đơn</div></div>
                    <div><div style="color:#94A3B8; font-size:0.75rem;">Monetary</div><div style="font-weight:800; font-size:1.05rem; color:#38BDF8;">£{cust_row['Monetary']:,.0f}</div></div>
                    <div><div style="color:#94A3B8; font-size:0.75rem;">Điểm RFM</div><div style="font-weight:800; font-size:1.05rem; color:#C084FC;">{int(cust_row['R_Score'])}-{int(cust_row['F_Score'])}-{int(cust_row['M_Score'])}</div></div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    recs_df, _ = get_personalized_recommendations(df_clean, rfm_df, chosen_cust, top_k=top_k)

    st.markdown('<div class="rec-section-title">MAY INTEREST YOU — GỢI Ý DÀNH RIÊNG CHO BẠN</div>', unsafe_allow_html=True)

    cols = st.columns(4)
    for idx, row in enumerate(recs_df.itertuples()):
        stars_str = _render_stars(row.Rating)
        title_short = str(row.Description).title()[:46]
        with cols[idx % 4]:
            st.markdown(
                f"""
                <div class="prod-card">
                    <div>
                        <span class="prod-badge">Top #{idx+1} trong {chosen_seg}</span>
                        <div class="prod-title">{title_short}</div>
                        <div class="prod-code">Mã SP: {row.StockCode}</div>
                    </div>
                    <div>
                        <div class="prod-price">£{row.Gia_TB:,.2f}</div>
                        <div class="prod-stars">{stars_str} <span style="color:#475569; font-size:0.8rem;">{row.Rating:.1f}/5</span></div>
                        <div class="prod-meta">{int(row.So_KH_Mua)} khách cùng nhóm đã mua</div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    with st.expander("📋 Xem lịch sử mua hàng gần nhất của khách hàng này"):
        hist = (
            df_clean[df_clean["CustomerID"] == chosen_cust]
            .sort_values("InvoiceDate", ascending=False)[["InvoiceNo", "InvoiceDate", "StockCode", "Description", "Quantity", "UnitPrice", "TotalPrice"]]
            .head(15)
        )
        st.dataframe(hist, use_container_width=True, hide_index=True)


# ==============================================================================
# TRANG 2: TỔNG QUAN & LÀM SẠCH DỮ LIỆU
# ==============================================================================
elif page.startswith("📊"):
    st.markdown(
        """
        <div class="hero-banner">
            <div class="hero-tag">Phần 2 • Online Retail II (UCI) • data_cleaning.py</div>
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
    tab1, tab2 = st.tabs(["📊 Phễu làm sạch 6 bước", "🗂️ Dữ liệu mẫu"])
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
        st.dataframe(df_clean.head(15), use_container_width=True, hide_index=True)


# ==============================================================================
# TRANG 3: PHÂN KHÚC RFM (NĂM 1)
# ==============================================================================
elif page.startswith("🎯"):
    st.markdown(
        """
        <div class="hero-banner">
            <div class="hero-tag">Phần 3 • Năm 1 (12/2009 – 11/2010) • rfm_segmentation.py</div>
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
            fig_cnt = px.bar(summary, x="Segment", y="So_KH", color="Segment", color_discrete_map=SEG_COLORS, text="So_KH", title="Số lượng khách hàng theo 5 phân khúc")
            fig_cnt.update_traces(texttemplate="%{text:,}", textposition="outside")
            fig_cnt.update_layout(showlegend=False, xaxis_title="", yaxis_title="Số khách hàng")
            st.plotly_chart(_plotly_dark_layout(fig_cnt, height=380), use_container_width=True)
        with c2:
            fig_pie = px.pie(summary, names="Segment", values="Tong_Doanh_Thu", color="Segment", color_discrete_map=SEG_COLORS, hole=0.48, title="Tỷ trọng doanh thu đóng góp theo phân khúc")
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
        st.download_button(label=f"⬇️ Tải danh sách {selected_seg} ({len(filtered):,} KH) dạng CSV", data=csv_bytes, file_name=f"rfm_{selected_seg.lower().replace(' ', '_')}.csv", mime="text/csv")


# ==============================================================================
# TRANG 4: KIỂM CHỨNG NĂM 2 & CHIẾN LƯỢC MARKETING
# ==============================================================================
else:
    st.markdown(
        """
        <div class="hero-banner">
            <div class="hero-tag">Phần 4 • Năm 2 (12/2010 – 11/2011) • validation_and_risk.py</div>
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
        fig_ret = px.bar(val_sum[::-1], x="Ty_Le_Mua_Lai", y="Segment", orientation="h", color="Segment", color_discrete_map=SEG_COLORS, text="Ty_Le_Mua_Lai", title="Tỷ lệ mua lại thực tế ở Năm 2 (%)")
        fig_ret.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
        fig_ret.update_layout(showlegend=False, xaxis_title="% Mua lại", yaxis_title="", xaxis_range=[0, 108])
        st.plotly_chart(_plotly_dark_layout(fig_ret, height=380), use_container_width=True)
    with c2:
        fig_rev = px.bar(val_sum, x="Segment", y="% Doanh thu Năm 2", color="Segment", color_discrete_map=SEG_COLORS, text="% Doanh thu Năm 2", title="Đóng góp doanh thu thực tế Năm 2 (%)")
        fig_rev.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
        fig_rev.update_layout(showlegend=False, xaxis_title="", yaxis_title="% Doanh thu", yaxis_range=[0, 88])
        st.plotly_chart(_plotly_dark_layout(fig_rev, height=380), use_container_width=True)

    st.subheader("Bảng tổng hợp kiểm chứng & Đề xuất hành động")
    val_sum["Chiến lược Marketing đề xuất"] = val_sum["Segment"].map(STRATEGIES)
    st.dataframe(val_sum, use_container_width=True, hide_index=True)
