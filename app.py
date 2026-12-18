import io
import os
import zipfile
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from data_cleaning import clean

try:
    from streamlit_option_menu import option_menu
except Exception:
    option_menu = None

st.set_page_config(
    page_title="RFM Enterprise • Nhóm 07",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)

HERO_SVG = (
    '<svg viewBox="0 0 360 210" fill="none" xmlns="http://www.w3.org/2000/svg" style="width:100%;max-width:340px;height:auto;">'
    '<defs>'
    '<linearGradient id="bgGlowDark" x1="0" y1="0" x2="360" y2="210" gradientUnits="userSpaceOnUse">'
    '<stop stop-color="#1E3A8A" stop-opacity="0.45"/><stop offset="1" stop-color="#0F172A" stop-opacity="0.8"/>'
    '</linearGradient>'
    '<linearGradient id="barGrad1" x1="0" y1="0" x2="0" y2="1">'
    '<stop stop-color="#3B82F6"/><stop offset="1" stop-color="#1D4ED8"/>'
    '</linearGradient>'
    '<linearGradient id="barGrad2" x1="0" y1="0" x2="0" y2="1">'
    '<stop stop-color="#38BDF8"/><stop offset="1" stop-color="#0284C7"/>'
    '</linearGradient>'
    '</defs>'
    '<rect x="14" y="14" width="332" height="182" rx="22" fill="url(#bgGlowDark)" stroke="#1E293B" stroke-width="1.2"/>'
    '<circle cx="315" cy="42" r="24" fill="#3B82F6" fill-opacity="0.18"/>'
    '<circle cx="48" cy="170" r="18" fill="#38BDF8" fill-opacity="0.15"/>'
    '<rect x="34" y="34" width="218" height="142" rx="16" fill="#0F172A" stroke="#334155" stroke-width="1.2"/>'
    '<circle cx="52" cy="50" r="4" fill="#EF4444"/><circle cx="66" cy="50" r="4" fill="#F59E0B"/><circle cx="80" cy="50" r="4" fill="#10B981"/>'
    '<rect x="102" y="46" width="84" height="8" rx="4" fill="#1E293B"/>'
    '<line x1="50" y1="146" x2="234" y2="146" stroke="#1E293B" stroke-width="1.5"/>'
    '<rect x="58" y="114" width="22" height="32" rx="6" fill="url(#barGrad2)"/>'
    '<rect x="92" y="96" width="22" height="50" rx="6" fill="url(#barGrad1)"/>'
    '<rect x="126" y="106" width="22" height="40" rx="6" fill="url(#barGrad2)"/>'
    '<rect x="160" y="76" width="22" height="70" rx="6" fill="url(#barGrad1)"/>'
    '<rect x="194" y="64" width="22" height="82" rx="6" fill="#10B981"/>'
    '<path d="M68 104 L103 84 L137 92 L171 64 L205 52" stroke="#60A5FA" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'
    '<circle cx="68" cy="104" r="4" fill="#0F172A" stroke="#60A5FA" stroke-width="2.2"/>'
    '<circle cx="103" cy="84" r="4" fill="#0F172A" stroke="#60A5FA" stroke-width="2.2"/>'
    '<circle cx="137" cy="92" r="4" fill="#0F172A" stroke="#60A5FA" stroke-width="2.2"/>'
    '<circle cx="171" cy="64" r="4" fill="#0F172A" stroke="#60A5FA" stroke-width="2.2"/>'
    '<circle cx="205" cy="52" r="4.5" fill="#10B981" stroke="#0F172A" stroke-width="2"/>'
    '<rect x="226" y="54" width="114" height="62" rx="14" fill="#1E293B" stroke="#334155" stroke-width="1.4"/>'
    '<circle cx="248" cy="76" r="11" fill="#1E3A8A"/>'
    '<path d="M243 76 L246.5 79.5 L253.5 72.5" stroke="#60A5FA" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'
    '<rect x="266" y="68" width="58" height="7" rx="3.5" fill="#F8FAFC"/>'
    '<rect x="266" y="81" width="42" height="6" rx="3" fill="#64748B"/>'
    '<rect x="238" y="98" width="90" height="7" rx="3.5" fill="#0F172A"/>'
    '<rect x="238" y="98" width="66" height="7" rx="3.5" fill="#3B82F6"/>'
    '<rect x="234" y="128" width="102" height="48" rx="14" fill="#2563EB"/>'
    '<text x="246" y="149" fill="#DBEAFE" font-size="9.5" font-family="Montserrat,sans-serif" font-weight="600">RFM SCORE</text>'
    '<text x="246" y="166" fill="#FFFFFF" font-size="13.5" font-family="Montserrat,sans-serif" font-weight="800">5 NHÓM MỤC TIÊU</text>'
    '</svg>'
)

KPI_ICONS = {
    "data": '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"/><path d="M3 12c0 1.66 4 3 9 3s9-1.34 9-3"/></svg>',
    "users": '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>',
    "revenue": '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="12" y1="2" x2="12" y2="22"/><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/></svg>',
    "globe": '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg>',
    "clock": '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>',
    "bag": '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 2L3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4z"/><line x1="3" y1="6" x2="21" y2="6"/><path d="M16 10a4 4 0 0 1-8 0"/></svg>',
    "check": '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg>',
}

SEG_ICONS = {
    "Champions": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M2 19h20M4 16l2-9 6 4 6-4 2 9H4z"/></svg>',
    "Loyal Customers": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>',
    "Potential Loyalists": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/><polyline points="17 6 23 6 23 12"/></svg>',
    "At Risk": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>',
    "Lost Customers": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><circle cx="12" cy="12" r="10"/><line x1="15" y1="9" x2="9" y2="15"/><line x1="9" y1="9" x2="15" y2="15"/></svg>',
}

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Montserrat', -apple-system, BlinkMacSystemFont, sans-serif !important;
        -webkit-font-smoothing: antialiased;
    }

    .stApp {
        background-color: #0B1120 !important;
        color: #F8FAFC !important;
    }

    section[data-testid="stSidebar"],
    button[data-testid="collapsedControl"],
    #MainMenu, footer, header {
        display: none !important;
        visibility: hidden !important;
    }

    .block-container {
        padding-top: 1.2rem !important;
        padding-bottom: 2.6rem !important;
        max-width: 1340px !important;
    }

    div[data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #111827 !important;
        border: 1px solid #1E293B !important;
        border-radius: 16px !important;
        padding: 20px 22px !important;
        box-shadow: 0 6px 24px rgba(0, 0, 0, 0.35) !important;
    }

    .misa-topbar {
        background: #111827;
        border: 1px solid #1E293B;
        border-radius: 16px;
        padding: 12px 20px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 12px;
        margin-bottom: 14px;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.28);
    }
    .misa-brand { display: flex; align-items: center; gap: 12px; }
    .misa-logo {
        width: 38px; height: 38px; border-radius: 11px;
        background: linear-gradient(135deg, #2563EB 0%, #38BDF8 100%);
        display: flex; align-items: center; justify-content: center;
        color: #FFFFFF; font-weight: 800; font-size: 1rem;
        box-shadow: 0 4px 16px rgba(37, 99, 235, 0.45);
    }
    .misa-title { font-size: 1.12rem; font-weight: 800; color: #F8FAFC; letter-spacing: -0.02em; line-height: 1.15; }
    .misa-sub { font-size: 0.76rem; color: #94A3B8; font-weight: 500; }
    .misa-badges { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
    .misa-pill {
        display: inline-flex; align-items: center; gap: 6px;
        background: #1E293B; color: #CBD5E1; border: 1px solid #334155;
        border-radius: 999px; padding: 5px 12px; font-size: 0.76rem; font-weight: 600;
    }
    .misa-pill-live { background: rgba(16, 185, 129, 0.14); color: #34D399; border-color: rgba(16, 185, 129, 0.35); }
    .misa-dot { width: 7px; height: 7px; border-radius: 50%; background: #10B981; box-shadow: 0 0 8px #10B981; }

    .misa-hero {
        background: linear-gradient(135deg, #111827 0%, #172554 65%, #0F172A 100%);
        border: 1px solid #1E3A8A; border-radius: 20px; padding: 24px 30px;
        margin-bottom: 18px; display: flex; justify-content: space-between;
        align-items: center; gap: 24px; flex-wrap: wrap;
        box-shadow: 0 12px 32px rgba(0, 0, 0, 0.4);
    }
    .hero-left { flex: 1.3; min-width: 280px; }
    .hero-right { flex: 0.9; min-width: 240px; display: flex; justify-content: flex-end; }
    .hero-chip {
        display: inline-flex; align-items: center; gap: 6px;
        background: rgba(59, 130, 246, 0.2); color: #93C5FD;
        border: 1px solid rgba(59, 130, 246, 0.35); font-size: 0.74rem;
        font-weight: 700; padding: 4px 12px; border-radius: 999px;
        margin-bottom: 10px; text-transform: uppercase; letter-spacing: 0.04em;
    }
    .hero-h1 { font-size: 1.8rem; font-weight: 800; color: #FFFFFF; margin: 0 0 8px 0; line-height: 1.2; letter-spacing: -0.02em; }
    .hero-p { font-size: 0.92rem; color: #CBD5E1; margin: 0 0 14px 0; line-height: 1.55; }
    .hero-tags { display: flex; gap: 8px; flex-wrap: wrap; }
    .hero-tag-item {
        background: rgba(15, 23, 42, 0.75); border: 1px solid #334155;
        color: #E2E8F0; font-size: 0.76rem; font-weight: 600;
        padding: 5px 12px; border-radius: 10px;
    }

    .misa-kpi {
        background: #111827; border: 1px solid #1E293B; border-radius: 16px;
        padding: 18px 20px; box-shadow: 0 6px 20px rgba(0, 0, 0, 0.28);
        transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
    }
    .misa-kpi:hover { transform: translateY(-3px); border-color: #3B82F6; box-shadow: 0 10px 28px rgba(37, 99, 235, 0.2); }
    .kpi-row { display: flex; justify-content: space-between; align-items: flex-start; gap: 12px; }
    .kpi-icon-box { width: 44px; height: 44px; border-radius: 12px; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
    .kpi-label { font-size: 0.78rem; font-weight: 600; color: #94A3B8; margin-bottom: 6px; }
    .kpi-val { font-size: 1.72rem; font-weight: 800; color: #F8FAFC; letter-spacing: -0.03em; font-variant-numeric: tabular-nums; line-height: 1.1; }
    .kpi-meta { margin-top: 10px; font-size: 0.76rem; color: #94A3B8; font-weight: 500; }
    .kpi-meta b { color: #E2E8F0; font-weight: 700; }

    .card-title { font-size: 1rem; font-weight: 700; color: #F8FAFC; margin: 0 0 2px 0; }
    .card-sub { font-size: 0.8rem; color: #94A3B8; margin: 0 0 12px 0; }

    .strat-card {
        background: #0F172A; border: 1px solid #1E293B; border-radius: 14px;
        padding: 14px 16px; margin-bottom: 10px; display: flex; gap: 14px; align-items: flex-start;
        transition: border-color 0.2s ease, background 0.2s ease;
    }
    .strat-card:hover { background: #162033; border-color: #3B82F6; }
    .strat-icon { width: 38px; height: 38px; border-radius: 10px; display: flex; align-items: center; justify-content: center; flex-shrink: 0; margin-top: 2px; }
    .strat-body { flex: 1; }
    .strat-head { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 6px; margin-bottom: 4px; }
    .strat-name { font-size: 0.92rem; font-weight: 700; color: #F8FAFC; }
    .strat-badge {
        font-size: 0.72rem; font-weight: 700; padding: 2px 10px; border-radius: 999px;
        background: rgba(59, 130, 246, 0.16); color: #93C5FD;
        border: 1px solid rgba(59, 130, 246, 0.3); font-variant-numeric: tabular-nums;
    }
    .strat-desc { font-size: 0.83rem; color: #94A3B8; line-height: 1.5; }

    .profile-box {
        background: linear-gradient(135deg, #111827 0%, #172554 100%);
        border: 1px solid #1E3A8A; border-left: 5px solid #3B82F6;
        border-radius: 16px; padding: 18px 22px; margin-bottom: 16px;
    }
    .profile-top { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; margin-bottom: 6px; }
    .profile-id { font-size: 1.25rem; font-weight: 800; color: #FFFFFF; font-variant-numeric: tabular-nums; }
    .seg-badge { font-size: 0.76rem; font-weight: 700; padding: 4px 12px; border-radius: 999px; color: #FFFFFF; }

    .stDownloadButton > button, .stButton > button {
        background: linear-gradient(135deg, #2563EB 0%, #1D4ED8 100%) !important;
        color: #FFFFFF !important; border: none !important; border-radius: 10px !important;
        font-weight: 600 !important; font-size: 0.85rem !important; padding: 0.55rem 1.2rem !important;
        box-shadow: 0 4px 14px rgba(37, 99, 235, 0.35) !important;
    }
    .stDownloadButton > button:hover, .stButton > button:hover { filter: brightness(1.1); }

    .misa-footer {
        margin-top: 2rem; padding-top: 1rem; border-top: 1px solid #1E293B;
        display: flex; justify-content: space-between; color: #64748B; font-size: 0.78rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

SEG_ORDER = ["Champions", "Loyal Customers", "Potential Loyalists", "At Risk", "Lost Customers"]
SEG_COLORS = {
    "Champions": "#3B82F6",
    "Loyal Customers": "#38BDF8",
    "Potential Loyalists": "#10B981",
    "At Risk": "#F59E0B",
    "Lost Customers": "#F43F5E",
}
SEG_BG = {
    "Champions": "rgba(59, 130, 246, 0.18)",
    "Loyal Customers": "rgba(56, 189, 248, 0.18)",
    "Potential Loyalists": "rgba(16, 185, 129, 0.18)",
    "At Risk": "rgba(245, 158, 11, 0.18)",
    "Lost Customers": "rgba(244, 63, 94, 0.18)",
}
STRATEGIES = {
    "Champions": "Giữ chân VIP, ưu tiên tiếp cận hàng mới, quà tri ân độc quyền — hạn chế giảm giá sâu làm giảm biên lợi nhuận.",
    "Loyal Customers": "Gợi ý combo bán kèm (cross-sell), chương trình tích điểm theo mốc để nâng hạng lên nhóm Champions.",
    "Potential Loyalists": "Gửi email chào mừng & voucher có thời hạn ngắn nhằm kích thích đơn hàng quay lại lần tiếp theo.",
    "At Risk": "Cảnh báo sớm theo chu kỳ mua riêng, ưu tiên chăm sóc trực tiếp nhóm có giá trị chi tiêu (Monetary) cao.",
    "Lost Customers": "Gửi 1 chiến dịch ưu đãi mạnh kèm khảo sát lý do rời bỏ; ngừng gửi nếu không phản hồi để tối ưu chi phí.",
}

REQUIRED_BASE_COLS = {"InvoiceNo", "InvoiceDate", "Quantity", "UnitPrice", "CustomerID"}
NAV_OPTIONS = ["Tổng quan", "Phân khúc RFM", "Kiểm chứng & Chiến lược", "Tra cứu khách hàng", "Quản lý dữ liệu"]


def _safe_read_csv_bytes(raw_bytes: bytes) -> pd.DataFrame:
    if not raw_bytes:
        raise ValueError("File CSV rỗng (0 byte), vui lòng kiểm tra lại file.")
    for enc in ("utf-8", "utf-8-sig", "cp1252", "latin1"):
        try:
            df = pd.read_csv(io.BytesIO(raw_bytes), encoding=enc, low_memory=False)
            if df is not None and not df.empty:
                return df
        except UnicodeDecodeError:
            continue
        except pd.errors.EmptyDataError as exc:
            raise ValueError("File CSV không có dữ liệu hoặc thiếu dòng tiêu đề cột.") from exc
    raise ValueError("Không thể giải mã bảng mã ký tự của file CSV (đã thử UTF-8, CP1252, Latin1).")


def _safe_read_excel_bytes(raw_bytes: bytes) -> pd.DataFrame:
    if not raw_bytes:
        raise ValueError("File Excel rỗng (0 byte).")
    try:
        sheets = pd.read_excel(io.BytesIO(raw_bytes), sheet_name=None)
    except Exception as exc:
        raise ValueError(f"Không thể đọc file Excel (có thể file hỏng hoặc sai định dạng): {exc}") from exc
    frames = [s for s in (sheets or {}).values() if isinstance(s, pd.DataFrame) and not s.empty]
    if not frames:
        raise ValueError("File Excel không chứa sheet nào có dữ liệu.")
    return pd.concat(frames, ignore_index=True)


def _read_table_from_bytes(file_bytes: bytes, filename: str) -> pd.DataFrame:
    if file_bytes is None or len(file_bytes) == 0:
        raise ValueError("Dữ liệu file tải lên bị rỗng.")
    name = (filename or "uploaded_file").strip().lower()
    if name.endswith(".zip"):
        try:
            with zipfile.ZipFile(io.BytesIO(file_bytes)) as zf:
                bad_item = zf.testzip()
                if bad_item is not None:
                    raise ValueError(f"File nén ZIP bị lỗi dữ liệu tại thành phần: {bad_item}.")
                valid = [
                    f for f in zf.namelist()
                    if not f.startswith("__MACOSX")
                    and not f.endswith("/")
                    and f.lower().endswith((".csv", ".xlsx", ".xls"))
                ]
                if not valid:
                    raise ValueError("File ZIP không chứa file .csv, .xlsx hoặc .xls hợp lệ.")
                inner_name = valid[0]
                with zf.open(inner_name) as inner_f:
                    b = inner_f.read()
                if inner_name.lower().endswith((".xlsx", ".xls")):
                    return _safe_read_excel_bytes(b)
                return _safe_read_csv_bytes(b)
        except zipfile.BadZipFile as exc:
            raise ValueError("File tải lên không phải là file nén ZIP hợp lệ.") from exc
    elif name.endswith((".xlsx", ".xls")):
        return _safe_read_excel_bytes(file_bytes)
    elif name.endswith(".csv"):
        return _safe_read_csv_bytes(file_bytes)
    else:
        raise ValueError(f"Định dạng file '{filename}' chưa được hỗ trợ. Chỉ nhận .csv, .xlsx, .xls hoặc .zip.")


def _normalize_and_validate_df(df: pd.DataFrame) -> pd.DataFrame:
    if not isinstance(df, pd.DataFrame) or df.empty:
        raise ValueError("Bảng dữ liệu đầu vào rỗng, không có dòng nào để xử lý.")

    out = df.copy()
    out.columns = [str(c).strip() for c in out.columns]

    rename_map = {
        "Invoice": "InvoiceNo",
        "invoice_no": "InvoiceNo",
        "invoice": "InvoiceNo",
        "Price": "UnitPrice",
        "price": "UnitPrice",
        "unit_price": "UnitPrice",
        "Customer ID": "CustomerID",
        "Customer Id": "CustomerID",
        "customer_id": "CustomerID",
        "customer id": "CustomerID",
        "Invoice Date": "InvoiceDate",
        "invoice_date": "InvoiceDate",
        "Stock Code": "StockCode",
        "stock_code": "StockCode",
        "quantity": "Quantity",
        "description": "Description",
        "country": "Country",
    }
    actual_renames = {k: v for k, v in rename_map.items() if k in out.columns and v not in out.columns}
    if actual_renames:
        out = out.rename(columns=actual_renames)

    missing_cols = sorted(REQUIRED_BASE_COLS - set(out.columns))
    if missing_cols:
        raise ValueError(
            f"File thiếu các cột bắt buộc cho mô hình RFM: {', '.join(missing_cols)}. "
            f"Các cột hiện có: {', '.join(list(out.columns)[:10])}."
        )

    out["InvoiceDate"] = pd.to_datetime(out["InvoiceDate"], errors="coerce")
    valid_date_mask = out["InvoiceDate"].notna()
    if not valid_date_mask.any():
        raise ValueError("Không có dòng nào có cột InvoiceDate hợp lệ sau khi chuyển đổi ngày tháng.")
    out = out[valid_date_mask].copy()

    out["Quantity"] = pd.to_numeric(out["Quantity"], errors="coerce")
    out["UnitPrice"] = pd.to_numeric(out["UnitPrice"], errors="coerce")
    out["InvoiceNo"] = out["InvoiceNo"].astype(str).str.strip()
    if "StockCode" in out.columns:
        out["StockCode"] = out["StockCode"].astype(str).str.strip()
    else:
        out["StockCode"] = "UNKNOWN"
    if "Description" not in out.columns:
        out["Description"] = ""
    if "Country" not in out.columns:
        out["Country"] = "Unknown"

    if "TotalPrice" not in out.columns:
        out["TotalPrice"] = out["Quantity"] * out["UnitPrice"]
    else:
        out["TotalPrice"] = pd.to_numeric(out["TotalPrice"], errors="coerce").fillna(out["Quantity"] * out["UnitPrice"])

    return out


def _run_clean_safely(df_norm: pd.DataFrame, raw_len: int):
    try:
        res = clean(df_norm)
    except Exception as exc:
        raise RuntimeError(f"Lỗi trong hàm clean() của module data_cleaning.py: {exc}") from exc

    if isinstance(res, tuple) and len(res) >= 2:
        df_c, log_d = res[0], res[1]
    elif isinstance(res, pd.DataFrame):
        df_c = res
        log_d = pd.DataFrame([
            {"Bước": "Dữ liệu gốc", "Số dòng còn lại": raw_len},
            {"Bước": "Sau làm sạch", "Số dòng còn lại": len(df_c)},
        ])
    else:
        raise RuntimeError("Hàm clean() trả về định dạng không hợp lệ (cần DataFrame hoặc (df_clean, log_df)).")

    if not isinstance(df_c, pd.DataFrame) or df_c.empty:
        raise ValueError("Sau khi chạy làm sạch, không còn dòng dữ liệu hợp lệ nào (0 dòng).")

    df_c = df_c.copy()
    if "TotalPrice" not in df_c.columns and {"Quantity", "UnitPrice"}.issubset(df_c.columns):
        df_c["TotalPrice"] = pd.to_numeric(df_c["Quantity"], errors="coerce") * pd.to_numeric(df_c["UnitPrice"], errors="coerce")
    if "InvoiceDate" in df_c.columns:
        df_c["InvoiceDate"] = pd.to_datetime(df_c["InvoiceDate"], errors="coerce")
        df_c = df_c[df_c["InvoiceDate"].notna()].copy()
    if df_c.empty:
        raise ValueError("Tất cả dòng sau làm sạch đều có ngày giao dịch không hợp lệ.")

    if not isinstance(log_d, pd.DataFrame) or log_d.empty or not {"Bước", "Số dòng còn lại"}.issubset(log_d.columns):
        log_d = pd.DataFrame([
            {"Bước": "Dữ liệu gốc", "Số dòng còn lại": raw_len},
            {"Bước": "Sau làm sạch", "Số dòng còn lại": len(df_c)},
        ])
    else:
        log_d = log_d.copy()
        log_d["Số dòng còn lại"] = pd.to_numeric(log_d["Số dòng còn lại"], errors="coerce").fillna(len(df_c)).astype(int)

    denom = max(raw_len, 1)
    log_d["% còn lại"] = (log_d["Số dòng còn lại"] / denom * 100).round(2)
    return df_c, log_d


@st.cache_data(show_spinner="Đang đọc, kiểm tra an toàn và làm sạch dữ liệu (6 bước)...")
def load_and_clean_from_bytes(file_bytes: bytes, filename: str):
    raw_df = _read_table_from_bytes(file_bytes, filename)
    raw_rows = max(len(raw_df), 1)
    norm_df = _normalize_and_validate_df(raw_df)
    df_clean, log_df = _run_clean_safely(norm_df, raw_rows)
    return raw_rows, df_clean, log_df


def _score_quintile(series: pd.Series, ascending: bool = True) -> pd.Series:
    s = pd.to_numeric(series, errors="coerce").fillna(0.0)
    if len(s) == 0:
        return pd.Series(dtype=int)
    if s.nunique() <= 1:
        return pd.Series([3] * len(s), index=s.index, dtype=int)

    ranked = s.rank(method="first", ascending=ascending)
    labels = [1, 2, 3, 4, 5]
    try:
        scored = pd.qcut(ranked, q=5, labels=labels)
        return scored.astype(int)
    except Exception:
        try:
            bins = pd.cut(ranked, bins=5, labels=labels, include_lowest=True)
            return bins.fillna(3).astype(int)
        except Exception:
            pct = ranked.rank(pct=True)
            return np.clip(np.ceil(pct * 5), 1, 5).astype(int)


@st.cache_data(show_spinner="Đang tính toán chỉ số RFM và kiểm chứng Năm 2...")
def compute_rfm_and_validation(df_clean: pd.DataFrame):
    if df_clean is None or df_clean.empty:
        raise ValueError("Không có dữ liệu sạch để tính toán RFM.")

    y1 = df_clean[(df_clean["InvoiceDate"] >= "2009-12-01") & (df_clean["InvoiceDate"] <= "2010-11-30")]
    y2 = df_clean[(df_clean["InvoiceDate"] >= "2010-12-01") & (df_clean["InvoiceDate"] <= "2011-11-30")]

    if y1.empty:
        sorted_df = df_clean.sort_values("InvoiceDate")
        cut_idx = max(1, int(len(sorted_df) * 0.7))
        y1 = sorted_df.iloc[:cut_idx]
        if y2.empty and cut_idx < len(sorted_df):
            y2 = sorted_df.iloc[cut_idx:]

    if y1.empty:
        y1 = df_clean

    snapshot_date = y1["InvoiceDate"].max() + pd.Timedelta(days=1)

    rfm = y1.groupby("CustomerID", as_index=False).agg(
        Recency=("InvoiceDate", lambda x: max(0, int((snapshot_date - x.max()).days))),
        Frequency=("InvoiceNo", "nunique"),
        Monetary=("TotalPrice", "sum"),
    )

    if rfm.empty:
        raise ValueError("Không thể nhóm khách hàng (CustomerID) từ tập dữ liệu.")

    rfm["Frequency"] = pd.to_numeric(rfm["Frequency"], errors="coerce").fillna(1).astype(int)
    rfm["Monetary"] = pd.to_numeric(rfm["Monetary"], errors="coerce").fillna(0.0)

    rfm["R_Score"] = _score_quintile(rfm["Recency"], ascending=False)
    rfm["F_Score"] = _score_quintile(rfm["Frequency"], ascending=True)
    rfm["M_Score"] = _score_quintile(rfm["Monetary"], ascending=True)
    rfm["RFM_Score"] = rfm["R_Score"].astype(str) + rfm["F_Score"].astype(str) + rfm["M_Score"].astype(str)

    def assign_segment(row):
        r, f = int(row["R_Score"]), int(row["F_Score"])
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

    if not y2.empty:
        y2_cust = y2.groupby("CustomerID", as_index=False).agg(Y2_Monetary=("TotalPrice", "sum"))
        y2_cust["Returned_Y2"] = 1
        val = rfm.merge(y2_cust, on="CustomerID", how="left")
        val["Y2_Monetary"] = pd.to_numeric(val["Y2_Monetary"], errors="coerce").fillna(0.0)
        val["Returned_Y2"] = pd.to_numeric(val["Returned_Y2"], errors="coerce").fillna(0).astype(int)
    else:
        val = rfm.copy()
        val["Y2_Monetary"] = 0.0
        val["Returned_Y2"] = 0

    return rfm, val


def _safe_summary_5_segments(rfm_df: pd.DataFrame) -> pd.DataFrame:
    base_cols = ["Segment", "So_KH", "Recency_TB", "Frequency_TB", "Monetary_TB", "Tong_Doanh_Thu", "Ty_Trong_KH", "Ty_Trong_DT"]
    if rfm_df is None or rfm_df.empty:
        return pd.DataFrame({
            "Segment": SEG_ORDER,
            "So_KH": [0] * 5,
            "Recency_TB": [0.0] * 5,
            "Frequency_TB": [0.0] * 5,
            "Monetary_TB": [0.0] * 5,
            "Tong_Doanh_Thu": [0.0] * 5,
            "Ty_Trong_KH": [0.0] * 5,
            "Ty_Trong_DT": [0.0] * 5,
        })[base_cols]

    rfm_5 = rfm_df[rfm_df["Segment"].isin(SEG_ORDER)]
    total_kh = max(len(rfm_df), 1)
    total_dt = float(pd.to_numeric(rfm_df["Monetary"], errors="coerce").sum())

    if rfm_5.empty:
        return pd.DataFrame({
            "Segment": SEG_ORDER,
            "So_KH": [0] * 5,
            "Recency_TB": [0.0] * 5,
            "Frequency_TB": [0.0] * 5,
            "Monetary_TB": [0.0] * 5,
            "Tong_Doanh_Thu": [0.0] * 5,
            "Ty_Trong_KH": [0.0] * 5,
            "Ty_Trong_DT": [0.0] * 5,
        })[base_cols]

    summary = (
        rfm_5.groupby("Segment", as_index=False)
        .agg(
            So_KH=("CustomerID", "count"),
            Recency_TB=("Recency", "mean"),
            Frequency_TB=("Frequency", "mean"),
            Monetary_TB=("Monetary", "mean"),
            Tong_Doanh_Thu=("Monetary", "sum"),
        )
        .set_index("Segment")
        .reindex(SEG_ORDER)
        .reset_index()
    )
    summary["So_KH"] = summary["So_KH"].fillna(0).astype(int)
    for c in ("Recency_TB", "Frequency_TB", "Monetary_TB", "Tong_Doanh_Thu"):
        summary[c] = pd.to_numeric(summary[c], errors="coerce").fillna(0.0)

    summary["Ty_Trong_KH"] = (summary["So_KH"] / total_kh * 100).round(1)
    summary["Ty_Trong_DT"] = ((summary["Tong_Doanh_Thu"] / total_dt * 100) if total_dt > 0 else 0.0)
    summary["Ty_Trong_DT"] = pd.to_numeric(summary["Ty_Trong_DT"], errors="coerce").fillna(0.0).round(1)
    return summary[base_cols]


def _safe_validation_5_segments(val_df: pd.DataFrame) -> pd.DataFrame:
    cols = ["Segment", "So_KH_Y1", "Ty_Le_Mua_Lai", "Doanh_Thu_Y2", "Pct_DT_Y2"]
    if val_df is None or val_df.empty:
        return pd.DataFrame({
            "Segment": SEG_ORDER,
            "So_KH_Y1": [0] * 5,
            "Ty_Le_Mua_Lai": [0.0] * 5,
            "Doanh_Thu_Y2": [0.0] * 5,
            "Pct_DT_Y2": [0.0] * 5,
        })[cols]

    val_5 = val_df[val_df["Segment"].isin(SEG_ORDER)]
    total_y2_rev = float(pd.to_numeric(val_df["Y2_Monetary"], errors="coerce").sum())

    if val_5.empty:
        return pd.DataFrame({
            "Segment": SEG_ORDER,
            "So_KH_Y1": [0] * 5,
            "Ty_Le_Mua_Lai": [0.0] * 5,
            "Doanh_Thu_Y2": [0.0] * 5,
            "Pct_DT_Y2": [0.0] * 5,
        })[cols]

    val_sum = (
        val_5.groupby("Segment", as_index=False)
        .agg(
            So_KH_Y1=("CustomerID", "count"),
            Ty_Le_Mua_Lai=("Returned_Y2", lambda x: round(float(pd.to_numeric(x, errors="coerce").fillna(0).mean()) * 100, 1)),
            Doanh_Thu_Y2=("Y2_Monetary", "sum"),
        )
        .set_index("Segment")
        .reindex(SEG_ORDER)
        .reset_index()
    )
    val_sum["So_KH_Y1"] = val_sum["So_KH_Y1"].fillna(0).astype(int)
    val_sum["Ty_Le_Mua_Lai"] = pd.to_numeric(val_sum["Ty_Le_Mua_Lai"], errors="coerce").fillna(0.0)
    val_sum["Doanh_Thu_Y2"] = pd.to_numeric(val_sum["Doanh_Thu_Y2"], errors="coerce").fillna(0.0)
    val_sum["Pct_DT_Y2"] = ((val_sum["Doanh_Thu_Y2"] / total_y2_rev * 100) if total_y2_rev > 0 else 0.0)
    val_sum["Pct_DT_Y2"] = pd.to_numeric(val_sum["Pct_DT_Y2"], errors="coerce").fillna(0.0).round(1)
    return val_sum[cols]


@st.cache_data(show_spinner=False)
def build_excel_report(raw_rows: int, df_clean: pd.DataFrame, log_df: pd.DataFrame, rfm_df: pd.DataFrame, val_df: pd.DataFrame) -> bytes:
    output = io.BytesIO()
    safe_raw = max(int(raw_rows or 0), 1)
    clean_len = len(df_clean) if df_clean is not None else 0
    uniq_kh = int(df_clean["CustomerID"].nunique()) if (df_clean is not None and "CustomerID" in df_clean.columns) else 0
    uniq_inv = int(df_clean["InvoiceNo"].nunique()) if (df_clean is not None and "InvoiceNo" in df_clean.columns) else 0
    tot_rev = float(pd.to_numeric(df_clean["TotalPrice"], errors="coerce").sum()) if (df_clean is not None and "TotalPrice" in df_clean.columns) else 0.0
    uniq_ctry = int(df_clean["Country"].nunique()) if (df_clean is not None and "Country" in df_clean.columns) else 0

    kpi_df = pd.DataFrame([
        {"Chỉ số": "Tổng dòng dữ liệu gốc", "Giá trị": f"{safe_raw:,}"},
        {"Chỉ số": "Dòng dữ liệu sạch sau 6 bước", "Giá trị": f"{clean_len:,} ({clean_len/safe_raw*100:.1f}%)"},
        {"Chỉ số": "Số khách hàng định danh", "Giá trị": f"{uniq_kh:,}"},
        {"Chỉ số": "Số hóa đơn hợp lệ", "Giá trị": f"{uniq_inv:,}"},
        {"Chỉ số": "Tổng doanh thu sạch (£)", "Giá trị": f"£{tot_rev:,.2f}"},
        {"Chỉ số": "Số quốc gia", "Giá trị": f"{uniq_ctry}"},
    ])

    seg_raw = _safe_summary_5_segments(rfm_df)
    seg_df = seg_raw.rename(columns={
        "Segment": "Phân khúc",
        "So_KH": "Số KH",
        "Ty_Trong_KH": "% Khách hàng",
        "Recency_TB": "Recency TB (ngày)",
        "Frequency_TB": "Frequency TB (đơn)",
        "Monetary_TB": "Monetary TB (£)",
        "Tong_Doanh_Thu": "Tổng doanh thu (£)",
        "Ty_Trong_DT": "% Doanh thu",
    })

    val_raw = _safe_validation_5_segments(val_df)
    val_out = val_raw.copy()
    val_out["Chiến lược Marketing đề xuất"] = val_out["Segment"].map(STRATEGIES)
    val_out = val_out.rename(columns={
        "Segment": "Phân khúc",
        "So_KH_Y1": "Số KH Năm 1",
        "Ty_Le_Mua_Lai": "Tỷ lệ mua lại Năm 2 (%)",
        "Doanh_Thu_Y2": "Doanh thu Năm 2 (£)",
        "Pct_DT_Y2": "% Doanh thu Năm 2",
    })

    cust_out = (
        val_df.sort_values("Monetary", ascending=False).head(50000).rename(columns={
            "CustomerID": "Mã KH",
            "Recency": "Recency (ngày)",
            "Frequency": "Frequency (đơn)",
            "Monetary": "Monetary Năm 1 (£)",
            "Segment": "Phân khúc",
            "Returned_Y2": "Quay lại Năm 2 (1=Có)",
            "Y2_Monetary": "Doanh thu Năm 2 (£)",
        })
        if (val_df is not None and not val_df.empty)
        else pd.DataFrame(columns=["Mã KH", "Recency (ngày)", "Frequency (đơn)", "Monetary Năm 1 (£)", "Phân khúc", "Quay lại Năm 2 (1=Có)", "Doanh thu Năm 2 (£)"])
    )

    safe_log = log_df if (isinstance(log_df, pd.DataFrame) and not log_df.empty) else pd.DataFrame([{"Bước": "Dữ liệu sạch", "Số dòng còn lại": clean_len}])

    try:
        with pd.ExcelWriter(output, engine="openpyxl") as writer:
            kpi_df.to_excel(writer, sheet_name="1_Tong_Quan", index=False, startrow=0)
            safe_log.to_excel(writer, sheet_name="1_Tong_Quan", index=False, startrow=len(kpi_df) + 3)
            seg_df.to_excel(writer, sheet_name="2_Phan_Khuc_RFM", index=False)
            val_out.to_excel(writer, sheet_name="3_Kiem_Chung_Chien_Luoc", index=False)
            cust_out.to_excel(writer, sheet_name="4_Danh_Sach_KH_RFM", index=False)
        return output.getvalue()
    except Exception:
        fallback = io.StringIO()
        fallback.write("=== TONG QUAN ===\n")
        kpi_df.to_csv(fallback, index=False)
        fallback.write("=== PHAN KHUC RFM ===\n")
        seg_df.to_csv(fallback, index=False)
        fallback.write("=== KIEM CHUNG & CHIEN LUOC ===\n")
        val_out.to_csv(fallback, index=False)
        return fallback.getvalue().encode("utf-8-sig")


def style_dark_chart(fig, height=320, show_ygrid=True):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Montserrat, sans-serif", color="#CBD5E1", size=12),
        height=height,
        margin=dict(l=10, r=16, t=12, b=10),
        xaxis=dict(showgrid=False, zeroline=False, linecolor="#1E293B"),
        yaxis=dict(
            showgrid=show_ygrid,
            gridcolor="rgba(148, 163, 184, 0.12)",
            griddash="dot",
            zeroline=False,
            linecolor="#1E293B",
        ),
        hoverlabel=dict(bgcolor="#0F172A", bordercolor="#3B82F6", font_color="#F8FAFC", font_size=12),
    )
    return fig


def misa_kpi_html(label, value, meta, icon_key, fg_color, bg_color):
    icon_svg = KPI_ICONS[icon_key]
    return (
        f'<div class="misa-kpi">'
        f'<div class="kpi-row">'
        f'<div><div class="kpi-label">{label}</div><div class="kpi-val">{value}</div></div>'
        f'<div class="kpi-icon-box" style="background:{bg_color};color:{fg_color};">{icon_svg}</div>'
        f'</div>'
        f'<div class="kpi-meta">{meta}</div>'
        f'</div>'
    )


def card_header(title, subtitle):
    st.markdown(f'<p class="card-title">{title}</p><p class="card-sub">{subtitle}</p>', unsafe_allow_html=True)



PHONE_DB_FILE = "customers_phone.csv"
PHONE_COLS = ["SDT", "HoTen", "Email", "CustomerID", "PhanKhuc", "GhiChu", "NgayTao"]


def _normalize_phone(raw_phone: str) -> str:
    if raw_phone is None:
        return ""
    return "".join(ch for ch in str(raw_phone).strip() if ch.isdigit())


def _init_phone_directory(rfm_df: pd.DataFrame):
    if "phone_directory" in st.session_state and isinstance(st.session_state["phone_directory"], pd.DataFrame):
        return
    if os.path.exists(PHONE_DB_FILE):
        try:
            df_p = pd.read_csv(PHONE_DB_FILE, dtype=str).fillna("")
            for c in PHONE_COLS:
                if c not in df_p.columns:
                    df_p[c] = ""
            st.session_state["phone_directory"] = df_p[PHONE_COLS].copy()
            return
        except Exception:
            pass

    # Tạo 3 dữ liệu mẫu mặc định từ tập RFM để test ngay trường hợp "Đã có khách hàng"
    sample_rows = []
    demo_phones = ["0901234567", "0912345678", "0987654321"]
    demo_names = ["Nguyễn Minh Anh", "Trần Quốc Bảo", "Lê Thảo Vy"]
    if rfm_df is not None and not rfm_df.empty:
        top3 = rfm_df.sort_values("Monetary", ascending=False).head(3).reset_index(drop=True)
        for i in range(min(3, len(top3))):
            sample_rows.append({
                "SDT": demo_phones[i],
                "HoTen": demo_names[i],
                "Email": f"khachhang{i+1}@example.com",
                "CustomerID": str(top3.loc[i, "CustomerID"]),
                "PhanKhuc": str(top3.loc[i, "Segment"]),
                "GhiChu": "Khách hàng mẫu có sẵn trong hệ thống",
                "NgayTao": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M"),
            })
    st.session_state["phone_directory"] = pd.DataFrame(sample_rows, columns=PHONE_COLS)


def _save_phone_directory(df_p: pd.DataFrame):
    st.session_state["phone_directory"] = df_p[PHONE_COLS].copy()
    try:
        df_p[PHONE_COLS].to_csv(PHONE_DB_FILE, index=False, encoding="utf-8-sig")
    except Exception:
        pass


# ==============================================================================
# QUẢN LÝ NGUỒN DỮ LIỆU
# ==============================================================================
if "custom_file_bytes" not in st.session_state:
    st.session_state["custom_file_bytes"] = None
    st.session_state["custom_file_name"] = None

raw_rows = df_clean = log_df = active_source = load_error = None
try:
    if st.session_state["custom_file_bytes"] is not None:
        raw_rows, df_clean, log_df = load_and_clean_from_bytes(
            st.session_state["custom_file_bytes"], st.session_state["custom_file_name"]
        )
        active_source = st.session_state["custom_file_name"]
    else:
        for candidate in ["online_retail_II.csv.zip", "online_retail_II.zip", "online_retail_II.csv", "online_retail_II.xlsx"]:
            if os.path.exists(candidate) and os.path.getsize(candidate) > 0:
                with open(candidate, "rb") as fp:
                    raw_rows, df_clean, log_df = load_and_clean_from_bytes(fp.read(), candidate)
                active_source = candidate
                break
except Exception as exc:
    load_error = str(exc)

# ==============================================================================
# HEADER BAR + NAVBAR AN TOÀN (LUÔN KHỞI TẠO selected_page)
# ==============================================================================
status_txt = f"Đã đồng bộ {len(df_clean):,} dòng sạch" if df_clean is not None else "Chờ nạp dữ liệu"
st.markdown(
    f'<div class="misa-topbar">'
    f'<div class="misa-brand">'
    f'<div class="misa-logo">R7</div>'
    f'<div><div class="misa-title">RFM Enterprise CRM</div>'
    f'<div class="misa-sub">Nền tảng Phân tích &amp; Phân khúc Khách hàng Tự động • Nhóm 07</div></div>'
    f'</div>'
    f'<div class="misa-badges">'
    f'<span class="misa-pill misa-pill-live"><span class="misa-dot"></span>{status_txt}</span>'
    f'<span class="misa-pill">GVHD: TS. Trần Vũ Hoàng</span>'
    f'</div>'
    f'</div>',
    unsafe_allow_html=True,
)

selected_page = NAV_OPTIONS[0]
if option_menu is not None:
    try:
        _nav = option_menu(
            menu_title=None,
            options=NAV_OPTIONS,
            icons=["grid-1x2-fill", "pie-chart-fill", "graph-up-arrow", "person-vcard-fill", "database-fill-up"],
            orientation="horizontal",
            styles={
                "container": {
                    "padding": "5px",
                    "background-color": "#111827",
                    "border": "1px solid #1E293B",
                    "border-radius": "14px",
                    "margin-bottom": "18px",
                },
                "icon": {"color": "#94A3B8", "font-size": "14px"},
                "nav-link": {
                    "font-size": "13.5px",
                    "font-weight": "600",
                    "color": "#94A3B8",
                    "text-align": "center",
                    "border-radius": "10px",
                    "padding": "9px 10px",
                    "--hover-color": "#1E293B",
                },
                "nav-link-selected": {
                    "background-color": "#2563EB",
                    "color": "#FFFFFF",
                },
            },
        )
        if _nav in NAV_OPTIONS:
            selected_page = _nav
    except Exception:
        selected_page = st.radio("Điều hướng trang:", NAV_OPTIONS, horizontal=True)
else:
    selected_page = st.radio("Điều hướng trang:", NAV_OPTIONS, horizontal=True)

if load_error is not None:
    with st.container(border=True):
        card_header("Phát hiện lỗi khi xử lý dữ liệu", "Hệ thống đã chặn lỗi an toàn để không sập trang")
        st.error(load_error)
        if st.session_state["custom_file_bytes"] is not None:
            if st.button("Gỡ file lỗi & thử lại", key="err_reset_btn"):
                st.session_state["custom_file_bytes"] = None
                st.session_state["custom_file_name"] = None
                st.cache_data.clear()
                st.rerun()
    if selected_page != "Quản lý dữ liệu":
        st.stop()

if df_clean is None and load_error is None and selected_page != "Quản lý dữ liệu":
    st.info("Chưa tìm thấy file dữ liệu trên server. Hãy kéo thả **`online_retail_II.csv.zip`** (hoặc `.csv` / `.xlsx`) ngay bên dưới:")
    uploaded = st.file_uploader("Chọn file dữ liệu:", type=["csv", "xlsx", "xls", "zip"], key="auto_up")
    if uploaded is None:
        st.stop()
    try:
        st.session_state["custom_file_bytes"] = uploaded.getvalue()
        st.session_state["custom_file_name"] = uploaded.name
        st.rerun()
    except Exception as exc:
        st.error(f"Không thể đọc file vừa tải lên: {exc}")
        st.stop()

rfm_df = val_df = None
if df_clean is not None and load_error is None:
    try:
        rfm_df, val_df = compute_rfm_and_validation(df_clean)
    except Exception as exc:
        st.error(f"Lỗi khi tính toán phân khúc RFM: {exc}")
        st.stop()


# ==============================================================================
# TAB 1: TỔNG QUAN
# ==============================================================================
if selected_page == "Tổng quan":
    st.markdown(
        f'<div class="misa-hero">'
        f'<div class="hero-left">'
        f'<div class="hero-chip">Đồ án Level 3 • Customer Analytics</div>'
        f'<h1 class="hero-h1">Hệ thống Tự động Phân khúc Thị trường RFM</h1>'
        f'<p class="hero-p">Chuyển hóa hơn 1 triệu giao dịch thô từ <b>Online Retail II</b> thành chân dung 5 nhóm khách hàng mục tiêu, kiểm chứng thực nghiệm sang Năm 2 và tự động hóa chiến lược giữ chân khách hàng.</p>'
        f'<div class="hero-tags">'
        f'<span class="hero-tag-item">✓ Làm sạch 6 bước tự động</span>'
        f'<span class="hero-tag-item">✓ Phân vị RFM 1–5</span>'
        f'<span class="hero-tag-item">✓ Kiểm chứng Năm 1 → Năm 2</span>'
        f'</div>'
        f'</div>'
        f'<div class="hero-right">{HERO_SVG}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.markdown(misa_kpi_html("Dòng dữ liệu sạch", f"{len(df_clean):,}", f"Giữ lại <b>{len(df_clean)/max(raw_rows,1)*100:.1f}%</b> từ {max(raw_rows,1):,} gốc", "data", "#60A5FA", "rgba(59,130,246,0.18)"), unsafe_allow_html=True)
    c2.markdown(misa_kpi_html("Khách hàng định danh", f"{df_clean['CustomerID'].nunique():,}", f"Trên <b>{df_clean['InvoiceNo'].nunique():,}</b> hóa đơn sạch", "users", "#38BDF8", "rgba(56,189,248,0.18)"), unsafe_allow_html=True)
    c3.markdown(misa_kpi_html("Tổng doanh thu sạch", f"£{df_clean['TotalPrice'].sum()/1e6:,.2f}M", f"Trung bình <b>£{(df_clean.groupby('InvoiceNo')['TotalPrice'].sum().mean() if df_clean['InvoiceNo'].nunique() > 0 else 0.0):,.0f}</b> / đơn", "revenue", "#34D399", "rgba(16,185,129,0.18)"), unsafe_allow_html=True)
    c4.markdown(misa_kpi_html("Phạm vi thị trường", f"{df_clean['Country'].nunique()} quốc gia", "Giai đoạn <b>12/2009 – 12/2011</b>", "globe", "#FBBF24", "rgba(245,158,11,0.18)"), unsafe_allow_html=True)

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
                    textfont=dict(color="#FFFFFF", size=12),
                    marker=dict(color=["#1E40AF", "#2563EB", "#3B82F6", "#0284C7", "#0EA5E9", "#14B8A6", "#10B981"][:len(log_df)]),
                    hovertemplate="<b>%{y}</b><br>Còn lại: %{x:,.0f} dòng<extra></extra>",
                )
            )
            st.plotly_chart(style_dark_chart(fig_funnel, height=345, show_ygrid=False), use_container_width=True)

    with right:
        with st.container(border=True):
            card_header("Cơ cấu 5 phân khúc RFM (Năm 1)", "Tỷ trọng khách hàng trong 5 nhóm mục tiêu cốt lõi")
            rfm_5_cnt = rfm_df[rfm_df["Segment"].isin(SEG_ORDER)]["Segment"].value_counts().reindex(SEG_ORDER).reset_index()
            rfm_5_cnt.columns = ["Phân khúc", "Số KH"]
            fig_donut = px.pie(
                rfm_5_cnt, names="Phân khúc", values="Số KH",
                color="Phân khúc", color_discrete_map=SEG_COLORS, hole=0.66,
            )
            fig_donut.update_traces(
                textinfo="percent", textposition="inside", textfont=dict(color="#FFFFFF", size=11.5),
                hovertemplate="<b>%{label}</b><br>Số lượng: %{value:,} KH (%{percent})<extra></extra>",
            )
            fig_donut.update_layout(
                showlegend=True,
                legend=dict(orientation="h", y=-0.16, x=0.5, xanchor="center", font=dict(size=10.5)),
                annotations=[dict(text=f"<b>{rfm_5_cnt['Số KH'].sum():,}</b><br><span style='font-size:11px;color:#94A3B8'>khách hàng</span>", x=0.5, y=0.5, font_size=16, showarrow=False, font_color="#F8FAFC")],
            )
            st.plotly_chart(style_dark_chart(fig_donut, height=345, show_ygrid=False), use_container_width=True)

    st.write("")
    with st.container(border=True):
        card_header("Xu hướng doanh thu theo tháng", "Tổng doanh thu sạch (£) toàn hệ thống từ 12/2009 đến 12/2011")
        monthly = df_clean.assign(Thang=df_clean["InvoiceDate"].dt.to_period("M").astype(str)).groupby("Thang", as_index=False)["TotalPrice"].sum()
        fig_rev_m = px.area(monthly, x="Thang", y="TotalPrice")
        fig_rev_m.update_traces(
            line=dict(color="#3B82F6", width=2.4),
            fillcolor="rgba(59, 130, 246, 0.18)",
            hovertemplate="<b>Tháng %{x}</b><br>Doanh thu: £%{y:,.0f}<extra></extra>",
        )
        fig_rev_m.update_layout(xaxis_title="", yaxis_title="")
        st.plotly_chart(style_dark_chart(fig_rev_m, height=265), use_container_width=True)

    st.write("")
    with st.container(border=True):
        ex_l, ex_r = st.columns([2.2, 1])
        with ex_l:
            card_header("Xuất báo cáo tổng hợp (Excel)", "Tải trọn bộ 4 sheet: Tổng quan & Làm sạch, Thống kê 5 phân khúc RFM, Kiểm chứng Năm 2 & Chiến lược, và Danh sách khách hàng")
        with ex_r:
            st.write("")
            excel_bytes = build_excel_report(raw_rows, df_clean, log_df, rfm_df, val_df)
            st.download_button(
                "Tải Báo cáo Tổng hợp (.xlsx)",
                data=excel_bytes,
                file_name="Bao_Cao_Tong_Hop_RFM_Nhom07.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
                key="dl_report_tab1",
            )


# ==============================================================================
# TAB 2: PHÂN KHÚC RFM
# ==============================================================================
elif selected_page == "Phân khúc RFM":
    summary = _safe_summary_5_segments(rfm_df)

    b_left, b_right = st.columns([1.15, 1])
    with b_left:
        with st.container(border=True):
            card_header("Ma trận phân bố khách hàng (R × F)", "Mật độ khách hàng theo điểm Recency (trục dọc) và Frequency (trục ngang)")
            if rfm_df is not None and not rfm_df.empty:
                heat = rfm_df.pivot_table(index="R_Score", columns="F_Score", values="CustomerID", aggfunc="count", fill_value=0).sort_index(ascending=False)
            else:
                heat = pd.DataFrame(0, index=[5, 4, 3, 2, 1], columns=[1, 2, 3, 4, 5])
            fig_heat = px.imshow(
                heat, text_auto=True,
                color_continuous_scale=["#0F172A", "#1E3A8A", "#2563EB", "#38BDF8"],
                labels=dict(x="Điểm Frequency (F)", y="Điểm Recency (R)", color="Số KH"),
            )
            fig_heat.update_traces(hovertemplate="R=%{y} · F=%{x}<br>Số lượng: <b>%{z:,} KH</b><extra></extra>")
            fig_heat.update_layout(coloraxis_showscale=False)
            st.plotly_chart(style_dark_chart(fig_heat, height=345, show_ygrid=False), use_container_width=True)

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
            st.plotly_chart(style_dark_chart(fig_bar, height=300), use_container_width=True)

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
        filtered = rfm_df[rfm_df["Segment"] == selected_seg].sort_values("Monetary", ascending=False) if (rfm_df is not None and not rfm_df.empty) else pd.DataFrame()
        with c_btn:
            st.write("")
            if filtered.empty:
                st.caption(f"Không có khách hàng nào thuộc nhóm {selected_seg} trong dữ liệu hiện tại.")
            else:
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
    val_sum = _safe_validation_5_segments(val_df)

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
            st.plotly_chart(style_dark_chart(fig_ret, height=310, show_ygrid=False), use_container_width=True)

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
            st.plotly_chart(style_dark_chart(fig_rev, height=310), use_container_width=True)

    st.write("")
    s_left, s_right = st.columns([1.08, 1])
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
            sim_df["Chi phí / KH (£)"] = np.where(sim_df["Số KH"] > 0, (sim_df["Ngân sách (£)"] / sim_df["Số KH"].replace(0, np.nan)).fillna(0.0), 0.0).round(2)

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
                fg = SEG_COLORS.get(row.Segment, "#3B82F6")
                bg = SEG_BG.get(row.Segment, "rgba(59,130,246,0.18)")
                ico = SEG_ICONS.get(row.Segment, "")
                st.markdown(
                    f'<div class="strat-card">'
                    f'<div class="strat-icon" style="background:{bg};color:{fg};">{ico}</div>'
                    f'<div class="strat-body">'
                    f'<div class="strat-head"><span class="strat-name">{row.Segment}</span>'
                    f'<span class="strat-badge">Mua lại {row.Ty_Le_Mua_Lai}% · {row.Pct_DT_Y2}% DT</span></div>'
                    f'<div class="strat-desc">{STRATEGIES.get(row.Segment, "")}</div>'
                    f'</div></div>',
                    unsafe_allow_html=True,
                )

    st.write("")
    with st.container(border=True):
        ex3_l, ex3_r = st.columns([2.2, 1])
        with ex3_l:
            card_header("Xuất báo cáo tổng hợp cho buổi thuyết trình", "Bao gồm toàn bộ số liệu kiểm chứng Năm 2, đề xuất chiến lược Marketing và danh sách khách hàng RFM")
        with ex3_r:
            st.write("")
            excel_bytes_3 = build_excel_report(raw_rows, df_clean, log_df, rfm_df, val_df)
            st.download_button(
                "Tải Báo cáo Tổng hợp (.xlsx)",
                data=excel_bytes_3,
                file_name="Bao_Cao_Tong_Hop_RFM_Nhom07.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
                key="dl_report_tab3",
            )


# ==============================================================================
# TAB 4: TRA CỨU HỒ SƠ KHÁCH HÀNG (CUSTOMER 360) & QUẢN LÝ SĐT KHÁCH HÀNG
# ==============================================================================
elif selected_page == "Tra cứu khách hàng":
    _init_phone_directory(rfm_df)

    sub_tab_phone, sub_tab_rfm = st.tabs(["📱 Kiểm tra SĐT & Thêm khách hàng", "🔍 Tra cứu RFM (Customer 360)"])

    with sub_tab_phone:
        with st.container(border=True):
            card_header(
                "Kiểm tra Số điện thoại & Đăng ký khách hàng mới",
                "Nhập SĐT khách hàng: nếu đã có hệ thống sẽ báo ngay thông tin; nếu chưa có sẽ mở form thêm mới (SĐT mẫu có sẵn để test: 0901234567)"
            )
            p_col1, p_col2 = st.columns([2, 1])
            with p_col1:
                raw_phone_in = st.text_input(
                    "Nhập số điện thoại khách hàng:",
                    placeholder="Ví dụ: 0901234567 hoặc 0988 111 222",
                    key="phone_search_input",
                )
            with p_col2:
                st.write("")
                st.write("")
                st.caption("Tự động bỏ khoảng trắng & dấu gạch ngang")

            norm_phone = _normalize_phone(raw_phone_in)
            phone_df = st.session_state["phone_directory"]

            if raw_phone_in.strip():
                if len(norm_phone) < 9 or len(norm_phone) > 11:
                    st.warning("Số điện thoại chưa hợp lệ (cần từ 9 đến 11 chữ số).")
                else:
                    matched = phone_df[phone_df["SDT"].astype(str) == norm_phone]
                    if not matched.empty:
                        row_m = matched.iloc[0]
                        st.info(f"✅ **Đã có khách hàng trong hệ thống** với SĐT `{norm_phone}`.")
                        st.markdown(
                            f'<div class="profile-box" style="border-left-color:#10B981;">'
                            f'<div class="profile-top">'
                            f'<span class="profile-id">{row_m["HoTen"]} · {row_m["SDT"]}</span>'
                            f'<span class="seg-badge" style="background:#10B981;">{row_m["PhanKhuc"] or "Khách hàng"}</span>'
                            f'</div>'
                            f'<div class="strat-desc">'
                            f'Email: <b style="color:#F8FAFC;">{row_m["Email"] or "Chưa cập nhật"}</b> · '
                            f'Mã RFM: <b style="color:#F8FAFC;">{row_m["CustomerID"] or "Chưa liên kết"}</b> · '
                            f'Ngày tạo: <b style="color:#F8FAFC;">{row_m["NgayTao"]}</b><br>'
                            f'Ghi chú: {row_m["GhiChu"] or "Không có"}'
                            f'</div>'
                            f'</div>',
                            unsafe_allow_html=True,
                        )
                    else:
                        st.warning(f"🆕 **Chưa có khách hàng** với SĐT `{norm_phone}`. Mời nhập thông tin bên dưới để thêm mới:")
                        with st.form("add_customer_phone_form", clear_on_submit=True):
                            f1, f2 = st.columns(2)
                            with f1:
                                new_name = st.text_input("Họ và tên khách hàng *:", placeholder="Nguyễn Văn A")
                                new_email = st.text_input("Email:", placeholder="nguyenvana@gmail.com")
                            with f2:
                                new_cid = st.text_input("Mã CustomerID (nếu có):", placeholder="Để trống nếu là khách mới")
                                new_seg = st.selectbox("Phân khúc khởi tạo:", ["Potential Loyalists", "Champions", "Loyal Customers", "At Risk", "Lost Customers"])
                            new_note = st.text_input("Ghi chú:", placeholder="Nguồn khách / Nhu cầu quan tâm...")
                            submitted = st.form_submit_button("Lưu thông tin khách hàng mới", use_container_width=True)

                            if submitted:
                                if not new_name.strip():
                                    st.error("Vui lòng nhập Họ và tên khách hàng trước khi lưu.")
                                else:
                                    new_row = pd.DataFrame([{
                                        "SDT": norm_phone,
                                        "HoTen": new_name.strip(),
                                        "Email": new_email.strip(),
                                        "CustomerID": new_cid.strip(),
                                        "PhanKhuc": new_seg,
                                        "GhiChu": new_note.strip(),
                                        "NgayTao": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M"),
                                    }])
                                    updated_df = pd.concat([phone_df, new_row], ignore_index=True)
                                    _save_phone_directory(updated_df)
                                    st.success(f"Đã thêm thành công khách hàng **{new_name.strip()}** (SĐT: `{norm_phone}`)!")
                                    st.rerun()

        st.write("")
        with st.container(border=True):
            h_l, h_r = st.columns([2, 1])
            with h_l:
                card_header("Danh bạ khách hàng đã lưu", f"Tổng cộng {len(st.session_state['phone_directory']):,} khách hàng trong hệ thống")
            with h_r:
                csv_phone = st.session_state["phone_directory"].to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig")
                st.download_button(
                    "Tải danh bạ SĐT (.csv)",
                    data=csv_phone,
                    file_name="danh_ba_khach_hang_sdt.csv",
                    mime="text/csv",
                    use_container_width=True,
                )
            st.dataframe(
                st.session_state["phone_directory"].rename(columns={
                    "SDT": "Số điện thoại",
                    "HoTen": "Họ và tên",
                    "Email": "Email",
                    "CustomerID": "Mã CustomerID",
                    "PhanKhuc": "Phân khúc",
                    "GhiChu": "Ghi chú",
                    "NgayTao": "Ngày tạo",
                }),
                use_container_width=True,
                hide_index=True,
            )

    with sub_tab_rfm:
        with st.container(border=True):
            card_header("Tra cứu hồ sơ khách hàng (Customer 360)", "Chọn phân khúc và mã CustomerID để xem điểm R-F-M, trạng thái Năm 2 và lịch sử mua hàng")
            c_f1, c_f2 = st.columns([1, 1.5])
            with c_f1:
                seg_filter = st.selectbox("Lọc theo phân khúc:", ["Tất cả"] + SEG_ORDER)
            pool = rfm_df if seg_filter == "Tất cả" else rfm_df[rfm_df["Segment"] == seg_filter]
            cust_list = pool.sort_values("Monetary", ascending=False)["CustomerID"].tolist()
            with c_f2:
                selected_cid = st.selectbox("Chọn hoặc gõ mã CustomerID:", cust_list)

        if not cust_list:
            st.warning("Không có khách hàng nào khớp với bộ lọc phân khúc hiện tại.")
            st.stop()
        crow = rfm_df[rfm_df["CustomerID"] == selected_cid].iloc[0]
        y2_matches = val_df[val_df["CustomerID"] == selected_cid]
        y2_row = y2_matches.iloc[0] if not y2_matches.empty else pd.Series({"Returned_Y2": 0, "Y2_Monetary": 0.0})
        scolor = SEG_COLORS.get(crow["Segment"], "#3B82F6")

        st.write("")
        st.markdown(
            f'<div class="profile-box" style="border-left-color:{scolor};">'
            f'<div class="profile-top">'
            f'<span class="profile-id">Khách hàng #{selected_cid}</span>'
            f'<span class="seg-badge" style="background:{scolor};">{crow["Segment"]} · RFM {crow["RFM_Score"]}</span>'
            f'</div>'
            f'<div class="strat-desc">Chiến lược chăm sóc: <b style="color:#F8FAFC;">{STRATEGIES.get(crow["Segment"], "Theo dõi thêm chu kỳ mua hàng.")}</b></div>'
            f'</div>',
            unsafe_allow_html=True,
        )

        k1, k2, k3, k4 = st.columns(4)
        k1.markdown(misa_kpi_html("Recency (Gần nhất)", f"{int(crow['Recency'])} ngày", f"Điểm thành phần: <b>R = {int(crow['R_Score'])}/5</b>", "clock", "#60A5FA", "rgba(59,130,246,0.18)"), unsafe_allow_html=True)
        k2.markdown(misa_kpi_html("Frequency (Tần suất)", f"{int(crow['Frequency'])} đơn", f"Điểm thành phần: <b>F = {int(crow['F_Score'])}/5</b>", "bag", "#38BDF8", "rgba(56,189,248,0.18)"), unsafe_allow_html=True)
        k3.markdown(misa_kpi_html("Monetary (Chi tiêu)", f"£{crow['Monetary']:,.0f}", f"Điểm thành phần: <b>M = {int(crow['M_Score'])}/5</b>", "revenue", "#34D399", "rgba(16,185,129,0.18)"), unsafe_allow_html=True)
        ret_lbl = "Đã quay lại" if y2_row["Returned_Y2"] == 1 else "Chưa quay lại"
        ret_fg = "#34D399" if y2_row["Returned_Y2"] == 1 else "#FB7185"
        ret_bg = "rgba(16,185,129,0.18)" if y2_row["Returned_Y2"] == 1 else "rgba(244,63,94,0.18)"
        k4.markdown(misa_kpi_html("Trạng thái Năm 2", ret_lbl, f"Doanh thu Năm 2: <b>£{y2_row['Y2_Monetary']:,.0f}</b>", "check", ret_fg, ret_bg), unsafe_allow_html=True)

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
            try:
                b_val = new_up.getvalue()
                _ = load_and_clean_from_bytes(b_val, new_up.name)
                st.session_state["custom_file_bytes"] = b_val
                st.session_state["custom_file_name"] = new_up.name
                st.rerun()
            except Exception as exc:
                st.error(f"File không hợp lệ, chưa áp dụng: {exc}")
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
    '<div class="misa-footer">'
    '<span>RFM Enterprise CRM · Đồ án Lập trình căn bản Python</span>'
    '<span>Nhóm 07 · HCM-UTE</span>'
    '</div>',
    unsafe_allow_html=True,
)
