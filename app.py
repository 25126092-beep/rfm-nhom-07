import io
import os
import zipfile
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from data_cleaning import clean

st.set_page_config(
    page_title="RFM Analytics • Nhóm 07",
    page_icon="🔥",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ==============================================================================
# CSS NỔI BẬT: GRADIENT TÍM - HỒNG - XANH & THẺ KPI / CHIẾN LƯỢC RỰC RỠ
# ==============================================================================
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800;900&display=swap');
    html, body, [class*="css"] { font-family: 'Inter', sans-serif !important; }

    .stApp {
        background:
            radial-gradient(circle at 10% 10%, rgba(168, 85, 247, 0.30), transparent 40%),
            radial-gradient(circle at 90% 15%, rgba(236, 72, 153, 0.22), transparent 38%),
            radial-gradient(circle at 50% 90%, rgba(56, 189, 248, 0.18), transparent 42%),
            #0B081B;
        color: #FFFFFF;
    }

    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #130E2E 0%, #0B081B 100%);
        border-right: 1px solid rgba(192, 132, 252, 0.35);
    }

    /* Hero Banner nổi bật */
    .hero-box {
        background: linear-gradient(135deg, #6D28D9 0%, #BE185D 55%, #0284C7 100%);
        border-radius: 20px;
        padding: 26px 32px;
        margin-bottom: 24px;
        box-shadow: 0 14px 40px rgba(168, 85, 247, 0.35);
        border: 1px solid rgba(255, 255, 255, 0.22);
    }
    .hero-badge {
        display: inline-block;
        background: rgba(255, 255, 255, 0.2);
        color: #FFFFFF;
        font-size: 0.75rem;
        font-weight: 800;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        padding: 5px 14px;
        border-radius: 999px;
        margin-bottom: 10px;
    }
    .hero-title {
        font-size: 2.1rem;
        font-weight: 900;
        margin: 0;
        color: #FFFFFF;
        letter-spacing: -0.02em;
    }
    .hero-desc {
        color: rgba(255, 255, 255, 0.9);
        font-size: 0.95rem;
        margin-top: 6px;
        margin-bottom: 0;
        font-weight: 500;
    }

    /* 4 Thẻ KPI có màu riêng cực nổi */
    .kpi-card {
        border-radius: 18px;
        padding: 20px 22px;
        color: #FFFFFF;
        box-shadow: 0 10px 28px rgba(0, 0, 0, 0.35);
        margin-bottom: 10px;
        border: 1px solid rgba(255, 255, 255, 0.18);
    }
    .kpi-label {
        font-size: 0.78rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        opacity: 0.9;
    }
    .kpi-val {
        font-size: 1.95rem;
        font-weight: 900;
        margin: 4px 0;
        line-height: 1.1;
    }
    .kpi-sub {
        font-size: 0.82rem;
        font-weight: 600;
        opacity: 0.92;
    }

    /* Thẻ chiến lược Marketing */
    .strat-card {
        background: rgba(24, 19, 54, 0.9);
        border-radius: 16px;
        padding: 16px 18px;
        margin-bottom: 14px;
        border-left: 6px solid #A855F7;
        border-top: 1px solid rgba(255, 255, 255, 0.12);
        border-right: 1px solid rgba(255, 255, 255, 0.12);
        border-bottom: 1px solid rgba(255, 255, 255, 0.12);
        box-shadow: 0 8px 20px rgba(0, 0, 0, 0.3);
    }
    .strat-head {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 6px;
    }
    .strat-name { font-size: 1.05rem; font-weight: 800; color: #FFFFFF; }
    .strat-pill {
        font-size: 0.74rem;
        font-weight: 800;
        padding: 3px 10px;
        border-radius: 99px;
        color: #FFFFFF;
    }
    .strat-text { color: #E2E8F0; font-size: 0.9rem; line-height: 1.45; }

    /* Nút tải CSV */
    .stDownloadButton > button {
        background: linear-gradient(90deg, #EC4899 0%, #8B5CF6 100%);
        color: #FFFFFF;
        border: none;
        border-radius: 12px;
        font-weight: 800;
        padding: 0.65rem 1.4rem;
        box-shadow: 0 6px 20px rgba(236, 72, 153, 0.4);
    }

    button[data-baseweb="tab"] { color: #CBD5E1; font-weight: 700; font-size: 0.95rem; }
    button[data-baseweb="tab"][aria-selected="true"] { color: #F472B6 !important; }

    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {background: transparent !important;}
    </style>
    """,
    unsafe_allow_html=True,
)

SEG_ORDER = ["Champions", "Loyal Customers", "Potential Loyalists", "At Risk", "Lost Customers"]
SEG_COLORS = {
    "Champions": "#C084FC",            # Tím sáng
    "Loyal Customers": "#38BDF8",      # Xanh cyan
    "Potential Loyalists": "#34D399",  # Xanh ngọc sáng
    "At Risk": "#FBBF24",              # Vàng rực
    "Lost Customers": "#FB7185",       # Đỏ hồng sáng
}
STRATEGIES = {
    "Champions": "Giữ chân VIP, ưu tiên hàng mới, quà tri ân độc quyền — không giảm giá sâu.",
    "Loyal Customers": "Gợi ý combo bán kèm, tích điểm theo mốc để nâng hạng lên Champions.",
    "Potential Loyalists": "Gửi email chào mừng & voucher có hạn kích thích đơn hàng tiếp theo.",
    "At Risk": "Cảnh báo sớm theo chu kỳ mua riêng, ưu tiên nhóm Monetary cao.",
    "Lost Customers": "Gửi 1 đợt ưu đãi lớn + khảo sát; ngừng gửi nếu im lặng để cắt chi phí.",
}


def _read_table_from_bytes(file_bytes: bytes, filename: str) -> pd.DataFrame:
    name = filename.lower()
    if name.endswith(".zip"):
        with zipfile.ZipFile(io.BytesIO(file_bytes)) as zf:
            valid = [f for f in zf.namelist() if not f.startswith("__MACOSX") and f.lower().endswith((".csv", ".xlsx", ".xls"))]
            if not valid:
                raise ValueError("File ZIP không chứa .csv hoặc .xlsx.")
            with zf.open(valid[0]) as inner_f:
                b = inner_f.read()
                if valid[0].lower().endswith((".xlsx", ".xls")):
                    return pd.concat(pd.read_excel(io.BytesIO(b), sheet_name=None).values(), ignore_index=True)
                return pd.read_csv(io.BytesIO(b))
    elif name.endswith((".xlsx", ".xls")):
        return pd.concat(pd.read_excel(io.BytesIO(file_bytes), sheet_name=None).values(), ignore_index=True)
    return pd.read_csv(io.BytesIO(file_bytes))


@st.cache_data(show_spinner="Đang đọc và làm sạch dữ liệu...")
def load_and_clean_from_bytes(file_bytes: bytes, filename: str):
    df = _read_table_from_bytes(file_bytes, filename)
    df = df.rename(columns={"Invoice": "InvoiceNo", "Price": "UnitPrice", "Customer ID": "CustomerID"})
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
    df["InvoiceNo"] = df["InvoiceNo"].astype(str)
    df["StockCode"] = df["StockCode"].astype(str)
    df_clean, log_df = clean(df)
    log_df["% còn lại"] = (log_df["Số dòng còn lại"] / len(df) * 100).round(2)
    return len(df), df_clean, log_df


@st.cache_data(show_spinner="Đang tính toán mô hình RFM...")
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
        return "Others"

    rfm["Segment"] = rfm.apply(assign_segment, axis=1)

    y2_cust = y2.groupby("CustomerID").agg(Y2_Monetary=("TotalPrice", "sum")).reset_index()
    y2_cust["Returned_Y2"] = 1
    val = rfm.merge(y2_cust, on="CustomerID", how="left")
    val["Y2_Monetary"] = val["Y2_Monetary"].fillna(0.0)
    val["Returned_Y2"] = val["Returned_Y2"].fillna(0).astype(int)
    return rfm, val


def style_plotly(fig, height=390):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(20, 15, 46, 0.72)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", color="#FFFFFF", size=12),
        title_font=dict(size=16, color="#FFFFFF"),
        height=height,
        margin=dict(l=20, r=20, t=50, b=24),
        xaxis=dict(showgrid=False),
        yaxis=dict(gridcolor="rgba(255,255,255,0.1)"),
        hoverlabel=dict(bgcolor="#3B0764", bordercolor="#F472B6", font_color="#FFFFFF"),
    )
    return fig


def kpi_html(label, value, sub, gradient):
    return f"""
    <div class="kpi-card" style="background:{gradient};">
        <div class="kpi-label">{label}</div>
        <div class="kpi-val">{value}</div>
        <div class="kpi-sub">{sub}</div>
    </div>
    """


# ==============================================================================
# SIDEBAR
# ==============================================================================
st.sidebar.markdown("## 🔥 RFM Dashboard")
st.sidebar.caption("Nhóm 07 • Lập trình Python • HCM-UTE")
st.sidebar.divider()

page = st.sidebar.radio(
    "MENU BÁO CÁO",
    [
        "1. Tổng quan & Làm sạch",
        "2. Phân khúc RFM (Năm 1)",
        "3. Kiểm chứng & Chiến lược",
    ],
)

st.sidebar.divider()
uploaded_file = st.sidebar.file_uploader("Đổi file CSV / XLSX / ZIP", type=["csv", "xlsx", "xls", "zip"])

raw_rows = df_clean = log_df = None
if uploaded_file is not None:
    raw_rows, df_clean, log_df = load_and_clean_from_bytes(uploaded_file.getvalue(), uploaded_file.name)
    st.sidebar.caption(f"File: `{uploaded_file.name}`")
else:
    for c in ["online_retail_II.csv.zip", "online_retail_II.zip", "online_retail_II.csv", "online_retail_II.xlsx"]:
        if os.path.exists(c):
            with open(c, "rb") as fp:
                raw_rows, df_clean, log_df = load_and_clean_from_bytes(fp.read(), c)
            st.sidebar.caption(f"File: `{c}`")
            break

if df_clean is None:
    st.markdown(
        """
        <div class="hero-box">
            <span class="hero-badge">Đồ án Level 3 • Nhóm 07</span>
            <p class="hero-title">Phân khúc Khách hàng RFM</p>
            <p class="hero-desc">Kéo thả file <code>online_retail_II.csv.zip</code> vào thanh bên trái để chạy ngay.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.stop()

rfm_df, val_df = compute_rfm_and_validation(df_clean)
st.sidebar.success(f"Đã tải: {len(df_clean):,} dòng sạch")


# ==============================================================================
# TRANG 1: TỔNG QUAN & LÀM SẠCH
# ==============================================================================
if page.startswith("1."):
    st.markdown(
        """
        <div class="hero-box">
            <span class="hero-badge">Module 01 • Online Retail II</span>
            <p class="hero-title">Tổng quan &amp; Tiền xử lý Dữ liệu</p>
            <p class="hero-desc">Quy trình làm sạch tự động 6 bước bằng Pandas • GVHD: TS. Trần Vũ Hoàng • Nhóm 07</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.markdown(kpi_html("Dòng dữ liệu sạch", f"{len(df_clean):,}", f"Giữ lại {len(df_clean)/raw_rows*100:.1f}% từ {raw_rows:,}", "linear-gradient(135deg, #7C3AED, #5B21B6)"), unsafe_allow_html=True)
    c2.markdown(kpi_html("Khách hàng", f"{df_clean['CustomerID'].nunique():,}", f"{df_clean['InvoiceNo'].nunique():,} hóa đơn hợp lệ", "linear-gradient(135deg, #0284C7, #0369A1)"), unsafe_allow_html=True)
    c3.markdown(kpi_html("Tổng doanh thu", f"£{df_clean['TotalPrice'].sum()/1e6:,.2f}M", f"TB £{df_clean.groupby('InvoiceNo')['TotalPrice'].sum().mean():,.0f} / đơn", "linear-gradient(135deg, #DB2777, #9D174D)"), unsafe_allow_html=True)
    c4.markdown(kpi_html("Quốc gia", f"{df_clean['Country'].nunique()}", "Giai đoạn 12/2009 – 12/2011", "linear-gradient(135deg, #D97706, #B45309)"), unsafe_allow_html=True)

    st.write("")
    tab1, tab2 = st.tabs(["📊 Phễu làm sạch 6 bước", "🗂️ Dữ liệu sạch mẫu"])
    with tab1:
        col_l, col_r = st.columns([1.25, 1])
        with col_l:
            fig_f = go.Figure(
                go.Funnel(
                    y=log_df["Bước"],
                    x=log_df["Số dòng còn lại"],
                    textposition="inside",
                    textinfo="value+percent initial",
                    marker=dict(color=["#A855F7", "#EC4899", "#F43F5E", "#F59E0B", "#38BDF8", "#34D399", "#22C55E"][:len(log_df)]),
                )
            )
            fig_f.update_layout(title="Biểu đồ phễu: Số dòng còn lại qua từng bước")
            st.plotly_chart(style_plotly(fig_f, height=400), use_container_width=True)
        with col_r:
            st.markdown("#### Nhật ký kiểm toán")
            st.dataframe(log_df, use_container_width=True, hide_index=True)
    with tab2:
        st.dataframe(df_clean.head(15), use_container_width=True, hide_index=True)


# ==============================================================================
# TRANG 2: PHÂN KHÚC RFM
# ==============================================================================
elif page.startswith("2."):
    st.markdown(
        """
        <div class="hero-box">
            <span class="hero-badge">Module 02 • RFM Segmentation</span>
            <p class="hero-title">Phân khúc Khách hàng (5 Nhóm RFM)</p>
            <p class="hero-desc">Tự động tính Recency, Frequency, Monetary &amp; chấm điểm phân vị 1–5 (Năm 1: 12/2009 – 11/2010)</p>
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

    tab1, tab2, tab3 = st.tabs(["📈 Biểu đồ trực quan", "📋 Bảng số liệu", "⬇️ Xuất CSV"])
    with tab1:
        c1, c2 = st.columns(2)
        with c1:
            fig_cnt = px.bar(summary, x="Segment", y="So_KH", color="Segment", color_discrete_map=SEG_COLORS, text="So_KH", title="Số lượng khách hàng theo 5 phân khúc")
            fig_cnt.update_traces(texttemplate="%{text:,}", textposition="outside")
            fig_cnt.update_layout(showlegend=False, xaxis_title="", yaxis_title="Số KH")
            st.plotly_chart(style_plotly(fig_cnt, height=390), use_container_width=True)
        with c2:
            fig_pie = px.pie(summary, names="Segment", values="Tong_Doanh_Thu", color="Segment", color_discrete_map=SEG_COLORS, hole=0.5, title="Tỷ trọng doanh thu theo phân khúc")
            fig_pie.update_traces(textposition="inside", textinfo="percent+label")
            fig_pie.update_layout(showlegend=False)
            st.plotly_chart(style_plotly(fig_pie, height=390), use_container_width=True)
    with tab2:
        st.dataframe(summary, use_container_width=True, hide_index=True)
    with tab3:
        selected_seg = st.selectbox("Chọn phân khúc muốn xuất file:", SEG_ORDER)
        filtered = rfm_df[rfm_df["Segment"] == selected_seg].sort_values("Monetary", ascending=False)
        st.dataframe(filtered.head(20), use_container_width=True, hide_index=True)
        csv_bytes = filtered.to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig")
        st.download_button(f"⬇️ Tải danh sách {selected_seg} ({len(filtered):,} KH)", data=csv_bytes, file_name=f"rfm_{selected_seg.lower().replace(' ', '_')}.csv", mime="text/csv")


# ==============================================================================
# TRANG 3: KIỂM CHỨNG & CHIẾN LƯỢC MARKETING
# ==============================================================================
else:
    st.markdown(
        """
        <div class="hero-box">
            <span class="hero-badge">Module 03 • Validation &amp; Strategy</span>
            <p class="hero-title">Kiểm chứng Năm 2 &amp; Chiến lược Marketing</p>
            <p class="hero-desc">Đối chiếu thực tế Năm 2 (12/2010 – 11/2011) &amp; đề xuất hành động riêng cho từng phân khúc</p>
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
        fig_ret = px.bar(val_sum[::-1], x="Ty_Le_Mua_Lai", y="Segment", orientation="h", color="Segment", color_discrete_map=SEG_COLORS, text="Ty_Le_Mua_Lai", title="Tỷ lệ mua lại thực tế Năm 2 (%)")
        fig_ret.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
        fig_ret.update_layout(showlegend=False, xaxis_title="% Mua lại", yaxis_title="", xaxis_range=[0, 112])
        st.plotly_chart(style_plotly(fig_ret, height=380), use_container_width=True)
    with c2:
        fig_rev = px.bar(val_sum, x="Segment", y="% Doanh thu Năm 2", color="Segment", color_discrete_map=SEG_COLORS, text="% Doanh thu Năm 2", title="Đóng góp doanh thu Năm 2 (%)")
        fig_rev.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
        fig_rev.update_layout(showlegend=False, xaxis_title="", yaxis_title="% Doanh thu", yaxis_range=[0, 88])
        st.plotly_chart(style_plotly(fig_rev, height=380), use_container_width=True)

    st.markdown("### Chiến lược Marketing đề xuất cho 5 nhóm")
    for row in val_sum.itertuples():
        color = SEG_COLORS.get(row.Segment, "#A855F7")
        st.markdown(
            f"""
            <div class="strat-card" style="border-left-color:{color};">
                <div class="strat-head">
                    <span class="strat-name">{row.Segment}</span>
                    <span class="strat-pill" style="background:{color}; color:#0F172A;">Mua lại {row.Ty_Le_Mua_Lai}% • {row._5}% DT Năm 2</span>
                </div>
                <div class="strat-text">{STRATEGIES.get(row.Segment, '')}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
