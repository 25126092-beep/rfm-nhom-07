import io
import os
import zipfile
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from streamlit_option_menu import option_menu
from data_cleaning import clean

# ==============================================================================
# CẤU HÌNH TRANG WEB (RFM STUDIO PRO — EXECUTIVE SAAS EDITION)
# ==============================================================================
st.set_page_config(
    page_title="RFM Studio • Nhóm 07",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ==============================================================================
# CSS CHUYÊN NGHIỆP: ĐỒNG BỘ MỌI WIDGET + CARD CONTAINER + TYPOGRAPHY
# ==============================================================================
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
        -webkit-font-smoothing: antialiased;
    }

    .stApp {
        background-color: #09090B;
        color: #F4F4F5;
    }

    /* Ẩn hoàn toàn Sidebar và chrome mặc định của Streamlit */
    section[data-testid="stSidebar"],
    button[data-testid="collapsedControl"],
    #MainMenu, footer, header {
        display: none !important;
        visibility: hidden !important;
    }

    .block-container {
        padding-top: 1.4rem !important;
        padding-bottom: 2.8rem !important;
        max-width: 1340px !important;
    }

    /* Biến st.container(border=True) thành Bento Card thực thụ */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #111115 !important;
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        border-radius: 16px !important;
        padding: 18px 20px !important;
        box-shadow: 0 4px 24px rgba(0, 0, 0, 0.25);
    }

    /* Top Header Bar */
    .topbar {
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 12px;
        padding: 6px 2px 16px 2px;
        border-bottom: 1px solid rgba(255, 255, 255, 0.08);
        margin-bottom: 16px;
    }
    .brand {
        display: flex;
        align-items: center;
        gap: 12px;
    }
    .brand-logo {
        width: 34px;
        height: 34px;
        border-radius: 10px;
        background: linear-gradient(135deg, #8B5CF6 0%, #6366F1 100%);
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 800;
        font-size: 0.95rem;
        color: #FFFFFF;
        box-shadow: 0 0 18px rgba(139, 92, 246, 0.45);
    }
    .brand-title {
        font-size: 1.12rem;
        font-weight: 700;
        color: #FAFAFA;
        letter-spacing: -0.02em;
        line-height: 1.15;
    }
    .brand-sub {
        font-size: 0.74rem;
        color: #71717A;
        font-weight: 500;
    }
    .status-group {
        display: flex;
        align-items: center;
        gap: 8px;
    }
    .status-pill {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        font-size: 0.74rem;
        font-weight: 600;
        color: #D4D4D8;
        background: #141419;
        border: 1px solid rgba(255, 255, 255, 0.08);
        padding: 5px 12px;
        border-radius: 999px;
    }
    .live-dot {
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background: #10B981;
        box-shadow: 0 0 8px #10B981;
    }

    /* Card Header bên trong Bento Card */
    .card-title {
        font-size: 0.96rem;
        font-weight: 700;
        color: #FAFAFA;
        margin: 0 0 2px 0;
        letter-spacing: -0.01em;
    }
    .card-sub {
        font-size: 0.78rem;
        color: #71717A;
        margin: 0 0 12px 0;
    }

    /* Executive KPI Card */
    .kpi-card {
        background: #111115;
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 18px 20px;
        position: relative;
        overflow: hidden;
        transition: border-color 0.2s ease, transform 0.2s ease;
    }
    .kpi-card:hover {
        border-color: rgba(139, 92, 246, 0.5);
        transform: translateY(-2px);
    }
    .kpi-top {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 10px;
    }
    .kpi-label {
        font-size: 0.76rem;
        font-weight: 600;
        color: #A1A1AA;
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }
    .kpi-accent {
        width: 8px;
        height: 8px;
        border-radius: 50%;
    }
    .kpi-value {
        font-size: 1.8rem;
        font-weight: 700;
        color: #FAFAFA;
        letter-spacing: -0.03em;
        font-variant-numeric: tabular-nums;
        line-height: 1.1;
    }
    .kpi-meta {
        margin-top: 10px;
        font-size: 0.76rem;
        color: #A1A1AA;
        font-weight: 500;
    }
    .kpi-meta b {
        color: #E4E4E7;
        font-weight: 600;
    }

    /* Profile Banner (Tab Tra cứu) */
    .profile-box {
        background: linear-gradient(135deg, #14141B 0%, #111115 100%);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-left: 4px solid #8B5CF6;
        border-radius: 16px;
        padding: 20px 24px;
        margin-bottom: 16px;
    }
    .profile-top {
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 10px;
        margin-bottom: 8px;
    }
    .profile-id {
        font-size: 1.3rem;
        font-weight: 800;
        color: #FAFAFA;
        letter-spacing: -0.02em;
        font-variant-numeric: tabular-nums;
    }
    .seg-badge {
        font-size: 0.74rem;
        font-weight: 700;
        padding: 4px 12px;
        border-radius: 999px;
        color: #09090B;
    }

    /* Strategy Card */
    .strat-card {
        background: #141419;
        border: 1px solid rgba(255, 255, 255, 0.07);
        border-radius: 14px;
        padding: 15px 18px;
        margin-bottom: 10px;
        transition: border-color 0.2s ease;
    }
    .strat-card:hover {
        border-color: rgba(139, 92, 246, 0.45);
    }
    .strat-head {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 10px;
        margin-bottom: 6px;
    }
    .strat-title {
        font-size: 0.92rem;
        font-weight: 700;
        color: #FAFAFA;
        display: flex;
        align-items: center;
        gap: 8px;
    }
    .strat-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
    }
    .strat-tag {
        font-size: 0.72rem;
        font-weight: 600;
        color: #D4D4D8;
        background: #1E1E26;
        border: 1px solid rgba(255, 255, 255, 0.08);
        padding: 2px 10px;
        border-radius: 999px;
        font-variant-numeric: tabular-nums;
    }
    .strat-desc {
        font-size: 0.84rem;
        color: #A1A1AA;
        line-height: 1.5;
    }

    /* Styling gọn cho nút bấm & input */
    .stDownloadButton > button, .stButton > button {
        background: #8B5CF6 !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
        font-size: 0.84rem !important;
        padding: 0.55rem 1.2rem !important;
        transition: background 0.15s ease !important;
    }
    .stDownloadButton > button:hover, .stButton > button:hover {
        background: #7C3AED !important;
    }

    /* Footer */
    .app-footer {
        margin-top: 2.2rem;
        padding-top: 1rem;
        border-top: 1px solid rgba(255, 255, 255, 0.07);
        display: flex;
        justify-content: space-between;
        color: #52525B;
        font-size: 0.76rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

SEG_ORDER = ["Champions", "Loyal Customers", "Potential Loyalists", "At Risk", "Lost Customers"]
SEG_COLORS = {
    "Champions": "#8B5CF6",
    "Loyal Customers": "#38BDF8",
    "Potential Loyalists": "#10B981",
    "At Risk": "#F59E0B",
    "Lost Customers": "#F43F5E",
}
STRATEGIES = {
    "Champions": "Giữ chân VIP, ưu tiên tiếp cận hàng mới, quà tri ân độc quyền — hạn chế giảm giá sâu.",
    "Loyal Customers": "Gợi ý combo bán kèm (cross-sell), chương trình tích điểm theo mốc để nâng hạng lên Champions.",
    "Potential Loyalists": "Gửi email chào mừng & voucher có thời hạn ngắn nhằm kích thích đơn hàng tiếp theo.",
    "At Risk": "Cảnh báo sớm theo chu kỳ mua riêng, ưu tiên tiếp cận lại nhóm có chi tiêu (Monetary) cao.",
    "Lost Customers": "Gửi 1 chiến dịch ưu đãi mạnh kèm khảo sát lý do rời bỏ; ngừng gửi nếu không phản hồi để tối ưu chi phí.",
}


# ==============================================================================
# XỬ LÝ DỮ LIỆU & TÍNH TOÁN RFM
# ==============================================================================
def _read_table_from_bytes(file_bytes: bytes, filename: str) -> pd.DataFrame:
    name = filename.lower()
    if name.endswith(".zip"):
        with zipfile.ZipFile(io.BytesIO(file_bytes)) as zf:
            valid = [f for f in zf.namelist() if not f.startswith("__MACOSX") and f.lower().endswith((".csv", ".xlsx", ".xls"))]
            if not valid:
                raise ValueError("File ZIP không chứa file .csv hoặc .xlsx.")
            with zf.open(valid[0]) as inner_f:
                b = inner_f.read()
                if valid[0].lower().endswith((".xlsx", ".xls")):
                    return pd.concat(pd.read_excel(io.BytesIO(b), sheet_name=None).values(), ignore_index=True)
                return pd.read_csv(io.BytesIO(b))
    elif name.endswith((".xlsx", ".xls")):
        return pd.concat(pd.read_excel(io.BytesIO(file_bytes), sheet_name=None).values(), ignore_index=True)
    return pd.read_csv(io.BytesIO(file_bytes))


@st.cache_data(show_spinner="Đang đọc và làm sạch dữ liệu (6 bước)...")
def load_and_clean_from_bytes(file_bytes: bytes, filename: str):
    df = _read_table_from_bytes(file_bytes, filename)
    df = df.rename(columns={"Invoice": "InvoiceNo", "Price": "UnitPrice", "Customer ID": "CustomerID"})
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
    df["InvoiceNo"] = df["InvoiceNo"].astype(str)
    df["StockCode"] = df["StockCode"].astype(str)
    df_clean, log_df = clean(df)
    log_df["% còn lại"] = (log_df["Số dòng còn lại"] / len(df) * 100).round(2)
    return len(df), df_clean, log_df


@st.cache_data(show_spinner="Đang tính toán chỉ số RFM và kiểm chứng Năm 2...")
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
    rfm["RFM_Score"] = rfm["R_Score"].astype(str) + rfm["F_Score"].astype(str) + rfm["M_Score"].astype(str)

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
        return "Others"

    rfm["Segment"] = rfm.apply(assign_segment, axis=1)

    y2_cust = y2.groupby("CustomerID").agg(Y2_Monetary=("TotalPrice", "sum")).reset_index()
    y2_cust["Returned_Y2"] = 1
    val = rfm.merge(y2_cust, on="CustomerID", how="left")
    val["Y2_Monetary"] = val["Y2_Monetary"].fillna(0.0)
    val["Returned_Y2"] = val["Returned_Y2"].fillna(0).astype(int)
    return rfm, val


def style_chart(fig, height=320, show_ygrid=True):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", color="#A1A1AA", size=11.5),
        height=height,
        margin=dict(l=10, r=14, t=12, b=10),
        xaxis=dict(showgrid=False, zeroline=False, linecolor="rgba(255,255,255,0.08)"),
        yaxis=dict(
            showgrid=show_ygrid,
            gridcolor="rgba(255,255,255,0.06)",
            griddash="dot",
            zeroline=False,
            linecolor="rgba(255,255,255,0.08)",
        ),
        hoverlabel=dict(bgcolor="#18181B", bordercolor="#8B5CF6", font_color="#FAFAFA", font_size=12),
    )
    return fig


def kpi_html(label, value, meta, accent="#8B5CF6"):
    return f"""
    <div class="kpi-card">
        <div class="kpi-top">
            <span class="kpi-label">{label}</span>
            <span class="kpi-accent" style="background:{accent}; box-shadow:0 0 10px {accent};"></span>
        </div>
        <div class="kpi-value">{value}</div>
        <div class="kpi-meta">{meta}</div>
    </div>
    """


def card_header(title, subtitle):
    st.markdown(f'<p class="card-title">{title}</p><p class="card-sub">{subtitle}</p>', unsafe_allow_html=True)


# ==============================================================================
# QUẢN LÝ NGUỒN DỮ LIỆU
# ==============================================================================
if "custom_file_bytes" not in st.session_state:
    st.session_state["custom_file_bytes"] = None
    st.session_state["custom_file_name"] = None

raw_rows = df_clean = log_df = active_source = None
if st.session_state["custom_file_bytes"] is not None:
    raw_rows, df_clean, log_df = load_and_clean_from_bytes(
        st.session_state["custom_file_bytes"], st.session_state["custom_file_name"]
    )
    active_source = st.session_state["custom_file_name"]
else:
    for candidate in ["online_retail_II.csv.zip", "online_retail_II.zip", "online_retail_II.csv", "online_retail_II.xlsx"]:
        if os.path.exists(candidate):
            with open(candidate, "rb") as fp:
                raw_rows, df_clean, log_df = load_and_clean_from_bytes(fp.read(), candidate)
            active_source = candidate
            break

# ==============================================================================
# HEADER BAR + NAVBAR NGANG
# ==============================================================================
status_text = f"{len(df_clean):,} dòng sạch" if df_clean is not None else "Chưa có dữ liệu"
st.markdown(
    f"""
    <div class="topbar">
        <div class="brand">
            <div class="brand-logo">R7</div>
            <div>
                <div class="brand-title">RFM Analytics Studio</div>
                <div class="brand-sub">Hệ thống tự động phân khúc khách hàng • Online Retail II</div>
            </div>
        </div>
        <div class="status-group">
            <span class="status-pill"><span class="live-dot"></span>{status_text}</span>
            <span class="status-pill">Nhóm 07 · GVHD: TS. Trần Vũ Hoàng</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

selected_page = option_menu(
    menu_title=None,
    options=["Tổng quan", "Phân khúc RFM", "Kiểm chứng & Chiến lược", "Tra cứu khách hàng", "Dữ liệu"],
    icons=["grid-1x2", "layers", "graph-up-arrow", "person-badge", "database"],
    orientation="horizontal",
    styles={
        "container": {
            "padding": "5px",
            "background-color": "#111115",
            "border": "1px solid rgba(255,255,255,0.08)",
            "border-radius": "14px",
            "margin-bottom": "20px",
        },
        "icon": {"color": "#A1A1AA", "font-size": "14px"},
        "nav-link": {
            "font-size": "13px",
            "font-weight": "600",
            "color": "#A1A1AA",
            "text-align": "center",
            "border-radius": "10px",
            "padding": "8px 10px",
            "--hover-color": "#18181B",
        },
        "nav-link-selected": {
            "background-color": "#8B5CF6",
            "color": "#FFFFFF",
        },
    },
)

if df_clean is None and selected_page != "Dữ liệu":
    with st.container(border=True):
        card_header("Khởi tạo dữ liệu", "Kéo thả file online_retail_II.csv.zip (hoặc .csv / .xlsx) để hệ thống tự động chạy quy trình làm sạch 6 bước")
        uploaded = st.file_uploader("Chọn file dữ liệu:", type=["csv", "xlsx", "xls", "zip"], key="auto_up")
        if uploaded is None:
            st.stop()
        st.session_state["custom_file_bytes"] = uploaded.getvalue()
        st.session_state["custom_file_name"] = uploaded.name
        st.rerun()

if df_clean is not None:
    rfm_df, val_df = compute_rfm_and_validation(df_clean)


# ==============================================================================
# TAB 1: TỔNG QUAN (EXECUTIVE BENTO GRID)
# ==============================================================================
if selected_page == "Tổng quan":
    c1, c2, c3, c4 = st.columns(4)
    c1.markdown(kpi_html("Dòng dữ liệu sạch", f"{len(df_clean):,}", f"Giữ lại <b>{len(df_clean)/raw_rows*100:.1f}%</b> từ {raw_rows:,} gốc", "#8B5CF6"), unsafe_allow_html=True)
    c2.markdown(kpi_html("Khách hàng định danh", f"{df_clean['CustomerID'].nunique():,}", f"Trên <b>{df_clean['InvoiceNo'].nunique():,}</b> hóa đơn hợp lệ", "#38BDF8"), unsafe_allow_html=True)
    c3.markdown(kpi_html("Tổng doanh thu", f"£{df_clean['TotalPrice'].sum()/1e6:,.2f}M", f"Trung bình <b>£{df_clean.groupby('InvoiceNo')['TotalPrice'].sum().mean():,.0f}</b> / đơn", "#10B981"), unsafe_allow_html=True)
    c4.markdown(kpi_html("Phạm vi thị trường", f"{df_clean['Country'].nunique()} quốc gia", "Giai đoạn <b>12/2009 – 12/2011</b>", "#F59E0B"), unsafe_allow_html=True)

    st.write("")
    left, right = st.columns([1.4, 1])
    with left:
        with st.container(border=True):
            card_header("Phễu làm sạch dữ liệu 6 bước", "Số dòng giao dịch còn lại sau từng quy tắc lọc nhiễu trong data_cleaning.py")
            fig_funnel = go.Figure(
                go.Funnel(
                    y=log_df["Bước"],
                    x=log_df["Số dòng còn lại"],
                    textposition="inside",
                    textinfo="value+percent initial",
                    marker=dict(color=["#8B5CF6", "#7C3AED", "#6366F1", "#3B82F6", "#0EA5E9", "#14B8A6", "#10B981"][:len(log_df)]),
                    hovertemplate="<b>%{y}</b><br>Còn lại: %{x:,.0f} dòng<extra></extra>",
                )
            )
            st.plotly_chart(style_chart(fig_funnel, height=340, show_ygrid=False), use_container_width=True)

    with right:
        with st.container(border=True):
            card_header("Cơ cấu 5 phân khúc RFM (Năm 1)", "Tỷ trọng khách hàng trong 5 nhóm mục tiêu cốt lõi")
            rfm_5_cnt = rfm_df[rfm_df["Segment"].isin(SEG_ORDER)]["Segment"].value_counts().reindex(SEG_ORDER).reset_index()
            rfm_5_cnt.columns = ["Phân khúc", "Số KH"]
            fig_donut = px.pie(
                rfm_5_cnt, names="Phân khúc", values="Số KH",
                color="Phân khúc", color_discrete_map=SEG_COLORS, hole=0.68,
            )
            fig_donut.update_traces(
                textinfo="percent", textposition="inside",
                hovertemplate="<b>%{label}</b><br>Số lượng: %{value:,} KH (%{percent})<extra></extra>",
            )
            fig_donut.update_layout(
                showlegend=True,
                legend=dict(orientation="h", y=-0.16, x=0.5, xanchor="center", font=dict(size=10.5)),
                annotations=[dict(text=f"<b>{rfm_5_cnt['Số KH'].sum():,}</b><br><span style='font-size:11px;color:#A1A1AA'>khách</span>", x=0.5, y=0.5, font_size=16, showarrow=False, font_color="#FAFAFA")],
            )
            st.plotly_chart(style_chart(fig_donut, height=340, show_ygrid=False), use_container_width=True)

    st.write("")
    with st.container(border=True):
        card_header("Xu hướng doanh thu theo tháng", "Tổng doanh thu sạch (£) toàn hệ thống từ 12/2009 đến 12/2011")
        monthly = df_clean.assign(Thang=df_clean["InvoiceDate"].dt.to_period("M").astype(str)).groupby("Thang", as_index=False)["TotalPrice"].sum()
        fig_rev_m = px.area(monthly, x="Thang", y="TotalPrice")
        fig_rev_m.update_traces(
            line=dict(color="#8B5CF6", width=2.2),
            fillcolor="rgba(139, 92, 246, 0.16)",
            hovertemplate="<b>Tháng %{x}</b><br>Doanh thu: £%{y:,.0f}<extra></extra>",
        )
        fig_rev_m.update_layout(xaxis_title="", yaxis_title="")
        st.plotly_chart(style_chart(fig_rev_m, height=270), use_container_width=True)


# ==============================================================================
# TAB 2: PHÂN KHÚC RFM (HEATMAP + SO SÁNH R/F/M + BẢNG PROGRESS BAR + CSV)
# ==============================================================================
elif selected_page == "Phân khúc RFM":
    rfm_5 = rfm_df[rfm_df["Segment"].isin(SEG_ORDER)]
    summary = rfm_5.groupby("Segment").agg(
        So_KH=("CustomerID", "count"),
        Recency_TB=("Recency", "mean"),
        Frequency_TB=("Frequency", "mean"),
        Monetary_TB=("Monetary", "mean"),
        Tong_Doanh_Thu=("Monetary", "sum"),
    ).reindex(SEG_ORDER).reset_index()
    summary["Ty_Trong_KH"] = (summary["So_KH"] / len(rfm_df) * 100).round(1)
    summary["Ty_Trong_DT"] = (summary["Tong_Doanh_Thu"] / rfm_df["Monetary"].sum() * 100).round(1)

    b_left, b_right = st.columns([1.15, 1])
    with b_left:
        with st.container(border=True):
            card_header("Ma trận phân bố khách hàng (R × F)", "Mật độ khách hàng theo điểm Recency (trục dọc) và Frequency (trục ngang)")
            heat = rfm_df.pivot_table(index="R_Score", columns="F_Score", values="CustomerID", aggfunc="count", fill_value=0).sort_index(ascending=False)
            fig_heat = px.imshow(
                heat, text_auto=True,
                color_continuous_scale=["#18181B", "#3B0764", "#7C3AED", "#38BDF8"],
                labels=dict(x="Điểm Frequency (F)", y="Điểm Recency (R)", color="Số KH"),
            )
            fig_heat.update_traces(hovertemplate="R=%{y} · F=%{x}<br>Số lượng: <b>%{z:,} KH</b><extra></extra>")
            fig_heat.update_layout(coloraxis_showscale=False)
            st.plotly_chart(style_chart(fig_heat, height=340, show_ygrid=False), use_container_width=True)

    with b_right:
        with st.container(border=True):
            card_header("So sánh chỉ số giữa 5 phân khúc", "Chọn tiêu chí bên dưới để đối chiếu trực tiếp")
            metric_choice = st.radio(
                "Tiêu chí:",
                ["Số KH", "Recency TB", "Frequency TB", "Monetary TB"],
                horizontal=True,
                label_visibility="collapsed",
            )
            col_map = {
                "Số KH": ("So_KH", "%{text:,}", "Số KH: %{y:,}"),
                "Recency TB": ("Recency_TB", "%{text:.1f}d", "Recency TB: %{y:.1f} ngày"),
                "Frequency TB": ("Frequency_TB", "%{text:.1f}", "Frequency TB: %{y:.1f} đơn"),
                "Monetary TB": ("Monetary_TB", "£%{text:,.0f}", "Monetary TB: £%{y:,.0f}"),
            }
            y_col, txt_fmt, hov_fmt = col_map[metric_choice]
            fig_bar = px.bar(summary, x="Segment", y=y_col, color="Segment", color_discrete_map=SEG_COLORS, text=y_col)
            fig_bar.update_traces(
                texttemplate=txt_fmt, textposition="outside",
                hovertemplate=f"<b>%{{x}}</b><br>{hov_fmt}<extra></extra>",
            )
            fig_bar.update_layout(showlegend=False, xaxis_title="", yaxis_title="")
            st.plotly_chart(style_chart(fig_bar, height=295), use_container_width=True)

    st.write("")
    with st.container(border=True):
        card_header("Bảng tổng hợp chỉ số 5 phân khúc mục tiêu", "Dữ liệu Năm 1 (12/2009 – 11/2010) kèm thanh tỷ trọng trực quan")
        display_sum = summary.rename(columns={
            "Segment": "Phân khúc",
            "So_KH": "Số KH",
            "Ty_Trong_KH": "% Khách hàng",
            "Recency_TB": "Recency TB (ngày)",
            "Frequency_TB": "Frequency TB (đơn)",
            "Monetary_TB": "Monetary TB (£)",
            "Tong_Doanh_Thu": "Tổng doanh thu (£)",
            "Ty_Trong_DT": "% Doanh thu",
        })[["Phân khúc", "Số KH", "% Khách hàng", "Recency TB (ngày)", "Frequency TB (đơn)", "Monetary TB (£)", "Tổng doanh thu (£)", "% Doanh thu"]]

        st.dataframe(
            display_sum,
            use_container_width=True,
            hide_index=True,
            column_config={
                "% Khách hàng": st.column_config.ProgressColumn("% Khách hàng", format="%.1f%%", min_value=0, max_value=100),
                "% Doanh thu": st.column_config.ProgressColumn("% Doanh thu", format="%.1f%%", min_value=0, max_value=100),
                "Recency TB (ngày)": st.column_config.NumberColumn(format="%.1f"),
                "Frequency TB (đơn)": st.column_config.NumberColumn(format="%.1f"),
                "Monetary TB (£)": st.column_config.NumberColumn(format="£%,.0f"),
                "Tổng doanh thu (£)": st.column_config.NumberColumn(format="£%,.0f"),
            },
        )

        st.write("")
        c_sel, c_btn = st.columns([1.4, 1])
        with c_sel:
            selected_seg = st.selectbox("Xuất danh sách khách hàng theo phân khúc (CSV):", SEG_ORDER)
        filtered = rfm_df[rfm_df["Segment"] == selected_seg].sort_values("Monetary", ascending=False)
        with c_btn:
            st.write("")
            csv_bytes = filtered.to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig")
            st.download_button(
                f"Tải danh sách {selected_seg} ({len(filtered):,} KH)",
                data=csv_bytes,
                file_name=f"rfm_{selected_seg.lower().replace(' ', '_')}.csv",
                mime="text/csv",
                use_container_width=True,
            )


# ==============================================================================
# TAB 3: KIỂM CHỨNG NĂM 2, MÔ PHỎNG NGÂN SÁCH & CHIẾN LƯỢC MARKETING
# ==============================================================================
elif selected_page == "Kiểm chứng & Chiến lược":
    val_5 = val_df[val_df["Segment"].isin(SEG_ORDER)]
    total_y2_rev = val_df["Y2_Monetary"].sum()
    val_sum = val_5.groupby("Segment").agg(
        So_KH_Y1=("CustomerID", "count"),
        Ty_Le_Mua_Lai=("Returned_Y2", lambda x: round(x.mean() * 100, 1)),
        Doanh_Thu_Y2=("Y2_Monetary", "sum"),
    ).reindex(SEG_ORDER).reset_index()
    val_sum["Pct_DT_Y2"] = (val_sum["Doanh_Thu_Y2"] / total_y2_rev * 100).round(1)

    c1, c2 = st.columns(2)
    with c1:
        with st.container(border=True):
            card_header("Tỷ lệ mua lại thực tế ở Năm 2 (%)", "Tỷ lệ khách hàng của từng nhóm Năm 1 quay lại mua hàng trong Năm 2")
            fig_ret = px.bar(
                val_sum[::-1], x="Ty_Le_Mua_Lai", y="Segment", orientation="h",
                color="Segment", color_discrete_map=SEG_COLORS, text="Ty_Le_Mua_Lai",
            )
            fig_ret.update_traces(
                texttemplate="%{text:.1f}%", textposition="outside",
                hovertemplate="<b>%{y}</b><br>Tỷ lệ mua lại: %{x:.1f}%<extra></extra>",
            )
            fig_ret.update_layout(showlegend=False, xaxis_title="", yaxis_title="", xaxis_range=[0, 112])
            st.plotly_chart(style_chart(fig_ret, height=310, show_ygrid=False), use_container_width=True)

    with c2:
        with st.container(border=True):
            card_header("Đóng góp doanh thu thực tế Năm 2 (%)", "Tỷ trọng doanh thu Năm 2 được tạo ra bởi từng nhóm khách hàng Năm 1")
            fig_rev = px.bar(
                val_sum, x="Segment", y="Pct_DT_Y2",
                color="Segment", color_discrete_map=SEG_COLORS, text="Pct_DT_Y2",
            )
            fig_rev.update_traces(
                texttemplate="%{text:.1f}%", textposition="outside",
                hovertemplate="<b>%{x}</b><br>Đóng góp DT Năm 2: %{y:.1f}%<extra></extra>",
            )
            fig_rev.update_layout(showlegend=False, xaxis_title="", yaxis_title="", yaxis_range=[0, 88])
            st.plotly_chart(style_chart(fig_rev, height=310), use_container_width=True)

    st.write("")
    s_left, s_right = st.columns([1.15, 1])
    with s_left:
        with st.container(border=True):
            card_header("Bộ mô phỏng phân bổ ngân sách Marketing", "Tự động tính ngân sách và chi phí tối ưu trên từng khách hàng")
            b1, b2 = st.columns(2)
            with b1:
                budget = st.number_input("Tổng ngân sách (£):", min_value=1000, max_value=500000, value=10000, step=1000)
            with b2:
                focus = st.selectbox("Mục tiêu ưu tiên:", ["Cân bằng", "Giữ chân VIP (Champions/Loyal)", "Cứu khách rời bỏ (At Risk)"])
            weights_map = {
                "Cân bằng": {"Champions": 0.30, "Loyal Customers": 0.25, "Potential Loyalists": 0.20, "At Risk": 0.20, "Lost Customers": 0.05},
                "Giữ chân VIP (Champions/Loyal)": {"Champions": 0.45, "Loyal Customers": 0.30, "Potential Loyalists": 0.15, "At Risk": 0.08, "Lost Customers": 0.02},
                "Cứu khách rời bỏ (At Risk)": {"Champions": 0.20, "Loyal Customers": 0.15, "Potential Loyalists": 0.15, "At Risk": 0.40, "Lost Customers": 0.10},
            }
            w = weights_map[focus]
            sim_df = val_sum[["Segment", "So_KH_Y1"]].copy()
            sim_df.columns = ["Phân khúc", "Số KH"]
            sim_df["Tỷ trọng"] = sim_df["Phân khúc"].map(lambda s: round(w[s] * 100))
            sim_df["Ngân sách (£)"] = sim_df["Phân khúc"].map(lambda s: round(budget * w[s], 0))
            sim_df["Chi phí / KH (£)"] = (sim_df["Ngân sách (£)"] / sim_df["Số KH"]).round(2)

            st.dataframe(
                sim_df,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Tỷ trọng": st.column_config.ProgressColumn("Tỷ trọng", format="%d%%", min_value=0, max_value=50),
                    "Ngân sách (£)": st.column_config.NumberColumn(format="£%,.0f"),
                    "Chi phí / KH (£)": st.column_config.NumberColumn(format="£%.2f"),
                },
            )

    with s_right:
        with st.container(border=True):
            card_header("Chiến lược Marketing đề xuất", "Hành động khuyến nghị tương ứng với kết quả kiểm chứng Năm 2")
            for row in val_sum.itertuples():
                color = SEG_COLORS.get(row.Segment, "#8B5CF6")
                st.markdown(
                    f"""
                    <div class="strat-card">
                        <div class="strat-head">
                            <span class="strat-title"><span class="strat-dot" style="background:{color};"></span>{row.Segment}</span>
                            <span class="strat-tag">Mua lại {row.Ty_Le_Mua_Lai}% · {row.Pct_DT_Y2}% DT</span>
                        </div>
                        <div class="strat-desc">{STRATEGIES.get(row.Segment, '')}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )


# ==============================================================================
# TAB 4: TRA CỨU HỒ SƠ KHÁCH HÀNG (CUSTOMER 360)
# ==============================================================================
elif selected_page == "Tra cứu khách hàng":
    with st.container(border=True):
        card_header("Tra cứu hồ sơ khách hàng (Customer 360)", "Chọn phân khúc và mã CustomerID để kiểm tra điểm R-F-M, trạng thái Năm 2 và lịch sử mua hàng")
        c_f1, c_f2 = st.columns([1, 1.5])
        with c_f1:
            seg_filter = st.selectbox("Lọc theo phân khúc:", ["Tất cả"] + SEG_ORDER)
        pool = rfm_df if seg_filter == "Tất cả" else rfm_df[rfm_df["Segment"] == seg_filter]
        cust_list = pool.sort_values("Monetary", ascending=False)["CustomerID"].tolist()
        with c_f2:
            selected_cid = st.selectbox("Chọn hoặc gõ mã CustomerID:", cust_list)

    crow = rfm_df[rfm_df["CustomerID"] == selected_cid].iloc[0]
    y2_row = val_df[val_df["CustomerID"] == selected_cid].iloc[0]
    scolor = SEG_COLORS.get(crow["Segment"], "#8B5CF6")

    st.write("")
    st.markdown(
        f"""
        <div class="profile-box" style="border-left-color:{scolor};">
            <div class="profile-top">
                <span class="profile-id">Khách hàng #{selected_cid}</span>
                <span class="seg-badge" style="background:{scolor};">{crow['Segment']} · RFM {crow['RFM_Score']}</span>
            </div>
            <div class="strat-desc">Chiến lược chăm sóc: <b style="color:#FAFAFA;">{STRATEGIES.get(crow['Segment'], 'Theo dõi thêm chu kỳ mua hàng.')}</b></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    k1, k2, k3, k4 = st.columns(4)
    k1.markdown(kpi_html("Recency (Gần nhất)", f"{int(crow['Recency'])} ngày", f"Điểm thành phần: <b>R = {int(crow['R_Score'])}/5</b>", "#8B5CF6"), unsafe_allow_html=True)
    k2.markdown(kpi_html("Frequency (Tần suất)", f"{int(crow['Frequency'])} đơn", f"Điểm thành phần: <b>F = {int(crow['F_Score'])}/5</b>", "#38BDF8"), unsafe_allow_html=True)
    k3.markdown(kpi_html("Monetary (Chi tiêu)", f"£{crow['Monetary']:,.0f}", f"Điểm thành phần: <b>M = {int(crow['M_Score'])}/5</b>", "#10B981"), unsafe_allow_html=True)
    ret_lbl = "Đã quay lại" if y2_row["Returned_Y2"] == 1 else "Chưa quay lại"
    ret_col = "#10B981" if y2_row["Returned_Y2"] == 1 else "#F43F5E"
    k4.markdown(kpi_html("Trạng thái Năm 2", ret_lbl, f"Doanh thu Năm 2: <b>£{y2_row['Y2_Monetary']:,.0f}</b>", ret_col), unsafe_allow_html=True)

    st.write("")
    with st.container(border=True):
        card_header("Lịch sử giao dịch gần nhất", f"Hiển thị tối đa 20 dòng giao dịch sạch mới nhất của khách hàng #{selected_cid}")
        hist = (
            df_clean[df_clean["CustomerID"] == selected_cid]
            .sort_values("InvoiceDate", ascending=False)[["InvoiceNo", "InvoiceDate", "StockCode", "Description", "Quantity", "UnitPrice", "TotalPrice"]]
            .head(20)
            .rename(columns={
                "InvoiceNo": "Mã hóa đơn",
                "InvoiceDate": "Ngày mua",
                "StockCode": "Mã SP",
                "Description": "Mô tả sản phẩm",
                "Quantity": "Số lượng",
                "UnitPrice": "Đơn giá (£)",
                "TotalPrice": "Thành tiền (£)",
            })
        )
        st.dataframe(
            hist,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Đơn giá (£)": st.column_config.NumberColumn(format="£%.2f"),
                "Thành tiền (£)": st.column_config.NumberColumn(format="£%,.2f"),
            },
        )


# ==============================================================================
# TAB 5: QUẢN LÝ DỮ LIỆU & KIỂM TOÁN
# ==============================================================================
else:
    with st.container(border=True):
        card_header("Quản lý nguồn dữ liệu", "Tải lên bộ dữ liệu khác (CSV / XLSX / ZIP) hoặc khôi phục bộ dữ liệu mặc định trên server")
        if active_source:
            st.success(f"Đang sử dụng: **`{active_source}`** — {len(df_clean):,} dòng sạch / {raw_rows:,} dòng gốc ({len(df_clean)/raw_rows*100:.1f}%)")

        new_up = st.file_uploader("Tải lên file mới (CSV / XLSX / ZIP):", type=["csv", "xlsx", "xls", "zip"], key="tab5_up")
        col_b1, col_b2 = st.columns([1, 3])
        if new_up is not None and col_b1.button("Áp dụng dữ liệu mới"):
            st.session_state["custom_file_bytes"] = new_up.getvalue()
            st.session_state["custom_file_name"] = new_up.name
            st.rerun()
        if st.session_state["custom_file_bytes"] is not None and col_b2.button("Khôi phục dữ liệu mặc định"):
            st.session_state["custom_file_bytes"] = None
            st.session_state["custom_file_name"] = None
            st.rerun()

    if df_clean is not None:
        st.write("")
        with st.container(border=True):
            t1, t2 = st.tabs(["Nhật ký làm sạch 6 bước", "Xem trước 20 dòng dữ liệu sạch"])
            with t1:
                st.dataframe(log_df, use_container_width=True, hide_index=True)
            with t2:
                st.dataframe(df_clean.head(20), use_container_width=True, hide_index=True)

st.markdown(
    """
    <div class="app-footer">
        <span>RFM Analytics Studio · Đồ án Lập trình căn bản Python</span>
        <span>Nhóm 07 · HCM-UTE</span>
    </div>
    """,
    unsafe_allow_html=True,
)
