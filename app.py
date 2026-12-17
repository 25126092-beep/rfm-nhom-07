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

st.set_page_config(
    page_title="RFM Studio • Nhóm 07",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ==============================================================================
# CSS TỐI GIẢN HIỆN ĐẠI: NỀN #09090B, VIỀN MẢNH, BENTO GRID, ẨN SIDEBAR
# ==============================================================================
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    }

    .stApp {
        background-color: #09090B;
        color: #FAFAFA;
    }

    /* Ẩn hoàn toàn Sidebar & chrome mặc định của Streamlit */
    section[data-testid="stSidebar"],
    button[data-testid="collapsedControl"],
    #MainMenu, footer, header {
        display: none !important;
        visibility: hidden !important;
    }

    .block-container {
        padding-top: 1.6rem !important;
        padding-bottom: 2.5rem !important;
        max-width: 1280px !important;
    }

    /* Header Top Bar */
    .topbar {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 10px 4px 16px 4px;
        border-bottom: 1px solid rgba(255, 255, 255, 0.08);
        margin-bottom: 14px;
    }
    .brand {
        display: flex;
        align-items: center;
        gap: 10px;
    }
    .brand-dot {
        width: 10px;
        height: 10px;
        border-radius: 50%;
        background: #8B5CF6;
        box-shadow: 0 0 12px #8B5CF6;
    }
    .brand-name {
        font-size: 1.12rem;
        font-weight: 800;
        letter-spacing: -0.02em;
        color: #FAFAFA;
    }
    .brand-tag {
        font-size: 0.72rem;
        font-weight: 600;
        color: #A1A1AA;
        background: #18181B;
        border: 1px solid rgba(255, 255, 255, 0.08);
        padding: 3px 10px;
        border-radius: 999px;
    }

    /* Bento KPI Card */
    .bento-kpi {
        background: #111115;
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 20px 22px;
        height: 100%;
        transition: border-color 0.2s ease, transform 0.2s ease;
    }
    .bento-kpi:hover {
        border-color: rgba(139, 92, 246, 0.55);
        transform: translateY(-2px);
    }
    .bento-label {
        font-size: 0.78rem;
        font-weight: 500;
        color: #A1A1AA;
        margin-bottom: 8px;
    }
    .bento-value {
        font-size: 1.85rem;
        font-weight: 700;
        color: #FAFAFA;
        letter-spacing: -0.03em;
        font-variant-numeric: tabular-nums;
        line-height: 1.1;
    }
    .bento-delta {
        display: inline-block;
        margin-top: 10px;
        font-size: 0.76rem;
        font-weight: 600;
        color: #38BDF8;
        background: rgba(56, 189, 248, 0.1);
        border: 1px solid rgba(56, 189, 248, 0.2);
        padding: 2px 9px;
        border-radius: 999px;
    }

    /* Strategy Bento Card */
    .strat-card {
        background: #111115;
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 14px;
        padding: 16px 18px;
        margin-bottom: 12px;
        transition: border-color 0.2s ease;
    }
    .strat-card:hover {
        border-color: rgba(139, 92, 246, 0.45);
    }
    .strat-head {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 6px;
    }
    .strat-title {
        font-size: 0.96rem;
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
        display: inline-block;
    }
    .strat-metric {
        font-size: 0.74rem;
        font-weight: 600;
        color: #D4D4D8;
        background: #18181B;
        border: 1px solid rgba(255, 255, 255, 0.08);
        padding: 2px 10px;
        border-radius: 999px;
        font-variant-numeric: tabular-nums;
    }
    .strat-desc {
        font-size: 0.86rem;
        color: #A1A1AA;
        line-height: 1.5;
    }

    /* Nút tải CSV */
    .stDownloadButton > button {
        background: #8B5CF6;
        color: #FFFFFF;
        border: none;
        border-radius: 10px;
        font-weight: 600;
        font-size: 0.86rem;
        padding: 0.55rem 1.2rem;
    }
    .stDownloadButton > button:hover {
        background: #7C3AED;
    }

    /* Footer tối giản */
    .app-footer {
        margin-top: 2.5rem;
        padding-top: 1rem;
        border-top: 1px solid rgba(255, 255, 255, 0.08);
        display: flex;
        justify-content: space-between;
        color: #71717A;
        font-size: 0.78rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

SEG_ORDER = ["Champions", "Loyal Customers", "Potential Loyalists", "At Risk", "Lost Customers"]
SEG_COLORS = {
    "Champions": "#8B5CF6",
    "Loyal Customers": "#38BDF8",
    "Potential Loyalists": "#2DD4BF",
    "At Risk": "#F59E0B",
    "Lost Customers": "#F43F5E",
}
STRATEGIES = {
    "Champions": "Giữ chân VIP, ưu tiên hàng mới, quà tri ân độc quyền — hạn chế giảm giá sâu.",
    "Loyal Customers": "Gợi ý combo bán kèm, tích điểm theo mốc để nâng hạng lên Champions.",
    "Potential Loyalists": "Gửi email chào mừng & voucher có hạn kích thích đơn hàng tiếp theo.",
    "At Risk": "Cảnh báo sớm theo chu kỳ mua riêng, ưu tiên nhóm chi tiêu (Monetary) cao.",
    "Lost Customers": "Gửi 1 đợt ưu đãi lớn kèm khảo sát; ngừng gửi nếu im lặng để tiết kiệm chi phí.",
}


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


def style_chart(fig, height=340):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#111115",
        plot_bgcolor="#111115",
        font=dict(family="Inter, sans-serif", color="#D4D4D8", size=12),
        title_font=dict(size=14, color="#FAFAFA"),
        height=height,
        margin=dict(l=20, r=20, t=46, b=20),
        xaxis=dict(showgrid=False, linecolor="rgba(255,255,255,0.08)"),
        yaxis=dict(showgrid=False, linecolor="rgba(255,255,255,0.08)"),
        hoverlabel=dict(bgcolor="#18181B", bordercolor="#8B5CF6", font_color="#FAFAFA"),
    )
    return fig


def kpi_card(label, value, delta):
    return f"""
    <div class="bento-kpi">
        <div class="bento-label">{label}</div>
        <div class="bento-value">{value}</div>
        <div class="bento-delta">{delta}</div>
    </div>
    """


# ==============================================================================
# TOP BAR + NAVBAR NGANG
# ==============================================================================
st.markdown(
    """
    <div class="topbar">
        <div class="brand">
            <span class="brand-dot"></span>
            <span class="brand-name">RFM Studio</span>
            <span class="brand-tag">Online Retail II • Level 3</span>
        </div>
        <div class="brand-tag">Nhóm 07 • GVHD: TS. Trần Vũ Hoàng</div>
    </div>
    """,
    unsafe_allow_html=True,
)

selected_page = option_menu(
    menu_title=None,
    options=["Tổng quan", "Phân khúc RFM", "Kiểm chứng & Chiến lược"],
    icons=["grid-1x2", "layers", "graph-up-arrow"],
    orientation="horizontal",
    styles={
        "container": {
            "padding": "4px",
            "background-color": "#111115",
            "border": "1px solid rgba(255,255,255,0.08)",
            "border-radius": "14px",
            "margin-bottom": "20px",
        },
        "icon": {"color": "#A1A1AA", "font-size": "15px"},
        "nav-link": {
            "font-size": "13.5px",
            "font-weight": "600",
            "color": "#A1A1AA",
            "text-align": "center",
            "border-radius": "10px",
            "padding": "8px 14px",
            "--hover-color": "#18181B",
        },
        "nav-link-selected": {
            "background-color": "#8B5CF6",
            "color": "#FFFFFF",
        },
    },
)

# Tự động nạp dữ liệu có sẵn trên GitHub; nếu chưa có thì hiện uploader ngay trên trang
raw_rows = df_clean = log_df = None
for candidate in ["online_retail_II.csv.zip", "online_retail_II.zip", "online_retail_II.csv", "online_retail_II.xlsx"]:
    if os.path.exists(candidate):
        with open(candidate, "rb") as fp:
            raw_rows, df_clean, log_df = load_and_clean_from_bytes(fp.read(), candidate)
        break

if df_clean is None:
    uploaded = st.file_uploader(
        "Chưa tìm thấy file dữ liệu trên server — kéo thả `online_retail_II.csv.zip` (hoặc `.csv` / `.xlsx`) vào đây:",
        type=["csv", "xlsx", "xls", "zip"],
    )
    if uploaded is None:
        st.stop()
    raw_rows, df_clean, log_df = load_and_clean_from_bytes(uploaded.getvalue(), uploaded.name)

rfm_df, val_df = compute_rfm_and_validation(df_clean)

# ==============================================================================
# TRANG 1: TỔNG QUAN (BENTO GRID)
# ==============================================================================
if selected_page == "Tổng quan":
    c1, c2, c3, c4 = st.columns(4)
    c1.markdown(kpi_card("Dòng dữ liệu sạch", f"{len(df_clean):,}", f"{len(df_clean)/raw_rows*100:.1f}% từ {raw_rows:,}"), unsafe_allow_html=True)
    c2.markdown(kpi_card("Khách hàng định danh", f"{df_clean['CustomerID'].nunique():,}", f"{df_clean['InvoiceNo'].nunique():,} hóa đơn"), unsafe_allow_html=True)
    c3.markdown(kpi_card("Tổng doanh thu", f"£{df_clean['TotalPrice'].sum()/1e6:,.2f}M", f"TB £{df_clean.groupby('InvoiceNo')['TotalPrice'].sum().mean():,.0f}/đơn"), unsafe_allow_html=True)
    c4.markdown(kpi_card("Phạm vi địa lý", f"{df_clean['Country'].nunique()} quốc gia", "12/2009 – 12/2011"), unsafe_allow_html=True)

    st.write("")
    left, right = st.columns([1.45, 1])
    with left:
        fig_funnel = go.Figure(
            go.Funnel(
                y=log_df["Bước"],
                x=log_df["Số dòng còn lại"],
                textposition="inside",
                textinfo="value+percent initial",
                marker=dict(color=["#8B5CF6", "#7C3AED", "#6366F1", "#3B82F6", "#0EA5E9", "#2DD4BF", "#10B981"][:len(log_df)]),
            )
        )
        fig_funnel.update_layout(title="Phễu làm sạch dữ liệu 6 bước")
        st.plotly_chart(style_chart(fig_funnel, height=370), use_container_width=True)

    with right:
        rfm_5_cnt = rfm_df[rfm_df["Segment"].isin(SEG_ORDER)]["Segment"].value_counts().reindex(SEG_ORDER).reset_index()
        rfm_5_cnt.columns = ["Segment", "Count"]
        fig_donut = px.pie(
            rfm_5_cnt, names="Segment", values="Count",
            color="Segment", color_discrete_map=SEG_COLORS,
            hole=0.68, title="Cơ cấu 5 phân khúc (Năm 1)",
        )
        fig_donut.update_traces(textinfo="percent", textposition="inside")
        fig_donut.update_layout(
            showlegend=True,
            legend=dict(orientation="h", y=-0.12, font=dict(size=10)),
            annotations=[dict(text=f"<b>{rfm_5_cnt['Count'].sum():,}</b><br>khách", x=0.5, y=0.5, font_size=14, showarrow=False, font_color="#FAFAFA")],
        )
        st.plotly_chart(style_chart(fig_donut, height=370), use_container_width=True)

    with st.expander("Xem nhật ký kiểm toán & 10 dòng dữ liệu sạch đầu tiên"):
        t1, t2 = st.tabs(["Nhật ký làm sạch", "Dữ liệu mẫu"])
        with t1:
            st.dataframe(log_df, use_container_width=True, hide_index=True)
        with t2:
            st.dataframe(df_clean.head(10), use_container_width=True, hide_index=True)

# ==============================================================================
# TRANG 2: PHÂN KHÚC RFM + HEATMAP R x F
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
    summary["% KH"] = (summary["So_KH"] / len(rfm_df) * 100).round(1)
    summary["Recency_TB"] = summary["Recency_TB"].round(1)
    summary["Frequency_TB"] = summary["Frequency_TB"].round(1)
    summary["Monetary_TB"] = summary["Monetary_TB"].round(1)
    summary["Tong_Doanh_Thu"] = summary["Tong_Doanh_Thu"].round(1)

    b_left, b_right = st.columns([1.25, 1])
    with b_left:
        # Heatmap ma trận điểm R x F
        heat = rfm_df.pivot_table(index="R_Score", columns="F_Score", values="CustomerID", aggfunc="count", fill_value=0)
        heat = heat.sort_index(ascending=False)
        fig_heat = px.imshow(
            heat,
            text_auto=True,
            color_continuous_scale=["#18181B", "#4C1D95", "#8B5CF6", "#38BDF8"],
            labels=dict(x="Điểm Frequency (F)", y="Điểm Recency (R)", color="Số KH"),
            title="Ma trận phân bố khách hàng (R × F)",
        )
        fig_heat.update_layout(coloraxis_showscale=False)
        st.plotly_chart(style_chart(fig_heat, height=360), use_container_width=True)

    with b_right:
        fig_bar = px.bar(
            summary, x="Segment", y="So_KH", color="Segment",
            color_discrete_map=SEG_COLORS, text="So_KH",
            title="Số lượng khách hàng theo 5 phân khúc",
        )
        fig_bar.update_traces(texttemplate="%{text:,}", textposition="outside")
        fig_bar.update_layout(showlegend=False, xaxis_title="", yaxis_title="")
        st.plotly_chart(style_chart(fig_bar, height=360), use_container_width=True)

    st.dataframe(summary, use_container_width=True, hide_index=True)

    st.write("")
    c_sel, c_btn = st.columns([1, 1])
    with c_sel:
        selected_seg = st.selectbox("Chọn phân khúc muốn xuất danh sách CSV:", SEG_ORDER)
    filtered = rfm_df[rfm_df["Segment"] == selected_seg].sort_values("Monetary", ascending=False)
    with c_btn:
        st.write("")
        csv_bytes = filtered.to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig")
        st.download_button(
            f"Tải danh sách {selected_seg} ({len(filtered):,} KH)",
            data=csv_bytes,
            file_name=f"rfm_{selected_seg.lower().replace(' ', '_')}.csv",
            mime="text/csv",
        )

# ==============================================================================
# TRANG 3: KIỂM CHỨNG NĂM 2 & CHIẾN LƯỢC MARKETING
# ==============================================================================
else:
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
            val_sum[::-1], x="Ty_Le_Mua_Lai", y="Segment", orientation="h",
            color="Segment", color_discrete_map=SEG_COLORS, text="Ty_Le_Mua_Lai",
            title="Tỷ lệ mua lại thực tế Năm 2 (%)",
        )
        fig_ret.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
        fig_ret.update_layout(showlegend=False, xaxis_title="", yaxis_title="", xaxis_range=[0, 110])
        st.plotly_chart(style_chart(fig_ret, height=340), use_container_width=True)

    with c2:
        fig_rev = px.bar(
            val_sum, x="Segment", y="% Doanh thu Năm 2",
            color="Segment", color_discrete_map=SEG_COLORS, text="% Doanh thu Năm 2",
            title="Đóng góp doanh thu Năm 2 (%)",
        )
        fig_rev.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
        fig_rev.update_layout(showlegend=False, xaxis_title="", yaxis_title="", yaxis_range=[0, 88])
        st.plotly_chart(style_chart(fig_rev, height=340), use_container_width=True)

    st.markdown("#### Chiến lược Marketing đề xuất theo từng phân khúc")
    for row in val_sum.itertuples():
        color = SEG_COLORS.get(row.Segment, "#8B5CF6")
        st.markdown(
            f"""
            <div class="strat-card">
                <div class="strat-head">
                    <span class="strat-title"><span class="strat-dot" style="background:{color};"></span>{row.Segment}</span>
                    <span class="strat-metric">Mua lại {row.Ty_Le_Mua_Lai}% · {row._5}% DT Năm 2</span>
                </div>
                <div class="strat-desc">{STRATEGIES.get(row.Segment, '')}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

# Footer tối giản
st.markdown(
    """
    <div class="app-footer">
        <span>RFM Studio · Đồ án Lập trình căn bản Python</span>
        <span>Nhóm 07 · HCM-UTE</span>
    </div>
    """,
    unsafe_allow_html=True,
)
