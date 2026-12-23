import base64
import io
import os
import zipfile
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from PIL import Image
from data_cleaning import clean

def find_logo_file():
    """Tìm file logo.png / .jpg / .webp đặt cạnh file app (hoặc trong thư mục đang chạy)."""
    for folder in (os.path.dirname(os.path.abspath(__file__)), os.getcwd()):
        for ext in ("png", "jpg", "jpeg", "webp"):
            path = os.path.join(folder, f"logo.{ext}")
            if os.path.exists(path):
                return path
    return None


LOGO_FILE = find_logo_file()

# Logo mặc định của nhóm (bánh burger), dùng khi không có file logo riêng cạnh app
BRAND_LOGO_B64 = (
    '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'
)

st.set_page_config(
    page_title="RFM Enterprise CRM • Nhóm 07",
    page_icon=LOGO_FILE or Image.open(io.BytesIO(base64.b64decode(BRAND_LOGO_B64))),
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Bật giao diện tối của Streamlit để bảng dữ liệu, ô chọn và ô nhập cùng tông với trang
if st.get_option("theme.base") != "dark":
    try:
        for _opt, _val in {
            "theme.base": "dark",
            "theme.primaryColor": "#FFC93C",
            "theme.backgroundColor": "#1B1F56",
            "theme.secondaryBackgroundColor": "#262B70",
            "theme.textColor": "#F5F7FF",
        }.items():
            st._config.set_option(_opt, _val)
        _theme_changed = True
    except Exception:
        _theme_changed = False
    if _theme_changed:
        st.rerun()

# ==============================================================================
# HÌNH MINH HỌA VECTOR (SVG) & BIỂU TƯỢNG
# ==============================================================================


GROUP_GROWTH_SVG = (
    '<svg width="64" height="64" viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" style="flex-shrink:0;">'
    '<defs>'
    '<linearGradient id="ggBg" x1="0" y1="0" x2="64" y2="64" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#2563EB" stop-opacity="0.32"/><stop offset="100%" stop-color="#10B981" stop-opacity="0.22"/>'
    '</linearGradient>'
    '<linearGradient id="ggCrown" x1="16" y1="20" x2="48" y2="46" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#60A5FA"/><stop offset="100%" stop-color="#34D399"/>'
    '</linearGradient>'
    '</defs>'
    '<rect x="2" y="2" width="60" height="60" rx="18" fill="url(#ggBg)" stroke="#38BDF8" stroke-opacity="0.45" stroke-width="1.3"/>'
    '<path d="M16 42 L19 24 L27 31 L32 20 L37 31 L45 24 L48 42 Z" fill="url(#ggCrown)" fill-opacity="0.25" stroke="url(#ggCrown)" stroke-width="2" stroke-linejoin="round"/>'
    '<line x1="16" y1="47" x2="48" y2="47" stroke="#67E8F9" stroke-width="2.2" stroke-linecap="round"/>'
    '<circle cx="32" cy="15" r="2.5" fill="#34D399"/>'
    '</svg>'
)

GROUP_RISK_SVG = (
    '<svg width="64" height="64" viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" style="flex-shrink:0;">'
    '<defs>'
    '<linearGradient id="grBg" x1="0" y1="0" x2="64" y2="64" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#F59E0B" stop-opacity="0.28"/><stop offset="100%" stop-color="#F43F5E" stop-opacity="0.24"/>'
    '</linearGradient>'
    '<linearGradient id="grShield" x1="18" y1="14" x2="46" y2="50" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#FBBF24"/><stop offset="100%" stop-color="#FB7185"/>'
    '</linearGradient>'
    '</defs>'
    '<rect x="2" y="2" width="60" height="60" rx="18" fill="url(#grBg)" stroke="#F59E0B" stroke-opacity="0.45" stroke-width="1.3"/>'
    '<path d="M32 14 L46 20 V33 C46 42 40 48 32 51 C24 48 18 42 18 33 V20 L32 14 Z" fill="url(#grShield)" fill-opacity="0.2" stroke="url(#grShield)" stroke-width="2" stroke-linejoin="round"/>'
    '<line x1="32" y1="25" x2="32" y2="34" stroke="#FDE68A" stroke-width="2.5" stroke-linecap="round"/>'
    '<circle cx="32" cy="40" r="1.8" fill="#FDA4AF"/>'
    '</svg>'
)

REPORT_SVG = (
    '<svg width="78" height="78" viewBox="0 0 80 80" fill="none" xmlns="http://www.w3.org/2000/svg" style="flex-shrink:0;">'
    '<defs>'
    '<linearGradient id="repGrad" x1="12" y1="8" x2="68" y2="72" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#10B981"/><stop offset="100%" stop-color="#059669"/>'
    '</linearGradient>'
    '</defs>'
    '<rect x="18" y="8" width="46" height="58" rx="10" fill="#1E293B" stroke="#334155" stroke-width="1.5"/>'
    '<rect x="12" y="14" width="46" height="58" rx="10" fill="#0F172A" stroke="#10B981" stroke-opacity="0.7" stroke-width="1.6"/>'
    '<rect x="20" y="24" width="30" height="6" rx="3" fill="#334155"/>'
    '<rect x="20" y="36" width="8" height="18" rx="2.5" fill="#3B82F6"/>'
    '<rect x="31" y="42" width="8" height="12" rx="2.5" fill="#38BDF8"/>'
    '<rect x="42" y="32" width="8" height="22" rx="2.5" fill="#10B981"/>'
    '<circle cx="58" cy="58" r="15" fill="url(#repGrad)" stroke="#060B16" stroke-width="3"/>'
    '<path d="M58 51 V62 M53.5 58.5 L58 63 L62.5 58.5" stroke="#FFFFFF" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'
    '</svg>'
)

UPLOAD_WELCOME_SVG = (
    '<svg width="170" height="120" viewBox="0 0 190 130" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<rect x="12" y="16" width="166" height="98" rx="20" fill="#0F172A" stroke="#334155" stroke-dasharray="5 5" stroke-width="1.5"/>'
    '<circle cx="95" cy="58" r="26" fill="#1E3A8A" fill-opacity="0.4" stroke="#3B82F6" stroke-width="1.6"/>'
    '<path d="M95 70 V48 M86 56 L95 47 L104 56" stroke="#60A5FA" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>'
    '<rect x="46" y="94" width="28" height="11" rx="5.5" fill="#1E293B"/><text x="51" y="102" fill="#7DD3FC" font-size="6.8" font-family="Nunito,sans-serif" font-weight="700">CSV</text>'
    '<rect x="81" y="94" width="28" height="11" rx="5.5" fill="#1E293B"/><text x="85" y="102" fill="#6EE7B7" font-size="6.8" font-family="Nunito,sans-serif" font-weight="700">XLSX</text>'
    '<rect x="116" y="94" width="28" height="11" rx="5.5" fill="#1E293B"/><text x="122" y="102" fill="#C4B5FD" font-size="6.8" font-family="Nunito,sans-serif" font-weight="700">ZIP</text>'
    '</svg>'
)

FEAT_CLEAN_SVG = (
    '<svg width="56" height="56" viewBox="0 0 56 56" fill="none" xmlns="http://www.w3.org/2000/svg" style="flex-shrink:0;">'
    '<defs>'
    '<linearGradient id="fcBg" x1="0" y1="0" x2="56" y2="56" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#38BDF8" stop-opacity="0.28"/><stop offset="100%" stop-color="#6366F1" stop-opacity="0.16"/>'
    '</linearGradient>'
    '</defs>'
    '<rect x="2" y="2" width="52" height="52" rx="16" fill="url(#fcBg)" stroke="#7DD3FC" stroke-opacity="0.4" stroke-width="1.2"/>'
    '<path d="M16 17 H40 L31 28.5 V38 L25 41 V28.5 L16 17 Z" fill="#38BDF8" fill-opacity="0.2" stroke="#7DD3FC" stroke-width="1.9" stroke-linejoin="round"/>'
    '<circle cx="40" cy="39" r="8" fill="#0F172A" stroke="#5EEAD4" stroke-width="1.5"/>'
    '<path d="M37 39 L39 41 L43 37" stroke="#5EEAD4" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
    '</svg>'
)

FEAT_RFM_SVG = (
    '<svg width="56" height="56" viewBox="0 0 56 56" fill="none" xmlns="http://www.w3.org/2000/svg" style="flex-shrink:0;">'
    '<defs>'
    '<linearGradient id="frBg" x1="0" y1="0" x2="56" y2="56" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#818CF8" stop-opacity="0.28"/><stop offset="100%" stop-color="#34D399" stop-opacity="0.16"/>'
    '</linearGradient>'
    '</defs>'
    '<rect x="2" y="2" width="52" height="52" rx="16" fill="url(#frBg)" stroke="#A5B4FC" stroke-opacity="0.4" stroke-width="1.2"/>'
    '<circle cx="28" cy="28" r="14" stroke="#818CF8" stroke-opacity="0.45" stroke-width="1.6" stroke-dasharray="3 3"/>'
    '<circle cx="28" cy="28" r="7" fill="#1E293B" stroke="#A5B4FC" stroke-width="1.8"/>'
    '<circle cx="28" cy="14" r="4" fill="#60A5FA"/>'
    '<circle cx="40" cy="34" r="4" fill="#5EEAD4"/>'
    '<circle cx="16" cy="34" r="4" fill="#FCD34D"/>'
    '</svg>'
)

FEAT_ACTION_SVG = (
    '<svg width="56" height="56" viewBox="0 0 56 56" fill="none" xmlns="http://www.w3.org/2000/svg" style="flex-shrink:0;">'
    '<defs>'
    '<linearGradient id="faBg" x1="0" y1="0" x2="56" y2="56" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#34D399" stop-opacity="0.26"/><stop offset="100%" stop-color="#38BDF8" stop-opacity="0.16"/>'
    '</linearGradient>'
    '</defs>'
    '<rect x="2" y="2" width="52" height="52" rx="16" fill="url(#faBg)" stroke="#6EE7B7" stroke-opacity="0.4" stroke-width="1.2"/>'
    '<rect x="14" y="15" width="28" height="26" rx="7" fill="#0F172A" stroke="#6EE7B7" stroke-width="1.7"/>'
    '<rect x="19" y="29" width="4.5" height="7" rx="2" fill="#7DD3FC"/>'
    '<rect x="25.8" y="24" width="4.5" height="12" rx="2" fill="#A5B4FC"/>'
    '<rect x="32.5" y="20" width="4.5" height="16" rx="2" fill="#6EE7B7"/>'
    '</svg>'
)

BUDGET_SIM_SVG = (
    '<svg width="64" height="64" viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" style="flex-shrink:0;">'
    '<defs>'
    '<linearGradient id="bsBg" x1="0" y1="0" x2="64" y2="64" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#38BDF8" stop-opacity="0.24"/><stop offset="100%" stop-color="#818CF8" stop-opacity="0.2"/>'
    '</linearGradient>'
    '</defs>'
    '<rect x="2" y="2" width="60" height="60" rx="18" fill="url(#bsBg)" stroke="#7DD3FC" stroke-opacity="0.42" stroke-width="1.2"/>'
    '<circle cx="28" cy="34" r="14" fill="#0F172A" stroke="#38BDF8" stroke-width="2.2"/>'
    '<path d="M28 20 A14 14 0 0 1 42 34 H28 Z" fill="#818CF8" fill-opacity="0.72"/>'
    '<path d="M28 34 L38 44 A14 14 0 0 1 16 41 Z" fill="#5EEAD4" fill-opacity="0.58"/>'
    '<circle cx="46" cy="20" r="9" fill="#064E3B" stroke="#6EE7B7" stroke-width="1.6"/>'
    '<text x="42.5" y="23.5" fill="#A7F3D0" font-size="10.5" font-family="Nunito,sans-serif" font-weight="700">£</text>'
    '</svg>'
)

CHART_TREND_SVG = (
    '<svg width="52" height="52" viewBox="0 0 52 52" fill="none" xmlns="http://www.w3.org/2000/svg" style="flex-shrink:0;">'
    '<defs>'
    '<linearGradient id="ctBg" x1="0" y1="0" x2="52" y2="52" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#38BDF8" stop-opacity="0.22"/><stop offset="100%" stop-color="#5EEAD4" stop-opacity="0.16"/>'
    '</linearGradient>'
    '</defs>'
    '<rect x="2" y="2" width="48" height="48" rx="14" fill="url(#ctBg)" stroke="#7DD3FC" stroke-opacity="0.38" stroke-width="1.1"/>'
    '<path d="M12 35 L20 27 L27 30 L39 17" stroke="#5EEAD4" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'
    '<polyline points="32 17 39 17 39 24" stroke="#5EEAD4" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'
    '<circle cx="20" cy="27" r="2.6" fill="#0F172A" stroke="#7DD3FC" stroke-width="1.8"/>'
    '<circle cx="27" cy="30" r="2.6" fill="#0F172A" stroke="#7DD3FC" stroke-width="1.8"/>'
    '</svg>'
)


NEXT_TAB_ICON_B64 = (
    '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'
)

KPI_ICONS = {
    "data": '<svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"/><path d="M3 12c0 1.66 4 3 9 3s9-1.34 9-3"/></svg>',
    "users": '<svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>',
    "revenue": '<svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="12" y1="2" x2="12" y2="22"/><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/></svg>',
    "globe": '<svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg>',
    "clock": '<svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>',
    "bag": '<svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 2L3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4z"/><line x1="3" y1="6" x2="21" y2="6"/><path d="M16 10a4 4 0 0 1-8 0"/></svg>',
    "check": '<svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg>',
    "shield": '<svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><polyline points="9 12 11 14 15 10"/></svg>',
    "spark": '<svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg>',
    "filter": '<svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="22 3 2 3 10 12.46 10 19 14 21 14 12.46 22 3"/></svg>',
}

SEG_ICONS = {
    "Champions": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M2 19h20M4 16l2-9 6 4 6-4 2 9H4z"/></svg>',
    "Loyal Customers": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>',
    "Potential Loyalists": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/><polyline points="17 6 23 6 23 12"/></svg>',
    "At Risk": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>',
    "Lost Customers": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="15" y1="9" x2="9" y2="15"/><line x1="9" y1="9" x2="15" y2="15"/></svg>',
}

FUNNEL_ART_SVG = (
    '<svg width="52" height="52" viewBox="0 0 52 52" fill="none" xmlns="http://www.w3.org/2000/svg" style="flex-shrink:0;">'
    '<defs><linearGradient id="fa6Bg" x1="0" y1="0" x2="52" y2="52" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#38BDF8" stop-opacity="0.24"/><stop offset="100%" stop-color="#6366F1" stop-opacity="0.18"/>'
    '</linearGradient></defs>'
    '<rect x="2" y="2" width="48" height="48" rx="14" fill="url(#fa6Bg)" stroke="#7DD3FC" stroke-opacity="0.38" stroke-width="1.1"/>'
    '<rect x="11" y="13" width="30" height="5.5" rx="2.75" fill="#60A5FA"/>'
    '<rect x="15" y="21.5" width="22" height="5.5" rx="2.75" fill="#38BDF8"/>'
    '<rect x="19" y="30" width="14" height="5.5" rx="2.75" fill="#5EEAD4"/>'
    '<circle cx="26" cy="40" r="2.6" fill="#A7F3D0"/>'
    '</svg>'
)

WEEKDAY_PULSE_SVG = (
    '<svg width="52" height="52" viewBox="0 0 52 52" fill="none" xmlns="http://www.w3.org/2000/svg" style="flex-shrink:0;">'
    '<defs><linearGradient id="wp7Bg" x1="0" y1="0" x2="52" y2="52" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#818CF8" stop-opacity="0.24"/><stop offset="100%" stop-color="#38BDF8" stop-opacity="0.18"/>'
    '</linearGradient></defs>'
    '<rect x="2" y="2" width="48" height="48" rx="14" fill="url(#wp7Bg)" stroke="#A5B4FC" stroke-opacity="0.38" stroke-width="1.1"/>'
    '<rect x="11" y="14" width="30" height="25" rx="6" fill="#0F172A" stroke="#A5B4FC" stroke-width="1.7"/>'
    '<line x1="11" y1="21" x2="41" y2="21" stroke="#6366F1" stroke-width="1.5"/>'
    '<line x1="19" y1="11" x2="19" y2="16" stroke="#BAE6FD" stroke-width="2" stroke-linecap="round"/>'
    '<line x1="33" y1="11" x2="33" y2="16" stroke="#BAE6FD" stroke-width="2" stroke-linecap="round"/>'
    '<rect x="16" y="28" width="4" height="7" rx="1.5" fill="#38BDF8"/>'
    '<rect x="24" y="24" width="4" height="11" rx="1.5" fill="#5EEAD4"/>'
    '<rect x="32" y="26" width="4" height="9" rx="1.5" fill="#818CF8"/>'
    '</svg>'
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
    "Champions": "rgba(59, 130, 246, 0.16)",
    "Loyal Customers": "rgba(56, 189, 248, 0.16)",
    "Potential Loyalists": "rgba(16, 185, 129, 0.16)",
    "At Risk": "rgba(245, 158, 11, 0.16)",
    "Lost Customers": "rgba(244, 63, 94, 0.16)",
}
STRATEGIES = {
    "Champions": "Giữ chân VIP, ưu tiên tiếp cận hàng mới, quà tri ân độc quyền — hạn chế giảm giá sâu làm giảm biên lợi nhuận.",
    "Loyal Customers": "Gợi ý combo bán kèm (cross-sell), chương trình tích điểm theo mốc để nâng hạng lên nhóm Champions.",
    "Potential Loyalists": "Gửi email chào mừng & voucher có thời hạn ngắn nhằm kích thích đơn hàng quay lại lần tiếp theo.",
    "At Risk": "Cảnh báo sớm theo chu kỳ mua riêng, ưu tiên chăm sóc trực tiếp nhóm có giá trị chi tiêu (Monetary) cao.",
    "Lost Customers": "Gửi 1 chiến dịch ưu đãi mạnh kèm khảo sát lý do rời bỏ; ngừng gửi nếu không phản hồi để tối ưu chi phí.",
}
SEG_RULES = {
    "Champions": "R ≥ 4 · F ≥ 4",
    "Loyal Customers": "R = 3 · F ≥ 4",
    "Potential Loyalists": "R ≥ 4 · F ∈ {2,3}",
    "At Risk": "R ≤ 2 · F ≥ 3",
    "Lost Customers": "R ≤ 2 · F ≤ 2",
}
SEG_SHORT_ACTION = {
    "Champions": "Ưu tiên VIP & quà độc quyền",
    "Loyal Customers": "Combo cross-sell nâng hạng",
    "Potential Loyalists": "Voucher ngắn hạn kích mua lại",
    "At Risk": "Cảnh báo trễ chu kỳ & chăm sóc gấp",
    "Lost Customers": "1 ưu đãi cuối & tối ưu ngân sách",
}
ALL_SEG_COLORS = {**SEG_COLORS, "Others": "#94A3B8"}
ALL_SEG_BG = {**SEG_BG, "Others": "rgba(148, 163, 184, 0.16)"}
ALL_SEG_RULES = {**SEG_RULES, "Others": "Trung tính (nhóm còn lại)"}
ALL_SEG_STRATEGIES = {
    **STRATEGIES,
    "Others": "Khách hàng mới hoặc có hành vi trung tính; tiếp tục nuôi dưỡng bằng bản tin sản phẩm định kỳ để nâng tần suất mua.",
}
SEG_BTN_SHORT = {
    "Champions": ":material/crown: Champions",
    "Loyal Customers": ":material/star: Loyal",
    "Potential Loyalists": ":material/trending_up: Potential",
    "At Risk": ":material/warning: At Risk",
    "Lost Customers": ":material/block: Lost",
    "Others": ":material/person: Others",
}

# ==============================================================================
# THẾ GIỚI KHỐI GẠCH — HÌNH NỀN & THÁP GẠCH VẼ BẰNG PYTHON (KHÔNG DÙNG ẢNH NGOÀI)
# ==============================================================================

def _shade(hex_color: str, factor: float) -> str:
    """Làm sáng (factor > 1) hoặc làm tối (factor < 1) một mã màu hex."""
    rgb = [int(hex_color[i:i + 2], 16) for i in (1, 3, 5)]
    if factor <= 1:
        rgb = [int(c * factor) for c in rgb]
    else:
        rgb = [int(c + (255 - c) * (factor - 1)) for c in rgb]
    return "#{:02X}{:02X}{:02X}".format(*rgb)


def _iso_block(x: float, y: float, w: float, h: float, color: str, studs: int = 2) -> str:
    """Vẽ 1 khối gạch isometric. (x, y) là tâm mặt trên, w là nửa bề ngang, h là chiều cao."""
    d = w / 2
    out = (
        f'<path d="M{x-w:.1f} {y:.1f}L{x:.1f} {y+d:.1f}V{y+d+h:.1f}L{x-w:.1f} {y+h:.1f}Z" fill="{_shade(color, 0.78)}"/>'
        f'<path d="M{x+w:.1f} {y:.1f}L{x:.1f} {y+d:.1f}V{y+d+h:.1f}L{x+w:.1f} {y+h:.1f}Z" fill="{_shade(color, 0.58)}"/>'
        f'<path d="M{x:.1f} {y-d:.1f}L{x+w:.1f} {y:.1f}L{x:.1f} {y+d:.1f}L{x-w:.1f} {y:.1f}Z" fill="{color}"/>'
    )
    if studs:
        r, sh = w / studs * 0.40, w / studs * 0.20
        for i in range(studs):
            for j in range(studs):
                u, v = (i + 0.5) / studs, (j + 0.5) / studs
                sx, sy = x + (u - v) * w, y - d + (u + v) * d
                out += (
                    f'<path d="M{sx-r:.1f} {sy-sh:.1f}V{sy:.1f}A{r:.1f} {r/2:.1f} 0 0 0 {sx+r:.1f} {sy:.1f}V{sy-sh:.1f}Z" fill="{_shade(color, 0.74)}"/>'
                    f'<ellipse cx="{sx:.1f}" cy="{sy-sh:.1f}" rx="{r:.1f}" ry="{r/2:.1f}" fill="{_shade(color, 1.22)}"/>'
                )
    return out


def _iso_tower(x: float, base_y: float, w: float, n: int, brick_h: float, color: str) -> str:
    """Xếp n viên gạch chồng lên nhau, chỉ viên trên cùng có núm."""
    return "".join(
        _iso_block(x, base_y - (i + 1) * brick_h, w, brick_h - 1.2, color, studs=2 if i == n - 1 else 0)
        for i in range(n)
    )


def brick_towers_svg(items: list, unit: float, max_bricks: int = 16, alt: str = "", buddies: list = None) -> str:
    """items = [(nhãn, giá trị, chữ hiển thị, màu)]. Mỗi viên gạch tương ứng `unit` đơn vị giá trị.
    `buddies` (nếu có) là danh sách phân khúc của nhân vật đứng trên từng tháp."""
    head = 98 if buddies else 0
    step, w, bh = 104, 33, 15
    counts = [min(max_bricks, max(1, int(round(float(v) / unit)))) for _, v, _, _ in items]
    base_y = max(counts) * bh + 62 + head
    width, height = step * len(items), base_y + 74
    body = ""
    for i, ((label, _, shown, color), n) in enumerate(zip(items, counts)):
        cx = step * i + step / 2
        body += _iso_block(cx, base_y, 47, 9, "#3FA34D", studs=0)
        body += _iso_tower(cx, base_y, w, n, bh, color)
        top = base_y - n * bh - w / 2 - 14
        if buddies:
            body += buddy_svg_group(buddies[i], cx, base_y - n * bh + 3, 0.66, delay=i * 0.4)
            av = AVATARS[buddies[i]]
            top = base_y - n * bh - 0.66 * av["tall"] * (1 + av["over"] / 100) - 9
        body += (
            f'<text x="{cx}" y="{top:.0f}" text-anchor="middle" class="bt-val">{shown}</text>'
            f'<text x="{cx}" y="{base_y+58}" text-anchor="middle" class="bt-lbl">{label}</text>'
        )
    return (
        f'<svg class="brick-towers" viewBox="0 0 {width} {height}" role="img" aria-label="{alt}" '
        f'xmlns="http://www.w3.org/2000/svg">{body}</svg>'
    )


def _segment_of_cell(r: int, f: int) -> str:
    if r >= 4 and f >= 4:
        return "Champions"
    if r == 3 and f >= 4:
        return "Loyal Customers"
    if r >= 4 and f in (2, 3):
        return "Potential Loyalists"
    if r <= 2 and f >= 3:
        return "At Risk"
    if r <= 2:
        return "Lost Customers"
    return "Others"


def brick_city_svg(rfm_data: pd.DataFrame) -> str:
    """Thành phố gạch 5×5: mỗi ô là một cặp điểm (R, F), chiều cao tỷ lệ với số khách hàng."""
    cells = rfm_data.groupby(["R_Score", "F_Score"]).size()
    peak = max(int(cells.max()), 1)
    w, d, bh = 27, 13.5, 11
    body = _iso_block(200, 172, 150, 9, "#3FA34D", studs=0)
    for row in range(5):
        for col in range(5):
            r, f = 5 - row, col + 1
            n = max(1, int(round(int(cells.get((r, f), 0)) / peak * 8)))
            x, y = 200 + (col - row) * w, 172 + (col + row - 4) * d
            body += _iso_tower(x, y, w * 0.86, n, bh, ALL_SEG_COLORS[_segment_of_cell(r, f)])
    body += (
        '<text x="92" y="250" text-anchor="middle" class="bt-lbl">R giảm dần</text>'
        '<text x="308" y="250" text-anchor="middle" class="bt-lbl">F tăng dần</text>'
    )
    return (
        '<svg class="brick-towers" viewBox="20 0 360 262" role="img" '
        f'aria-label="Số khách hàng theo từng cặp điểm R và F" xmlns="http://www.w3.org/2000/svg">{body}</svg>'
    )


# ==============================================================================
# BIỆT ĐỘI LINH VẬT — ẢNH AVATAR CỦA NHÓM (ĐÃ TÁCH NỀN) + PHỤ KIỆN NHẬN BIẾT PHÂN KHÚC
# Mọi tọa độ bên dưới tính theo % chiều cao ảnh: (0, 0) là góc trên trái, 100 là mép dưới.
#   tall = chiều cao khi đứng trên gạch, over = phần phụ kiện nhô lên khỏi đầu
#   box  = (x, y, cạnh) của khung vuông cắt phần đầu để làm biểu tượng nhỏ
# ==============================================================================
AVATARS = {
    "Champions": {"w": 263, "h": 260, "tall": 106, "over": 20, "box": (20, -18, 60), "src": (
        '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'
    )},
    "Loyal Customers": {"w": 216, "h": 260, "tall": 110, "over": 4, "box": (-1, -10, 84), "src": (
        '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'
    )},
    "Potential Loyalists": {"w": 214, "h": 260, "tall": 108, "over": 20, "box": (4, -20, 72), "src": (
        'UklGRlwqAABXRUJQVlA4WAoAAAAQAAAA1QAAAwEAQUxQSPIPAAABGQZtG0mSu//e8Sc8dxwi+h8ePI8gyfkGb1rNnmrppXVofxMe6P+XOZKzZ/aBme012wdm+9jMzMxQzIwZMzMzMzMzHJrtYzMzs90tzejtd/+dfqPjtxTt1GvaSWVUdWS25yKVLtp0Incp2quvaS76lxxNdXYbak1TMrNnM8nRHvNdlyJP/U3H9y2ZVtXRTCjjVGcTuUprUsk44VzUpYtu3ot2Q51pqk274VymUrQbKlPpzOyJrFJk1Ws6vtNFqnbEIEcqRWZ7MpWy24qYgAnYJoz1APg+AFyFAzugbV2DzEEUrwrfy9t5Y0fzlt4BjJ54XwCuTKbu2tyQ67X5mlyNq5apXDm8t3fzFt7Aq3hpr+VdmA2rpeoxQUDuWjTdiEM4uBtUW7xKVwJVv6e3diTP7wWc0jQIgFVI1XJViZASZq/ODRs+mBt1/UYzMSRbjSvVf6vuz7N6Sqek/IxVqaYIUMIC58QEOYjvrqrEMg/kul27m7Rs+DpcrQphARLVVTh8Z27L03lXlF8RUFUklEwLxAQhKVHuj3Jh5CIXFeLMNcqFFBBEyGbfXDD2nkpWwXtQGBevR/t1Gr4BA7MhJIBYUMKtvAs7vBL4NCGgXAFgZfXOUDUpAEpC0CKxUgnL16y/tdjYPnoQxUoYhS4s5CKXi0lIUql3TKW5fH4sP1eKK61Xr3++GMECxMJlfFPu0CMapPyIQuuSzuvTmQFtPlsafHuDb6u37U1lrUpYwKgQN3c01dU2znc0VgrlQi6MIkdQAIgFtFaBtQGiXEhBIBa+G7oVO7ws+DGV2XLzbtpwfyZ0lA2E/NzgO1mxav/6/JvY9I5G7NoVEMiOvqHp6dpr1Tk+W87FIQmBAoRECgtKERQBCUTN0vXchkcxQ/kONfvRd2KH/kwEUnBIJFQayQYj9W9lcG7F26jPuzjTcV0G+kfLYQwKEBIJf+TQLTnuK4PvOtt35+7ejck4EIQDICQlCEmyQX4uoItz5ZgQBBA+Sw7fnMcgyl9o++7BPdoQkliIAgCKIBIlgPBlDp1i8g3BX6nGu3RPzhgTNasEwsfj4a0vgb5CVW7XPTuokDXl/1HzTcj0Uj4CHNKJt4Qkttup9uNW4KfU9IkPq+yI7fxyS//r8BMVfnH7PsIAXdMA/JSrb093RBoARjt8hJr/6JtRAGGAbG2GfAPub2/dPAgDJHKTTV2UP1BNu58xohFAcUcGfikcyuEMkTDDqL0C+gM1/g09DqbohirwSXHZvo2gKaBS9gmqcBhLIphj2S+AJav7QGNg1M/34Q9uy9aQMEUyzBF+SDV+TD9hjJKL4JPjw0XQGOgc/UHo7gwJg2TgD0DHPGGOoqx8YrZiEoAtwSdbc6RByHbJ+UMlhkmyNAKfDCmTUO+cT9A5yCDQ1usTiCAYZFA/AvmDg1GWVjXAJwUahGaOrh7yCcEcpeVvRPDJfGAQKO2/HD6ptrxJzE2th/MH1PdayRSUHSnBL5dPjFmYImEjnyDWr28IZAooF7thfQFYdRxdeWNguakRflnaf1Mexhj3j9IfxOWrGqwxKJpvaQb9ANDICGkKxNB00S8wko9hjKq0tETyCRVCc2DcuTQS/aEwn6MxAE1LWuGPHGqKYJCtK3t8gZqd7qNJhJ11oR8A5c1FmKRr6mkV/WDlcAU0CMxuzsAHhYsvcTDKTMtSKOWIgR36QZNQbqAZPug2LCvDKMnRJfNgilHhsknSKMDZ6dQDWi4+L5ilMi09kU01nvHGVWCYjLu3FsCUovoOr5s0DLBjw2aktrB09axgnJmldVFqYdVgLoJxKu7eISOmkFOXyqBxEE3LJpHC0tqZXAwTLU9vTSVqKsiQBsKodnpUTJ2ZTeVYMNL2lUNIWbIrm3Ew08zmTpcyyq7NFUAjUVh3cSemBlHfVnQwU0Yd3eNIUZYmWAbNBBga7k4VTdXnHIy1MjldFFOB2jRWBo0lau7JITWjqUIBBjs6PZ8SVLktQ5OpbF6SEsBwVADNRa5lgClA5NZVHIy26RwdouegJbegDBoMVdkwC89R0eq9Y5ht1NlNeQ1ovlmTMFx29Mh7POO6img2mu3OgN6i5q/YAsOlCj0D8Pxx920EzQaIWtpBT1GNH7MhhvmOd1KeAjv/dpQ0HarxjAXRQxSX9eQE41VxaRneHtoy4Gg+CHtWemz6HEMw4uZOLxHxkp6cGfV150TPQJU9+50JUZmVQ/Dy9HEbQQOCCi0ZTy3tCQkjdp2zoFeovi21Dobc2A3rFaB9wxBpSK2j8HBdSwhDVqWRnhEG5iNTQq7PgR4BZ1tpSETULni3UibNCHLFUa8QiCOYMlGe9QpAR8iQgJjegSPMOXbekZUxCYy8IiigMVGiVwAEMiZoTB7KW5OyHuoNaEqyczOeIRqyMOaxweWeAXrNSdkV8CzxZkbMqW25hTwCNAyakrS2y8KrQlu9KWGs6zhArwAzv2NNKfs7E/Cs2HAsc5ARafD1zXgHsPt0OZiwgo2LBynvYL9jszIhjLyu1wNP73ckIzShYOLIfsdL4toX8dok81F2zavJU94B9KpeUBeMV6q/6CUCeFmYutiuJZkOSsf0iuohL4FY83I2UoZj6z92LxCeFqfW/UceZqv8zvVdlLeolrqwJMNZv08fvE2n6Tvzi90RzDa/z6CjPCU7fDfu2KHN5wwn+54sPE2EB/XPd2mHxpxzRqNCd/slRO9Q5S/759vXUyZMt7DyuKtC0TNAJEqATAd4H8cwInhUfDcrXGBhxARCySNA/YosCEDmA8ERhLzARV++KY9EEwIIOZA1JmSP5stnLM0JIm0g1Rhf00X2ywtJZEQAZibEmqLd4ySLAoAkYUpsWHwy1LDF+osunhMEgJTMCFy/ay9UI7Bn2mP/AMkJyZBKR7WXZY1w1ZFcYlDVMGVx0Ss4GWpQKJ1z51V5qQrKkAC7ZtcxaqEB9et2bLCoAgbFmV2+HAtdGFx3shUloWrCmMX/uMIgtJCIwYmpkoWqMmhh7uUtBRcO7e9Mrc1awczdxz6XTdDCEEr1M3kBMjP2Pq86cGGgNDOTt1amJi59ZllqgcSGjfVtFuYut/xpLcaCgZs2tQUw+uCFPLcxLpA2TdWXrAAZm9xeT2M5VT2h4ZT1c4LZcfDCJ0H1yVJD14hg/P/27NqcqiEE6ybqx5ggg5Pb+Cz2ga0OV+28KRsAAGHyHLvg14vVwNgei2csAAhGL37sJ6yiqhDWX2xdoDQAbPvvXVAV8NnPZxHSAuGlPL08q2D+by7YS6QF7pSfsJ5KIp7yKRxFoCTGz+wzeWHbSC7t+t/7E+mheIX/HqESaJ/f0AgSlQa49f+wGAnixDM6E0SmBUD+l34cBEAVDmMrCABMB3L/Pozko1/WLgAk0sLh3UIw4bjnCJE20jb+9rgAIL74tgSmCwDPcUYAVP/HFOWQRg6sLojAyj0jIn2krXxZHyBcvNYireQhTAPIrD4IMa3AwN4QWrbGRDpJO3TxRqBzAOkmt3QCw/M23cCSabjNGTHN0PwZXXkgQppJhQdVKbQjDe1pKgylI83D7e3pyNBA0xCYfoSV9gzS0DgqFtKRKBe6tIQ2SEdgs6V0hFo7ko4gmOlNR4LSprZ0ZKx3xVoo/cgOZqeQhs50zXWlIxvX5yfGoLRjny6cco5SesH8OUdwyjYH85ZqQtz46oSuFQBkWjX9Go4J6HwsSwOCRiWwJqhbc3dioPBwtg+INFKFe3XLQOD+XdYmKJlkeLTT961WJLb/kIIAgAkSjH/3P40FqPahTFoiuQTDp239vz0BCe4+XChIJgmJNLrj3ouMCDjdovvkUH2aHKIfW45E2vYPGR9jEiaHudN23qkOEUlv2262Chi/2+1jICRSjT8zCwKk8VF1u7eDSQB0njEWSBi/cldcimpv7aEE46e2bJ8TqyLCnpyLYK3MTuXdp1FtqbzfBdZaRxre'
        'hsNwqhaAmYs+m+f0+L7jGdRDxkbbsdMsuAAkVj2VH3wgj2djUTQ2d3jnwIILhIjZUxSMTZP7FsQFAgSAWDINM6dtXdeEhSxQ0TmaAxoZL76MCytRrftmYOIa+PeyWAPAkg1GFk72oWaJlf1yxqUoA9WQKj/TZA2L6J1DzWtgb0cjUoIssHZmBK7mgM2dkgHJJURubs2aPDxJjBdB4xHOecrucbfXF/7Srg2QJyBUYpmO3JE8tDUdHcF3PKG9BK8S8XgraDTi1AN6JsE2gBGA8gqAsK8Aswke2SPIOhGk4GVxkjIY8fcfxAQFQPA20VcLGouNdrl3l6CQikKlBFO10Zd/yEkppCbBGKSRoGlDQUTqzjYjcCZiywWkdst8k6VpEL0jAVKYdETLwxgCzUJ2agKpLdlw9Uf8ooxCQsNEnkqlXN2fne48F2mZj2CQhIvzJRGpy//7tJf33Sd9YqdzAs1BBAMQqRwd1ZO5Sx/TGQqEQTKYGwOUSsSjOW7pfVgSJsnSfjNIcarjFM6RSFQSbteJdqoNPrhhGES1AG6XCag/5VqkPuF+e9wyQQAIpYQA0B8U2Y/deRC+qI6dYgFCNT0miEhKP8CiXRdb+gOw48VFAqoK9BoAAgBTjna/i6wH5A9U36d2BBGSKrXAFNPUyf92DH66426wLgmUAHoPBECkdrTq5BvhfIQq793UCiaBABDeggCAKWfPcfbNgHwEwPjwiSMyiferAlOM2mmXEwyA/oLR71sul3pgKgGZ+7LzecZBXxEu9PD2FZkSkG+w/EfH9Dgm4a/kTg9rR4HgdhkKf7nPkyj4C8AvezBfkAEkgJ6DABAAmFIgcvdmYzPoKxQmz/5jA+2ZSgQrMAlrTAlQAsHUA237Hh3yF4ByA5tbWrZ13OHGnAMIiVA1yOoIoFQNASBBEEwxZO+I8x1QADDaccZD6F45Xw6jXC6myBgRHEkQoCAAsAoCqyQkCDhHOkeAKaWJ3yEE/yUgAFFuYH62UqiMTs4Xc2EujuMoDAs5F4OAo0ojc3Nzc4EAxyiO4zCOc4U4DENHAi6F6jcG8G0CQvKoLxfGLnbNReZaC2GUI3IOzOfb8vnsmOCiKMqFYaEwlCk2FstDxUq5nItAMCXEnAX9CwABUKBFlQQoEYkCiEQCAEHQdZcLldnJ1tnWxvmBug5nXTJ6isiVsV1JgAAsvNlK5xo7m1b/zJbGMHIgIFGgNwTNWZgmAUJC0r6ePQ9pc2YIYSGcLYcRIYA1JqI0BkNlMgEdjYVCEBabD6qnv7apWHAkBYALTwyexxhkKFUSQvIonN/cPrlserJpKIwjJ6garJbgBi/8qGDABBMsAESjnXW18+3jdR3j7TmyCqkaZGnNV516EQ2oagK0SGxtP6DaDdMDze1lh7FsMN5ZqEbDuhfzjRcoEaZNAAIAuvaOTBgpyGt+t7/tnC2EcTy26AIv44gWz4EyrqQEJVS3UNtdyVQqxYbjXaINIIRUBVZQOCBEGgAAsIYAnQEq1gAEAT5hKJBFpCKjlvqN6EAGBLKl/2yj1HIABjfUWwH2V/k80R3LMafb9I88Xb9eb3zTfTxvTnou/pn1tP7vekjmM34l+K3+o/KP0d9FfwP2q9jZ1v+QP2f975C/mV/j+oX+Tf0T/XZgj3U/3X969dn67/e+mHqAfYF/NP6H/vvKq8bH0b2Av5T/YP97/cPy7+Sf/c/0n5Ue8j6V/6P+T+Af+S/0L/Y/3T98v9J39/219hn9S/v/TJT5mND5UJaALBhhlvUNnC8lQ6gwMZyPZrR4Dz8lvEzsOjHr/MrBbWMwnvjIpA2xyk40HIrzDCISVOQwq9j1cKc6o+Dcks8Aws4PUr9j4rX7q2r16cHwbMWS6Po6iNjdXMoyT4UYqSPh/pjE3xzxwpZf++F6SnaRBIJKQu0DPLHOdtwyUfq5J7RPUx+6ibxSxM7TiQmWbYa+Kqx9adNkecpDeznVKQC3y+0aFYkD8GP7aAke5ogyRCmnzjUFYw9qQRM4+YEEulP0c18DZw0hA1BaTfNwt5tIlr6VTiI6k2+t6bM24Fh8AvGfiZUV0I7Gd6SJdPec6wcZIFB7GhTB8Z+R+EnYBm0TWhP8vTKFafKThXgn2CjFKq+N1vaGMtlNqKQwSz/NmWUGLxZktDjbJvgv+K4Ax08yPeleXwYhFh2JFqnYviy2GN+dOVKqDrmY72CH/HpzZgJKA3dbBmc38pEir7N2u9p64BsGXj9p+5hzIixDp4wl50bmUqXtI1O/5XHV3hKhMy1KrIBVcZQhRDCWdf56irDNOufLsoNgZDsrxEdFwg0kgj+m0/7S9H2dEmJXkyb51EIeDVcZE5VUBBAjtlKc7yyoKp11PKEsKyKvff+PQELsx2Sd6l8SsWyzUgP36BbfF1T9SYbVRjL1EqPCyo/eFe8sncQbxyNR4nDSHYbl+/yzQK7+B1gvp/l+m0BAhcbhe1Pmne2+7veAuSWl2Ed93JdEC8Z3QKK6zrU7B+jWg2iMU760BvmBf9EXqeELYJCj3jkEKp0ruDz0M9v0idKcM5JyCGmIZynXLcx8jn7A6Pr37xDWaKy9Fjo5WRD0rh4W2F5JaDn1Kuv2jDdl57gpZOAM2znhd8Ezir3D5Itn6uxEkfu9b+CrHczMEa7YFENbo4/Z1XmrVRFAnPLP/0+OslqCPYI5qWAv3eXaFyeZCdVJgqbo2qhtru7sqQvuyirpx1cdqQnFu7L4pXezSUcF7IFAQLSDwLyw75uLghb4hmt7qwzH9QljJ0KP8ghEdB/iy7j0PnO/gPtryFkUDUvWq4QnMugO4PId14QaJ+dG53QSqHOktGj6t2aqEqcoh1L5L7DQ6lV8DwmGpB75haYtMxT2puSk4e/hcBKODfVvgW17V1bm8UXbj9ZNBdw9dvB+4vTkP6A6dqRSftkJoSH77LHJKCl6apOydHcAAP7f6AoTDXcUcVPWBA/q93IFGOe8laypjOFuVnxGpLZlvJjEbtCCXIQCacb6mIBmDOP7feDCoHS93lnKZ4kvrZ4JwlIG4Jrj/Naj35N9Cqhe+mlg44nJdh4SQ4d/qTyqN67dSqZnpXcWuBtd5BPGyfYGJvZB2h1oiFAe8qXlR9PZWOkeU8X7aMu6au2zHp0Qak1bpCv9JM2HYRYfhLSnfuIw4C7I9Bxwk5OBzx+3qRgxECl44n99nZt/a9Dh/k/fzZpRpV2RBayl21VX2YVNjoj2LG3zfkDPX+WOUw7wt+T1TIt/HwYhhcu26ti+zkEdTOYCvsX2Z9nhZRNApdw/OI9NXOtIDmuBSTGps4FPpFr3jG/fomP2qfi5VQax6UxH+k9JJCoc2x1ECr212jecUWjc0cuZ+3JvJkzfwVeyb3NSgqvQc5F/jvKC2d090Qn8b+MNOZ+z0RlHvnvnQJ7pZbx8X7h3DspUIM4q68KX+s5Zq1S/s1ax+B/5WJhp99SCNbjjAppUb18721dY+Ztzn0aGgyRyry9MoP7clCSe5G46kcj/n1ZtcuRI8q+YVSwfVz6GWt1aVDZbb8EVi9jzTQHClKP8kdKgFHpLoIcfQOc9UdH8T9aInZKbr3rw3/SzIZ0UyeDkmh3N9L0bjnZLBbLbJaEQAOFm7XFY3N0n7fFBo0/Cf2+CKuNUqjBgPdQP3jA4pTg2jKYd3onaI1JX0ADd5Vn2Ud6MEFqzv/gXFiouSH26ukENLmogPh/6xeKrcVkLAnFgrEefJEMmfDP9m3E3n+2kzBjEbA7lokoCaar/uFstFcMaUjwngnm4w3A3Uz/XZwrra8dqXwxR6AXLJQOYWnUhqQj/mtIxuhFPx4ZdTBIAT30HeXv+YxAL3jS9Cumc+3GUIMe5uNt7igukpdNkEdaKXK7hONelN30dLsi0c2BBUp3AszNVMPRDKIUhvmCwZj9kADytaVSxHMrl30JXy2vFKyxgJX8O7yZdj10l+m6g6LlnwEsiZQK8FM4iuOtlwXSebecr/qKVjhun3NNz'
        'PJkjxYz8/GDDp2r3jXZ9pW97FgrRo9lW8AaKl5wMNSVHTJb/9X2IHdCTWb03sP2EH4SZ7k/iuyoqojboM1iS12Z65qrciTV1q7mKp0+PxcVmZdaW8SVLo0WMXUAQJmJgA1HrPqXQrptukTdWI9M6E7tWgklqI/XgQapABzFFMSiisAVGILraKJBurFgYzEgkjvssV7hYFXYFb6y1SB9qc7/uAcZHGLDV+PEJmSL9w0lg0QLmMDiKyG+LfvptK6gLtmH7teWQTfUyFfvavZfYXZ8an9fgNIuvsDtIE0v4nU9YpOQmo5VRjk18rHwAxvgRSG9tmdnK9YHd2k3u5JOroJo5vPEJIkZ+A//qhKNlU/gIWl6XTO27xsdv/6Zbo2OBPPi8TuE5I8fPVjl/EPRuPwGc14ItF+hdQaIsla39e7Cv71e8YLfJ1HGkcDJw/oHJPayY4DKuP9M3KsUpkY6yWpT8nCt7ew6ye42lRSR3sO3nNrjtVA9Y/xPOFXJN8qSB4xQdniu6lwYL7WjO+F/R38m7Oh1+R1blqAOnGpz/2kEjVUsGvkJ0nAIQ4GkqfxhjKu8sbxM9mxkGJumXM5T+EhUz6C5kw8prWQk/ja98lmZ2uVs7Y2O0irjDymdLCvCaXjuw3FQ195H7cLFdRtE1IY5pSxga4tRP8XLANh4QW/rEriqggq5tvC/ll7+ZIAuKMOKbQnlJOFNfMZNWr0gUgp17i6gCIoC4l7X70iZBOc9GeyaEbOlNi7ED/JxdX3cY1kP/+11kprQ+8qVjxMGhkSzj4JMvN+Ybw3nvYJJJf19JX/wqeFXpXcQpK/WUogCifMQTSnEJLV+5AC508b2Oilt+ZFs3WvruHiZtUsTe/YGStxlwCxA2qAXKsyuu+R/W4lQXawrXIxmK2S6sB+GBZRSZRi+cDaT9RD4yZWn2ixjoOG5v5NQcBVN37YeOrK3slHPjF6CnPlT0aPGDpicAz3E88/Zt8RrvBoqUv6J4DtXKoc47WJvhwpfdXmQYis1SeenWhLOTTZhIllvdK7KSYvjtb7kEYXkY/38HefUAOXWS+GwGduLjdaqvI20m8NiGeZaIpFnOe/onrTmvxJKvbZn6w1lD6UhGcUAr4WOSDa+4sbt3lHjGMjW+inLDPA+XAcjcPhPD2p7vnwyyNDbFO/HVByYNpNz3mxE3Ix6T5b6rk/DxR3xAvhdwpWaf6Ln31Irbd3eFvubS/JAvZ4kVRnIPrh4TYM/eoXj1ffZQ7LjkLs+N+1dev4RQc42BJ+i72jFzqgqIkHmEhEO73BqdBzOkmLl//7sut5brD4Oavz2rEf/5qBPOQdXLq0c5AHvtSx1A42hO05tOG0tKeWisUme4HaLV+1exnWMh+4zWGGQv7f4mQWbc28UCmG5T4dzZhUFb8bqpZUMYhoaDeLwuP4Yh+Zog7ic1TUinnsSHCyoAyOzad7zHbg/6VduI4muNUL9e8qOLj/GKVWy/DUkSBx3+h4OXA3IjzdJysRpa1aiYFRugcF29xP0xaSuqlmXMoe4iFg/kUcSDMnnIgZklbBFlznPAL3RGFDvQBZlXERWH8fJtv0va7uZTagQhfGj2U4dfhf/5e5sTc0Rdr+uRdW9Ux+E2NERyiodyLjozvHLvXEze5eKdyS5T0lFv1MGE/HuEu01UQGtRpu7UNcQxPgKR5cO7zz09uy6rSsv1N36kkH/9YAPXImDha58Z7xZh+wJb41/VlmzI0zoYwL6MvlChT/+uLYNjP/H79cLhib4c0eDfyb+H38XMKxJp5n+B71N6vJxvkuAIxzT7bWwZscBOkBjQXsyf+ripPozwo9CNKoNCJIToWVeIUHUJBRRDS2RbNxaiv81epvzZFfGlQbIY0Ow4XzV1Wj18TCjWK1TbW0DBdFFe31IRLv0mkKvtpHdOHwB1SQW2HqJjWMClCeF3Y8qG12NbphjNjOIybvMRJIVGo2bOHu8B952KPnxW01iYqi+VJ6a0Y97T9XrnLC20ykTNS6X8GbIwMXSwWP0ZmBKQglCgoMVCCZVVmqdaiUfuH7PG3eNdsckY16FNpifyP4iIOyJ/s+U/8Zauh9zf3WQrzZPNmVVi/NqcCPCozxUw6oQwSz/Z6m9e+YQQ3vZtkiVMli9fc/vnwy3F3M9X9KjyTyxheuyrxMouqVym8ZIcwPsWzn68eGtS8w0zEWzHJrwd03HmEmd7yAYvtbMnSQx2w7pFFAZW4Z64SRcgrDwTu/cMFYixpHKAlC3Ser6n7PQ50QuZ88BBbC9Qv71eNTSBU2Bh36pt6ZvHA0HBPeRUB34uCwZjfoReG6gnAw4LTiGMuDBOoP4QzZxxmpet5d+7E4ea7wDv0LI9+JIQ0QhpSieWyPyBEJZae2ANf0JZR2ijD1wqAB/G45x+j7IDEVoVFDPF5xDSBHIARUTupRpfy8Lj3lAlO314GpBz0OmxayeJ1FtTQH0t92UB89anScGmqOF74I+AYdMuvCY1df9KdgYwA3KAXYQYLTb/qnLzEzfw1f3zr7pEp+7AH6Us4muqogYkVyliNh3swvIQcyK8V5H8FYYshegtUMazTBS2xhwKy/qhFge9PaAkWRoRsJY2TrlOoN+xQ6uUct8UYjQ3iqOtjx+CyQ8zTWxVr17o1a1lFlgjduGvSZwITIrEfCUUmqPJeh2EQ71gKoBV3Qu4nwHhkK/rnEYOPksiUD3ZHctq4FtLeNYHiEjbuVK/UCU0KaZx0Z62usYWbYASbYcEq4TxbnnQVT/LblmFE8rYH4q/D2JwC6WY99Gf6KYaSSFbwBor+30rRK4DFJfrEiNEiFrI68F6RgDklWPgWx1+HZyEhoQYb2vs8Hdjd6YSbuhmaYSK63eTKtOmJYcWABPMqYRhY8Moi2lXdfgmbLYPhfPh8yfAfmhM7ZRaMnYjTjr0wnYt4bBK/PR7ypGGRDhmNLbUHZMWaqOytndOdRHXvM+eTSqS/TzdAzUjN88c2rwYQpz01Cme19M02y32lOH1fEAY+2/6cnsPjExLPDUSaxB8jZ44PJk6ZCUuTnnS6cCtdsTEsYpylPOF5nGfJaJULhXBqo7Ml/l225YBmU/yTOcsJAMD+1K17awJ4V5R0E3ha/MP2hn9AF64bIKXVUhnx3On/JwYSj20cw5t3qu+foh6fn9gso3uZXvWF1Obr+lGW00LnZZo2ykF5znL0p8Y37GZFiPYWHgtvi6YpgxyOsXYJdY0E5ZU+ZPXgLL3vXg3ZHVrGX6RbNXp9QNVHlTVjPEZQ2FET547Gr4Jmhl4icMpo5GRMqVZ3OUfsY642Wul0wD6sOtZGuioS6rEMp0rELMW/+MiNrAONOjFiK5MOOC+qptrK24qnx+8oqjiZZK5q/t4fTuQPZO1+gmbDykJZFNEvfPV9DlENFpevKyC/0CPvpMdKlVLBcSFi3gxYMj9Jh5WRkitVZtasH0oy3qdij08kAAs56avkmKIa0yCT8f/RI+jee+GFfpUP+NDWY6uciQ5TV+DGuavXeFencSvoaKEhPRfpn2JvsHiCVLrn1C15bVX2w7vZ/AN/GFPSd+38z8mdtVn1ApJoiG9lR4wDjnTFw+FHH1nc4H+MvOjeS4IJOpzJ5hWG1LemCCFGJ1FR875EyYMAEqs81A7Rsgz/IHuS7OU6UMmPqZoP+QdbNgQtX9q0WtqKETFEGelv85sQgJV58kg1kwldv9Jah7I6ocPKCopN8cQFdOKZs+DJKw7U6rnw4AkONvCyMqv5cf446QzOjQp7/L/28OEq5JOwzXcgzVjoR3hD1agrr2K3aSCg0f2ULa+JTy/YrBoo+t5hmN221BFL99m0hW4z9CD7/CYakUzVr7R9Y0HeV4QdDmWsZVYaSY6cyyAOOcpAv7fsGtkuSe1xnmpAo/xtpUlf8Z0ndjRYGnJhqvdJANsOlJ1g6VBJMU05mVknXjExShcgkguyQnOOtMGolMpZuHJB1GvRKNWjf5ohN+6lYLmL2U2TzQL'
        'PTlF93P/BpIngSh7OqoQ8l2U7cXRlvuT6HIy00pUfNPJv2VxOr187ivyiPmCM7TJzFOyPVjbmTOxBemWBBN+qdggaonuohWvI7b3wBol152uf7qa3TLXAo7ccibLZSBSlsuSyGTNRNP+G3MaA905i655okwWfI15cuitaK2muXIh70llftpHz81xp1YSIxnxz8gjOPhpaHvc19xAeLVeORz3aTC19IHGPVW/MbN2KefBtmclrn/4lDGKXf8lWzWAkuRwBBlUUjBS7kTqGDMGth7Z3hREbmyyQ6Pkgqa7bbCH/KJ3AcIits/i8C4yXqHLrADV8dV9VtFrfa54wuUJ5kIG+rXrqGSdFj4MfAkzHsKRrfNu6yQbKUFZKbq9lhKXYhqilO+8HvMPQNDu3qHDmBfkSw1RLKuinbnlXSGyTyfe1/DyBr/vyUAQ7oN9tlMwGxhHan4pyIKoJaJNAL9wqHdSkUzog4ya/VHkJzYcee8twBS1tMqIP4wuxKk7+M/7SOC7byzxP7p9nj0ZdLtT95sRi1yx+vdic2PQG0yURmShQEKJAEm350OpPC9IV3clC9AHEyqOjOfQCMYNkElHhJuBL8VXTxBajRYrGL/bv3dJwJjdrh7bYFqq4HiS7CdfqgfJgGcESR1nfeaW02881lrIdLZNNquDFsag+phVKrLaz0wrh3j4Qlo8XHrhghH/Dv63oQgEFwHp20DevWFMEhegzsBIBD6AcG1cwcHjRaxjrAlQsGVG6zC11hKCZzwNXa6Ak4xW+9dQhSply3sY4yrXxy2lpJYnx3k78IKMf+bUGjRVJCmCChfD88lyGYsR238Euz7GzEqRWoDtGG1IczNPfWJtiw1vYEOsSPK4m8XHtkMpO/i3bo/nXAH/jw9EI9H5Nkgn837KYr1N6iQx+CzG7fE2TzO5OJ5yi77znliHyhi3JdPI0Olnv5sMIjDMqwVIo5dcs2GjnVq6v9btqxJyT09FjudnBt7B8mdmNjFAkvk/FS+uTToKFC+RlcuN5GswPTuslDTjsHKvvXRzK7qNPr9irDGjVUdmVwYlOSEeU0NFCozk/bhZR0sSs2OCFz7HO1YoJ6p5PQ4IHs/sN6CXkBXDQKCUeeRcOK2AG9kCW1/aPMpsUzUvcOH/gCA36K2N2ZpvPgY+QSF2FG5gmnRBuX2Ov/A4MohwVujhvBhU1x4vZ/bPT3N3sMsi2UM46FOnj9fE8biNHQHjX/7VUaTCCmfM5A+SbKEmdnx8SLtrdO710wAWCO/eK1BDMQIC5iAUv3V3UaQFdqeerbbeOdbdlVZK2a6AcKtgHgAxQbg0F//RL/YMQ/yl6eNDJhJ7L1u2AKa0I+V9iI2yStwSZV486DC8c/o+E3gJx4g+jNVKmVbcAW92AJlbKkGHWICiQeSkvuYz1NFurFqmExCbmzUu7T2taIE8Kg3b+uiCTBgvRHQPTB3hIeIj1kwUSCtJ3Rdqjw+xQDXu/1AJwO6UJAH+P8NNonINbOrMA5VQi9x1dBB4Y2jgLj81f20JWInrNEIQCw60nYLQD+RejdxtqARS6CJ8DUW3yk83zSBL/fRod1LjWHyEQ1TQSbJtQEeZcrJJeAm8alJ+63EpJVLZTfEJ4VDcrhBZvFZbqFpjtA+2JfH5DdRtT2DGckDo3uF6EC3RfXVc/dKOdMt0rRydEv6RS8j7Lg+Niumi3eyXIZAe5TCrh1Szm80pX43MQlOjtRCJNqDw0keQCJcrQR2chzWW8efF7xz2CQGK4PAjUINrMd+VzS3VTbRNkCFJAOdYXlOM8qE7MAdeB2uEHAGR23pDmTNYAfOaMAJt5B4WybdNWV0ON/RUQsOMlbm/wC9DJCXscy6Y9LM2oOTblJHyG3HAMZpT+QlSPeS+uFQ6ojR2P2qoJ40vAAYyimQmU2OX5rDPDX93TPE8KDr5tisxwnsWtrT5/LaJjxTr4VkwA3rpIZZ34LmRud3zQdkhtQiZP4LAGsLs5i+xx48b5yHssoeYDtbwd1Fjo+quW/xEzwanVj78A11yKOkeZvALpv2OLRMglMti0kOCRKp0a300f7C39tiIkmNkfP9fngZJljTcTS4gjrcvyB7OcLJaojZkkjUdboGSGN3tjUb4AV5ghKrvOuDHqujAwhMcMyJV0O53QwKMSsjuVxERoB27GNkw+avBoHmDOUuhmcTugYKy7M1J27wgTDVQS2aVR5oBIyHdlXj884qjSA0G4n8n74tNr2w4yAt3rrSeAGBfipAzQiEnpSj2mAAf94Hrz0iJgHa5o0ItWz0AAAAAAANLg2T2cVPmweDH7/zFf+FJNtLVgWPKWs1kmntJTXUlCC1U13svEKNSuQs2zHxuU6bPXax+fgiwwYgTFCdoMfusvEGtwKk2UOg7gCGda2yUB9nlWHKlewXnHMRoatPIWlgdKOBWzDYSEdO7iHF4RzSmX8JjswTla7v+CFouEAAAAA=='
    )},
    "At Risk": {"w": 174, "h": 260, "tall": 118, "over": 10, "box": (2, -11, 70), "src": (
        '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'
    )},
    "Lost Customers": {"w": 157, "h": 260, "tall": 114, "over": 10, "box": (8, -15, 66), "src": (
        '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'
    )},
    "Others": {"w": 142, "h": 260, "tall": 116, "over": 3, "box": (-4, -1, 66), "src": (
        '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'
        'XHwqF8hafzr6oOYHy5QZ9FuBgkDn6ExEj2AAAA=='
    )},
}

ACCESSORY_NAMES = {
    "Champions": "vương miện và huy chương vàng",
    "Loyal Customers": "trái tim",
    "Potential Loyalists": "mầm cây và mũi tên đi lên",
    "At Risk": "biển cảnh báo",
    "Lost Customers": "ngủ gật và vali rời đi",
    "Others": "dấu hỏi",
}


def _rect(x, y, w, h, r, color, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{color}"{extra}/>'


def _heart(cx: float, cy: float, k: float) -> str:
    return (
        f'<g transform="translate({cx} {cy}) scale({k})"><path d="M0 10C-16 -1 -11 -12 -5 -12C-2 -12 0 -9 0 -7C0 -9 2 -12 5 -12C11 -12 16 -1 0 10Z" '
        'fill="#FF4F86" stroke="#fff" stroke-width="2.6" stroke-linejoin="round" paint-order="stroke"/>'
        '<ellipse cx="-5" cy="-7" rx="2" ry="1.6" fill="#FFC2D6"/></g>'
    )


def _accessories(seg: str) -> str:
    """Phụ kiện riêng của từng phân khúc, vẽ đè lên ảnh avatar."""
    if seg == "Champions":
        return (
            '<path d="M39 41L50 57L61 41" stroke="#E5484D" stroke-width="5" fill="none" stroke-linejoin="round"/>'
            '<circle cx="50" cy="61" r="9" fill="#FFD23F" stroke="#C98A00" stroke-width="2"/>'
            '<path d="M50 55.4L51.7 59.1L55.7 59.5L52.7 62.2L53.6 66.2L50 64.1L46.4 66.2L47.3 62.2L44.3 59.5L48.3 59.1Z" fill="#fff"/>'
            '<path d="M32 6L29 -11L40 -3L50 -17L60 -3L71 -11L68 6Q50 10 32 6Z" fill="#FFD23F" stroke="#C98A00" stroke-width="2" stroke-linejoin="round"/>'
            '<circle cx="50" cy="0" r="3.2" fill="#FF4F86"/><circle cx="40" cy="1.5" r="2.2" fill="#4CC3FF"/><circle cx="60" cy="1.5" r="2.2" fill="#4CC3FF"/>'
        )
    if seg == "Loyal Customers":
        return _heart(10, 6, 0.95) + _heart(64, 76, 1.15)
    if seg == "Potential Loyalists":
        return (
            '<path d="M39 4V-8" stroke="#2F9E4F" stroke-width="3.6" stroke-linecap="round"/>'
            '<path d="M39 -7C35 -20 21 -20 19 -14C22 -5 33 -3 39 -7ZM39 -7C43 -21 57 -22 60 -16C57 -5 45 -3 39 -7Z" fill="#5FD068" stroke="#2F9E4F" stroke-width="1.6"/>'
            '<circle cx="71" cy="78" r="12" fill="#22B866" stroke="#fff" stroke-width="2.4"/>'
            '<path d="M71 85V72M65 77.5L71 71.5L77 77.5" stroke="#fff" stroke-width="3.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
        )
    if seg == "At Risk":
        return (
            '<path d="M58 -8L71 14H45Z" fill="#FFB020" stroke="#fff" stroke-width="7" stroke-linejoin="round"/>'
            '<path d="M58 -8L71 14H45Z" fill="#FFB020" stroke="#FFB020" stroke-width="3" stroke-linejoin="round"/>'
            '<path d="M58 -2V6" stroke="#4A2B00" stroke-width="3.2" stroke-linecap="round"/><circle cx="58" cy="11" r="1.9" fill="#4A2B00"/>'
        )
    if seg == "Lost Customers":
        return (
            '<path d="M52 -2h9l-9 9h9M62 -12h6l-6 6h6" stroke="#fff" stroke-width="6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
            '<path d="M52 -2h9l-9 9h9M62 -12h6l-6 6h6" stroke="#5B54D6" stroke-width="2.8" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
            '<path d="M51 76V70H61V76" stroke="#7A2E3A" stroke-width="2.6" fill="none" stroke-linejoin="round"/>'
            + _rect(42, 76, 28, 22, 4, "#F43F5E", ' stroke="#fff" stroke-width="2"')
            + _rect(48, 76, 3, 22, 0, "#A8213B") + _rect(61, 76, 3, 22, 0, "#A8213B")
        )
    return (
        '<circle cx="50" cy="13" r="11" fill="#fff" stroke="#8B93B8" stroke-width="2"/><path d="M42 21L39 29L48 24Z" fill="#fff"/>'
        '<path d="M46.4 10.4Q46.6 6.6 50 6.6Q53.8 6.6 53.8 10Q53.8 12.4 50 14V15.4" stroke="#4A5380" stroke-width="2.6" fill="none" stroke-linecap="round"/><circle cx="50" cy="19.4" r="1.7" fill="#4A5380"/>'
    )


def _mascot(seg: str) -> str:
    """Avatar kèm phụ kiện, trong hệ tọa độ cao 100 đơn vị."""
    av = AVATARS[seg]
    return (
        f'<image x="0" y="0" width="{100 * av["w"] / av["h"]:.1f}" height="100" '
        f'href="data:image/webp;base64,{av["src"]}"/>{_accessories(seg)}'
    )


def buddy_svg_group(seg: str, x: float, y: float, scale: float = 1.0, sign: str = "", delay: float = 0) -> str:
    """Nhân vật đứng tại (x, y) là điểm giữa hai chân; `sign` là chữ trên bảng cầm tay."""
    av = AVATARS[seg]
    k = av["tall"] / 100
    figure = f'<g transform="translate({-av["tall"] * av["w"] / av["h"] / 2:.1f} {-av["tall"]}) scale({k})">{_mascot(seg)}</g>'
    board = ""
    if sign:
        size = 20 if len(sign) <= 2 else (15 if len(sign) <= 4 else 12)
        board = (
            _rect(-27, -31, 54, 27, 7, "#FFFFFF", ' stroke="#D6DAF5" stroke-width="2"')
            + f'<text x="0" y="{-17.5 + size * 0.35:.1f}" text-anchor="middle" class="bd-sign" style="font-size:{size}px">{sign}</text>'
        )
    return (
        f'<g transform="translate({x:.1f} {y:.1f}) scale({scale})">'
        f'<g class="bd" style="animation-delay:{delay:.2f}s">{figure}{board}</g></g>'
    )


def buddy_avatar_svg(seg: str, size: int = 54) -> str:
    """Biểu tượng phân khúc: phần đầu linh vật kèm phụ kiện, trên nền màu của phân khúc."""
    x, y, side = AVATARS[seg]["box"]
    tint = _shade(ALL_SEG_COLORS[seg], 1.55)
    return (
        f'<svg class="bd-avatar" width="{size}" height="{size}" viewBox="0 0 100 100" role="img" '
        f'aria-label="{seg}: {ACCESSORY_NAMES[seg]}" xmlns="http://www.w3.org/2000/svg">{_rect(0, 0, 100, 100, 24, tint)}'
        f'<svg x="4" y="4" width="92" height="92" viewBox="{x} {y} {side} {side}">{_mascot(seg)}</svg></svg>'
    )


def brand_logo_html() -> str:
    """Logo góc trái: dùng file logo.png (hoặc .jpg, .webp) đặt cạnh app nếu có, nếu không thì dùng bánh burger."""
    if LOGO_FILE:
        with open(LOGO_FILE, "rb") as fp:
            data = base64.b64encode(fp.read()).decode("ascii")
        kind = "jpeg" if LOGO_FILE.endswith(("jpg", "jpeg")) else LOGO_FILE.rsplit(".", 1)[-1]
        return f'<img class="brand-logo" src="data:image/{kind};base64,{data}" alt="Logo"/>'
    return f'<img class="brand-logo" src="data:image/webp;base64,{BRAND_LOGO_B64}" alt="Logo"/>'


def buddy_scene_svg(cast: list, width: int = 260, sky: str = "#BFE6FF", names: bool = False) -> str:
    """Khung cảnh nhỏ. cast = [(phân khúc, chữ trên bảng, số gạch dưới chân)]"""
    n, step = len(cast), width / len(cast)
    lift = max(c[2] for c in cast)
    ground = 142 + lift * 15
    height = ground + (44 if names else 24)
    scale = min(1.0, step / 106)
    ground -= int(142 * (1 - scale))
    height -= int(142 * (1 - scale))
    out = f'<rect width="{width}" height="{height}" rx="18" fill="{sky}"/>'
    for cx, cy in ((width * 0.12, 24), (width * 0.86, 34)):
        out += _rect(cx - 17, cy, 34, 10, 5, "#fff", ' opacity=".85"') + _rect(cx - 9, cy - 7, 19, 12, 6, "#fff", ' opacity=".85"')
    out += f'<path d="M0 {ground-4}H{width}V{height-18}A18 18 0 0 1 {width-18} {height}H18A18 18 0 0 1 0 {height-18}Z" fill="#62C965"/>'
    out += "".join(_rect(x, ground - 9, 13, 7, 2.5, "#7FDD7A") for x in range(8, width - 12, 24))
    for i, (seg, sign, bricks) in enumerate(cast):
        cx = step * (i + 0.5)
        for k in range(bricks):
            top = ground - (k + 1) * 15
            out += _rect(cx - 33, top, 66, 14, 3, ALL_SEG_COLORS[seg]) + _rect(cx - 33, top + 10, 66, 4, 2, _shade(ALL_SEG_COLORS[seg], 0.75))
        out += buddy_svg_group(seg, cx, ground - bricks * 15 + 2, scale, sign, delay=i * 0.35)
        if names:
            out += f'<text x="{cx:.0f}" y="{height-12}" text-anchor="middle" class="bd-name">{SEG_BTN_SHORT[seg].split(": ")[-1]}</text>'
    return f'<svg class="buddy-scene" viewBox="0 0 {width} {height}" aria-hidden="true" xmlns="http://www.w3.org/2000/svg">{out}</svg>'


SEG_BUDDIES = {seg: buddy_avatar_svg(seg) for seg in SEG_ORDER + ["Others"]}
BUDDY_ART = {
    "SQUAD_BANNER": buddy_scene_svg([(seg, "", 0) for seg in SEG_ORDER], width=510, names=True),
    "MARKET": buddy_scene_svg([("Loyal Customers", "UK", 0)], width=110),
    "SHOP": buddy_scene_svg([("Potential Loyalists", "£", 0)], width=110, sky="#FFE0EE"),
    "RFM_BASEPLATE": buddy_scene_svg([("Potential Loyalists", "R", 0), ("Champions", "F", 1), ("Loyal Customers", "M", 0)]),
    "VALIDATION": buddy_scene_svg([("Loyal Customers", "Y1", 0), ("Champions", "Y2", 1)], sky="#D9F5DC"),
    "CRM_AGENT": buddy_scene_svg([("At Risk", "SĐT", 0), ("Loyal Customers", "360°", 0)], sky="#E6DDFF"),
    "VIP_PODIUM": buddy_scene_svg([("Loyal Customers", "2", 1), ("Champions", "1", 2), ("Potential Loyalists", "3", 0)], sky="#FFF0BF"),
    "VAULT_KNIGHT": buddy_scene_svg([("Loyal Customers", "CSV", 0), ("Potential Loyalists", "XLSX", 0), ("At Risk", "ZIP", 0)]),
    "PHONE_GUY": buddy_scene_svg([("Potential Loyalists", "SĐT", 0)], width=150, sky="#FFE0EE"),
}


@st.cache_data(show_spinner=False)
def build_block_world_bg() -> str:
    """Hình nền: trời ban ngày, cầu vồng, mặt trời cười, mây gạch, thành phố kẹo và sàn cỏ. Trả về SVG dạng base64."""
    def cloud(cx, cy, w, shape, color="#C9CFF5"):
        cells = sorted(shape, key=lambda c: (c[2], c[0] + c[1]))
        return "".join(
            _iso_block(cx + (a - b) * w, cy + (a + b) * w / 2 - k * w * 0.7, w, w * 0.7, color, 2)
            for a, b, k in cells
        )

    def tree(x, y, s, leaf):
        return (
            _iso_block(x, y - s * 1.1, s * 0.34, s * 1.1, "#8A5A3C", 0)
            + _iso_block(x, y - s * 1.7, s, s * 0.8, leaf, 0)
            + _iso_block(x, y - s * 2.4, s * 0.66, s * 0.7, _shade(leaf, 1.12), 2)
        )

    def island(cx, cy, n, w, grass, extras=""):
        parts = ""
        for depth, size, color in ((2, n - 2, "#6B4A86"), (1, n - 1, "#8A5FA0")):
            if size > 0:
                parts += _iso_block(cx, cy + w * 0.8 * depth, size * w, w * 0.8, color, 0)
        return parts + _iso_block(cx, cy, n * w, w * 0.8, grass, n * 2) + extras

    sky = (
        '<defs><linearGradient id="s" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#58B7FF"/><stop offset=".45" stop-color="#A6DCFF"/>'
        '<stop offset=".78" stop-color="#FFE4F2"/><stop offset="1" stop-color="#FFD0E3"/></linearGradient></defs>'
        '<rect width="1600" height="900" fill="url(#s)"/>'
    )
    # Cầu vồng 6 màu và ông mặt trời vuông biết cười
    rainbow = '<g fill="none" stroke-width="20" opacity=".6">' + "".join(
        f'<circle cx="800" cy="850" r="{330 - k * 20}" stroke="{color}"/>'
        for k, color in enumerate(["#FF8FA3", "#FFB870", "#FFE27A", "#9BE59A", "#8CCBFF", "#C3A8FF"])
    ) + "</g>"
    sun = (
        '<g transform="translate(792 268) rotate(8)"><rect x="-44" y="-44" width="88" height="88" rx="22" fill="#FFB93C"/>'
        '<rect x="-36" y="-36" width="72" height="72" rx="17" fill="#FFDD55"/>'
        '<ellipse cx="-13" cy="-4" rx="4.5" ry="6.5" fill="#5B3A00"/><ellipse cx="13" cy="-4" rx="4.5" ry="6.5" fill="#5B3A00"/>'
        '<path d="M-9 10Q0 20 9 10" stroke="#5B3A00" stroke-width="3.6" fill="none" stroke-linecap="round"/>'
        '<circle cx="-23" cy="9" r="5" fill="#FF9C7A"/><circle cx="23" cy="9" r="5" fill="#FF9C7A"/></g>'
    )
    heights = [70, 120, 90, 160, 110, 60, 140, 180, 100, 80, 150, 120, 60, 100, 170, 130, 70, 110, 150, 90]
    pastel = ["#FFB3CF", "#B9C6FF", "#FFD9A0", "#B4EBCB", "#D3BEFF"]
    skyline = ""
    for i, h in enumerate(heights):
        color = pastel[i % 5]
        skyline += f'<path d="M{i*82} 830V{830-h}h12v-10h20v10h18v-10h20v10h12V830Z" fill="{color}"/>'
        skyline += "".join(
            f'<rect x="{i*82 + wx}" y="{wy}" width="15" height="17" rx="4" fill="#fff" opacity=".75"/>'
            for wx in (16, 49) for wy in range(830 - h + 18, 800, 32)
        )
    c1 = [(0, 0, 0), (1, 0, 0), (2, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 1)]
    clouds = (
        cloud(1520, 236, 26, c1, "#FFFFFF") + cloud(60, 196, 20, c1, "#FFFFFF")
        + cloud(560, 226, 11, c1[:5], "#FFFFFF") + cloud(1240, 226, 12, c1[:5], "#FFFFFF")
    )
    islands = (
        island(70, 760, 4, 30, "#74D86E", tree(30, 752, 26, "#FF9CC2") + tree(112, 770, 22, "#4CC38A"))
        + island(1530, 752, 4, 30, "#74D86E", tree(1566, 752, 26, "#FF9CC2") + _iso_tower(1490, 756, 18, 3, 15, "#FFC93C"))
    )
    floor = "".join(
        f'<rect x="{x}" y="806" width="26" height="12" rx="4" fill="#8BE685"/>' for x in range(12, 1600, 50)
    ) + (
        '<rect y="816" width="1600" height="84" fill="#62C965"/><rect y="816" width="1600" height="9" fill="#8BE685"/>'
        '<path d="M0 858H1600M200 825V858M600 825V858M1000 825V858M1400 825V858M400 858V900M800 858V900M1200 858V900" stroke="#4BB053" stroke-width="4"/>'
    ) + "".join(
        f'<g transform="translate({x} {842 if k % 2 else 880})"><path d="M-7 0H7M0 -7V7" stroke="{pastel[k % 3 * 2]}" stroke-width="8" stroke-linecap="round"/><circle r="3.6" fill="#FFF3B0"/></g>'
        for k, x in enumerate(range(50, 1600, 118))
    )
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMax slice">'
        f'{sky}{rainbow}{sun}{clouds}{skyline}{islands}{floor}</svg>'
    )
    return base64.b64encode(svg.encode("utf-8")).decode("ascii")


# ==============================================================================
# GIAO DIỆN (CSS) — KHỐI GẠCH KẸO NGỌT TRÊN NỀN TRỜI BAN NGÀY
# ==============================================================================
APP_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Baloo+2:wght@500;600;700;800&family=Nunito:wght@400;600;700;800&display=swap');

/* ---------- 1. Màu & chữ ---------- */
:root {
    --font-display: 'Baloo 2', 'Nunito', system-ui, sans-serif;
    --font-body: 'Nunito', system-ui, sans-serif;
    --font-num: 'Baloo 2', 'Nunito', system-ui, sans-serif;
    --panel: #262B70;
    --inset: #1B1F56;
    --line: #5C67DB;
    --edge: #14174A;
    --text: #F5F7FF;
    --muted: #CFD6FF;
    --gold: #FFC93C;
    --gold-edge: #C68A00;
    --ink: #2B1D00;
}
html, body, .stApp { font-family: var(--font-body); font-size: 16px; }
.stApp, .stApp p, .stApp li, .stApp label { color: var(--text); font-family: var(--font-body); }
.stApp {
    background: #7CCBFF url("data:image/svg+xml;base64,__BG__") center bottom / cover no-repeat fixed !important;
}
[data-testid="stAppViewContainer"], [data-testid="stMain"] { background: transparent !important; }
section[data-testid="stSidebar"], #MainMenu, footer, header { display: none !important; }
.block-container { padding: 1.6rem 2rem 1.2rem !important; max-width: 1480px !important; }
[data-testid="stMarkdownContainer"] { margin-bottom: 0 !important; }
[data-testid="stMarkdownContainer"] > *:last-child { margin-bottom: 0 !important; }
[data-testid="stHeaderActionElements"] { display: none !important; }
[data-testid="stCaptionContainer"] { opacity: 1 !important; }
[data-testid="stCaptionContainer"] p { color: var(--muted) !important; font-size: 0.9rem; }
:focus-visible { outline: 3px solid var(--gold) !important; outline-offset: 2px; }

/* Phần tử chỉ dùng làm dấu mốc hoặc rỗng thì không chiếm chỗ */
[data-testid="stElementContainer"]:has(.glass-card-mark),
[data-testid="stElementContainer"]:has(.next-tab-circle-marker),
[data-testid="stElementContainer"]:has(.rf-radio-one-row),
[data-testid="stElementContainer"]:has([data-testid="stMarkdownContainer"]:empty) { display: none !important; }

/* ---------- 2. Khung nội dung: khối đặc, đáy dày như viên gạch ---------- */
div[data-testid="stVerticalBlock"]:has(> div[data-testid="stElementContainer"] .glass-card-mark),
.web-intro-box, .crm-kpi, .group-frame, .persona-card, .crm-topbar, .crm-footer {
    background: var(--panel) !important;
    border: 3px solid var(--line) !important;
    border-radius: 22px !important;
    box-shadow: 0 6px 0 var(--edge) !important;
}
div[data-testid="stVerticalBlock"]:has(> div[data-testid="stElementContainer"] .glass-card-mark) { padding: 20px 22px 22px !important; gap: 12px !important; }

/* ---------- 3. Thanh tên ứng dụng, có hàng núm gạch phía trên ---------- */
.crm-topbar, .crm-footer {
    position: relative; margin-top: 10px; padding: 12px 20px;
    display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px;
}
.crm-topbar::before, .crm-footer::before {
    content: ""; position: absolute; left: 22px; right: 22px; top: -11px; height: 9px;
    background: repeating-linear-gradient(90deg, var(--line) 0 26px, transparent 26px 52px);
}
.crm-brand { display: flex; align-items: center; gap: 14px; }
.crm-brand-title { font-family: var(--font-display); font-size: 1.45rem; font-weight: 700; line-height: 1.2; }
.crm-brand-sub { font-size: 0.92rem; color: var(--muted); }
.crm-badges { display: flex; gap: 18px; align-items: center; flex-wrap: wrap; font-size: 0.92rem; font-weight: 700; }
.crm-pill { color: var(--muted); }
.crm-pill-live { color: #7CE6A0; }
.crm-dot { display: inline-block; width: 10px; height: 10px; border-radius: 3px; background: #4ADE80; margin-right: 8px; }
.footer-parade { max-width: 520px; margin: 18px auto -6px; }
.footer-parade svg { display: block; width: 100%; }
.crm-footer { margin-top: 0; font-size: 0.92rem; color: var(--muted); }
.crm-footer b { color: var(--text); }

/* ---------- 4. Nút bấm: khối nổi, bấm thì lún xuống ---------- */
.stButton button, .stDownloadButton button, .stFormSubmitButton button {
    border-radius: 14px !important; border: 0 !important; min-height: 44px; padding: 0.45rem 0.8rem !important;
    transition: transform 0.08s ease, box-shadow 0.08s ease !important;
}
.stButton button p, .stDownloadButton button p, .stFormSubmitButton button p {
    font-family: var(--font-display) !important; font-size: 1rem !important; font-weight: 600 !important;
    color: inherit !important; white-space: nowrap;
}
.stButton button[kind="secondary"] {
    background: #4653CF !important; color: var(--text) !important; box-shadow: 0 4px 0 var(--edge) !important;
}
.stButton button[kind="secondary"]:hover { background: #5B69EC !important; }
.stButton button[kind="primary"], .stDownloadButton button, .stFormSubmitButton button {
    background: var(--gold) !important; color: var(--ink) !important; box-shadow: 0 4px 0 var(--gold-edge) !important;
}
.stButton button[kind="primary"]:hover, .stDownloadButton button:hover, .stFormSubmitButton button:hover { background: #FFD766 !important; }
.stButton button:active, .stDownloadButton button:active, .stFormSubmitButton button:active {
    transform: translateY(4px); box-shadow: 0 0 0 transparent !important;
}

/* Nút tròn chuyển sang tab tiếp theo */
.st-key-next_tab_top_btn .stButton button[kind], .st-key-next_tab_bottom_btn .stButton button[kind] {
    width: 48px !important; height: 48px !important; min-width: 48px !important; padding: 0 !important; margin: 0 auto;
    border-radius: 50% !important; font-size: 0 !important;
    background: #F8FAFC url("data:image/png;base64,__NEXT__") center / 84% no-repeat !important;
    box-shadow: 0 0 0 3px var(--gold), 0 6px 0 2px var(--gold-edge) !important;
}
.st-key-next_tab_top_btn button p, .st-key-next_tab_bottom_btn button p { display: none; }

/* ---------- 5. Tab phụ (hỗ trợ cả Streamlit cũ và mới) ---------- */
.stTabs [role="tablist"] { gap: 8px; border: 0 !important; background: transparent !important; padding-bottom: 6px; flex-wrap: wrap; }
.stTabs [role="tab"] {
    background: #4653CF !important; border-radius: 14px !important; padding: 7px 16px !important; height: auto !important;
    box-shadow: 0 4px 0 var(--edge);
}
.stTabs [role="tab"] p { font-family: var(--font-display); font-size: 1rem !important; font-weight: 600; color: var(--text) !important; }
.stTabs [role="tab"][aria-selected="true"] { background: var(--gold) !important; box-shadow: 0 4px 0 var(--gold-edge); }
.stTabs [role="tab"][aria-selected="true"] p { color: var(--ink) !important; }
.react-aria-SelectionIndicator, .stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] { display: none !important; }
.stTabs [data-orientation="horizontal"]::after, .stTabs [data-orientation="horizontal"]::before { display: none !important; }

/* ---------- 6. Ô nhập, chọn, tải file, bảng, biểu đồ ---------- */
[data-testid="stTextInputRootElement"], [data-testid="stNumberInputContainer"],
.stSelectbox [role="group"], .stSelectbox [data-baseweb="select"] > div {
    background: var(--inset) !important; border: 2px solid var(--line) !important; border-radius: 14px !important;
}
.stTextInput input, .stNumberInput input, .stSelectbox input { background: transparent !important; color: var(--text) !important; font-family: var(--font-body); }
.stTextInput input::placeholder { color: #93A0D0 !important; opacity: 1; }
[data-testid="stWidgetLabel"] p { font-size: 0.94rem !important; font-weight: 700; }
[data-testid="stFileUploaderDropzone"] { background: var(--inset) !important; border: 2px dashed #7F8BF5 !important; border-radius: 12px !important; }
[data-testid="stExpander"] details { background: var(--inset); border: 2px solid var(--line) !important; border-radius: 12px !important; }
[data-testid="stDataFrame"] { border-radius: 14px; overflow: hidden; }
.stRadio [role="radiogroup"] { gap: 6px 18px; }

/* ---------- 7. Phần mở đầu: chữ và tháp gạch đặt thẳng trên nền trời ---------- */
.world-hero { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1.05fr); gap: 32px; align-items: center; padding: 26px 0 22px; }
.world-hero.is-section { grid-template-columns: minmax(0, 1.25fr) minmax(0, 1fr); gap: 20px; padding: 0 0 12px; }
.stApp h1.hero-h1 { font-family: var(--font-display); font-size: clamp(2.2rem, 4vw, 3.5rem); font-weight: 800; line-height: 1.08; letter-spacing: -0.01em; margin: 0 0 14px; padding: 0; color: #fff; text-wrap: balance; }
.stApp h2.banner-h2, .stApp .banner-h2 { font-family: var(--font-display); font-size: 1.95rem; font-weight: 700; line-height: 1.16; margin: 0 0 10px; padding: 0; color: #fff; text-wrap: balance; }
.stApp .hero-p { font-size: 1.06rem; line-height: 1.6; margin: 0 0 16px; color: #E8ECFF; max-width: 60ch; }
.world-hero > div:first-child {
    background: var(--panel); border: 2px solid var(--line); border-radius: 22px;
    box-shadow: 0 6px 0 var(--edge); padding: 28px 30px;
}
.world-hero.is-section > div:first-child { padding: 20px 22px; }
.stApp .world-hero .hero-p { color: #F5F7FF; }
.hero-tags { display: flex; gap: 6px 20px; flex-wrap: wrap; }
.hero-tag-item { font-weight: 700; font-size: 0.95rem; color: #fff; display: inline-flex; align-items: center; gap: 8px; }
.hero-tag-item::before { content: ""; width: 12px; height: 9px; border-radius: 2px; background: var(--gold); box-shadow: 0 3px 0 var(--gold-edge); }
.hero-art { text-align: center; }
.brick-towers { width: 100%; max-height: 430px; display: block; }
.is-section .brick-towers { max-height: 270px; }
.bt-val, .bt-lbl { fill: #262B70; stroke: #fff; stroke-width: 5px; paint-order: stroke; stroke-linejoin: round; }
.bt-val { font-family: var(--font-num); font-size: 22px; font-weight: 800; }
.bt-lbl { font-family: var(--font-display); font-size: 17px; font-weight: 700; }
.stApp p.art-note { display: inline-block; font-size: 0.92rem; font-weight: 700; color: #262B70; background: #fff; border-radius: 999px; padding: 4px 16px; margin: 6px 0 0; }

/* Bậc thang số đơn -> phân khúc */
.ladder { display: flex; flex-wrap: wrap; gap: 6px 8px; margin-top: 10px; }
.ladder-step { display: inline-flex; align-items: center; gap: 7px; font-size: 0.88rem; color: var(--muted); padding: 2px 10px; border-radius: 9px; border: 2px solid transparent; }
.ladder-step i { width: 12px; height: 10px; border-radius: 3px; }
.ladder-step.is-on { color: var(--text); background: #343B8E; border-color: var(--gold); }

/* Biệt đội 5 phân khúc: nhún nhẹ */
.buddy-legend { display: flex; flex-wrap: wrap; gap: 2px 16px; margin-top: 10px; font-size: 0.9rem; color: var(--muted); }
.brand-logo { width: 62px; height: 62px; object-fit: contain; border-radius: 12px; }
.bd { animation: bd-hop 2.8s ease-in-out infinite; }
@keyframes bd-hop { 0%, 60%, 100% { transform: translateY(0); } 75% { transform: translateY(-7px); } 88% { transform: translateY(1px); } }
.bd-sign { font-family: var(--font-display); font-weight: 800; fill: #262B70; }
.bd-name { font-family: var(--font-display); font-weight: 700; font-size: 15px; fill: #123F1C; }
.bd-avatar { flex-shrink: 0; overflow: visible; }
.buddy-scene { display: block; width: 100%; height: auto; }
.gf-header .buddy-scene { width: 96px; flex-shrink: 0; }
.empty-state-box .buddy-scene { width: 170px; flex-shrink: 0; }

/* ---------- 8. Giới thiệu ---------- */
.web-intro-box { padding: 24px 26px; }
.intro-top-grid { display: grid; grid-template-columns: 1.3fr 1fr; gap: 30px; align-items: center; margin-bottom: 20px; }
.stApp h2.intro-title { font-family: var(--font-display); font-size: 1.6rem; font-weight: 700; line-height: 1.22; margin: 0 0 10px; padding: 0; }
.stApp .intro-text { font-size: 1rem; line-height: 1.65; color: #DCE2FA; margin: 0 0 10px; }
.intro-art-wrap svg { max-width: none !important; }
h2.intro-title { text-wrap: balance; }
.intro-feat-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 24px; padding-top: 18px; border-top: 2px solid var(--line); }
.intro-feat-card { display: flex; gap: 14px; align-items: flex-start; }
.stApp .intro-feat-title { font-family: var(--font-display); font-size: 1.1rem; font-weight: 600; margin: 0 0 2px; }
.stApp .intro-feat-desc { font-size: 0.93rem; line-height: 1.5; color: var(--muted); margin: 0; }

/* ---------- 9. Thẻ chỉ số ---------- */
.kpi-grid-4 { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 14px; margin-bottom: 8px; }
.kpi-grid-3 { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; margin-bottom: 8px; }
.crm-kpi { padding: 16px 18px; }
.kpi-row { display: flex; justify-content: space-between; align-items: flex-start; gap: 8px; }
.kpi-icon-box { width: 40px; height: 40px; border-radius: 9px; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
.kpi-label { font-size: 0.92rem; font-weight: 700; color: var(--muted); }
.kpi-val { font-family: var(--font-num); font-size: clamp(1.45rem, 1.75vw, 1.9rem); font-weight: 700; line-height: 1.25; }
.kpi-meta { font-size: 0.9rem; color: var(--muted); margin-top: 4px; overflow-wrap: anywhere; }
.kpi-meta b { color: var(--text); }

/* ---------- 10. Tiêu đề khung ---------- */
.stApp .card-title, .gf-title, .rail-title { font-family: var(--font-display); font-size: 1.24rem; font-weight: 700; line-height: 1.28; margin: 0 0 2px; color: var(--text); }
.stApp .card-sub, .gf-sub, .rail-sub { font-size: 0.94rem; line-height: 1.5; color: var(--muted); margin: 0 0 8px; }
.card-head-art, .gf-header { display: flex; align-items: center; gap: 14px; margin-bottom: 6px; }
.gf-header { margin-bottom: 16px; }
.rail-title { margin-bottom: 8px; }

/* ---------- 11. Hộp số liệu bên trong khung ---------- */
.gf-stat-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 10px; margin-bottom: 14px; }
.rail-stat-grid, .spot-metrics { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px; margin: 4px 0 8px; }
.seg-mini-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 10px; }
.gf-stat-box, .rail-stat-box, .spot-m, .seg-mini-box, .gf-seg-row, .rail-list-item, .strat-card, .seg-quick-box, .profile-box, .seg-drawer-banner, .empty-state-box {
    background: var(--inset); border-radius: 14px; padding: 11px 13px;
}
.rail-stat-box { padding: 9px 10px; }
.gf-stat-lbl, .rail-stat-lbl, .spot-m-lbl, .seg-mini-lbl { font-size: 0.85rem; font-weight: 700; color: var(--muted); }
.gf-stat-val, .rail-stat-val, .spot-m-val, .seg-mini-val { font-family: var(--font-num); font-size: 1.25rem; font-weight: 700; line-height: 1.3; }
.seg-mini-sub { font-size: 0.84rem; color: var(--muted); }

/* ---------- 12. Dòng xếp hạng & phân khúc ---------- */
.group-frame { padding: 20px 22px; height: 100%; }
.gf-seg-row { margin-bottom: 10px; }
.gf-seg-top { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 6px; }
.gf-seg-left { display: flex; align-items: center; gap: 10px; min-width: 0; flex-wrap: wrap; }
.gf-seg-name { font-family: var(--font-display); font-size: 1.06rem; font-weight: 600; }
.gf-rule-tag { font-size: 0.82rem; font-weight: 700; color: var(--muted); white-space: nowrap; }
.gf-seg-nums { font-family: var(--font-num); font-size: 1rem; font-weight: 600; }
.gf-bar-track, .persona-bar-track { height: 12px; border-radius: 6px; background: #3A4198; overflow: hidden; margin: 7px 0; }
.gf-bar-fill, .persona-bar-fill { height: 100%; border-radius: 6px; }
.gf-seg-meta, .gf-foot-note { display: flex; justify-content: space-between; flex-wrap: wrap; gap: 4px 14px; font-size: 0.88rem; color: var(--muted); }
.gf-seg-meta b, .gf-foot-note b { color: var(--text); }
.gf-foot-note { padding-top: 4px; }
.ov-rank-badge { font-family: var(--font-num); font-weight: 700; width: 30px; height: 30px; border-radius: 7px; display: flex; align-items: center; justify-content: center; }
.seg-click-hint { color: var(--muted); font-size: 0.92rem; margin-top: 12px; }

/* ---------- 13. Thẻ nhân vật phân khúc ---------- */
.persona-card { padding: 13px 14px; }
.persona-top { display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; }
.persona-pct { font-family: var(--font-num); font-size: 0.98rem; font-weight: 700; border-radius: 6px; padding: 1px 8px; }
.persona-name { font-family: var(--font-display); font-size: 1rem; font-weight: 600; line-height: 1.2; min-height: 2.4em; display: flex; align-items: flex-end; }
.persona-count { font-family: var(--font-num); font-size: 1.6rem; font-weight: 700; line-height: 1.25; }
.persona-rf-row { display: flex; justify-content: space-between; flex-wrap: wrap; gap: 0 8px; font-size: 0.84rem; color: var(--muted); }
.persona-rf-row b { color: var(--text); }

/* ---------- 14. Hồ sơ, chiến lược, danh sách ---------- */
.rail-list-item { margin-bottom: 8px; }
.rail-list-top { display: flex; justify-content: space-between; flex-wrap: wrap; gap: 0 8px; }
.rail-list-name { font-family: var(--font-display); font-weight: 600; }
.rail-list-val { font-family: var(--font-num); font-weight: 700; color: var(--gold); }
.rail-list-sub { font-size: 0.86rem; color: var(--muted); line-height: 1.45; }
.strat-card { display: flex; gap: 14px; margin-bottom: 10px; }
.strat-body { flex: 1; }
.strat-head, .profile-top, .spot-head { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 6px 12px; margin-bottom: 6px; }
.strat-name { font-family: var(--font-display); font-size: 1.1rem; font-weight: 600; }
.strat-badge { font-size: 0.88rem; font-weight: 700; color: var(--muted); }
.strat-desc, .spot-action { font-size: 0.95rem; line-height: 1.55; color: #DCE2FA; }
.profile-box { padding: 16px 18px; }
.profile-box.has-mascot { display: flex; align-items: center; gap: 18px; }
.profile-main { flex: 1; min-width: 0; }
.profile-id, .seg-drawer-title { font-family: var(--font-display); font-size: 1.35rem; font-weight: 700; line-height: 1.3; }
.seg-badge { font-weight: 800; font-size: 0.9rem; padding: 3px 11px; border-radius: 7px; color: #0B1028; }
.seg-drawer-left { display: flex; align-items: center; gap: 14px; }
.seg-drawer-sub { font-size: 0.95rem; color: var(--muted); }
.meter-row { display: flex; flex-wrap: wrap; gap: 8px 28px; margin-top: 12px; }
.meter-item { display: flex; align-items: center; gap: 9px; }
.meter-lbl { font-size: 0.9rem; font-weight: 700; }
.meter-dots { display: flex; gap: 4px; }
.m-dot { width: 17px; height: 10px; border-radius: 3px; }
.spot-top-list, .seg-prods { display: flex; flex-wrap: wrap; gap: 4px 14px; margin: 4px 0 10px; }
.spot-cust-pill, .seg-prod-chip { font-size: 0.9rem; font-weight: 600; margin-right: 12px; }
.sample-pill { display: inline-block; font-family: var(--font-num); font-weight: 600; background: #4653CF; border-radius: 7px; padding: 2px 10px; margin: 4px 6px 0 0; }
.export-cta { display: flex; align-items: center; gap: 16px; }
.spot-card { padding-top: 14px; }
.empty-state-box { display: flex; align-items: center; gap: 20px; padding: 18px 20px; }

/* Ma trận quy tắc 5×5 và thanh so sánh Pareto ở cột bên */
.rule-grid { display: grid; grid-template-columns: 16px repeat(5, 1fr); gap: 4px; font-size: 0.8rem; font-weight: 700; color: var(--muted); text-align: center; align-items: center; margin-bottom: 12px; }
.rule-cell { aspect-ratio: 1.25; border-radius: 4px; box-shadow: inset 0 -4px 0 rgba(0, 0, 0, 0.26); }
.legend-row { display: flex; align-items: baseline; gap: 8px; font-size: 0.88rem; font-weight: 700; line-height: 1.75; }
.legend-row i { width: 12px; height: 10px; border-radius: 3px; flex-shrink: 0; }
.legend-row span { margin-left: auto; color: var(--muted); font-weight: 600; white-space: nowrap; }
.stack-lbl { font-size: 0.88rem; font-weight: 700; color: var(--muted); margin: 6px 0 4px; }
.stack-bar { display: flex; gap: 2px; height: 26px; }
.stack-bar i { border-radius: 4px; box-shadow: inset 0 -5px 0 rgba(0, 0, 0, 0.24); min-width: 3px; }

/* ---------- 14b. Hiệu ứng chuyển động mượt (hover, xuất hiện, phản hồi) ---------- */
@keyframes card-rise {
    from { opacity: 0; transform: translateY(10px); }
    to { opacity: 1; transform: translateY(0); }
}
.crm-kpi, .persona-card, .group-frame, .web-intro-box, .strat-card, .rail-list-item, .gf-seg-row, .seg-mini-box {
    transition: transform 0.18s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.18s ease, border-color 0.18s ease !important;
}
.crm-kpi, .persona-card, .group-frame {
    animation: card-rise 0.35s ease both;
}
.crm-kpi:hover, .persona-card:hover, .group-frame:hover {
    transform: translateY(-4px);
    box-shadow: 0 10px 0 var(--edge) !important;
    border-color: var(--gold) !important;
}
.strat-card:hover, .gf-seg-row:hover, .rail-list-item:hover, .seg-mini-box:hover {
    transform: translateY(-2px);
    border-color: rgba(255, 201, 60, 0.65);
}
.persona-card:hover .bd-avatar, .strat-card:hover .bd-avatar, .gf-seg-row:hover .bd-avatar {
    transform: scale(1.08) rotate(-3deg);
    transition: transform 0.18s ease;
}
.bd-avatar { transition: transform 0.18s ease; }

/* ---------- 15. Màn hình nhỏ & người dùng tắt chuyển động ---------- */
@media (max-width: 1100px) {
    .world-hero, .world-hero.is-section, .intro-top-grid, .intro-feat-grid { grid-template-columns: 1fr; }
    .kpi-grid-4, .seg-mini-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
@media (max-width: 640px) {
    .block-container { padding: 1rem 0.8rem !important; }
    .kpi-grid-3, .gf-stat-grid { grid-template-columns: 1fr; }
    .kpi-val { font-size: 1.5rem; }
    .empty-state-box, .export-cta, .profile-box.has-mascot { flex-direction: column; align-items: flex-start; }
}
@media (prefers-reduced-motion: reduce) { * { transition: none !important; animation: none !important; } }
"""
st.markdown(
    "<style>" + APP_CSS.replace("__BG__", build_block_world_bg()).replace("__NEXT__", NEXT_TAB_ICON_B64) + "</style>",
    unsafe_allow_html=True,
)

def _fragment(func):
    """Khung chạy độc lập: chỉ render lại vùng bên trong (tương thích mọi phiên bản Streamlit)."""
    frag = getattr(st, "fragment", None)
    return frag(func) if callable(frag) else func


REQUIRED_BASE_COLS = {"InvoiceNo", "InvoiceDate", "Quantity", "UnitPrice", "CustomerID"}

NAV_ITEMS = [
    ("Tổng quan", ":material/home: Tổng quan"),
    ("Phân khúc RFM", ":material/grid_view: Phân khúc RFM"),
    ("Kiểm chứng & Chiến lược", ":material/target: Kiểm chứng & Chiến lược"),
    ("Tra cứu khách hàng", ":material/person_search: Tra cứu khách hàng"),
    ("Quản lý dữ liệu", ":material/database: Quản lý dữ liệu"),
]

# ==============================================================================
# CÁC HÀM XỬ LÝ DỮ LIỆU AN TOÀN & TÍNH TOÁN RFM
# ==============================================================================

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


def _compute_auc_safe(y_true: pd.Series, y_score: pd.Series) -> float:
    try:
        y = pd.to_numeric(y_true, errors="coerce").fillna(0).astype(int).to_numpy()
        s = pd.to_numeric(y_score, errors="coerce").fillna(0.0).to_numpy()
        pos_mask = y == 1
        n_pos = int(pos_mask.sum())
        n_neg = int(len(y) - n_pos)
        if n_pos == 0 or n_neg == 0:
            return 0.0
        ranks = pd.Series(s).rank(method="average").to_numpy()
        auc = (ranks[pos_mask].sum() - n_pos * (n_pos + 1) / 2.0) / (n_pos * n_neg)
        return float(np.clip(auc, 0.0, 1.0))
    except Exception:
        return 0.0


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

# ==============================================================================
# CÁC COMPONENT GIAO DIỆN CHUYÊN NGHIỆP
# ==============================================================================

def glass_card():
    box = st.container(border=True)
    box.markdown('<div class="glass-card-mark"></div>', unsafe_allow_html=True)
    return box


def style_dark_chart(fig, height=320, show_ygrid=True):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Nunito, sans-serif", color="#FFFFFF", size=13.5),
        height=height,
        margin=dict(l=12, r=22, t=18, b=14),
        xaxis=dict(
            showgrid=False,
            zeroline=False,
            automargin=True,
            linecolor="rgba(148, 163, 184, 0.32)",
            tickfont=dict(color="#FFFFFF", size=12.5, family="Nunito, sans-serif"),
            title_font=dict(color="#F8FAFC", size=13, family="Nunito, sans-serif"),
        ),
        yaxis=dict(
            showgrid=show_ygrid,
            gridcolor="rgba(148, 163, 184, 0.18)",
            griddash="dot",
            zeroline=False,
            automargin=True,
            linecolor="rgba(148, 163, 184, 0.32)",
            tickfont=dict(color="#FFFFFF", size=12.5, family="Nunito, sans-serif"),
            title_font=dict(color="#F8FAFC", size=13, family="Nunito, sans-serif"),
        ),
        hoverlabel=dict(
            bgcolor="#14174A",
            bordercolor="#FFC93C",
            font_color="#FFFFFF",
            font_family="Nunito, sans-serif",
            font_size=13.5,
        ),
    )
    return fig


def kpi_card_html(label, value, meta, icon_key, fg_color, bg_color):
    icon_svg = KPI_ICONS.get(icon_key, KPI_ICONS["data"])
    return (
        f'<div class="crm-kpi">'
        f'<div class="kpi-row">'
        f'<div><div class="kpi-label">{label}</div><div class="kpi-val">{value}</div></div>'
        f'<div class="kpi-icon-box" style="background:{bg_color};color:{fg_color};">{icon_svg}</div>'
        f'</div>'
        f'<div class="kpi-meta">{meta}</div>'
        f'</div>'
    )


def _inject_kpi_countup(seed_key: str = ""):
    """Chạy hiệu ứng đếm số mượt cho các thẻ .kpi-val khi đổi dữ liệu hoặc mở tab."""
    try:
        import streamlit.components.v1 as components
        safe_seed = str(seed_key).replace('"', "").replace("'", "")
        components.html(
            f"""
            <script>
            (function() {{
                const doc = window.parent.document;
                if (!doc) return;
                const seed = "{safe_seed}";
                const els = doc.querySelectorAll('.kpi-val');
                els.forEach((el) => {{
                    if (el.dataset.countedSeed === seed) return;
                    const raw = (el.textContent || '').trim();
                    const m = raw.match(/^([^0-9\-]*)([0-9][0-9,\.]*)(.*)$/);
                    if (!m) {{ el.dataset.countedSeed = seed; return; }}
                    const prefix = m[1] || '';
                    const numStr = m[2];
                    const suffix = m[3] || '';
                    const hasComma = numStr.includes(',');
                    const decPart = numStr.split('.')[1];
                    const decimals = decPart ? decPart.length : 0;
                    const target = parseFloat(numStr.replace(/,/g, ''));
                    if (isNaN(target) || target === 0) {{ el.dataset.countedSeed = seed; return; }}
                    el.dataset.countedSeed = seed;
                    const dur = 680;
                    const start = performance.now();
                    function step(now) {{
                        const p = Math.min((now - start) / dur, 1);
                        const eased = 1 - Math.pow(1 - p, 3);
                        let val = target * eased;
                        let out = decimals > 0 ? val.toFixed(decimals) : Math.round(val).toString();
                        if (hasComma) {{
                            const parts = out.split('.');
                            parts[0] = parts[0].replace(/\B(?=(\d{{3}})+(?!\d))/g, ',');
                            out = parts.join('.');
                        }}
                        el.textContent = prefix + out + suffix;
                        if (p < 1) requestAnimationFrame(step);
                        else el.textContent = raw;
                    }}
                    requestAnimationFrame(step);
                }});
            }})();
            </script>
            """,
            height=0,
        )
    except Exception:
        pass


def render_kpi_grid(cards_html: list, cols: int = 4, animate: bool = True):
    cls = "kpi-grid-3" if cols == 3 else "kpi-grid-4"
    st.markdown(f'<div class="{cls}">{"".join(cards_html)}</div>', unsafe_allow_html=True)
    if animate:
        seed = f"{st.session_state.get('selected_page', '')}|{st.session_state.get('custom_file_name', '')}|{len(cards_html)}|{st.session_state.get('added_tx_memory_only', False)}"
        _inject_kpi_countup(seed)


def card_header(title, subtitle):
    st.markdown(f'<p class="card-title">{title}</p><p class="card-sub">{subtitle}</p>', unsafe_allow_html=True)


def card_header_with_svg(svg_art, title, subtitle):
    st.markdown(
        f'<div class="card-head-art">{svg_art}'
        f'<div><p class="card-title" style="margin-bottom:3px;">{title}</p>'
        f'<p class="card-sub" style="margin:0;">{subtitle}</p>'
        f'</div></div>',
        unsafe_allow_html=True,
    )


def section_banner_html(title, desc, svg_art, tags=None, note=""):
    items = "".join(f'<span class="hero-tag-item">{t}</span>' for t in (tags or []))
    return (
        f'<div class="world-hero is-section">'
        f'<div>'
        f'<h2 class="banner-h2">{title}</h2>'
        f'<p class="hero-p">{desc}</p>'
        f'<div class="hero-tags">{items}</div>'
        f'</div>'
        f'<div class="hero-art">{svg_art}<p class="art-note">{note}</p></div>'
        f'</div>'
    )


def rule_matrix_html():
    """Bảng quy tắc gán nhãn 5×5 (hàng R, cột F) kèm chú giải."""
    cells = "".join(
        f'<span>{r}</span>' + "".join(
            f'<div class="rule-cell" style="background:{ALL_SEG_COLORS[_segment_of_cell(r, f)]};" title="R={r}, F={f}: {_segment_of_cell(r, f)}"></div>'
            for f in range(1, 6)
        )
        for r in range(5, 0, -1)
    )
    axis = "<span></span>" + "".join(f"<span>{f}</span>" for f in range(1, 6))
    legend = "".join(
        f'<div class="legend-row"><i style="background:{ALL_SEG_COLORS[s]};"></i>{s}</div>' for s in SEG_ORDER + ["Others"]
    )
    return f'<div class="rail-sub">Hàng là điểm R, cột là điểm F</div><div class="rule-grid">{cells}{axis}</div>{legend}'


def share_compare_html(rows, label_a, label_b):
    """Hai thanh xếp chồng: tỷ trọng khách hàng so với tỷ trọng doanh thu. rows = [(phân khúc, %a, %b)]"""
    def bar(idx):
        return "".join(
            f'<i style="flex:{max(float(r[idx]), 0.1):.1f};background:{SEG_COLORS[r[0]]};" title="{r[0]}: {r[idx]:.1f}%"></i>' for r in rows
        )
    legend = "".join(
        f'<div class="legend-row"><i style="background:{SEG_COLORS[s]};"></i>{s.split()[0] if s != "At Risk" else s}<span>{a:.0f}% / {b:.0f}%</span></div>'
        for s, a, b in rows
    )
    return (
        f'<div class="stack-lbl">{label_a}</div><div class="stack-bar">{bar(1)}</div>'
        f'<div class="stack-lbl">{label_b}</div><div class="stack-bar" style="margin-bottom:10px;">{bar(2)}</div>{legend}'
    )


def score_dots_html(label, score, color):
    s = max(0, min(5, int(score)))
    dots = "".join(
        f'<span class="m-dot" style="background:{color if i < s else "rgba(51,65,85,0.85)"};"></span>'
        for i in range(5)
    )
    return f'<div class="meter-item"><span class="meter-lbl">{label} {s}/5</span><div class="meter-dots">{dots}</div></div>'


def render_web_intro_section(raw_rows: int, df_clean: pd.DataFrame):
    total_raw = max(int(raw_rows or 0), 1)
    clean_cnt = len(df_clean) if df_clean is not None else 0
    uniq_kh = int(df_clean["CustomerID"].nunique()) if (df_clean is not None and "CustomerID" in df_clean.columns) else 0
    st.markdown(
        f'<div class="web-intro-box">'
        f'<div class="intro-top-grid">'
        f'<div>'
        f'<h2 class="intro-title">Trợ lý phân tích hành vi khách hàng toàn diện cho Thương mại điện tử</h2>'
        f'<p class="intro-text">'
        f'<b>RFM Enterprise CRM</b> là hệ thống ứng dụng web do <b>Nhóm 07 (Khoa Kinh tế – HCM-UTE)</b> xây dựng trên nền tảng Python &amp; Streamlit, '
        f'giúp chuyển hóa dữ liệu hóa đơn thô quy mô lớn (<b>{total_raw:,} dòng giao dịch</b>) thành bức tranh chân dung khách hàng rõ ràng và dễ hành động.'
        f'</p>'
        f'<p class="intro-text" style="margin-bottom:0;">'
        f'Thay vì áp dụng khuyến mãi đại trà gây lãng phí ngân sách cho nhóm VIP hoặc bỏ quên khách sắp rời bỏ, trang web tự động làm sạch còn '
        f'<b>{clean_cnt:,} dòng dữ liệu chuẩn</b> (<b>{uniq_kh:,} khách hàng định danh</b>), phân loại 5 phân khúc mục tiêu theo mô hình <b>Recency – Frequency – Monetary</b>, '
        f'kiểm chứng độ tin cậy sang Năm 2 và hỗ trợ ra quyết định Marketing ngay trên trình duyệt.'
        f'</p>'
        f'</div>'
        f'<div class="intro-art-wrap">'
        f'{BUDDY_ART["SQUAD_BANNER"]}'
        f'<div class="buddy-legend">'
        + "".join(
            f'<span><b style="color:{_shade(ALL_SEG_COLORS[seg], 1.35)};">{SEG_BTN_SHORT[seg].split(": ")[-1]}</b> {ACCESSORY_NAMES[seg]}</span>'
            for seg in SEG_ORDER
        )
        + f'</div>'
        f'</div>'
        f'</div>'
        f'<div class="intro-feat-grid">'
        f'<div class="intro-feat-card">'
        f'{FEAT_CLEAN_SVG}'
        f'<div>'
        f'<p class="intro-feat-title">Làm sạch &amp; Kiểm toán tự động</p>'
        f'<p class="intro-feat-desc">Tự động lọc đơn hủy, dòng trùng lặp và bản ghi thiếu mã khách hàng, kèm nhật ký đối chiếu minh bạch.</p>'
        f'</div>'
        f'</div>'
        f'<div class="intro-feat-card">'
        f'{FEAT_RFM_SVG}'
        f'<div>'
        f'<p class="intro-feat-title">Phân khúc RFM &amp; Kiểm chứng Năm 2</p>'
        f'<p class="intro-feat-desc">Chấm điểm phân vị 1–5 trực quan thành 5 nhóm mục tiêu và kiểm định sức mạnh dự báo thực tế qua chỉ số AUC.</p>'
        f'</div>'
        f'</div>'
        f'<div class="intro-feat-card">'
        f'{FEAT_ACTION_SVG}'
        f'<div>'
        f'<p class="intro-feat-title">Tra cứu 360° &amp; Báo cáo 1 chạm</p>'
        f'<p class="intro-feat-desc">Nhận diện khách qua SĐT, xem hồ sơ Radar R-F-M, mô phỏng ngân sách Marketing và tải ngay báo cáo Excel 4 sheet.</p>'
        f'</div>'
        f'</div>'
        f'</div>'
        f'</div>',
        unsafe_allow_html=True,
    )


@st.cache_data(show_spinner=False)
def _build_customer_meta(df_clean: pd.DataFrame) -> pd.DataFrame:
    cols = ["CustomerID", "QuocGia", "LanMuaCuoi", "TongSL", "SoMatHang"]
    if df_clean is None or df_clean.empty or "CustomerID" not in df_clean.columns:
        return pd.DataFrame(columns=cols)
    df_tmp = df_clean.copy()
    if "Country" not in df_tmp.columns:
        df_tmp["Country"] = "Unknown"
    if "StockCode" not in df_tmp.columns:
        df_tmp["StockCode"] = "UNKNOWN"
    if "Quantity" not in df_tmp.columns:
        df_tmp["Quantity"] = 1

    meta = df_tmp.groupby("CustomerID", as_index=False).agg(
        QuocGia=("Country", "first"),
        LanMuaCuoi=("InvoiceDate", "max"),
        TongSL=("Quantity", "sum"),
        SoMatHang=("StockCode", "nunique"),
    )
    meta["LanMuaCuoi"] = pd.to_datetime(meta["LanMuaCuoi"], errors="coerce").dt.strftime("%Y-%m-%d").fillna("")
    meta["TongSL"] = pd.to_numeric(meta["TongSL"], errors="coerce").fillna(0).astype(int)
    meta["SoMatHang"] = pd.to_numeric(meta["SoMatHang"], errors="coerce").fillna(0).astype(int)
    return meta[cols]


def _toggle_segment_state(state_key: str, seg_name: str):
    if st.session_state.get(state_key) == seg_name:
        st.session_state[state_key] = None
    else:
        st.session_state[state_key] = seg_name


def _top_customers_in_segment(rfm_df: pd.DataFrame, seg_name: str, n: int = 3):
    if rfm_df is None or rfm_df.empty:
        return []
    sub = rfm_df[rfm_df["Segment"] == seg_name].sort_values("Monetary", ascending=False).head(n)
    return [(str(r.CustomerID), float(r.Monetary), int(r.Frequency)) for r in sub.itertuples()]


@_fragment
def _render_segment_filter_table_fragment(seg_df, seg_name, seg_kh, fg, df_clean, key_prefix):
    fc1, fc2, fc3 = st.columns([1.4, 1.1, 1.3])
    with fc1:
        q_txt = st.text_input("Tìm theo Mã KH hoặc Quốc gia:", placeholder="VD: 18102, United Kingdom...", key=f"{key_prefix}_search_{seg_name}")
    with fc2:
        y2_filter = st.selectbox("Trạng thái Năm 2:", ["Tất cả", "Đã quay lại Năm 2", "Chưa quay lại Năm 2"], key=f"{key_prefix}_y2f_{seg_name}")
    with fc3:
        sort_opt = st.selectbox(
            "Sắp xếp theo:",
            ["Chi tiêu Năm 1 (cao → thấp)", "Tần suất mua (cao → thấp)", "Mua gần nhất (R nhỏ → lớn)", "Doanh thu Năm 2 (cao → thấp)"],
            key=f"{key_prefix}_sort_{seg_name}",
        )
    view_df = seg_df.copy()
    if q_txt.strip():
        q_low = q_txt.strip().lower()
        mask_q = (
            view_df["CustomerID"].astype(str).str.lower().str.contains(q_low, na=False)
            | view_df["QuocGia"].astype(str).str.lower().str.contains(q_low, na=False)
        )
        view_df = view_df[mask_q]
    if y2_filter == "Đã quay lại Năm 2":
        view_df = view_df[view_df["Returned_Y2"] == 1]
    elif y2_filter == "Chưa quay lại Năm 2":
        view_df = view_df[view_df["Returned_Y2"] == 0]
    sort_map = {
        "Chi tiêu Năm 1 (cao → thấp)": ("Monetary", False),
        "Tần suất mua (cao → thấp)": ("Frequency", False),
        "Mua gần nhất (R nhỏ → lớn)": ("Recency", True),
        "Doanh thu Năm 2 (cao → thấp)": ("Y2_Monetary", False),
    }
    s_col, s_asc = sort_map[sort_opt]
    view_df = view_df.sort_values(s_col, ascending=s_asc).reset_index(drop=True)
    tb_l, tb_r = st.columns([2.1, 1])
    with tb_l:
        st.caption(f"Đang hiển thị **{len(view_df):,} / {seg_kh:,}** khách hàng thuộc phân khúc **{seg_name}**")
    with tb_r:
        csv_seg = view_df[
            ["CustomerID", "QuocGia", "LanMuaCuoi", "Recency", "Frequency", "Monetary", "RFM_Score", "Returned_Y2", "Y2_Monetary", "SoMatHang"]
        ].to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig")
        st.download_button(
            f"Tải CSV ({len(view_df):,} KH)",
            data=csv_seg,
            file_name=f"khach_hang_{seg_name.lower().replace(' ', '_')}.csv",
            mime="text/csv",
            use_container_width=True,
            key=f"{key_prefix}_dl_{seg_name}",
        )
    if view_df.empty:
        st.warning("Không tìm thấy khách hàng nào khớp với bộ lọc hiện tại.")
        return
    display_tbl = view_df.assign(
        TrangThaiY2=np.where(view_df["Returned_Y2"] == 1, "✅ Quay lại", "⭕ Chưa"),
        DiemRFM=view_df["R_Score"].astype(str) + "-" + view_df["F_Score"].astype(str) + "-" + view_df["M_Score"].astype(str),
    )[
        ["CustomerID", "QuocGia", "LanMuaCuoi", "Recency", "Frequency", "Monetary", "DiemRFM", "TrangThaiY2", "Y2_Monetary", "SoMatHang"]
    ].rename(columns={
        "CustomerID": "Mã KH", "QuocGia": "Quốc gia", "LanMuaCuoi": "Mua cuối",
        "Recency": "Recency (ngày)", "Frequency": "Frequency (đơn)", "Monetary": "Chi tiêu Y1 (£)",
        "DiemRFM": "R-F-M", "TrangThaiY2": "Năm 2", "Y2_Monetary": "DT Y2 (£)", "SoMatHang": "Mã SP",
    })
    st.dataframe(
        display_tbl, use_container_width=True, hide_index=True, height=320,
        column_config={
            "Recency (ngày)": st.column_config.NumberColumn(format="%d"),
            "Frequency (đơn)": st.column_config.NumberColumn(format="%d"),
            "Chi tiêu Y1 (£)": st.column_config.NumberColumn(format="£%,.2f"),
            "DT Y2 (£)": st.column_config.NumberColumn(format="£%,.2f"),
            "Mã SP": st.column_config.NumberColumn(format="%d"),
        },
    )


def render_segment_customer_explorer(
    seg_name: str,
    rfm_df: pd.DataFrame,
    val_df: pd.DataFrame,
    df_clean: pd.DataFrame,
    state_key: str,
    key_prefix: str,
):
    if not seg_name or rfm_df is None or rfm_df.empty:
        return

    src_df = val_df if (val_df is not None and not val_df.empty) else rfm_df
    seg_df = src_df[src_df["Segment"] == seg_name].copy()

    fg = ALL_SEG_COLORS.get(seg_name, "#38BDF8")
    bg = ALL_SEG_BG.get(seg_name, "rgba(56,189,248,0.16)")
    ico = SEG_BUDDIES.get(seg_name, SEG_BUDDIES["Others"])
    rule = ALL_SEG_RULES.get(seg_name, "")
    strat = ALL_SEG_STRATEGIES.get(seg_name, "")

    total_kh_all = max(len(rfm_df), 1)
    total_dt_all = float(pd.to_numeric(rfm_df["Monetary"], errors="coerce").sum())
    seg_kh = len(seg_df)
    seg_kh_pct = seg_kh / total_kh_all * 100
    seg_dt = float(pd.to_numeric(seg_df["Monetary"], errors="coerce").sum()) if seg_kh > 0 else 0.0
    seg_dt_pct = (seg_dt / total_dt_all * 100) if total_dt_all > 0 else 0.0
    avg_r = float(seg_df["Recency"].mean()) if seg_kh > 0 else 0.0
    avg_f = float(seg_df["Frequency"].mean()) if seg_kh > 0 else 0.0
    avg_m = float(seg_df["Monetary"].mean()) if seg_kh > 0 else 0.0
    ret_rate = float(seg_df["Returned_Y2"].mean() * 100) if (seg_kh > 0 and "Returned_Y2" in seg_df.columns) else 0.0
    y2_rev = float(seg_df["Y2_Monetary"].sum()) if (seg_kh > 0 and "Y2_Monetary" in seg_df.columns) else 0.0

    with glass_card():
        h_left, h_right = st.columns([5.8, 1.1])
        with h_left:
            st.markdown(
                f'<div class="seg-drawer-banner">'
                f'<div class="seg-drawer-left">'
                f'{ico}'
                f'<div>'
                f'<div class="seg-drawer-title">Danh sách Khách hàng · {seg_name} '
                f'<span class="gf-rule-tag" style="color:{fg};border-color:{fg}55;">{rule}</span></div>'
                f'<div class="seg-drawer-sub">{strat}</div>'
                f'</div>'
                f'</div>'
                f'</div>',
                unsafe_allow_html=True,
            )
        with h_right:
            st.write("")
            if st.button("✕ Đóng", key=f"{key_prefix}_close_{seg_name}", use_container_width=True, type="secondary"):
                st.session_state[state_key] = None
                st.rerun()

        st.write("")
        st.markdown(
            f'<div class="seg-mini-grid">'
            f'<div class="seg-mini-box"><div class="seg-mini-lbl">Số khách hàng</div><div class="seg-mini-val" style="color:{fg};">{seg_kh:,}</div><div class="seg-mini-sub">Chiếm {seg_kh_pct:.1f}% tập KH Năm 1</div></div>'
            f'<div class="seg-mini-box"><div class="seg-mini-lbl">Tổng doanh thu Năm 1</div><div class="seg-mini-val">£{seg_dt/1e6:,.2f}M</div><div class="seg-mini-sub">Đóng góp {seg_dt_pct:.1f}% tổng DT</div></div>'
            f'<div class="seg-mini-box"><div class="seg-mini-lbl">Hành vi R · F · M TB</div><div class="seg-mini-val" style="font-size:1.02rem;">{avg_r:.0f}d · {avg_f:.1f}đ · £{avg_m:,.0f}</div><div class="seg-mini-sub">Trung bình mỗi khách hàng</div></div>'
            f'<div class="seg-mini-box"><div class="seg-mini-lbl">Quay lại Năm 2</div><div class="seg-mini-val" style="color:#5EEAD4;">{ret_rate:.1f}%</div><div class="seg-mini-sub">Doanh thu Y2: £{y2_rev/1e6:,.2f}M</div></div>'
            f'</div>',
            unsafe_allow_html=True,
        )

        if seg_df.empty:
            st.info(f"Hiện không có khách hàng nào trong phân khúc **{seg_name}**.")
            return

        cust_meta = _build_customer_meta(df_clean)
        if not cust_meta.empty:
            seg_df = seg_df.merge(cust_meta, on="CustomerID", how="left")
        else:
            seg_df["QuocGia"] = "Unknown"
            seg_df["LanMuaCuoi"] = ""
            seg_df["TongSL"] = 0
            seg_df["SoMatHang"] = 0

        seg_df["QuocGia"] = seg_df["QuocGia"].fillna("Unknown")
        seg_df["LanMuaCuoi"] = seg_df["LanMuaCuoi"].fillna("")
        seg_df["SoMatHang"] = pd.to_numeric(seg_df["SoMatHang"], errors="coerce").fillna(0).astype(int)
        if "Returned_Y2" not in seg_df.columns:
            seg_df["Returned_Y2"] = 0
        if "Y2_Monetary" not in seg_df.columns:
            seg_df["Y2_Monetary"] = 0.0

        _render_segment_filter_table_fragment(seg_df, seg_name, seg_kh, fg, df_clean, key_prefix)
        view_df = seg_df.sort_values('Monetary', ascending=False).reset_index(drop=True)

        st.write("")
        cid_choices = view_df["CustomerID"].astype(str).tolist()
        sel_c = st.selectbox(
            f"Xem nhanh hồ sơ & lịch sử mua hàng của 1 khách hàng trong nhóm {seg_name}:",
            cid_choices,
            key=f"{key_prefix}_inspect_{seg_name}",
        )
        crow_match = view_df[view_df["CustomerID"].astype(str) == str(sel_c)]
        if not crow_match.empty:
            cr = crow_match.iloc[0]
            meters_inline = (
                score_dots_html("Recency (R)", cr["R_Score"], "#60A5FA")
                + score_dots_html("Frequency (F)", cr["F_Score"], "#38BDF8")
                + score_dots_html("Monetary (M)", cr["M_Score"], "#34D399")
            )
            cust_tx = df_clean[df_clean["CustomerID"].astype(str) == str(sel_c)].sort_values("InvoiceDate", ascending=False)
            top_prods = []
            if not cust_tx.empty and "Description" in cust_tx.columns:
                tp = (
                    cust_tx[cust_tx["Description"].astype(str).str.strip() != ""]
                    .groupby("Description", as_index=False)["Quantity"]
                    .sum()
                    .sort_values("Quantity", ascending=False)
                    .head(3)
                )
                top_prods = [(str(r.Description)[:36], int(r.Quantity)) for r in tp.itertuples()]
            prod_html = (
                "".join(f'<span class="seg-prod-chip">{name} · <b>{qty:,} cái</b></span>' for name, qty in top_prods)
                if top_prods
                else '<span class="seg-prod-chip">Chưa có mô tả sản phẩm</span>'
            )
            y2_status_txt = f"Đã quay lại (£{cr['Y2_Monetary']:,.0f})" if cr["Returned_Y2"] == 1 else "Chưa quay lại Năm 2"
            st.markdown(
                f'<div class="seg-quick-box">'
                f'<div class="profile-top" style="margin-bottom:6px;">'
                f'<span class="profile-id" style="font-size:1.15rem;">Khách hàng #{sel_c} · {cr["QuocGia"]}</span>'
                f'<span class="seg-badge" style="background:{fg};">{seg_name} · RFM {cr["RFM_Score"]}</span>'
                f'</div>'
                f'<div class="strat-desc">Mua cuối: <b style="color:#F8FAFC;">{cr["LanMuaCuoi"]}</b> ({int(cr["Recency"])} ngày trước) · '
                f'Tổng <b style="color:#F8FAFC;">{int(cr["Frequency"])} đơn</b> · Chi tiêu Y1: <b style="color:#5EEAD4;">£{cr["Monetary"]:,.2f}</b> · '
                f'Năm 2: <b style="color:#BAE6FD;">{y2_status_txt}</b></div>'
                f'<div class="meter-row" style="margin-top:10px;padding-top:10px;">{meters_inline}</div>'
                f'<div style="margin-top:10px;"><span class="gf-stat-lbl">Sản phẩm mua nhiều nhất:</span><br>{prod_html}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

            if not cust_tx.empty:
                with st.expander(f"Xem 10 giao dịch gần nhất của khách hàng #{sel_c}", expanded=False):
                    recent10 = cust_tx[["InvoiceNo", "InvoiceDate", "StockCode", "Description", "Quantity", "UnitPrice", "TotalPrice"]].head(10).rename(columns={
                        "InvoiceNo": "Mã hóa đơn", "InvoiceDate": "Ngày mua", "StockCode": "Mã SP",
                        "Description": "Mô tả sản phẩm", "Quantity": "Số lượng", "UnitPrice": "Đơn giá (£)", "TotalPrice": "Thành tiền (£)",
                    })
                    st.dataframe(
                        recent10, use_container_width=True, hide_index=True,
                        column_config={
                            "Đơn giá (£)": st.column_config.NumberColumn(format="£%.2f"),
                            "Thành tiền (£)": st.column_config.NumberColumn(format="£%,.2f"),
                        },
                    )


@st.cache_data(show_spinner=False)
def _build_overview_market_product(df_clean: pd.DataFrame):
    if df_clean is None or df_clean.empty:
        return {
            "top_countries": pd.DataFrame(),
            "top_products": pd.DataFrame(),
            "weekday_rev": pd.DataFrame(),
            "total_rev": 0.0,
            "total_qty": 0,
            "n_countries": 0,
            "n_products": 0,
            "n_invoices": 0,
            "n_customers": 0,
            "peak_hour": 12,
            "peak_day": "Thứ 5",
        }

    df = df_clean.copy()
    total_rev = float(pd.to_numeric(df["TotalPrice"], errors="coerce").sum())
    total_qty = int(pd.to_numeric(df["Quantity"], errors="coerce").fillna(0).sum())
    n_countries = int(df["Country"].nunique()) if "Country" in df.columns else 0
    n_products = int(df["StockCode"].nunique()) if "StockCode" in df.columns else 0
    n_invoices = int(df["InvoiceNo"].nunique()) if "InvoiceNo" in df.columns else 0
    n_customers = int(df["CustomerID"].nunique()) if "CustomerID" in df.columns else 0

    # Top 4 countries by revenue
    if "Country" in df.columns:
        top_c = (
            df.groupby("Country", as_index=False)
            .agg(
                DoanhThu=("TotalPrice", "sum"),
                SoHD=("InvoiceNo", "nunique"),
                SoKH=("CustomerID", "nunique"),
            )
            .sort_values("DoanhThu", ascending=False)
            .head(4)
            .reset_index(drop=True)
        )
        top_c["PctDT"] = ((top_c["DoanhThu"] / total_rev * 100) if total_rev > 0 else 0.0).round(1)
    else:
        top_c = pd.DataFrame(columns=["Country", "DoanhThu", "SoHD", "SoKH", "PctDT"])

    # Top 4 products by revenue
    if {"StockCode", "Description"}.issubset(df.columns):
        prod_df = df.copy()
        prod_df["DescClean"] = prod_df["Description"].astype(str).str.strip().replace("", "Sản phẩm bán lẻ")
        top_p = (
            prod_df.groupby("StockCode", as_index=False)
            .agg(
                TenSP=("DescClean", "first"),
                DoanhThu=("TotalPrice", "sum"),
                SoLuong=("Quantity", "sum"),
                SoHD=("InvoiceNo", "nunique"),
            )
            .sort_values("DoanhThu", ascending=False)
            .head(4)
            .reset_index(drop=True)
        )
        top_p["PctDT"] = ((top_p["DoanhThu"] / total_rev * 100) if total_rev > 0 else 0.0).round(2)
    else:
        top_p = pd.DataFrame(columns=["StockCode", "TenSP", "DoanhThu", "SoLuong", "SoHD", "PctDT"])

    # Weekday revenue & order tempo
    day_names = {0: "Thứ 2", 1: "Thứ 3", 2: "Thứ 4", 3: "Thứ 5", 4: "Thứ 6", 5: "Thứ 7", 6: "Chủ nhật"}
    dt_col = pd.to_datetime(df["InvoiceDate"], errors="coerce")
    wk = (
        df.assign(DayNum=dt_col.dt.dayofweek)
        .groupby("DayNum", as_index=False)
        .agg(DoanhThu=("TotalPrice", "sum"), SoHD=("InvoiceNo", "nunique"))
        .set_index("DayNum")
        .reindex([0, 1, 2, 3, 4, 5, 6])
        .fillna(0)
        .reset_index()
    )
    wk["Thu"] = wk["DayNum"].map(day_names)
    wk["SoHD"] = wk["SoHD"].astype(int)

    peak_day_idx = int(wk.loc[wk["DoanhThu"].idxmax(), "DayNum"]) if not wk.empty and wk["DoanhThu"].max() > 0 else 3
    peak_day = day_names.get(peak_day_idx, "Thứ 5")

    hr_counts = dt_col.dt.hour.value_counts()
    peak_hour = int(hr_counts.idxmax()) if not hr_counts.empty else 12

    return {
        "top_countries": top_c,
        "top_products": top_p,
        "weekday_rev": wk,
        "total_rev": total_rev,
        "total_qty": total_qty,
        "n_countries": n_countries,
        "n_products": n_products,
        "n_invoices": n_invoices,
        "n_customers": n_customers,
        "peak_hour": peak_hour,
        "peak_day": peak_day,
    }


def render_overview_market_product_frames(df_clean: pd.DataFrame):
    ov = _build_overview_market_product(df_clean)
    top_c = ov["top_countries"]
    top_p = ov["top_products"]

    lead_country = str(top_c.iloc[0]["Country"]) if not top_c.empty else "N/A"
    lead_pct = float(top_c.iloc[0]["PctDT"]) if not top_c.empty else 0.0
    intl_pct = max(0.0, round(100.0 - lead_pct, 1))
    avg_rev_per_kh = ov["total_rev"] / max(ov["n_customers"], 1)
    avg_items_per_inv = ov["total_qty"] / max(ov["n_invoices"], 1)

    c_palette = ["#38BDF8", "#60A5FA", "#818CF8", "#5EEAD4"]
    p_palette = ["#818CF8", "#38BDF8", "#34D399", "#FBBF24"]

    # Build Country Rows
    country_rows = []
    max_c_rev = float(top_c["DoanhThu"].max()) if (not top_c.empty and float(top_c["DoanhThu"].max()) > 0) else 1.0
    for idx, r in enumerate(top_c.itertuples()):
        fg = c_palette[idx % len(c_palette)]
        bar_w = min(100.0, max(6.0, float(r.DoanhThu) / max_c_rev * 100))
        rev_lbl = f"£{r.DoanhThu/1e6:,.2f}M" if r.DoanhThu >= 1e6 else f"£{r.DoanhThu/1e3:,.1f}K"
        country_rows.append(
            f'<div class="gf-seg-row">'
            f'<div class="gf-seg-top">'
            f'<div class="gf-seg-left">'
            f'<div class="ov-rank-badge" style="background:{fg}22;color:{fg};border:1px solid {fg}55;">#{idx+1}</div>'
            f'<span class="gf-seg-name">{r.Country}</span>'
            f'</div>'
            f'<div class="gf-seg-nums">{rev_lbl} · <span style="color:{fg};">{r.PctDT:.1f}% DT</span></div>'
            f'</div>'
            f'<div class="gf-bar-track"><div class="gf-bar-fill" style="width:{bar_w:.1f}%;background:{fg};"></div></div>'
            f'<div class="gf-seg-meta">'
            f'<span>Khách hàng: <b>{int(r.SoKH):,}</b></span>'
            f'<span>Hóa đơn hợp lệ: <b>{int(r.SoHD):,}</b></span>'
            f'</div>'
            f'</div>'
        )
    country_html = "".join(country_rows) if country_rows else '<div class="gf-seg-row">Chưa có dữ liệu quốc gia.</div>'

    # Build Product Rows
    product_rows = []
    max_p_rev = float(top_p["DoanhThu"].max()) if (not top_p.empty and float(top_p["DoanhThu"].max()) > 0) else 1.0
    for idx, r in enumerate(top_p.itertuples()):
        fg = p_palette[idx % len(p_palette)]
        bar_w = min(100.0, max(8.0, float(r.DoanhThu) / max_p_rev * 100))
        short_name = str(r.TenSP)
        if len(short_name) > 34:
            short_name = short_name[:33].rstrip() + "…"
        product_rows.append(
            f'<div class="gf-seg-row">'
            f'<div class="gf-seg-top">'
            f'<div class="gf-seg-left">'
            f'<div class="ov-rank-badge" style="background:{fg}22;color:{fg};border:1px solid {fg}55;">#{idx+1}</div>'
            f'<span class="gf-seg-name">{short_name}</span>'
            f'<span class="gf-rule-tag">{r.StockCode}</span>'
            f'</div>'
            f'<div class="gf-seg-nums" style="color:{fg};">£{r.DoanhThu:,.0f}</div>'
            f'</div>'
            f'<div class="gf-bar-track"><div class="gf-bar-fill" style="width:{bar_w:.1f}%;background:{fg};"></div></div>'
            f'<div class="gf-seg-meta">'
            f'<span>Đã bán: <b>{int(r.SoLuong):,}</b> sản phẩm</span>'
            f'<span>Xuất hiện trên <b>{int(r.SoHD):,}</b> hóa đơn</span>'
            f'</div>'
            f'</div>'
        )
    product_html = "".join(product_rows) if product_rows else '<div class="gf-seg-row">Chưa có dữ liệu sản phẩm.</div>'

    c_l, c_r = st.columns(2)
    with c_l:
        st.markdown(
            f'<div class="group-frame group-frame-growth">'
            f'<div class="gf-header">'
            f'{BUDDY_ART["MARKET"]}'
            f'<div>'
            f'<div class="gf-title">Phân bổ Doanh thu theo Thị trường</div>'
            f'<div class="gf-sub">Quy mô phủ sóng toàn cầu và Top 4 quốc gia đóng góp doanh thu lớn nhất</div>'
            f'</div>'
            f'</div>'
            f'<div class="gf-stat-grid">'
            f'<div class="gf-stat-box"><div class="gf-stat-lbl">Thị trường chính</div><div class="gf-stat-val" style="color:#7DD3FC;font-size:1.05rem;">{lead_country[:14]}</div></div>'
            f'<div class="gf-stat-box"><div class="gf-stat-lbl">Tỷ trọng nội địa</div><div class="gf-stat-val" style="color:#5EEAD4;">{lead_pct:.1f}%</div></div>'
            f'<div class="gf-stat-box"><div class="gf-stat-lbl">Thị trường quốc tế</div><div class="gf-stat-val" style="color:#A5B4FC;">{intl_pct:.1f}%</div></div>'
            f'</div>'
            f'{country_html}'
            f'<div class="gf-foot-note">'
            f'<span>Phủ sóng <b>{ov["n_countries"]} quốc gia</b> · Chi tiêu TB/KH: <b>£{avg_rev_per_kh:,.0f}</b></span>'
            f'<span style="color:#7DD3FC;">Dữ liệu giao dịch thực tế</span>'
            f'</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    with c_r:
        st.markdown(
            f'<div class="group-frame group-frame-product">'
            f'<div class="gf-header">'
            f'{BUDDY_ART["SHOP"]}'
            f'<div>'
            f'<div class="gf-title">Sản phẩm Chủ lực &amp; Sức mua Hệ thống</div>'
            f'<div class="gf-sub">Top 4 mã hàng mang lại doanh thu cao nhất cùng nhịp độ giao dịch cao điểm</div>'
            f'</div>'
            f'</div>'
            f'<div class="gf-stat-grid">'
            f'<div class="gf-stat-box"><div class="gf-stat-lbl">Mã SP hợp lệ</div><div class="gf-stat-val" style="color:#A5B4FC;">{ov["n_products"]:,}</div></div>'
            f'<div class="gf-stat-box"><div class="gf-stat-lbl">Tổng SL bán ra</div><div class="gf-stat-val" style="color:#5EEAD4;">{ov["total_qty"]/1e6:,.2f}M</div></div>'
            f'<div class="gf-stat-box"><div class="gf-stat-lbl">TB món / đơn</div><div class="gf-stat-val" style="color:#FCD34D;">{avg_items_per_inv:,.0f}</div></div>'
            f'</div>'
            f'{product_html}'
            f'<div class="gf-foot-note">'
            f'<span>Ngày cao điểm: <b>{ov["peak_day"]}</b> · Khung giờ vàng: <b>{ov["peak_hour"]:02d}:00</b></span>'
            f'<span style="color:#A7F3D0;">Sức mua sỉ &amp; lẻ ổn định</span>'
            f'</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    return ov


def render_dual_customer_group_frames(rfm_df: pd.DataFrame, val_df: pd.DataFrame, df_clean: pd.DataFrame, state_key: str = "tab2_active_seg", key_prefix: str = "t2_dual", show_inline_explorer: bool = False):
    summary = _safe_summary_5_segments(rfm_df).set_index("Segment")
    val_sum = _safe_validation_5_segments(val_df).set_index("Segment")
    total_kh_all = max(len(rfm_df) if rfm_df is not None else 0, 1)
    total_dt_all = float(pd.to_numeric(rfm_df["Monetary"], errors="coerce").sum()) if (rfm_df is not None and not rfm_df.empty) else 0.0

    growth_segs = ["Champions", "Loyal Customers", "Potential Loyalists"]
    risk_segs = ["At Risk", "Lost Customers"]

    g_kh = int(summary.loc[growth_segs, "So_KH"].sum())
    g_dt = float(summary.loc[growth_segs, "Tong_Doanh_Thu"].sum())
    g_dt_pct = (g_dt / total_dt_all * 100) if total_dt_all > 0 else 0.0
    g_sub_val = val_df[val_df["Segment"].isin(growth_segs)] if (val_df is not None and not val_df.empty) else pd.DataFrame()
    g_ret = float(g_sub_val["Returned_Y2"].mean() * 100) if not g_sub_val.empty else 0.0

    r_kh = int(summary.loc[risk_segs, "So_KH"].sum())
    r_dt = float(summary.loc[risk_segs, "Tong_Doanh_Thu"].sum())
    r_dt_pct = (r_dt / total_dt_all * 100) if total_dt_all > 0 else 0.0
    r_sub_val = val_df[val_df["Segment"].isin(risk_segs)] if (val_df is not None and not val_df.empty) else pd.DataFrame()
    r_ret = float(r_sub_val["Returned_Y2"].mean() * 100) if not r_sub_val.empty else 0.0

    others_df = rfm_df[rfm_df["Segment"] == "Others"] if (rfm_df is not None and not rfm_df.empty) else pd.DataFrame()
    others_kh = len(others_df)
    others_pct = others_kh / total_kh_all * 100

    def _build_seg_rows(seg_list, bar_mode="rev"):
        rows_html = []
        for seg in seg_list:
            srow = summary.loc[seg]
            vrow = val_sum.loc[seg]
            fg = SEG_COLORS.get(seg, "#3B82F6")
            bg = SEG_BG.get(seg, "rgba(59,130,246,0.16)")
            ico = SEG_BUDDIES.get(seg, SEG_BUDDIES["Others"])
            rule = SEG_RULES.get(seg, "")
            top1 = _top_customers_in_segment(rfm_df, seg, n=1)
            top_txt = f"Top KH: <b>#{top1[0][0]}</b> (£{top1[0][1]:,.0f})" if top1 else "Chưa có giao dịch"
            if bar_mode == "rev":
                bar_w = min(100.0, max(4.0, float(srow["Ty_Trong_DT"])))
                right_stat = f"{int(srow['So_KH']):,} KH · <span style='color:{fg};'>{srow['Ty_Trong_DT']:.1f}% DT</span>"
            else:
                bar_w = min(100.0, max(4.0, float(vrow["Ty_Le_Mua_Lai"])))
                right_stat = f"{int(srow['So_KH']):,} KH · <span style='color:{fg};'>Mua lại {vrow['Ty_Le_Mua_Lai']:.1f}%</span>"

            rows_html.append(
                f'<div class="gf-seg-row">'
                f'<div class="gf-seg-top">'
                f'<div class="gf-seg-left">'
                f'{ico}'
                f'<span class="gf-seg-name">{seg}</span>'
                f'<span class="gf-rule-tag">{rule}</span>'
                f'</div>'
                f'<div class="gf-seg-nums">{right_stat}</div>'
                f'</div>'
                f'<div class="gf-bar-track"><div class="gf-bar-fill" style="width:{bar_w}%;background:{fg};"></div></div>'
                f'<div class="gf-seg-meta">'
                f'<span>R: <b>{srow["Recency_TB"]:.0f}d</b> · F: <b>{srow["Frequency_TB"]:.1f} đơn</b> · M: <b>£{srow["Monetary_TB"]:,.0f}</b></span>'
                f'<span>{top_txt}</span>'
                f'</div>'
                f'</div>'
            )
        return "".join(rows_html)

    col_left, col_right = st.columns(2)
    with col_left:
        st.markdown(
            f'<div class="group-frame group-frame-growth">'
            f'<div class="gf-header">'
            f'{GROUP_GROWTH_SVG}'
            f'<div>'
            f'<div class="gf-title">Khách hàng Giá trị cao &amp; Tiềm năng</div>'
            f'<div class="gf-sub">Tập trung Champions, Loyal Customers và Potential Loyalists — động lực doanh thu chính</div>'
            f'</div>'
            f'</div>'
            f'<div class="gf-stat-grid">'
            f'<div class="gf-stat-box"><div class="gf-stat-lbl">Tổng khách hàng</div><div class="gf-stat-val" style="color:#60A5FA;">{g_kh:,}</div></div>'
            f'<div class="gf-stat-box"><div class="gf-stat-lbl">Đóng góp doanh thu</div><div class="gf-stat-val" style="color:#34D399;">{g_dt_pct:.1f}%</div></div>'
            f'<div class="gf-stat-box"><div class="gf-stat-lbl">Mua lại Năm 2</div><div class="gf-stat-val" style="color:#38BDF8;">{g_ret:.1f}%</div></div>'
            f'</div>'
            f'{_build_seg_rows(growth_segs, bar_mode="rev")}'
            f'<div class="gf-foot-note">'
            f'<span>Tổng giá trị đóng góp Năm 1: <b>£{g_dt/1e6:,.2f}M</b></span>'
            f'<span style="color:#6EE7B7;">Ưu tiên giữ chân VIP &amp; nâng hạng</span>'
            f'</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    with col_right:
        st.markdown(
            f'<div class="group-frame group-frame-risk">'
            f'<div class="gf-header">'
            f'{GROUP_RISK_SVG}'
            f'<div>'
            f'<div class="gf-title">Khách hàng Giảm tương tác &amp; Rời bỏ</div>'
            f'<div class="gf-sub">Theo dõi nhóm At Risk (cần cứu sớm) và Lost Customers (tối ưu chi phí tiếp thị)</div>'
            f'</div>'
            f'</div>'
            f'<div class="gf-stat-grid">'
            f'<div class="gf-stat-box"><div class="gf-stat-lbl">KH cần chú ý</div><div class="gf-stat-val" style="color:#FBBF24;">{r_kh:,}</div></div>'
            f'<div class="gf-stat-box"><div class="gf-stat-lbl">Doanh thu cụm Y1</div><div class="gf-stat-val" style="color:#FB7185;">{r_dt_pct:.1f}%</div></div>'
            f'<div class="gf-stat-box"><div class="gf-stat-lbl">Mua lại Năm 2</div><div class="gf-stat-val" style="color:#FDA4AF;">{r_ret:.1f}%</div></div>'
            f'</div>'
            f'{_build_seg_rows(risk_segs, bar_mode="ret")}'
            f'<div class="gf-seg-row">'
            f'<div class="gf-seg-top">'
            f'<div class="gf-seg-left">'
            f'{SEG_BUDDIES["Others"]}'
            f'<span class="gf-seg-name">Nhóm còn lại (Others)</span>'
            f'<span class="gf-rule-tag">Trung tính</span>'
            f'</div>'
            f'<div class="gf-seg-nums">{others_kh:,} KH · <span style="color:#94A3B8;">{others_pct:.1f}% tập KH</span></div>'
            f'</div>'
            f'<div class="gf-seg-meta">'
            f'<span>Khách mới hoặc chưa đạt ngưỡng phân hóa mạnh</span>'
            f'<span>Nuôi dưỡng tự động qua email định kỳ</span>'
            f'</div>'
            f'</div>'
            f'<div class="gf-foot-note">'
            f'<span>Doanh thu cần bảo vệ (At Risk + Lost): <b>£{r_dt/1e6:,.2f}M</b></span>'
            f'<span style="color:#FDE68A;">Cảnh báo sớm theo chu kỳ mua</span>'
            f'</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    if state_key not in st.session_state:
        st.session_state[state_key] = None

    with col_left:
        st.markdown('<div class="seg-click-hint">Bấm vào phân khúc bên dưới để mở danh sách khách hàng:</div>', unsafe_allow_html=True)
        gb1, gb2, gb3 = st.columns(3)
        for btn_col, seg in zip((gb1, gb2, gb3), growth_segs):
            is_act = st.session_state.get(state_key) == seg
            lbl = f"✓ {SEG_BTN_SHORT[seg]}" if is_act else SEG_BTN_SHORT[seg]
            if btn_col.button(lbl, key=f"{key_prefix}_btn_{seg}", use_container_width=True, type="primary" if is_act else "secondary"):
                _toggle_segment_state(state_key, seg)
                st.rerun()

    with col_right:
        st.markdown('<div class="seg-click-hint">Bấm vào phân khúc bên dưới để mở danh sách khách hàng:</div>', unsafe_allow_html=True)
        rb1, rb2, rb3 = st.columns(3)
        for btn_col, seg in zip((rb1, rb2, rb3), ["At Risk", "Lost Customers", "Others"]):
            is_act = st.session_state.get(state_key) == seg
            lbl = f"✓ {SEG_BTN_SHORT[seg]}" if is_act else SEG_BTN_SHORT[seg]
            if btn_col.button(lbl, key=f"{key_prefix}_btn_{seg}", use_container_width=True, type="primary" if is_act else "secondary"):
                _toggle_segment_state(state_key, seg)
                st.rerun()

    if show_inline_explorer and st.session_state.get(state_key):
        st.write("")
        render_segment_customer_explorer(
            st.session_state[state_key],
            rfm_df, val_df, df_clean,
            state_key=state_key,
            key_prefix=f"{key_prefix}_exp",
        )


def render_segment_spotlight_card(seg_name: str, summary_df: pd.DataFrame, val_sum_df: pd.DataFrame, rfm_df: pd.DataFrame):
    srow = summary_df.set_index("Segment").loc[seg_name]
    vrow = val_sum_df.set_index("Segment").loc[seg_name]
    fg = SEG_COLORS.get(seg_name, "#3B82F6")
    bg = SEG_BG.get(seg_name, "rgba(59,130,246,0.16)")
    ico = SEG_BUDDIES.get(seg_name, SEG_BUDDIES["Others"])
    rule = SEG_RULES.get(seg_name, "")
    top3 = _top_customers_in_segment(rfm_df, seg_name, n=3)
    top_pills = (
        "".join(f'<span class="spot-cust-pill">#{cid} · £{mon:,.0f} · {freq} đơn</span>' for cid, mon, freq in top3)
        if top3
        else '<span class="spot-cust-pill">Chưa có dữ liệu khách hàng</span>'
    )
    st.markdown(
        f'<div class="spot-card" style="border-top:3px solid {fg};">'
        f'<div class="spot-head">'
        f'<div class="gf-seg-left">'
        f'{ico}'
        f'<div><div class="gf-title" style="font-size:1.1rem;">{seg_name}</div>'
        f'<div style="font-size:0.84rem;color:#94A3B8;">{SEG_SHORT_ACTION.get(seg_name, "")}</div></div>'
        f'</div>'
        f'<span class="persona-pct" style="background:{bg};color:{fg};border:1px solid {fg}55;">{rule}</span>'
        f'</div>'
        f'<div class="spot-metrics">'
        f'<div class="spot-m"><div class="spot-m-lbl">Số khách hàng</div><div class="spot-m-val">{int(srow["So_KH"]):,} <span style="font-size:0.75rem;color:{fg};">({srow["Ty_Trong_KH"]:.1f}%)</span></div></div>'
        f'<div class="spot-m"><div class="spot-m-lbl">Doanh thu Năm 1</div><div class="spot-m-val">£{srow["Tong_Doanh_Thu"]/1e6:,.2f}M <span style="font-size:0.75rem;color:#34D399;">({srow["Ty_Trong_DT"]:.1f}%)</span></div></div>'
        f'<div class="spot-m"><div class="spot-m-lbl">R · F · M trung bình</div><div class="spot-m-val" style="font-size:0.94rem;">{srow["Recency_TB"]:.0f}d · {srow["Frequency_TB"]:.1f}đ · £{srow["Monetary_TB"]:,.0f}</div></div>'
        f'<div class="spot-m"><div class="spot-m-lbl">Tỷ lệ mua lại Năm 2</div><div class="spot-m-val" style="color:{fg};">{vrow["Ty_Le_Mua_Lai"]:.1f}% <span style="font-size:0.74rem;color:#94A3B8;">({vrow["Pct_DT_Y2"]:.1f}% DT Y2)</span></div></div>'
        f'</div>'
        f'<div class="gf-stat-lbl" style="margin-bottom:2px;">Top 3 khách hàng tiêu biểu trong nhóm:</div>'
        f'<div class="spot-top-list">{top_pills}</div>'
        f'<div class="spot-action"><b style="color:#F8FAFC;">Hành động khuyến nghị:</b> {STRATEGIES.get(seg_name, "")}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

# ==============================================================================
# DANH BẠ SỐ ĐIỆN THOẠI KHÁCH HÀNG
# ==============================================================================

PHONE_DB_FILE = "customers_phone.csv"
PHONE_COLS = ["SDT", "HoTen", "Email", "CustomerID", "PhanKhuc", "GhiChu", "NgayTao"]


def _normalize_phone(raw_phone: str) -> str:
    if raw_phone is None:
        return ""
    return "".join(ch for ch in str(raw_phone).strip() if ch.isdigit())


def _init_phone_directory(rfm_df: pd.DataFrame):
    # Luôn đọc bản mới nhất từ file, để người này lưu không ghi đè mất thay đổi của người khác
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
    if isinstance(st.session_state.get("phone_directory"), pd.DataFrame):
        return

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
                "NgayTao": pd.Timestamp.now(tz="Asia/Ho_Chi_Minh").strftime("%Y-%m-%d %H:%M"),
            })
    st.session_state["phone_directory"] = pd.DataFrame(sample_rows, columns=PHONE_COLS)


def _save_phone_directory(df_p: pd.DataFrame):
    st.session_state["phone_directory"] = df_p[PHONE_COLS].copy()
    try:
        df_p[PHONE_COLS].to_csv(PHONE_DB_FILE, index=False, encoding="utf-8-sig")
    except Exception:
        pass


# ==============================================================================
# GHI TRỰC TIẾP KHÁCH HÀNG & GIAO DỊCH MỚI VÀO DỮ LIỆU GỐC (CẬP NHẬT RFM TỨC THÌ)
# ==============================================================================

ADDED_TX_FILE = "added_transactions.csv"
ADDED_TX_COLS = ["InvoiceNo", "StockCode", "Description", "Quantity", "InvoiceDate", "UnitPrice", "CustomerID", "Country", "TotalPrice"]


def _load_added_transactions() -> pd.DataFrame:
    # Ưu tiên đọc file, để người này lưu không ghi đè mất đơn hàng người khác vừa thêm
    if os.path.exists(ADDED_TX_FILE):
        try:
            df_t = pd.read_csv(ADDED_TX_FILE, encoding="utf-8-sig", dtype={"CustomerID": str, "InvoiceNo": str, "StockCode": str})
        except Exception:
            df_t = pd.DataFrame(columns=ADDED_TX_COLS)
    elif st.session_state.get("added_tx_memory_only") and isinstance(st.session_state.get("added_transactions"), pd.DataFrame):
        df_t = st.session_state["added_transactions"].copy()
    else:
        df_t = pd.DataFrame(columns=ADDED_TX_COLS)

    for c in ADDED_TX_COLS:
        if c not in df_t.columns:
            df_t[c] = "" if c in ("InvoiceNo", "StockCode", "Description", "CustomerID", "Country") else 0
    if not df_t.empty:
        df_t["InvoiceDate"] = pd.to_datetime(df_t["InvoiceDate"], errors="coerce")
        df_t["Quantity"] = pd.to_numeric(df_t["Quantity"], errors="coerce").fillna(1).astype(int)
        df_t["UnitPrice"] = pd.to_numeric(df_t["UnitPrice"], errors="coerce").fillna(0.0)
        df_t["TotalPrice"] = pd.to_numeric(df_t["TotalPrice"], errors="coerce").fillna(df_t["Quantity"] * df_t["UnitPrice"])
        df_t["InvoiceNo"] = df_t["InvoiceNo"].astype(str).str.strip()
        df_t["StockCode"] = df_t["StockCode"].astype(str).str.strip()
        df_t["Description"] = df_t["Description"].astype(str).str.strip()
        df_t["Country"] = df_t["Country"].astype(str).str.strip()
        df_t["CustomerID"] = df_t["CustomerID"].astype(str).str.strip()
        df_t = df_t[df_t["InvoiceDate"].notna()].copy()
    st.session_state["added_transactions"] = df_t[ADDED_TX_COLS].copy()
    return st.session_state["added_transactions"]


def _save_added_transactions(df_tx: pd.DataFrame):
    out = df_tx[ADDED_TX_COLS].copy()
    st.session_state["added_transactions"] = out
    try:
        out.to_csv(ADDED_TX_FILE, index=False, encoding="utf-8-sig")
        st.session_state["added_tx_memory_only"] = False
    except Exception:
        st.session_state["added_tx_memory_only"] = True  # máy chủ không cho ghi file: giữ tạm trong phiên


def _clear_added_transactions():
    empty = pd.DataFrame(columns=ADDED_TX_COLS)
    st.session_state["added_transactions"] = empty
    st.session_state["added_tx_memory_only"] = False
    try:
        if os.path.exists(ADDED_TX_FILE):
            os.remove(ADDED_TX_FILE)
    except Exception:
        pass


def _next_customer_id(df_clean: pd.DataFrame, phone_df: pd.DataFrame) -> str:
    nums = []
    if df_clean is not None and not df_clean.empty and "CustomerID" in df_clean.columns:
        s = pd.to_numeric(df_clean["CustomerID"], errors="coerce").dropna()
        if not s.empty:
            nums.append(int(s.max()))
    if phone_df is not None and not phone_df.empty and "CustomerID" in phone_df.columns:
        s2 = pd.to_numeric(phone_df["CustomerID"], errors="coerce").dropna()
        if not s2.empty:
            nums.append(int(s2.max()))
    return str(max(nums) + 1) if nums else "20001"


def _next_invoice_no(df_clean: pd.DataFrame) -> int:
    if df_clean is not None and not df_clean.empty and "InvoiceNo" in df_clean.columns:
        s = pd.to_numeric(df_clean["InvoiceNo"].astype(str).str.extract(r"(\d+)", expand=False), errors="coerce").dropna()
        if not s.empty:
            return int(s.max()) + 1
    return 900001


def _pick_y1_anchor_date(df_clean: pd.DataFrame) -> pd.Timestamp:
    """Chọn mốc ngày cuối giai đoạn Năm 1 để khách hàng mới vào thẳng bảng phân khúc RFM ngay lập tức."""
    if df_clean is None or df_clean.empty or "InvoiceDate" not in df_clean.columns:
        return pd.Timestamp.now().normalize()
    y1 = df_clean[(df_clean["InvoiceDate"] >= "2009-12-01") & (df_clean["InvoiceDate"] <= "2010-11-30")]
    if not y1.empty:
        return pd.Timestamp(y1["InvoiceDate"].max())
    sorted_dates = df_clean["InvoiceDate"].dropna().sort_values()
    if sorted_dates.empty:
        return pd.Timestamp.now().normalize()
    cut_idx = max(0, int(len(sorted_dates) * 0.68))
    return pd.Timestamp(sorted_dates.iloc[min(cut_idx, len(sorted_dates) - 1)])


def _order_window(df_clean: pd.DataFrame):
    """Khoảng ngày (đầu, cuối) của giai đoạn tính RFM (Năm 1)."""
    end = _pick_y1_anchor_date(df_clean)
    dates = df_clean["InvoiceDate"]
    y1 = dates[(dates >= "2009-12-01") & (dates <= end)]
    return pd.Timestamp(y1.min() if not y1.empty else dates.min()), end


def _order_dates(df_clean: pd.DataFrame, n_orders: int, days_ago: int = 0) -> list:
    """Rải n đơn hàng lùi dần từ lần mua cuối, luôn nằm trong giai đoạn tính RFM."""
    start, end = _order_window(df_clean)
    last = max(start, end - pd.Timedelta(days=int(days_ago)))
    gap = min(pd.Timedelta(days=5), (last - start) / max(n_orders - 1, 1))
    return [last - gap * i for i in range(n_orders)]


def _build_new_tx_rows(
    df_clean: pd.DataFrame,
    customer_id: str,
    country: str,
    description: str,
    n_orders: int,
    qty_per_order: int,
    unit_price: float,
    days_ago: int = 0,
) -> pd.DataFrame:
    inv_start = _next_invoice_no(df_clean)
    desc_clean = (description or "Đơn hàng khách hàng mới").strip()
    ctry_clean = (country or "Vietnam").strip()
    n_ord = max(1, int(n_orders))
    qty = max(1, int(qty_per_order))
    price = max(0.01, float(unit_price))
    rows = []
    for i, dt in enumerate(_order_dates(df_clean, n_ord, days_ago)):
        rows.append({
            "InvoiceNo": str(inv_start + i),
            "StockCode": "99001",
            "Description": desc_clean,
            "Quantity": qty,
            "InvoiceDate": dt,
            "UnitPrice": round(price, 2),
            "CustomerID": str(customer_id).strip(),
            "Country": ctry_clean,
            "TotalPrice": round(qty * price, 2),
        })
    return pd.DataFrame(rows, columns=ADDED_TX_COLS)


def _merge_added_transactions(df_clean: pd.DataFrame, raw_rows: int, log_df: pd.DataFrame, added_tx: pd.DataFrame):
    if df_clean is None or df_clean.empty or added_tx is None or added_tx.empty:
        return df_clean, raw_rows, log_df, 0

    base = df_clean.copy()
    extra = added_tx.copy()

    # Đồng bộ kiểu dữ liệu CustomerID giữa bảng gốc và giao dịch thêm mới
    cid_dtype = base["CustomerID"].dtype
    if pd.api.types.is_integer_dtype(cid_dtype):
        conv = pd.to_numeric(extra["CustomerID"], errors="coerce")
        if conv.notna().all():
            extra["CustomerID"] = conv.astype(cid_dtype)
        else:
            base["CustomerID"] = base["CustomerID"].astype(str)
            extra["CustomerID"] = extra["CustomerID"].astype(str)
    elif pd.api.types.is_float_dtype(cid_dtype):
        conv = pd.to_numeric(extra["CustomerID"], errors="coerce")
        if conv.notna().all():
            extra["CustomerID"] = conv.astype(cid_dtype)
        else:
            base["CustomerID"] = base["CustomerID"].astype(str)
            extra["CustomerID"] = extra["CustomerID"].astype(str)
    else:
        base["CustomerID"] = base["CustomerID"].astype(str)
        extra["CustomerID"] = extra["CustomerID"].astype(str)

    # Giữ đúng cấu trúc cột của df_clean
    for col in base.columns:
        if col not in extra.columns:
            extra[col] = np.nan
    extra = extra[base.columns]

    merged = pd.concat([base, extra], ignore_index=True)
    new_raw = int(raw_rows or 0) + len(extra)

    new_log = log_df.copy() if isinstance(log_df, pd.DataFrame) else pd.DataFrame(columns=["Bước", "Số dòng còn lại", "% còn lại"])
    add_log_row = pd.DataFrame([{
        "Bước": f"Bổ sung giao dịch mới (+{len(extra):,} dòng)",
        "Số dòng còn lại": len(merged),
        "% còn lại": round(len(merged) / max(new_raw, 1) * 100, 2),
    }])
    new_log = pd.concat([new_log, add_log_row], ignore_index=True)
    return merged, new_raw, new_log, len(extra)


def _check_customer_input(phone: str, name: str, email: str, phone_df: pd.DataFrame, skip_idx=None) -> list:
    """Kiểm tra thông tin nhập tay, trả về danh sách lỗi (rỗng nếu hợp lệ). skip_idx là dòng đang sửa."""
    errors = []
    if not name.strip():
        errors.append("Vui lòng nhập họ và tên khách hàng.")
    if not 9 <= len(phone) <= 11:
        errors.append("Số điện thoại cần có từ 9 đến 11 chữ số.")
    else:
        others = phone_df if skip_idx is None else phone_df.drop(index=skip_idx)
        same = others[others["SDT"].astype(str) == phone]
        if not same.empty:
            errors.append(f"Số {phone} đang thuộc về khách hàng khác: {same.iloc[0]['HoTen']}.")
    mail = email.strip()
    if mail and ("@" not in mail or "." not in mail.split("@")[-1] or " " in mail):
        errors.append("Email chưa đúng dạng, ví dụ: ten@gmail.com.")
    return errors


# ==============================================================================
# TỰ XẾP NHÓM KHÁCH HÀNG THEO SỐ ĐƠN MUA
#   F = thứ hạng của số đơn so với toàn bộ khách Năm 1 (chia 5 bậc như bảng RFM)
#   R = thứ hạng của lần mua gần nhất. Nhóm suy ra từ cặp (R, F) theo ma trận 5×5
# ==============================================================================

MAX_ORDERS_INPUT = 200
# Khung chạy độc lập: gõ số đơn chỉ tính lại khung này, không tải lại cả trang (Streamlit từ 1.37)
# (_fragment đã được định nghĩa sớm ở đầu file)


def _cid_key(value) -> str:
    text = "" if value is None else str(value).strip()
    return "" if text.lower() == "nan" else text.removesuffix(".0")


def _rfm_row(rfm_df: pd.DataFrame, cid: str):
    """Dòng RFM hiện tại của khách, hoặc None nếu khách chưa có đơn nào trong Năm 1."""
    key = _cid_key(cid)
    if not key or rfm_df is None or rfm_df.empty:
        return None
    hit = rfm_df[rfm_df["CustomerID"].map(_cid_key) == key]
    return None if hit.empty else hit.iloc[0]


def _frame_with_customer(rfm_df: pd.DataFrame, cid: str) -> pd.DataFrame:
    """Bảng R/F/M có sẵn một dòng cho khách `cid`, xếp theo mã khách như compute_rfm_and_validation."""
    key = _cid_key(cid) or "0"
    frame = rfm_df[["CustomerID", "Recency", "Frequency", "Monetary"]].copy()
    frame["_me"] = frame["CustomerID"].map(_cid_key) == key
    if not frame["_me"].any():
        number = pd.to_numeric(key, errors="coerce")
        if pd.api.types.is_numeric_dtype(frame["CustomerID"]) and pd.notna(number):
            new_id = number
        else:
            frame["CustomerID"] = frame["CustomerID"].map(_cid_key)
            new_id = key
        row = pd.DataFrame([{"CustomerID": new_id, "Recency": 1, "Frequency": 1, "Monetary": 0.0, "_me": True}])
        frame = pd.concat([frame, row], ignore_index=True)
    return frame.sort_values("CustomerID", kind="stable").reset_index(drop=True)


def classify_by_orders(rfm_df: pd.DataFrame, cid: str, orders: int, days_ago: int, money: float) -> dict:
    """Xếp nhóm một khách theo số đơn, dùng đúng cách chấm điểm của bảng RFM."""
    frame = _frame_with_customer(rfm_df, cid)
    me = frame["_me"]
    frame["Recency"] = frame["Recency"].astype(float).mask(me, float(days_ago) + 1)
    frame["Frequency"] = frame["Frequency"].astype(float).mask(me, float(orders))
    frame["Monetary"] = frame["Monetary"].astype(float).mask(me, float(money))
    r = int(_score_quintile(frame["Recency"], ascending=False)[me].iloc[0])
    f = int(_score_quintile(frame["Frequency"], ascending=True)[me].iloc[0])
    m = int(_score_quintile(frame["Monetary"], ascending=True)[me].iloc[0])
    return {"segment": _segment_of_cell(r, f), "R": r, "F": f, "M": m}


def order_ladder(rfm_df: pd.DataFrame, cid: str, r_score: int) -> list:
    """Bậc thang số đơn -> nhóm khi giữ nguyên điểm R. Trả về [(từ, đến hoặc None, nhóm)]."""
    frame = _frame_with_customer(rfm_df, cid)
    me = frame["_me"]
    steps = []
    for n in range(1, MAX_ORDERS_INPUT + 1):
        f = int(_score_quintile(frame["Frequency"].astype(float).mask(me, float(n)), ascending=True)[me].iloc[0])
        seg = _segment_of_cell(r_score, f)
        if not steps or steps[-1][2] != seg:
            steps.append([n, n, seg])
        steps[-1][1] = n
        if f == 5:
            break
    steps[-1][1] = None
    return [tuple(x) for x in steps]


def render_segment_preview(rfm_df: pd.DataFrame, cid: str, orders: int, days_ago: int, money: float) -> str:
    """Thẻ xem trước: linh vật, tên nhóm, điểm và bậc thang số đơn. Trả về tên nhóm."""
    res = classify_by_orders(rfm_df, cid, orders, days_ago, money)
    seg = res["segment"]
    steps = []
    for lo, hi, name in order_ladder(rfm_df, cid, res["R"]):
        label = f"từ {lo} đơn" if hi is None else (f"{lo} đơn" if lo == hi else f"{lo}–{hi} đơn")
        on = " is-on" if orders >= lo and (hi is None or orders <= hi) else ""
        steps.append(f'<span class="ladder-step{on}"><i style="background:{ALL_SEG_COLORS[name]};"></i>{label}: <b>{name}</b></span>')
    when = "vừa mua gần đây" if days_ago == 0 else f"mua lần cuối {days_ago} ngày trước"
    st.markdown(
        f'<div class="profile-box has-mascot">{buddy_avatar_svg(seg, 84)}<div class="profile-main">'
        f'<div class="profile-top"><span class="profile-id">Tự xếp nhóm: {seg}</span>'
        f'<span class="seg-badge" style="background:{ALL_SEG_COLORS[seg]};">R{res["R"]} F{res["F"]} M{res["M"]}</span></div>'
        f'<div class="strat-desc"><b>{orders} đơn</b>, {when}. {ALL_SEG_STRATEGIES.get(seg, "")}</div>'
        f'<div class="ladder">{"".join(steps)}</div>'
        f'</div></div>',
        unsafe_allow_html=True,
    )
    return seg


def _with_live_segment(phone_df: pd.DataFrame, rfm_df: pd.DataFrame) -> pd.DataFrame:
    """Danh bạ kèm số đơn và phân khúc đang có trong bảng RFM (điểm là xếp hạng nên có thể dịch chuyển)."""
    out = phone_df.copy()
    live = rfm_df.assign(_k=rfm_df["CustomerID"].map(_cid_key)).drop_duplicates("_k").set_index("_k")
    keys = out["CustomerID"].map(_cid_key)
    out["PhanKhuc"] = keys.map(live["Segment"]).fillna(out["PhanKhuc"])
    out.insert(out.columns.get_loc("PhanKhuc"), "SoDon", keys.map(live["Frequency"]).fillna(0).astype(int))
    return out


def _check_customer_id(cid: str, phone_df: pd.DataFrame, skip_idx=None) -> list:
    key = _cid_key(cid)
    others = phone_df if skip_idx is None else phone_df.drop(index=skip_idx)
    same = others[others["CustomerID"].map(_cid_key) == key] if key else others.iloc[0:0]
    return [f"Mã CustomerID {key} đang thuộc về khách hàng khác: {same.iloc[0]['HoTen']}."] if not same.empty else []


@_fragment
def render_new_customer_form(norm_phone: str, df_clean: pd.DataFrame, rfm_df: pd.DataFrame):
    """Form thêm khách mới; phân khúc tự tính theo số đơn đã mua."""
    phone_df = st.session_state["phone_directory"]
    auto_cid = _next_customer_id(df_clean, phone_df)
    country_opts = df_clean["Country"].value_counts().head(12).index.astype(str).tolist() if "Country" in df_clean.columns else []
    country_opts += [c for c in ("Vietnam", "United Kingdom", "Singapore") if c not in country_opts]
    start, end = _order_window(df_clean)
    k = f"new_{norm_phone}"

    f1, f2 = st.columns(2)
    with f1:
        name = st.text_input("Họ và tên khách hàng *:", placeholder="Nguyễn Văn A", key=f"{k}_name")
        email = st.text_input("Email:", placeholder="nguyenvana@gmail.com", key=f"{k}_email")
        country = st.selectbox("Quốc gia:", country_opts, key=f"{k}_country")
    with f2:
        cid_in = st.text_input("Mã CustomerID (tự sinh, có thể sửa):", value=auto_cid, key=f"{k}_cid")
        desc = st.text_input("Sản phẩm đơn đầu tiên:", value="Đơn hàng khách hàng mới", key=f"{k}_desc")
        note = st.text_input("Ghi chú:", placeholder="Nguồn khách / Nhu cầu quan tâm...", key=f"{k}_note")

    o1, o2 = st.columns(2)
    with o1:
        orders = int(st.number_input("Số đơn đã mua:", min_value=1, max_value=MAX_ORDERS_INPUT, value=1, step=1, key=f"{k}_orders"))
        qty = int(st.number_input("Số lượng / đơn:", min_value=1, max_value=500, value=2, step=1, key=f"{k}_qty"))
    with o2:
        days = int(st.number_input(
            "Lần mua gần nhất cách đây (ngày):", min_value=0, max_value=max((end - start).days, 1), value=0, step=10, key=f"{k}_days",
            help=f"Đếm lùi từ ngày cuối của kỳ phân tích ({end:%d/%m/%Y}). Khách vừa mua thì để 0.",
        ))
        price = float(st.number_input("Đơn giá (£):", min_value=0.5, max_value=100000.0, value=25.0, step=5.0, key=f"{k}_price"))

    cid = _cid_key(cid_in) or auto_cid
    known = _rfm_row(rfm_df, cid)  # mã đã có sẵn trong dữ liệu gốc thì cộng dồn đơn
    total_orders = orders + (int(known["Frequency"]) if known is not None else 0)
    total_money = orders * qty * price + (float(known["Monetary"]) if known is not None else 0.0)
    total_days = min(days, int(known["Recency"]) - 1) if known is not None else days
    if known is not None:
        st.info(f"Mã {cid} đã có {int(known['Frequency'])} đơn trong dữ liệu, số đơn mới sẽ được cộng thêm.")
    seg = render_segment_preview(rfm_df, cid, total_orders, total_days, total_money)
    sync = st.checkbox("Ghi đơn hàng vào dữ liệu RFM (cập nhật luôn KPI, biểu đồ và phân khúc)", value=True, key=f"{k}_sync")

    if st.button("Lưu khách hàng mới", key=f"{k}_save", type="primary", use_container_width=True):
        _init_phone_directory(rfm_df)
        phone_df = st.session_state["phone_directory"]
        errors = _check_customer_input(norm_phone, name, email, phone_df) + _check_customer_id(cid, phone_df)
        if errors:
            for msg in errors:
                st.error(msg)
            return
        if sync:
            new_tx = _build_new_tx_rows(df_clean, cid, country, desc, orders, qty, price, days)
            _save_added_transactions(pd.concat([_load_added_transactions(), new_tx], ignore_index=True))
        new_row = pd.DataFrame([{
            "SDT": norm_phone, "HoTen": name.strip(), "Email": email.strip(),
            "CustomerID": cid, "PhanKhuc": seg, "GhiChu": note.strip(),
            "NgayTao": pd.Timestamp.now(tz="Asia/Ho_Chi_Minh").strftime("%Y-%m-%d %H:%M"),
        }])
        _save_phone_directory(pd.concat([phone_df, new_row], ignore_index=True))
        st.session_state["phone_flash"] = f"Đã thêm **{name.strip()}** (mã `{cid}`) với **{total_orders} đơn**, xếp nhóm **{seg}**."
        st.rerun()


def _apply_order_edit(df_clean: pd.DataFrame, old_cid: str, new_cid: str, n_added: int, days: int, value: float, redate: bool, revalue: bool):
    """Cập nhật các đơn thêm tay của một khách: đổi mã, thêm/bớt số đơn, ngày mua và giá trị đơn."""
    tx = _load_added_transactions()
    mine = tx["CustomerID"].map(_cid_key) == _cid_key(old_cid) if _cid_key(old_cid) else pd.Series(False, index=tx.index)
    rows = tx[mine].sort_values("InvoiceDate", ascending=False)
    rest = tx[~mine]
    changed_count = n_added != len(rows)
    if n_added < len(rows):
        rows = rows.head(n_added)
    elif n_added > len(rows):
        same = df_clean[df_clean["CustomerID"].map(_cid_key).isin({_cid_key(old_cid), _cid_key(new_cid)} - {""})]
        country = str(same.iloc[0]["Country"]) if not same.empty else "Vietnam"
        extra = _build_new_tx_rows(df_clean, new_cid, country, "Đơn hàng bổ sung", n_added - len(rows), 1, value)
        rows = pd.concat([rows, extra], ignore_index=True) if len(rows) else extra
    rows = rows.copy()
    if len(rows):
        rows["CustomerID"] = _cid_key(new_cid)
        if redate or changed_count:
            rows["InvoiceDate"] = _order_dates(df_clean, len(rows), days)
        if revalue:
            rows["UnitPrice"] = (value / rows["Quantity"]).round(4)
            rows["TotalPrice"] = round(value, 2)
    _save_added_transactions(pd.concat([rest, rows], ignore_index=True) if len(rows) else rest)


@_fragment
def render_customer_edit_card(searched_phone: str, df_clean: pd.DataFrame, rfm_df: pd.DataFrame):
    """Khung sửa thông tin khách hàng đã lưu; phân khúc tự tính lại theo số đơn."""
    phone_df = st.session_state["phone_directory"]
    if phone_df.empty:
        return
    found = phone_df.index[phone_df["SDT"].astype(str) == searched_phone].tolist() if searched_phone else []
    options = phone_df.index.tolist()

    with glass_card():
        card_header("Sửa thông tin khách hàng", "Sửa thông tin hoặc số đơn, phân khúc sẽ tự xếp lại theo số đơn mua")
        idx = st.selectbox(
            "Chọn khách hàng cần sửa:", options,
            index=options.index(found[-1]) if found else 0,
            format_func=lambda i: f"{phone_df.at[i, 'HoTen']} ({phone_df.at[i, 'SDT']})",
            key=f"edit_pick_{searched_phone}_{found[-1] if found else 'none'}",
        )
        cur = phone_df.loc[idx]
        old_cid = _cid_key(cur["CustomerID"])
        start, end = _order_window(df_clean)

        # Đơn của khách = đơn có sẵn trong dữ liệu gốc (không sửa được) + đơn thêm tay (sửa được)
        tx = _load_added_transactions()
        mine = tx[tx["CustomerID"].map(_cid_key) == old_cid] if old_cid else tx.iloc[0:0]
        live = _rfm_row(rfm_df, old_cid)
        cur_orders = int(live["Frequency"]) if live is not None else 0
        base_orders = max(0, cur_orders - len(mine))
        cur_days = max(0, int(live["Recency"]) - 1) if live is not None else 0
        cur_value = round(float(mine["TotalPrice"].mean()), 2) if len(mine) else 50.0
        base_money = (float(live["Monetary"]) if live is not None else 0.0) - float(mine["TotalPrice"].sum())

        # Khóa gắn với nội dung hiện tại, nên khung tự nạp lại khi đổi khách hoặc sau khi lưu
        key = f"edit_{idx}_{abs(hash((*cur.astype(str), cur_orders, cur_days, cur_value)))}"
        e1, e2 = st.columns(2)
        with e1:
            name = st.text_input("Họ và tên *:", value=cur["HoTen"], key=f"{key}_name")
            phone_raw = st.text_input("Số điện thoại *:", value=cur["SDT"], key=f"{key}_phone")
            email = st.text_input("Email:", value=cur["Email"], key=f"{key}_email")
        with e2:
            cid_in = st.text_input("Mã CustomerID:", value=cur["CustomerID"], key=f"{key}_cid")
            note = st.text_input("Ghi chú:", value=cur["GhiChu"], key=f"{key}_note")
            orders = int(st.number_input(
                "Số đơn đã mua:", min_value=base_orders, max_value=max(MAX_ORDERS_INPUT, cur_orders + MAX_ORDERS_INPUT),
                value=cur_orders, step=1, key=f"{key}_orders",
                help=f"{base_orders} đơn nằm trong dữ liệu gốc nên không giảm được, {len(mine)} đơn được thêm trên web.",
            ))
        days, value = cur_days, cur_value
        if base_orders == 0 and orders > 0:
            d1, d2 = st.columns(2)
            with d1:
                days = int(st.number_input(
                    "Lần mua gần nhất cách đây (ngày):", min_value=0, max_value=max((end - start).days, cur_days, 1), value=cur_days, step=10,
                    key=f"{key}_days", help=f"Đếm lùi từ ngày cuối của kỳ phân tích ({end:%d/%m/%Y}). Khách vừa mua thì để 0.",
                ))
            with d2:
                value = float(st.number_input("Giá trị trung bình mỗi đơn (£):", min_value=0.5, max_value=1000000.0, value=max(cur_value, 0.5), step=5.0, key=f"{key}_value"))
        elif orders > base_orders:
            value = float(st.number_input("Giá trị trung bình mỗi đơn thêm (£):", min_value=0.5, max_value=1000000.0, value=max(cur_value, 0.5), step=5.0, key=f"{key}_value"))
            days = 0 if orders != cur_orders else cur_days

        new_cid = _cid_key(cid_in)
        n_added = orders - base_orders
        cid_changed = new_cid != old_cid
        if orders == 0:
            seg = str(cur["PhanKhuc"]).strip() or "Others"
            st.info(f"Khách này chưa có đơn hàng nào nên tạm giữ nhóm cũ ({seg}). Nhập số đơn đã mua để hệ thống tự xếp nhóm.")
        elif cid_changed:
            target = _rfm_row(rfm_df, new_cid)  # chuyển sang mã khác: đơn thêm tay đi theo mã mới
            t_orders = n_added + (int(target["Frequency"]) if target is not None else 0)
            t_money = n_added * value + (float(target["Monetary"]) if target is not None else 0.0)
            t_days = min(days, int(target["Recency"]) - 1) if target is not None else days
            if t_orders > 0:
                seg = render_segment_preview(rfm_df, new_cid, t_orders, t_days, t_money)
            else:
                seg = str(cur["PhanKhuc"]).strip() or "Others"
                st.info("Mã mới chưa có đơn hàng nào, phân khúc tạm giữ như cũ.")
        else:
            seg = render_segment_preview(rfm_df, old_cid or "0", orders, days, base_money + n_added * value)

        if st.button("Lưu thay đổi", key=f"{key}_save", type="primary", use_container_width=True):
            _init_phone_directory(rfm_df)
            fresh = st.session_state["phone_directory"]
            if idx not in fresh.index or tuple(fresh.loc[idx].astype(str)) != tuple(cur.astype(str)):
                st.warning("Khách hàng này vừa được người khác sửa. Hãy tải lại trang để xem thông tin mới nhất.")
                return
            if n_added > 0 and not new_cid:
                new_cid = _next_customer_id(df_clean, fresh)
            phone = _normalize_phone(phone_raw)
            errors = _check_customer_input(phone, name, email, fresh, skip_idx=idx) + _check_customer_id(new_cid, fresh, skip_idx=idx)
            if errors:
                for msg in errors:
                    st.error(msg)
                return
            new_vals = {
                "SDT": phone, "HoTen": name.strip(), "Email": email.strip(),
                "CustomerID": new_cid, "PhanKhuc": seg, "GhiChu": note.strip(),
            }
            count_changed, redate, revalue = n_added != len(mine), days != cur_days, abs(value - cur_value) > 0.004
            tx_changed = count_changed or (n_added > 0 and (redate or revalue or cid_changed))
            same_info = all(str(cur[c]).strip() == v for c, v in new_vals.items() if c != "PhanKhuc")
            if same_info and not tx_changed and str(cur["PhanKhuc"]) == seg:
                st.info("Chưa có thông tin nào thay đổi.")
                return
            if tx_changed:
                _apply_order_edit(df_clean, old_cid, new_cid, n_added, days, value, redate, revalue)
            updated = fresh.copy()
            for col, val in new_vals.items():
                updated.at[idx, col] = val
            _save_phone_directory(updated)
            st.session_state["phone_flash"] = f"Đã cập nhật **{new_vals['HoTen']}**: {orders} đơn, nhóm **{seg}**."
            if searched_phone and searched_phone == str(cur["SDT"]):
                st.session_state["phone_search_next"] = phone  # ô tra cứu đi theo số mới
            st.rerun()


# ==============================================================================
# QUẢN LÝ NGUỒN DỮ LIỆU & TRẠNG THÁI ĐIỀU HƯỚNG
# ==============================================================================
if "custom_file_bytes" not in st.session_state:
    st.session_state["custom_file_bytes"] = None
    st.session_state["custom_file_name"] = None
if "selected_page" not in st.session_state:
    st.session_state["selected_page"] = NAV_ITEMS[0][0]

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

added_tx_df = _load_added_transactions()
added_tx_count = 0
if df_clean is not None and load_error is None and not added_tx_df.empty:
    df_clean, raw_rows, log_df, added_tx_count = _merge_added_transactions(df_clean, raw_rows, log_df, added_tx_df)

# ==============================================================================
# HEADER BAR + THANH MENU 5 TÍNH NĂNG 1 HÀNG GỌN ĐẸP (KHÔNG RỚT DÒNG)
# ==============================================================================
status_txt = f"{len(df_clean):,} dòng sạch" if df_clean is not None else "Chờ nạp dữ liệu"
st.markdown(
    f'<div class="crm-topbar">'
    f'<div class="crm-brand">'
    f'{brand_logo_html()}'
    f'<div><div class="crm-brand-title">RFM Enterprise CRM</div>'
    f'<div class="crm-brand-sub">Phân tích và phân khúc khách hàng tự động</div></div>'
    f'</div>'
    f'<div class="crm-badges">'
    f'<span class="crm-pill crm-pill-live"><span class="crm-dot"></span>{status_txt}</span>'
    f'<span class="crm-pill">GVHD: TS. Trần Vũ Hoàng</span>'
    f'</div>'
    f'</div>',
    unsafe_allow_html=True,
)

page_keys = [k for k, _ in NAV_ITEMS]
cur_page_idx = page_keys.index(st.session_state["selected_page"]) if st.session_state["selected_page"] in page_keys else 0
next_page_idx = (cur_page_idx + 1) % len(NAV_ITEMS)
next_page_key, next_page_label = NAV_ITEMS[next_page_idx]

nav_cols = st.columns([0.95, 1.15, 1.6, 1.4, 1.2, 0.42], vertical_alignment="center")
for ncol, (page_key, page_label) in zip(nav_cols[:5], NAV_ITEMS):
    is_cur = st.session_state["selected_page"] == page_key
    if ncol.button(page_label, key=f"topnav_{page_key}", use_container_width=True, type="primary" if is_cur else "secondary"):
        st.session_state["selected_page"] = page_key
        st.rerun()
with nav_cols[5]:
    st.markdown('<div class="next-tab-circle-marker"></div>', unsafe_allow_html=True)
    if st.button("​", key="next_tab_top_btn", help=f"Chuyển sang tab sau: {next_page_label}", type="secondary"):
        st.session_state["selected_page"] = next_page_key
        st.rerun()

selected_page = st.session_state["selected_page"]
st.write("")

if load_error is not None:
    with glass_card():
        card_header("Phát hiện lỗi khi xử lý dữ liệu", "Hệ thống đã chặn lỗi an toàn để bảo vệ phiên làm việc")
        st.error(load_error)
        if st.session_state["custom_file_bytes"] is not None:
            if st.button("Gỡ file lỗi & thử lại", key="err_reset_btn", type="primary"):
                st.session_state["custom_file_bytes"] = None
                st.session_state["custom_file_name"] = None
                st.cache_data.clear()
                st.rerun()
    if selected_page != "Quản lý dữ liệu":
        st.stop()

if df_clean is None and load_error is None and selected_page != "Quản lý dữ liệu":
    with glass_card():
        st.markdown(
            f'<div class="empty-state-box" style="margin-top:0;margin-bottom:14px;">'
            f'{UPLOAD_WELCOME_SVG}'
            f'<div>'
            f''
            f'<div class="banner-h2" style="font-size:1.3rem;">Chào mừng đến với RFM Enterprise CRM</div>'
            f'<p class="hero-p" style="margin:0;">Chưa tìm thấy tệp dữ liệu mặc định trên server. Hãy kéo thả tệp <b>online_retail_II.csv.zip</b> (hoặc <b>.csv / .xlsx</b>) bên dưới để tự động làm sạch và phân khúc RFM.</p>'
            f'</div>'
            f'</div>',
            unsafe_allow_html=True,
        )
        uploaded = st.file_uploader("Chọn tệp dữ liệu giao dịch:", type=["csv", "xlsx", "xls", "zip"], key="auto_up")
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
# TAB 1: TỔNG QUAN (GIỮ NGUYÊN BỐ CỤC FULL-WIDTH ĐẸP RỘNG RÃI, KHÔNG CHIA BƯỚC)
# ==============================================================================
if selected_page == "Tổng quan":
    seg_share = _safe_summary_5_segments(rfm_df)
    hero_towers = brick_towers_svg(
        [
            (SEG_BTN_SHORT[r.Segment].split(": ")[-1], r.Ty_Trong_DT, f"{r.Ty_Trong_DT:.1f}%", SEG_COLORS[r.Segment])
            for r in seg_share.itertuples()
        ],
        unit=5,
        buddies=SEG_ORDER,
        alt="Tỷ trọng doanh thu Năm 1 của 5 phân khúc",
    )
    st.markdown(
        f'<div class="world-hero">'
        f'<div>'
        f'<h1 class="hero-h1">Hệ thống tự động phân khúc khách hàng RFM</h1>'
        f'<p class="hero-p">Biến {max(raw_rows, 1):,} dòng giao dịch bán lẻ của <b>Online Retail II</b> thành chân dung 5 nhóm khách hàng, kiểm chứng lại bằng dữ liệu Năm 2 và gợi ý cách phân bổ ngân sách giữ chân.</p>'
        f'<div class="hero-tags">'
        f'<span class="hero-tag-item">Làm sạch tự động</span>'
        f'<span class="hero-tag-item">Chấm điểm RFM 1–5</span>'
        f'<span class="hero-tag-item">Kiểm chứng Năm 1 sang Năm 2</span>'
        f'<span class="hero-tag-item">Báo cáo Excel 4 sheet</span>'
        f'</div>'
        f'</div>'
        f'<div class="hero-art">{hero_towers}<p class="art-note">Tỷ trọng doanh thu Năm 1. Mỗi viên gạch tương ứng khoảng 5%.</p></div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    avg_order = df_clean.groupby("InvoiceNo")["TotalPrice"].sum().mean() if df_clean["InvoiceNo"].nunique() > 0 else 0.0
    render_kpi_grid([
        kpi_card_html("Dòng dữ liệu sạch", f"{len(df_clean):,}", f"Giữ lại <b>{len(df_clean)/max(raw_rows,1)*100:.1f}%</b> từ {max(raw_rows,1):,} gốc", "data", "#60A5FA", "rgba(59,130,246,0.16)"),
        kpi_card_html("Khách hàng định danh", f"{df_clean['CustomerID'].nunique():,}", f"Trên <b>{df_clean['InvoiceNo'].nunique():,}</b> hóa đơn hợp lệ", "users", "#38BDF8", "rgba(56,189,248,0.16)"),
        kpi_card_html("Tổng doanh thu sạch", f"£{df_clean['TotalPrice'].sum()/1e6:,.2f}M", f"Trung bình <b>£{avg_order:,.0f}</b> / hóa đơn", "revenue", "#34D399", "rgba(16,185,129,0.16)"),
        kpi_card_html("Phạm vi thị trường", f"{df_clean['Country'].nunique()} quốc gia", f"Từ <b>{df_clean['InvoiceDate'].min():%m/%Y}</b> đến <b>{df_clean['InvoiceDate'].max():%m/%Y}</b>", "globe", "#FBBF24", "rgba(245,158,11,0.16)"),
    ])

    render_web_intro_section(raw_rows, df_clean)
    st.write("")

    ov_data = render_overview_market_product_frames(df_clean)

    st.write("")
    left, right = st.columns([1.25, 1])
    with left:
        with glass_card():
            card_header_with_svg(FUNNEL_ART_SVG, "Phễu làm sạch dữ liệu tự động", "Số dòng còn lại sau từng bước lọc")
            funnel_palette = [
                "#1D4ED8", "#2563EB", "#3B82F6", "#0284C7",
                "#0EA5E9", "#06B6D4", "#14B8A6", "#10B981", "#22C55E", "#34D399",
            ]
            fig_funnel = go.Figure(
                go.Funnel(
                    y=log_df["Bước"],
                    x=log_df["Số dòng còn lại"],
                    textposition="inside",
                    textinfo="value+percent initial",
                    textfont=dict(color="#FFFFFF", size=13, family="Nunito, sans-serif"),
                    connector=dict(
                        line=dict(color="rgba(125, 211, 252, 0.35)", width=1.4),
                        fillcolor="rgba(16, 24, 58, 0.9)",
                    ),
                    marker=dict(color=[funnel_palette[i % len(funnel_palette)] for i in range(len(log_df))]),
                    hovertemplate="<b>%{y}</b><br>Còn lại: %{x:,.0f} dòng<extra></extra>",
                )
            )
            fig_funnel = style_dark_chart(fig_funnel, height=365, show_ygrid=False)
            fig_funnel.update_layout(margin=dict(l=16, r=18, t=14, b=14))
            fig_funnel.update_yaxes(automargin=True, tickfont=dict(color="#FFFFFF", size=12.5, family="Nunito, sans-serif"))
            st.plotly_chart(fig_funnel, use_container_width=True)

    with right:
        with glass_card():
            card_header_with_svg(WEEKDAY_PULSE_SVG, "Nhịp độ giao dịch theo thứ trong tuần", "Doanh thu sạch (£) từ Thứ 2 đến Chủ nhật")
            wk_df = ov_data["weekday_rev"].copy()
            wk_df["DoanhThuM"] = (wk_df["DoanhThu"] / 1e6).round(2)
            bar_colors = ["#38BDF8" if d != ov_data["peak_day"] else "#34D399" for d in wk_df["Thu"]]
            fig_wk = go.Figure(
                go.Bar(
                    x=wk_df["Thu"],
                    y=wk_df["DoanhThu"],
                    marker=dict(color=bar_colors, line=dict(width=0)),
                    text=wk_df["DoanhThuM"].map(lambda v: f"£{v:.2f}M" if v >= 0.1 else f"£{v*1000:.0f}K"),
                    textposition="outside",
                    textfont=dict(color="#FFFFFF", size=12.5, family="Nunito, sans-serif"),
                    customdata=wk_df["SoHD"],
                    hovertemplate="<b>%{x}</b><br>Doanh thu: £%{y:,.0f}<br>Số hóa đơn: %{customdata:,}<extra></extra>",
                )
            )
            max_wk = float(wk_df["DoanhThu"].max()) if not wk_df.empty else 1.0
            fig_wk.update_layout(showlegend=False, xaxis_title="", yaxis_title="", yaxis_range=[0, max(max_wk * 1.18, 1)])
            st.plotly_chart(style_dark_chart(fig_wk, height=365), use_container_width=True)

    st.write("")
    with glass_card():
        card_header_with_svg(CHART_TREND_SVG, "Xu hướng doanh thu theo tháng", "Tổng doanh thu sạch (£) toàn hệ thống từ 12/2009 đến 12/2011 theo dõi mùa vụ bán lẻ")
        monthly = df_clean.assign(Thang=df_clean["InvoiceDate"].dt.to_period("M").astype(str)).groupby("Thang", as_index=False)["TotalPrice"].sum()
        fig_rev_m = px.area(monthly, x="Thang", y="TotalPrice")
        fig_rev_m.update_traces(
            line=dict(color="#38BDF8", width=2.6),
            fillcolor="rgba(56, 189, 248, 0.16)",
            hovertemplate="<b>Tháng %{x}</b><br>Doanh thu: £%{y:,.0f}<extra></extra>",
        )
        fig_rev_m.update_layout(xaxis_title="", yaxis_title="")
        st.plotly_chart(style_dark_chart(fig_rev_m, height=265), use_container_width=True)

    st.write("")
    with glass_card():
        card_header("Khám phá nhanh các phân hệ chuyên sâu", "Chuyển nhanh sang từng phân hệ phân tích RFM, kiểm chứng Năm 2, tra cứu hồ sơ 360° hoặc quản lý tập dữ liệu")
        ql1, ql2, ql3, ql4 = st.columns(4)
        if ql1.button("Mở Phân khúc RFM", key="ov_ql_rfm", use_container_width=True, type="secondary"):
            st.session_state["selected_page"] = "Phân khúc RFM"
            st.rerun()
        if ql2.button("Mở Kiểm chứng & Chiến lược", key="ov_ql_val", use_container_width=True, type="secondary"):
            st.session_state["selected_page"] = "Kiểm chứng & Chiến lược"
            st.rerun()
        if ql3.button("Mở Tra cứu khách hàng", key="ov_ql_crm", use_container_width=True, type="secondary"):
            st.session_state["selected_page"] = "Tra cứu khách hàng"
            st.rerun()
        if ql4.button("Mở Quản lý dữ liệu", key="ov_ql_data", use_container_width=True, type="secondary"):
            st.session_state["selected_page"] = "Quản lý dữ liệu"
            st.rerun()

    st.write("")
    with glass_card():
        ex_l, ex_r = st.columns([2.2, 1])
        with ex_l:
            st.markdown(
                f'<div class="export-cta">{REPORT_SVG}'
                f'<div><p class="card-title" style="margin-bottom:4px;">Xuất Báo cáo Tổng hợp Chuyên nghiệp (Excel 4 Sheet)</p>'
                f'<p class="card-sub" style="margin:0;">Tải trọn bộ 4 sheet tự động: Tổng quan &amp; Nhật ký làm sạch, Thống kê 5 phân khúc RFM, Kiểm chứng Năm 2 &amp; Chiến lược Marketing, và Danh sách khách hàng chi tiết.</p>'
                f'</div></div>',
                unsafe_allow_html=True,
            )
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
# TAB 2: PHÂN KHÚC RFM — CHIA 3 PHẦN (TRÁI: MÔ HÌNH | GIỮA: CHÍNH | PHẢI: PARETO & CSV)
# ==============================================================================
elif selected_page == "Phân khúc RFM":
    summary = _safe_summary_5_segments(rfm_df)
    val_sum_tab2 = _safe_validation_5_segments(val_df)
    if "tab2_active_seg" not in st.session_state:
        st.session_state["tab2_active_seg"] = None

    col_l, col_c, col_r = st.columns([1.12, 3.6, 1.12], gap="medium")

    with col_l:
        with glass_card():
            st.markdown('<div class="rail-title">3 Trụ cột RFM</div>', unsafe_allow_html=True)
            st.markdown(BUDDY_ART["RFM_BASEPLATE"], unsafe_allow_html=True)
            st.write("")
            st.markdown('<div class="rail-title">Chọn nhanh phân khúc</div><div class="rail-sub">Bấm vào nhóm để xem danh sách KH chi tiết ở phần giữa.</div>', unsafe_allow_html=True)
            for seg in SEG_ORDER + ["Others"]:
                is_act = st.session_state.get("tab2_active_seg") == seg
                lbl = f"✓ {SEG_BTN_SHORT[seg]}" if is_act else SEG_BTN_SHORT[seg]
                if st.button(lbl, key=f"t2_left_btn_{seg}", use_container_width=True, type="primary" if is_act else "secondary"):
                    _toggle_segment_state("tab2_active_seg", seg)
                    st.rerun()

        st.write("")
        with glass_card():
            st.markdown('<div class="rail-title">Bản đồ Ma trận 5×5</div>', unsafe_allow_html=True)
            st.markdown(rule_matrix_html(), unsafe_allow_html=True)

    with col_r:
        with glass_card():
            st.markdown('<div class="rail-title">Hiệu ứng Pareto</div>', unsafe_allow_html=True)
            st.markdown(
                share_compare_html([(r.Segment, r.Ty_Trong_KH, r.Ty_Trong_DT) for r in summary.itertuples()], "Tỷ trọng khách hàng", "Tỷ trọng doanh thu"),
                unsafe_allow_html=True,
            )

        st.write("")
        with glass_card():
            st.markdown('<div class="rail-title">Tải CSV theo nhóm</div>', unsafe_allow_html=True)
            selected_seg = st.selectbox("Chọn phân khúc:", SEG_ORDER, key="t2_right_csv_sel")
            filtered = rfm_df[rfm_df["Segment"] == selected_seg].sort_values("Monetary", ascending=False)
            if filtered.empty:
                st.caption(f"Không có KH nhóm {selected_seg}.")
            else:
                csv_bytes = filtered.to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig")
                st.download_button(
                    f"Tải CSV ({len(filtered):,} KH)",
                    data=csv_bytes,
                    file_name=f"rfm_{selected_seg.lower().replace(' ', '_')}.csv",
                    mime="text/csv",
                    use_container_width=True,
                    key="t2_right_csv_dl",
                )

        st.write("")
        with glass_card():
            st.markdown('<div class="rail-title">Gợi ý khai thác</div><div class="rail-sub">Bấm vào một phân khúc bất kỳ để mở danh sách khách hàng, lọc theo quốc gia và tải CSV.</div>', unsafe_allow_html=True)

    with col_c:
        st.markdown(
            section_banner_html(
                "Phân khúc khách hàng Năm 1 theo ma trận <span style=\"white-space:nowrap;\">R&nbsp;×&nbsp;F</span>",
                "Mỗi khách được chấm điểm 1–5 cho Recency, Frequency, Monetary rồi tự động xếp vào 5 nhóm để chạy chiến dịch riêng.",
                brick_city_svg(rfm_df),
                tags=["Ma trận phân vị 5×5", "So sánh R, F, M"],
                note="Tháp càng cao, càng nhiều khách ở cặp điểm đó",
            ),
            unsafe_allow_html=True,
        )

        # 5 Persona Cards (Clickable)
        p_cols = st.columns(5)
        for col_box, row in zip(p_cols, summary.itertuples()):
            fg = SEG_COLORS.get(row.Segment, "#3B82F6")
            bg = SEG_BG.get(row.Segment, "rgba(59,130,246,0.16)")
            ico = SEG_BUDDIES.get(row.Segment, SEG_BUDDIES["Others"])
            bar_w = min(100.0, max(4.0, float(row.Ty_Trong_DT)))
            is_act = st.session_state.get("tab2_active_seg") == row.Segment
            active_glow = f"box-shadow:0 0 0 2px {fg}, 0 10px 24px rgba(0,0,0,0.36);" if is_act else ""
            col_box.markdown(
                f'<div class="persona-card" style="border-top:3px solid {fg};{active_glow}">'
                f'<div class="persona-top">'
                f'{ico}'
                f'<span class="persona-pct" style="background:{bg};color:{fg};">{row.Ty_Trong_KH:.1f}%</span>'
                f'</div>'
                f'<div class="persona-name">{row.Segment}</div>'
                f'<div class="persona-count">{int(row.So_KH):,}</div>'
                f'<div class="persona-bar-track"><div class="persona-bar-fill" style="width:{bar_w}%;background:{fg};"></div></div>'
                f'<div class="persona-rf-row"><span>R <b>{row.Recency_TB:.0f}d</b></span><span>F <b>{row.Frequency_TB:.1f}đ</b></span><span><b>{row.Ty_Trong_DT:.1f}%</b> DT</span></div>'
                f'</div>',
                unsafe_allow_html=True,
            )
            btn_lbl = "✓ Đang xem" if is_act else "Xem khách hàng"
            if col_box.button(btn_lbl, key=f"t2_persona_btn_{row.Segment}", use_container_width=True, type="primary" if is_act else "secondary"):
                _toggle_segment_state("tab2_active_seg", row.Segment)
                st.rerun()

        if st.session_state.get("tab2_active_seg"):
            st.write("")
            render_segment_customer_explorer(
                st.session_state["tab2_active_seg"],
                rfm_df, val_df, df_clean,
                state_key="tab2_active_seg",
                key_prefix="tab2_exp",
            )

        st.write("")
        b_left, b_right = st.columns([1.04, 1], vertical_alignment="top")
        with b_left:
            with glass_card():
                card_header("Ma trận mật độ khách hàng (<span style=\"white-space:nowrap;\">R&nbsp;×&nbsp;F</span>)", "Số khách theo điểm R (dọc) và F (ngang)")
                heat = rfm_df.pivot_table(index="R_Score", columns="F_Score", values="CustomerID", aggfunc="count", fill_value=0).sort_index(ascending=False)
                fig_heat = px.imshow(
                    heat, text_auto=True, aspect="auto",
                    color_continuous_scale=["#1B1F56", "#24449C", "#2563EB", "#3B82F6"],
                    labels=dict(x="Điểm F", y="Điểm R", color="Số KH"),
                )
                fig_heat.update_traces(
                    textfont=dict(color="#FFFFFF", size=12.5, family="Nunito, sans-serif"),
                    hovertemplate="R=%{y} · F=%{x}<br>Số lượng: <b>%{z:,} KH</b><extra></extra>",
                )
                fig_heat.update_layout(coloraxis_showscale=False)
                fig_heat = style_dark_chart(fig_heat, height=330, show_ygrid=False)
                fig_heat.update_xaxes(dtick=1, tickmode="linear", side="bottom")
                fig_heat.update_yaxes(dtick=1, tickmode="linear", autorange=True)  # R = 5 nằm trên cùng
                st.plotly_chart(fig_heat, use_container_width=True)

        with b_right:
            with glass_card():
                card_header("So sánh chỉ số 5 phân khúc", "Chọn tiêu chí để đối chiếu các nhóm")
                st.markdown('<div class="rf-radio-one-row"></div>', unsafe_allow_html=True)
                metric_choice = st.radio(
                    "Tiêu chí:",
                    ["Số KH", "R TB", "F TB", "M TB"],
                    horizontal=True,
                    label_visibility="collapsed",
                    key="t2_metric_radio",
                )
                col_map = {
                    "Số KH": ("So_KH", "%{text:,}", "Số KH: %{y:,}"),
                    "R TB": ("Recency_TB", "%{text:.1f}d", "Recency TB: %{y:.1f} ngày"),
                    "F TB": ("Frequency_TB", "%{text:.1f}", "Frequency TB: %{y:.1f} đơn"),
                    "M TB": ("Monetary_TB", "£%{text:,.0f}", "Monetary TB: £%{y:,.0f}"),
                }
                y_col, txt_fmt, hov_fmt = col_map[metric_choice]
                fig_bar = px.bar(summary, x="Segment", y=y_col, color="Segment", color_discrete_map=SEG_COLORS, text=y_col)
                fig_bar.update_traces(
                    texttemplate=txt_fmt, textposition="outside",
                    textfont=dict(color="#FFFFFF", family="Nunito, sans-serif", size=12.5),
                    hovertemplate=f"<b>%{{x}}</b><br>{hov_fmt}<extra></extra>",
                )
                fig_bar.update_layout(showlegend=False, xaxis_title="", yaxis_title="")
                fig_bar.update_xaxes(tickvals=SEG_ORDER, ticktext=["Champions", "Loyal", "Potential", "At Risk", "Lost"], tickangle=0, tickfont_size=11.5)
                st.plotly_chart(style_dark_chart(fig_bar, height=286), use_container_width=True)

        st.write("")
        with glass_card():
            t_tbl, t_grp, t_cmp = st.tabs(["Bảng tổng hợp 5 phân khúc", "Nhóm tăng trưởng và rủi ro", "Đối chiếu nhóm A và B"])
            with t_tbl:
                display_sum = summary.rename(columns={
                    "Segment": "Phân khúc", "So_KH": "Số KH", "Ty_Trong_KH": "% KH",
                    "Recency_TB": "R TB (ngày)", "Frequency_TB": "F TB (đơn)", "Monetary_TB": "M TB (£)",
                    "Tong_Doanh_Thu": "Tổng DT (£)", "Ty_Trong_DT": "% DT",
                })[["Phân khúc", "Số KH", "% KH", "R TB (ngày)", "F TB (đơn)", "M TB (£)", "Tổng DT (£)", "% DT"]]
                st.dataframe(
                    display_sum, use_container_width=True, hide_index=True,
                    column_config={
                        "% KH": st.column_config.ProgressColumn("% KH", format="%.1f%%", min_value=0, max_value=100),
                        "% DT": st.column_config.ProgressColumn("% DT", format="%.1f%%", min_value=0, max_value=100),
                        "R TB (ngày)": st.column_config.NumberColumn(format="%.1f"),
                        "F TB (đơn)": st.column_config.NumberColumn(format="%.1f"),
                        "M TB (£)": st.column_config.NumberColumn(format="£%,.0f"),
                        "Tổng DT (£)": st.column_config.NumberColumn(format="£%,.0f"),
                    },
                )
            with t_grp:
                render_dual_customer_group_frames(rfm_df, val_df, df_clean, state_key="tab2_active_seg", key_prefix="t2_dual", show_inline_explorer=False)
            with t_cmp:
                sp_col1, sp_col2 = st.columns(2)
                with sp_col1:
                    seg_a = st.selectbox("Chọn phân khúc A:", SEG_ORDER, index=0, key="spot_seg_a")
                    render_segment_spotlight_card(seg_a, summary, val_sum_tab2, rfm_df)
                    st.write("")
                    if st.button(f"Xem danh sách KH {seg_a} ›", key="spot_open_a", use_container_width=True, type="secondary"):
                        st.session_state["tab2_active_seg"] = seg_a
                        st.rerun()
                with sp_col2:
                    seg_b = st.selectbox("Chọn phân khúc B:", SEG_ORDER, index=3, key="spot_seg_b")
                    render_segment_spotlight_card(seg_b, summary, val_sum_tab2, rfm_df)
                    st.write("")
                    if st.button(f"Xem danh sách KH {seg_b} ›", key="spot_open_b", use_container_width=True, type="secondary"):
                        st.session_state["tab2_active_seg"] = seg_b
                        st.rerun()


# ==============================================================================
# TAB 3: KIỂM CHỨNG & CHIẾN LƯỢC — CHIA 3 PHẦN (TRÁI: ROC/LỌC | GIỮA: CHÍNH | PHẢI: CHIẾN DỊCH & EXCEL)
# ==============================================================================
elif selected_page == "Kiểm chứng & Chiến lược":
    val_sum = _safe_validation_5_segments(val_df)
    score_sum = val_df["R_Score"] + val_df["F_Score"] + val_df["M_Score"] if (val_df is not None and not val_df.empty) else pd.Series(dtype=float)
    auc_score = _compute_auc_safe(val_df["Returned_Y2"], score_sum) if (val_df is not None and not val_df.empty) else 0.0
    champ_row = val_sum[val_sum["Segment"] == "Champions"].iloc[0]
    lost_row = val_sum[val_sum["Segment"] == "Lost Customers"].iloc[0]
    ret_gap = float(champ_row["Ty_Le_Mua_Lai"]) - float(lost_row["Ty_Le_Mua_Lai"])

    if "tab3_active_seg" not in st.session_state:
        st.session_state["tab3_active_seg"] = None

    col_l, col_c, col_r = st.columns([1.12, 3.6, 1.12], gap="medium")

    with col_l:
        with glass_card():
            st.markdown('<div class="rail-title">Kiểm chứng Năm 2</div>', unsafe_allow_html=True)
            st.markdown(BUDDY_ART["VALIDATION"], unsafe_allow_html=True)
            st.write("")
            st.markdown(
                f'<div class="rail-stat-grid">'
                f'<div class="rail-stat-box"><div class="rail-stat-lbl">AUC thực tế</div><div class="rail-stat-val" style="color:#5EEAD4;">{auc_score:.3f}</div></div>'
                f'<div class="rail-stat-box"><div class="rail-stat-lbl">Chênh VIP-Lost</div><div class="rail-stat-val" style="color:#60A5FA;">+{ret_gap:.1f}%</div></div>'
                f'</div>',
                unsafe_allow_html=True,
            )

        st.write("")
        with glass_card():
            st.markdown('<div class="rail-title">Mở danh sách KH</div><div class="rail-sub">Bấm nhóm để lấy danh sách khách chạy chiến dịch Marketing.</div>', unsafe_allow_html=True)
            for seg in SEG_ORDER:
                is_act = st.session_state.get("tab3_active_seg") == seg
                lbl = f"✓ {SEG_BTN_SHORT[seg]}" if is_act else SEG_BTN_SHORT[seg]
                if st.button(lbl, key=f"t3_left_btn_{seg}", use_container_width=True, type="primary" if is_act else "secondary"):
                    _toggle_segment_state("tab3_active_seg", seg)
                    st.rerun()

    with col_r:
        with glass_card():
            st.markdown('<div class="rail-title">Tối ưu Ngân sách</div>', unsafe_allow_html=True)
            st.markdown(
                "".join(
                    f'<div class="rail-list-item"><div class="rail-list-name" style="color:{SEG_COLORS[seg]};">{seg}</div>'
                    f'<div class="rail-list-sub">{SEG_SHORT_ACTION[seg]}</div></div>'
                    for seg in SEG_ORDER
                ),
                unsafe_allow_html=True,
            )

        st.write("")
        with glass_card():
            st.markdown(
                f'<div class="export-cta" style="margin-bottom:10px;">{REPORT_SVG}'
                f'<div><div class="rail-title" style="font-size:0.98rem;">Báo cáo Thuyết trình</div>'
                f'<div style="font-size:0.82rem;color:#94A3B8;line-height:1.4;">Xuất trọn bộ Excel 4 sheet gồm kiểm chứng &amp; chiến lược</div>'
                f'</div></div>',
                unsafe_allow_html=True,
            )
            excel_bytes_3 = build_excel_report(raw_rows, df_clean, log_df, rfm_df, val_df)
            st.download_button(
                "Tải Báo cáo (.xlsx)",
                data=excel_bytes_3,
                file_name="Bao_Cao_Tong_Hop_RFM_Nhom07.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
                key="dl_report_tab3",
            )

    with col_c:
        st.markdown(
            section_banner_html(
                "Kiểm chứng thực nghiệm và chiến lược Marketing",
                "Lấy các nhóm của Năm 1 đối chiếu với hành vi mua thật ở Năm 2 để đo sức dự báo, sau đó mô phỏng cách chia ngân sách.",
                brick_towers_svg(
                    [(SEG_BTN_SHORT[r.Segment].split(": ")[-1], r.Ty_Le_Mua_Lai, f"{r.Ty_Le_Mua_Lai:.0f}%", SEG_COLORS[r.Segment]) for r in val_sum.itertuples()],
                    unit=10, alt="Tỷ lệ mua lại Năm 2 của 5 phân khúc", buddies=SEG_ORDER,
                ),
                note="Tỷ lệ mua lại Năm 2, mỗi viên khoảng 10%",
                tags=[f"Chỉ số AUC = {auc_score:.3f}", f"VIP mua lại {champ_row['Ty_Le_Mua_Lai']:.1f}%", f"VIP tạo {champ_row['Pct_DT_Y2']:.1f}% DT Năm 2"],
            ),
            unsafe_allow_html=True,
        )

        if st.session_state.get("tab3_active_seg"):
            render_segment_customer_explorer(
                st.session_state["tab3_active_seg"],
                rfm_df, val_df, df_clean,
                state_key="tab3_active_seg",
                key_prefix="tab3_exp",
            )
            st.write("")

        render_kpi_grid([
            kpi_card_html("Chỉ số AUC", f"{auc_score:.3f}", "Dự báo <b>quay lại Năm 2</b>", "spark", "#34D399", "rgba(16,185,129,0.16)"),
            kpi_card_html("VIP quay lại Y2", f"{champ_row['Ty_Le_Mua_Lai']:.1f}%", f"Hơn Lost <b>+{ret_gap:.1f} điểm %</b>", "check", "#60A5FA", "rgba(59,130,246,0.16)"),
            kpi_card_html("Đóng góp DT VIP", f"{champ_row['Pct_DT_Y2']:.1f}%", f"Đạt <b>£{champ_row['Doanh_Thu_Y2']/1e6:,.2f}M</b> Y2", "revenue", "#38BDF8", "rgba(56,189,248,0.16)"),
            kpi_card_html("Lost quay lại", f"{lost_row['Ty_Le_Mua_Lai']:.1f}%", f"Chỉ tạo <b>{lost_row['Pct_DT_Y2']:.1f}%</b> DT Y2", "filter", "#FB7185", "rgba(244,63,94,0.16)"),
        ])

        c1, c2 = st.columns(2)
        with c1:
            with glass_card():
                card_header("Tỷ lệ mua lại thực tế Năm 2 (%)", "Khách Năm 1 quay lại mua trong Năm 2")
                fig_ret = px.bar(val_sum[::-1], x="Ty_Le_Mua_Lai", y="Segment", orientation="h", color="Segment", color_discrete_map=SEG_COLORS, text="Ty_Le_Mua_Lai")
                fig_ret.update_traces(
                    texttemplate="%{text:.1f}%", textposition="outside",
                    textfont=dict(color="#FFFFFF", family="Nunito, sans-serif", size=12.5),
                    hovertemplate="<b>%{y}</b><br>Tỷ lệ mua lại: %{x:.1f}%<extra></extra>",
                )
                fig_ret.update_layout(showlegend=False, xaxis_title="", yaxis_title="", xaxis_range=[0, 114])
                st.plotly_chart(style_dark_chart(fig_ret, height=295, show_ygrid=False), use_container_width=True)

        with c2:
            with glass_card():
                card_header("Đóng góp doanh thu Năm 2 (%)", "Tỷ trọng doanh thu Năm 2 theo nhóm Năm 1")
                fig_rev = px.bar(val_sum, x="Segment", y="Pct_DT_Y2", color="Segment", color_discrete_map=SEG_COLORS, text="Pct_DT_Y2")
                fig_rev.update_traces(
                    texttemplate="%{text:.1f}%", textposition="outside",
                    textfont=dict(color="#FFFFFF", family="Nunito, sans-serif", size=12.5),
                    hovertemplate="<b>%{x}</b><br>Đóng góp DT Năm 2: %{y:.1f}%<extra></extra>",
                )
                fig_rev.update_layout(showlegend=False, xaxis_title="", yaxis_title="", yaxis_range=[0, max(float(val_sum["Pct_DT_Y2"].max()) * 1.18, 1)])
                fig_rev.update_xaxes(tickvals=SEG_ORDER, ticktext=["Champions", "Loyal", "Potential", "At Risk", "Lost"], tickangle=0, tickfont_size=11.5)
                st.plotly_chart(style_dark_chart(fig_rev, height=295), use_container_width=True)

        st.write("")
        with glass_card():
            tb_bud, tb_str = st.tabs(["Mô phỏng ngân sách", "Chiến lược cho 5 phân khúc"])
            with tb_bud:
                @_fragment
                def _budget_sim_fragment():
                    card_header_with_svg(BUDGET_SIM_SVG, "Bộ mô phỏng phân bổ ngân sách Marketing", "Tự động tính ngân sách và chi phí tối ưu trên từng khách hàng theo mục tiêu chiến dịch")
                    b1, b2 = st.columns(2)
                    with b1:
                        budget = st.number_input("Tổng ngân sách (£):", min_value=1000, max_value=500000, value=10000, step=1000, key="frag_budget_val")
                    with b2:
                        focus = st.selectbox("Mục tiêu ưu tiên:", ["Cân bằng", "Giữ chân VIP (Champions/Loyal)", "Cứu khách rời bỏ (At Risk)"], key="frag_budget_focus")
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
                        sim_df, use_container_width=True, hide_index=True,
                        column_config={
                            "Tỷ trọng": st.column_config.ProgressColumn("Tỷ trọng", format="%d%%", min_value=0, max_value=50),
                            "Ngân sách (£)": st.column_config.NumberColumn(format="£%,.0f"),
                            "Chi phí / KH (£)": st.column_config.NumberColumn(format="£%.2f"),
                        },
                    )
                _budget_sim_fragment()
            with tb_str:
                for row in val_sum.itertuples():
                    fg = SEG_COLORS.get(row.Segment, "#3B82F6")
                    bg = SEG_BG.get(row.Segment, "rgba(59,130,246,0.16)")
                    ico = SEG_BUDDIES.get(row.Segment, SEG_BUDDIES["Others"])
                    st.markdown(
                        f'<div class="strat-card">'
                        f'{ico}'
                        f'<div class="strat-body">'
                        f'<div class="strat-head"><span class="strat-name">{row.Segment}</span>'
                        f'<span class="strat-badge">Mua lại {row.Ty_Le_Mua_Lai}% · {row.Pct_DT_Y2}% DT</span></div>'
                        f'<div class="strat-desc">{STRATEGIES.get(row.Segment, "")}</div>'
                        f'</div></div>',
                        unsafe_allow_html=True,
                    )


# ==============================================================================
# TAB 4: TRA CỨU KHÁCH HÀNG — CHIA 3 PHẦN (TRÁI: HỒ SƠ/SĐT | GIỮA: CHÍNH | PHẢI: TOP VIP & LỌC NHÓM)
# ==============================================================================
elif selected_page == "Tra cứu khách hàng":
    _init_phone_directory(rfm_df)
    if "tab4_active_seg" not in st.session_state:
        st.session_state["tab4_active_seg"] = None

    col_l, col_c, col_r = st.columns([1.12, 3.6, 1.12], gap="medium")

    with col_l:
        with glass_card():
            st.markdown('<div class="rail-title">Hồ sơ 360° &amp; SĐT</div>', unsafe_allow_html=True)
            st.markdown(BUDDY_ART["CRM_AGENT"], unsafe_allow_html=True)
            st.write("")
            st.markdown(
                f'<div class="rail-stat-grid">'
                f'<div class="rail-stat-box"><div class="rail-stat-lbl">KH RFM Y1</div><div class="rail-stat-val" style="color:#7DD3FC;">{len(rfm_df):,}</div></div>'
                f'<div class="rail-stat-box"><div class="rail-stat-lbl">Danh bạ SĐT</div><div class="rail-stat-val" style="color:#5EEAD4;">{len(st.session_state["phone_directory"]):,}</div></div>'
                f'</div>'
                f'<div class="rail-sub" style="margin-bottom:4px;">SĐT mẫu test nhanh:</div>'
                f'<div><span class="sample-pill">0901234567</span><span class="sample-pill">0912345678</span><span class="sample-pill">0987654321</span></div>',
                unsafe_allow_html=True,
            )

        st.write("")
        with glass_card():
            st.markdown('<div class="rail-title">Xem nhanh theo nhóm</div><div class="rail-sub">Bấm nhóm để mở bảng khách hàng ngay ở giữa.</div>', unsafe_allow_html=True)
            for seg in SEG_ORDER:
                is_act = st.session_state.get("tab4_active_seg") == seg
                lbl = f"✓ {SEG_BTN_SHORT[seg]}" if is_act else SEG_BTN_SHORT[seg]
                if st.button(lbl, key=f"t4_left_btn_{seg}", use_container_width=True, type="primary" if is_act else "secondary"):
                    _toggle_segment_state("tab4_active_seg", seg)
                    st.rerun()

    with col_r:
        with glass_card():
            st.markdown('<div class="rail-title">Top 5 Khách VIP</div>', unsafe_allow_html=True)
            st.markdown(BUDDY_ART["VIP_PODIUM"], unsafe_allow_html=True)
            st.write("")
            top5 = rfm_df.sort_values("Monetary", ascending=False).head(5)
            for rk, r_v in enumerate(top5.itertuples(), 1):
                fg_v = ALL_SEG_COLORS.get(r_v.Segment, "#38BDF8")
                st.markdown(
                    f'<div class="rail-list-item">'
                    f'<div class="rail-list-top"><span class="rail-list-name">#{rk} · KH {r_v.CustomerID}</span><span class="rail-list-val">£{r_v.Monetary:,.0f}</span></div>'
                    f'<div class="rail-list-sub">{r_v.Segment} · {int(r_v.Frequency)} đơn · RFM {r_v.RFM_Score}</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )

    with col_c:
        st.markdown(
            section_banner_html(
                "Tra cứu hồ sơ và danh bạ khách hàng",
                "Nhập số điện thoại để biết khách cũ hay mới, hoặc mở hồ sơ theo mã khách để xem điểm R, F, M và lịch sử mua.",
                brick_towers_svg(
                    [(f"KH {r.CustomerID}", r.Monetary, f"£{r.Monetary/1e3:,.0f}K", ALL_SEG_COLORS[r.Segment]) for r in top5.itertuples()],
                    unit=max(float(top5["Monetary"].max()) / 9, 1), alt="Chi tiêu Năm 1 của 5 khách hàng lớn nhất", buddies=top5["Segment"].tolist(),
                ),
                note="Chi tiêu Năm 1 của 5 khách lớn nhất",
                tags=["Kiểm tra SĐT tức thì", "Hồ sơ Customer 360°", "Biểu đồ Radar R-F-M"],
            ),
            unsafe_allow_html=True,
        )

        if st.session_state.get("tab4_active_seg"):
            render_segment_customer_explorer(
                st.session_state["tab4_active_seg"],
                rfm_df, val_df, df_clean,
                state_key="tab4_active_seg",
                key_prefix="tab4_exp",
            )
            st.write("")

        sub_tab_phone, sub_tab_rfm = st.tabs(["Kiểm tra SĐT và thêm khách hàng", "Tra cứu hồ sơ RFM"])

        with sub_tab_phone:
            with glass_card():
                card_header("Kiểm tra Số điện thoại & Đăng ký khách hàng mới", "Nhập SĐT khách hàng: nếu đã có hệ thống sẽ hiển thị thẻ hồ sơ ngay; nếu chưa có sẽ mở form đăng ký mới")
                if "phone_search_next" in st.session_state:
                    st.session_state["phone_search_input"] = st.session_state.pop("phone_search_next")
                raw_phone_in = st.text_input(
                    "Nhập số điện thoại khách hàng:", placeholder="Ví dụ: 0901234567 hoặc 0988 111 222",
                    key="phone_search_input", help="Tự động bỏ khoảng trắng và dấu gạch ngang",
                )

                norm_phone = _normalize_phone(raw_phone_in)
                phone_df = st.session_state["phone_directory"]
                if st.session_state.get("phone_flash"):
                    st.success(st.session_state.pop("phone_flash"))

                if not raw_phone_in.strip():
                    st.markdown(
                        f'<div class="empty-state-box">{BUDDY_ART["PHONE_GUY"]}'
                        f'<div><p class="card-title" style="margin-bottom:4px;">Sẵn sàng tra cứu danh bạ CRM</p>'
                        f'<p class="card-sub" style="margin-bottom:6px;">Nhập bất kỳ SĐT 9–11 chữ số nào để kiểm tra trùng lặp hoặc tạo hồ sơ mới. Thử nhanh:</p>'
                        f'<div><span class="sample-pill">0901234567</span><span class="sample-pill">0912345678</span><span class="sample-pill">0987654321</span></div>'
                        f'</div></div>',
                        unsafe_allow_html=True,
                    )
                elif len(norm_phone) < 9 or len(norm_phone) > 11:
                    st.warning("Số điện thoại chưa hợp lệ (cần từ 9 đến 11 chữ số).")
                else:
                    matched = phone_df[phone_df["SDT"].astype(str) == norm_phone]
                    if not matched.empty:
                        row_m = matched.iloc[-1]
                        cid_m_str = str(row_m["CustomerID"]).strip()
                        # Đồng bộ phân khúc thực tế từ bảng RFM nếu khách đã có trong dữ liệu giao dịch
                        rfm_live_match = rfm_df[rfm_df["CustomerID"].astype(str).str.replace(r"\.0$", "", regex=True) == cid_m_str.removesuffix(".0")] if (cid_m_str and rfm_df is not None) else pd.DataFrame()
                        seg_m = str(rfm_live_match.iloc[0]["Segment"]) if not rfm_live_match.empty else str(row_m["PhanKhuc"]).strip()
                        seg_key = seg_m if seg_m in SEG_BUDDIES else "Others"
                        rfm_live_txt = ""
                        if not rfm_live_match.empty:
                            rm = rfm_live_match.iloc[0]
                            rfm_live_txt = (
                                f' · RFM thực tế: <b style="color:#5EEAD4;">{int(rm["Frequency"])} đơn · £{rm["Monetary"]:,.2f} · Điểm {rm["RFM_Score"]}</b>'
                            )
                        st.info(f"✅ **Đã có khách hàng trong hệ thống** với SĐT `{norm_phone}`.")
                        st.markdown(
                            f'<div class="profile-box has-mascot">{buddy_avatar_svg(seg_key, 92)}<div class="profile-main">'
                            f'<div class="profile-top">'
                            f'<span class="profile-id">{row_m["HoTen"]} · {row_m["SDT"]}</span>'
                            f'<span class="seg-badge" style="background:{ALL_SEG_COLORS[seg_key]};">{seg_m or "Khách hàng"}</span>'
                            f'</div>'
                            f'<div class="strat-desc">Email: <b style="color:#F8FAFC;">{row_m["Email"] or "Chưa cập nhật"}</b> · '
                            f'Mã RFM: <b style="color:#F8FAFC;">{cid_m_str or "Chưa liên kết"}</b>{rfm_live_txt} · '
                            f'Ngày tạo: <b style="color:#F8FAFC;">{row_m["NgayTao"]}</b><br>Ghi chú: {row_m["GhiChu"] or "Không có"}</div>'
                            f'</div></div>',
                            unsafe_allow_html=True,
                        )
                        with st.expander("➕ Ghi nhận thêm đơn hàng mới cho khách hàng này vào dữ liệu RFM", expanded=False):
                            with st.form(f"add_order_existing_{norm_phone}", clear_on_submit=True):
                                ao1, ao2, ao3 = st.columns(3)
                                with ao1:
                                    ex_orders = st.number_input("Số đơn thêm:", min_value=1, max_value=30, value=1, step=1)
                                with ao2:
                                    ex_qty = st.number_input("Số lượng / đơn:", min_value=1, max_value=500, value=2, step=1)
                                with ao3:
                                    ex_price = st.number_input("Đơn giá (£):", min_value=0.5, max_value=100000.0, value=35.0, step=5.0)
                                ex_desc = st.text_input("Sản phẩm mua:", value="Đơn hàng mua lại")
                                ex_submit = st.form_submit_button("Cộng dồn đơn vào dữ liệu gốc", use_container_width=True)
                                if ex_submit:
                                    target_cid = cid_m_str or _next_customer_id(df_clean, phone_df)
                                    ex_country = "United Kingdom"
                                    if df_clean is not None and not df_clean.empty:
                                        cm = df_clean[df_clean["CustomerID"].astype(str) == target_cid]
                                        if not cm.empty and "Country" in cm.columns:
                                            ex_country = str(cm.iloc[0]["Country"])
                                        elif "Country" in df_clean.columns:
                                            ex_country = str(df_clean["Country"].mode().iloc[0])
                                    extra_rows = _build_new_tx_rows(df_clean, target_cid, ex_country, ex_desc, ex_orders, ex_qty, ex_price)
                                    cur_added = _load_added_transactions()
                                    _save_added_transactions(pd.concat([cur_added, extra_rows], ignore_index=True))
                                    if not cid_m_str:
                                        upd_p = phone_df.copy()
                                        upd_p.at[matched.index[-1], "CustomerID"] = target_cid
                                        _save_phone_directory(upd_p)
                                    added_val = float(extra_rows["TotalPrice"].sum())
                                    st.session_state["phone_flash"] = (
                                        f"Đã ghi nhận thêm **{int(ex_orders)} đơn hàng (£{added_val:,.2f})** cho **{row_m['HoTen']}** "
                                        f"(Mã KH `{target_cid}`) vào thẳng dữ liệu gốc — toàn bộ biểu đồ & phân khúc RFM đã cập nhật!"
                                    )
                                    st.rerun()
                    else:
                        st.warning(f"🆕 **Chưa có khách hàng** với SĐT `{norm_phone}`. Nhập thông tin và số đơn đã mua, hệ thống tự xếp nhóm:")
                        render_new_customer_form(norm_phone, df_clean, rfm_df)

            st.write("")
            directory_view = _with_live_segment(st.session_state["phone_directory"], rfm_df)
            with glass_card():
                h_l, h_r = st.columns([2, 1])
                with h_l:
                    card_header("Danh bạ khách hàng đã lưu", f"Tổng cộng {len(st.session_state['phone_directory']):,} khách hàng trong hệ thống")
                with h_r:
                    csv_phone = directory_view.to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig")
                    st.download_button("Tải danh bạ SĐT (.csv)", data=csv_phone, file_name="danh_ba_khach_hang_sdt.csv", mime="text/csv", use_container_width=True)
                st.dataframe(
                    directory_view.rename(columns={
                        "SDT": "Số điện thoại", "HoTen": "Họ và tên", "Email": "Email",
                        "CustomerID": "Mã CustomerID", "SoDon": "Số đơn", "PhanKhuc": "Phân khúc", "GhiChu": "Ghi chú", "NgayTao": "Ngày tạo",
                    }),
                    use_container_width=True, hide_index=True,
                )

            st.write("")
            render_customer_edit_card(norm_phone, df_clean, rfm_df)

        with sub_tab_rfm:
            with glass_card():
                card_header("Tra cứu hồ sơ khách hàng (Customer 360°)", "Chọn phân khúc và mã CustomerID để xem điểm R-F-M, biểu đồ Radar và lịch sử mua hàng")
                c_f1, c_f2 = st.columns([1, 1.5])
                with c_f1:
                    seg_filter = st.selectbox("Lọc theo phân khúc:", ["Tất cả"] + SEG_ORDER)
                pool = rfm_df if seg_filter == "Tất cả" else rfm_df[rfm_df["Segment"] == seg_filter]
                cust_list = pool.sort_values("Monetary", ascending=False)["CustomerID"].tolist()
                with c_f2:
                    selected_cid = st.selectbox("Chọn hoặc gõ mã CustomerID:", cust_list)

            if not cust_list:
                st.warning("Không có khách hàng nào khớp với bộ lọc phân khúc hiện tại.")
            else:
                crow = rfm_df[rfm_df["CustomerID"] == selected_cid].iloc[0]
                y2_matches = val_df[val_df["CustomerID"] == selected_cid]
                y2_row = y2_matches.iloc[0] if not y2_matches.empty else pd.Series({"Returned_Y2": 0, "Y2_Monetary": 0.0})
                scolor = ALL_SEG_COLORS.get(crow["Segment"], "#94A3B8")

                st.write("")
                meters_html = (
                    score_dots_html("Recency (R)", crow["R_Score"], "#60A5FA")
                    + score_dots_html("Frequency (F)", crow["F_Score"], "#38BDF8")
                    + score_dots_html("Monetary (M)", crow["M_Score"], "#34D399")
                )
                st.markdown(
                    f'<div class="profile-box has-mascot">{buddy_avatar_svg(crow["Segment"], 92)}<div class="profile-main">'
                    f'<div class="profile-top">'
                    f'<span class="profile-id">Khách hàng #{selected_cid}</span>'
                    f'<span class="seg-badge" style="background:{scolor};">{crow["Segment"]} · RFM {crow["RFM_Score"]}</span>'
                    f'</div>'
                    f'<div class="strat-desc">Chiến lược chăm sóc khuyến nghị: <b style="color:#F8FAFC;">{STRATEGIES.get(crow["Segment"], "Theo dõi thêm chu kỳ mua hàng.")}</b></div>'
                    f'<div class="meter-row">{meters_html}</div>'
                    f'</div></div>',
                    unsafe_allow_html=True,
                )

                ret_lbl = "Đã quay lại" if y2_row["Returned_Y2"] == 1 else "Chưa quay lại"
                ret_fg = "#34D399" if y2_row["Returned_Y2"] == 1 else "#FB7185"
                ret_bg = "rgba(16,185,129,0.16)" if y2_row["Returned_Y2"] == 1 else "rgba(244,63,94,0.16)"
                render_kpi_grid([
                    kpi_card_html("Recency", f"{int(crow['Recency'])} ngày", f"Điểm <b>R = {int(crow['R_Score'])}/5</b>", "clock", "#60A5FA", "rgba(59,130,246,0.16)"),
                    kpi_card_html("Frequency", f"{int(crow['Frequency'])} đơn", f"Điểm <b>F = {int(crow['F_Score'])}/5</b>", "bag", "#38BDF8", "rgba(56,189,248,0.16)"),
                    kpi_card_html("Monetary", f"£{crow['Monetary']:,.0f}", f"Điểm <b>M = {int(crow['M_Score'])}/5</b>", "revenue", "#34D399", "rgba(16,185,129,0.16)"),
                    kpi_card_html("Năm 2", ret_lbl, f"DT Y2: <b>£{y2_row['Y2_Monetary']:,.0f}</b>", "check", ret_fg, ret_bg),
                ])

                r_col, h_col = st.columns([0.95, 1.45])
                with r_col:
                    with glass_card():
                        card_header("Biểu đồ Radar R-F-M", f"KH #{selected_cid} vs. trung bình")
                        avg_r = float(rfm_df["R_Score"].mean())
                        avg_f = float(rfm_df["F_Score"].mean())
                        avg_m = float(rfm_df["M_Score"].mean())
                        cats = ["Recency", "Frequency", "Monetary", "Recency"]
                        fig_radar = go.Figure()
                        fig_radar.add_trace(go.Scatterpolar(
                            r=[avg_r, avg_f, avg_m, avg_r], theta=cats, fill="toself",
                            name="Trung bình", line=dict(color="#64748B", width=1.8, dash="dot"),
                            fillcolor="rgba(148, 163, 184, 0.14)",
                        ))
                        fig_radar.add_trace(go.Scatterpolar(
                            r=[int(crow["R_Score"]), int(crow["F_Score"]), int(crow["M_Score"]), int(crow["R_Score"])],
                            theta=cats, fill="toself", name=f"KH #{selected_cid}",
                            line=dict(color=scolor, width=2.6),
                            fillcolor=SEG_BG.get(crow["Segment"], "rgba(59,130,246,0.22)"),
                        ))
                        fig_radar.update_layout(
                            template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                            font=dict(family="Nunito, sans-serif", color="#FFFFFF", size=13),
                            height=315, margin=dict(l=64, r=64, t=30, b=38),
                            polar=dict(
                                bgcolor="#1B1F56",
                                radialaxis=dict(visible=True, range=[0, 5], tickvals=[1, 2, 3, 4, 5], gridcolor="rgba(148,163,184,0.28)", tickfont=dict(color="#FFFFFF", size=11.5)),
                                angularaxis=dict(rotation=90, gridcolor="rgba(148,163,184,0.28)", tickfont=dict(color="#FFFFFF", size=12.5)),
                            ),
                            legend=dict(orientation="h", y=-0.14, x=0.5, xanchor="center", font=dict(color="#FFFFFF", size=11.5)),
                        )
                        st.plotly_chart(fig_radar, use_container_width=True)

                with h_col:
                    with glass_card():
                        card_header("Lịch sử giao dịch gần nhất", f"Tối đa 20 dòng sạch mới nhất của KH #{selected_cid}")
                        hist = (
                            df_clean[df_clean["CustomerID"] == selected_cid]
                            .sort_values("InvoiceDate", ascending=False)[["InvoiceNo", "InvoiceDate", "StockCode", "Description", "Quantity", "UnitPrice", "TotalPrice"]]
                            .head(20)
                            .rename(columns={
                                "InvoiceNo": "Mã HĐ", "InvoiceDate": "Ngày mua", "StockCode": "Mã SP",
                                "Description": "Sản phẩm", "Quantity": "SL", "UnitPrice": "Đơn giá (£)", "TotalPrice": "Thành tiền (£)",
                            })
                        )
                        st.dataframe(
                            hist, use_container_width=True, hide_index=True, height=315,
                            column_config={
                                "Đơn giá (£)": st.column_config.NumberColumn(format="£%.2f"),
                                "Thành tiền (£)": st.column_config.NumberColumn(format="£%,.2f"),
                            },
                        )


# ==============================================================================
# TAB 5: QUẢN LÝ DỮ LIỆU — CHIA 3 PHẦN (TRÁI: ĐỊNH DẠNG/BẢO VỆ | GIỮA: UPLOAD & LOG | PHẢI: SỨC KHỎE DL)
# ==============================================================================
else:
    col_l, col_c, col_r = st.columns([1.12, 3.6, 1.12], gap="medium")

    with col_l:
        with glass_card():
            st.markdown('<div class="rail-title">Bảo vệ &amp; Kiểm định</div>', unsafe_allow_html=True)
            st.markdown(BUDDY_ART["VAULT_KNIGHT"], unsafe_allow_html=True)
            st.write("")
            st.markdown(
                '<div class="rail-list-item"><div class="rail-list-name">5 Cột bắt buộc</div><div class="rail-list-sub">InvoiceNo, InvoiceDate, Quantity, UnitPrice, CustomerID</div></div>'
                '<div class="rail-list-item"><div class="rail-list-name">Tự nhận diện bảng mã</div><div class="rail-list-sub">Hỗ trợ UTF-8, UTF-8-SIG, CP1252, Latin1</div></div>'
                '<div class="rail-list-item"><div class="rail-list-name">Chống lỗi an toàn</div><div class="rail-list-sub">Bắt lỗi file rỗng, ZIP hỏng &amp; sai ngày giờ</div></div>',
                unsafe_allow_html=True,
            )

    with col_r:
        with glass_card():
            st.markdown('<div class="rail-title">Sức khỏe Tập tin</div>', unsafe_allow_html=True)
            if df_clean is not None and raw_rows:
                rem = max(0, int(raw_rows) - len(df_clean))
                kp = len(df_clean) / max(raw_rows, 1) * 100
                st.markdown(
                    f'<div class="gf-bar-track" style="height:16px;"><div class="gf-bar-fill" style="width:{kp:.1f}%;background:#34D399;"></div></div>'
                    f'<div class="rail-stat-grid">'
                    f'<div class="rail-stat-box"><div class="rail-stat-lbl">Tỷ lệ sạch</div><div class="rail-stat-val" style="color:#5EEAD4;">{kp:.1f}%</div></div>'
                    f'<div class="rail-stat-box"><div class="rail-stat-lbl">Đã lọc bỏ</div><div class="rail-stat-val" style="color:#FBBF24;">{rem:,}</div></div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
                excel_t5 = build_excel_report(raw_rows, df_clean, log_df, rfm_df, val_df)
                st.download_button(
                    "Tải Báo cáo (.xlsx)",
                    data=excel_t5,
                    file_name="Bao_Cao_Tong_Hop_RFM_Nhom07.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True,
                    key="dl_excel_tab5_right",
                )
            else:
                st.caption("Chưa có dữ liệu đang nạp.")

    with col_c:
        clean_art = clean_note = ""
        if df_clean is not None and raw_rows and log_df is not None:
            rem_pct = len(df_clean) / max(raw_rows, 1) * 100
            clean_art = brick_towers_svg(
                [("Dữ liệu gốc", 100, "100%", "#8E9AE0"), ("Còn lại", rem_pct, f"{rem_pct:.1f}%", "#34D399"), ("Đã lọc", 100 - rem_pct, f"{100 - rem_pct:.1f}%", "#F59E0B")],
                unit=10, alt="Tỷ lệ dữ liệu còn lại sau làm sạch",
            )
            clean_note = "Tỷ lệ dòng dữ liệu, mỗi viên gạch khoảng 10%"
        st.markdown(
            section_banner_html(
                "Quản lý nguồn và chất lượng dữ liệu",
                "Tải lên tập giao dịch mới. Hệ thống tự kiểm tra định dạng, bảng mã, cột bắt buộc và ghi lại từng bước làm sạch.",
                clean_art,
                note=clean_note,
                tags=["Hỗ trợ CSV / XLSX / ZIP", "Tự nhận diện bảng mã", "Nhật ký kiểm toán tự động"],
            ),
            unsafe_allow_html=True,
        )

        if df_clean is not None and raw_rows:
            removed_rows = max(0, int(raw_rows) - len(df_clean))
            keep_pct = len(df_clean) / max(raw_rows, 1) * 100
            render_kpi_grid([
                kpi_card_html("Tổng dòng nguồn", f"{raw_rows:,}", f"Tệp: <b>{active_source or 'N/A'}</b>", "data", "#60A5FA", "rgba(59,130,246,0.16)"),
                kpi_card_html("Nhiễu đã lọc bỏ", f"{removed_rows:,}", f"Chiếm <b>{100 - keep_pct:.1f}%</b> dữ liệu thô", "filter", "#FBBF24", "rgba(245,158,11,0.16)"),
                kpi_card_html("Tỷ lệ dữ liệu sạch", f"{keep_pct:.1f}%", f"Đạt chuẩn: <b>{len(df_clean):,} dòng</b>", "shield", "#34D399", "rgba(16,185,129,0.16)"),
            ], cols=3)

        with glass_card():
            card_header_with_svg(UPLOAD_WELCOME_SVG, "Thay đổi hoặc khôi phục nguồn dữ liệu", "Tải lên bộ dữ liệu khác (CSV / XLSX / ZIP) hoặc khôi phục bộ dữ liệu mặc định trên server")
            if active_source and df_clean is not None:
                st.success(f"Đang sử dụng: **`{active_source}`** — {len(df_clean):,} dòng sạch / {raw_rows:,} dòng gốc ({len(df_clean)/raw_rows*100:.1f}%)")
            if added_tx_count > 0:
                st.info(f"✨ Đang gộp thêm **{added_tx_count:,} dòng giao dịch mới** (từ khách hàng thêm trực tiếp trên web) vào tập dữ liệu hiện tại.")
                ax1, ax2 = st.columns([1.4, 1])
                with ax1:
                    merged_csv = df_clean.to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig")
                    st.download_button(
                        f"Tải dữ liệu sạch đã gộp ({len(df_clean):,} dòng .csv)",
                        data=merged_csv,
                        file_name="du_lieu_rfm_da_gop_kh_moi.csv",
                        mime="text/csv",
                        use_container_width=True,
                        key="dl_merged_df_tab5",
                    )
                with ax2:
                    if st.button("Xóa các giao dịch thêm tay", key="clear_added_tx_btn", use_container_width=True, type="secondary"):
                        _clear_added_transactions()
                        st.rerun()

            new_up = st.file_uploader("Tải lên file mới (CSV / XLSX / ZIP):", type=["csv", "xlsx", "xls", "zip"], key="tab5_up")
            col_b1, col_b2 = st.columns([1, 2.5])
            if new_up is not None and col_b1.button("Áp dụng dữ liệu mới", type="primary"):
                try:
                    b_val = new_up.getvalue()
                    _ = load_and_clean_from_bytes(b_val, new_up.name)
                    st.session_state["custom_file_bytes"] = b_val
                    st.session_state["custom_file_name"] = new_up.name
                    st.rerun()
                except Exception as exc:
                    st.error(f"File không hợp lệ, chưa áp dụng: {exc}")
            if st.session_state["custom_file_bytes"] is not None and col_b2.button("Khôi phục dữ liệu mặc định", type="secondary"):
                st.session_state["custom_file_bytes"] = None
                st.session_state["custom_file_name"] = None
                st.rerun()

        if df_clean is not None:
            st.write("")
            with glass_card():
                t1, t2 = st.tabs(["Nhật ký làm sạch", "Xem trước 20 dòng sạch"])
                with t1:
                    st.dataframe(log_df, use_container_width=True, hide_index=True)
                with t2:
                    st.dataframe(df_clean.head(20), use_container_width=True, hide_index=True)

st.write("")
nt_spacer, nt_btn = st.columns([6.0, 0.58], vertical_alignment="center")
with nt_btn:
    st.markdown('<div class="next-tab-circle-marker"></div>', unsafe_allow_html=True)
    if st.button("​", key="next_tab_bottom_btn", help=f"Chuyển sang tab sau: {next_page_label}", type="secondary"):
        st.session_state["selected_page"] = next_page_key
        st.rerun()

parade = "".join(buddy_svg_group(seg, 50 + i * 88, 126, 0.86, delay=i * 0.3) for i, seg in enumerate(SEG_ORDER + ["Others"]))
st.markdown(
    f'<div class="footer-parade"><svg viewBox="0 -16 540 144" aria-hidden="true" xmlns="http://www.w3.org/2000/svg">{parade}</svg></div>'
    '<div class="crm-footer">'
    '<span><b>RFM Enterprise CRM</b>, đồ án Lập trình căn bản Python</span>'
    '<span>Nhóm 07, Khoa Kinh tế, HCM-UTE</span>'
    '</div>',
    unsafe_allow_html=True,
)
