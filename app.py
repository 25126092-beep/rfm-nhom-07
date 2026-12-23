import base64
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
    page_title="RFM Enterprise CRM • Nhóm 07",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Bật giao diện tối của Streamlit để bảng dữ liệu, ô chọn và ô nhập cùng tông với trang
if st.get_option("theme.base") != "dark":
    try:
        for _opt, _val in {
            "theme.base": "dark",
            "theme.primaryColor": "#FFC93C",
            "theme.backgroundColor": "#10183A",
            "theme.secondaryBackgroundColor": "#18214A",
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


BRAND_LOGO_SVG = (
    '<svg width="44" height="44" viewBox="0 0 44 44" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<defs>'
    '<linearGradient id="rbxLogoBg" x1="0" y1="0" x2="44" y2="44" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#3B82F6"/><stop offset="55%" stop-color="#6366F1"/><stop offset="100%" stop-color="#06B6D4"/>'
    '</linearGradient>'
    '<linearGradient id="rbxTiltSq" x1="10" y1="8" x2="34" y2="36" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#FFFFFF"/><stop offset="100%" stop-color="#BAE6FD"/>'
    '</linearGradient>'
    '</defs>'
    '<rect width="44" height="44" rx="13" fill="url(#rbxLogoBg)"/>'
    '<rect x="1" y="1" width="42" height="42" rx="12" stroke="#FFFFFF" stroke-opacity="0.25" stroke-width="1"/>'
    '<g transform="rotate(14 22 22)">'
    '<rect x="9.5" y="9.5" width="25" height="25" rx="5.5" fill="url(#rbxTiltSq)"/>'
    '<rect x="17.5" y="17.5" width="9" height="9" rx="2" fill="#1E3A8A"/>'
    '</g>'
    '<circle cx="35.5" cy="9.5" r="3" fill="#FDE047" stroke="#0F172A" stroke-width="1.2"/>'
    '</svg>'
)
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

# ==============================================================================
# BỘ HÌNH MINH HỌA PHONG CÁCH ROBLOX (BLOCKY AVATARS, STUDS, VIP CROWN, ROBUX)
# ==============================================================================

ROBLOX_SQUAD_BANNER_SVG = (
    '<svg viewBox="0 0 430 148" fill="none" xmlns="http://www.w3.org/2000/svg" style="width:100%;max-width:430px;height:auto;display:block;">'
    '<defs>'
    '<linearGradient id="rbxSqBg" x1="0" y1="0" x2="430" y2="148" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#131F36"/><stop offset="100%" stop-color="#0B1222"/>'
    '</linearGradient>'
    '</defs>'
    '<rect x="2" y="2" width="426" height="144" rx="18" fill="url(#rbxSqBg)" stroke="#334155" stroke-opacity="0.7"/>'
    '<text x="18" y="22" fill="#BAE6FD" font-size="8.8" font-family="Nunito,sans-serif" font-weight="600">BIỆT ĐỘI 5 PHÂN KHÚC KHÁCH HÀNG · RFM SQUAD</text>'
    # Stud baseplate
    '<rect x="16" y="114" width="398" height="12" rx="4" fill="#1E293B" stroke="#334155"/>'
    # 1. Champions (Blue + Crown)
    '<g transform="translate(26,32)">'
    '<rect x="14" y="54" width="12" height="26" rx="3" fill="#1E3A8A"/><rect x="28" y="54" width="12" height="26" rx="3" fill="#1E3A8A"/>'
    '<rect x="11" y="30" width="32" height="26" rx="5" fill="#3B82F6"/>'
    '<rect x="2" y="32" width="8" height="22" rx="3" fill="#60A5FA"/><rect x="44" y="32" width="8" height="22" rx="3" fill="#60A5FA"/>'
    '<rect x="15" y="10" width="24" height="20" rx="6" fill="#FDE047"/>'
    '<circle cx="22" cy="18" r="1.8" fill="#0F172A"/><circle cx="32" cy="18" r="1.8" fill="#0F172A"/>'
    '<path d="M23 24 Q27 27 31 24" stroke="#0F172A" stroke-width="1.5" stroke-linecap="round"/>'
    '<path d="M16 11 L19 2 L24 7 L27 0 L30 7 L35 2 L38 11 Z" fill="#FBBF24"/>'
    '<text x="27" y="106" text-anchor="middle" fill="#93C5FD" font-size="8.2" font-family="Nunito,sans-serif" font-weight="600">Champions</text>'
    '</g>'
    # 2. Loyal Customers (Cyan + Star)
    '<g transform="translate(106,32)">'
    '<rect x="14" y="54" width="12" height="26" rx="3" fill="#0C4A6E"/><rect x="28" y="54" width="12" height="26" rx="3" fill="#0C4A6E"/>'
    '<rect x="11" y="30" width="32" height="26" rx="5" fill="#38BDF8"/>'
    '<rect x="2" y="32" width="8" height="22" rx="3" fill="#7DD3FC"/><rect x="44" y="32" width="8" height="22" rx="3" fill="#7DD3FC"/>'
    '<rect x="15" y="10" width="24" height="20" rx="6" fill="#FDE68A"/>'
    '<circle cx="22" cy="18" r="1.8" fill="#0F172A"/><circle cx="32" cy="18" r="1.8" fill="#0F172A"/>'
    '<path d="M23 24 Q27 27 31 24" stroke="#0F172A" stroke-width="1.5" stroke-linecap="round"/>'
    '<polygon points="27,36 29,41 34,41.5 30,45 31,50 27,47.5 23,50 24,45 20,41.5 25,41" fill="#FFFFFF"/>'
    '<text x="27" y="106" text-anchor="middle" fill="#7DD3FC" font-size="8.2" font-family="Nunito,sans-serif" font-weight="600">Loyal</text>'
    '</g>'
    # 3. Potential Loyalists (Emerald + Cap)
    '<g transform="translate(186,32)">'
    '<rect x="14" y="54" width="12" height="26" rx="3" fill="#065F46"/><rect x="28" y="54" width="12" height="26" rx="3" fill="#065F46"/>'
    '<rect x="11" y="30" width="32" height="26" rx="5" fill="#10B981"/>'
    '<rect x="2" y="32" width="8" height="22" rx="3" fill="#34D399"/><rect x="44" y="24" width="8" height="22" rx="3" fill="#34D399"/>'
    '<rect x="15" y="10" width="24" height="20" rx="6" fill="#FDE047"/>'
    '<rect x="14" y="6" width="26" height="6" rx="3" fill="#059669"/><rect x="30" y="9" width="13" height="3.5" rx="1.5" fill="#34D399"/>'
    '<circle cx="22" cy="19" r="1.8" fill="#0F172A"/><circle cx="32" cy="19" r="1.8" fill="#0F172A"/>'
    '<path d="M23 25 Q27 28 31 25" stroke="#0F172A" stroke-width="1.5" stroke-linecap="round"/>'
    '<text x="27" y="106" text-anchor="middle" fill="#6EE7B7" font-size="8.2" font-family="Nunito,sans-serif" font-weight="600">Potential</text>'
    '</g>'
    # 4. At Risk (Amber + Warning)
    '<g transform="translate(266,32)">'
    '<rect x="14" y="54" width="12" height="26" rx="3" fill="#78350F"/><rect x="28" y="54" width="12" height="26" rx="3" fill="#78350F"/>'
    '<rect x="11" y="30" width="32" height="26" rx="5" fill="#F59E0B"/>'
    '<rect x="2" y="32" width="8" height="22" rx="3" fill="#FBBF24"/><rect x="44" y="32" width="8" height="22" rx="3" fill="#FBBF24"/>'
    '<rect x="15" y="10" width="24" height="20" rx="6" fill="#FDE68A"/>'
    '<circle cx="22" cy="18" r="1.8" fill="#0F172A"/><circle cx="32" cy="18" r="1.8" fill="#0F172A"/>'
    '<line x1="23" y1="25" x2="31" y2="25" stroke="#0F172A" stroke-width="1.6" stroke-linecap="round"/>'
    '<circle cx="43" cy="10" r="6.5" fill="#F59E0B"/><text x="41.2" y="13" fill="#0F172A" font-size="9" font-family="Nunito,sans-serif" font-weight="800">!</text>'
    '<text x="27" y="106" text-anchor="middle" fill="#FCD34D" font-size="8.2" font-family="Nunito,sans-serif" font-weight="600">At Risk</text>'
    '</g>'
    # 5. Lost Customers (Rose + Zzz)
    '<g transform="translate(346,32)">'
    '<rect x="14" y="54" width="12" height="26" rx="3" fill="#881337"/><rect x="28" y="54" width="12" height="26" rx="3" fill="#881337"/>'
    '<rect x="11" y="30" width="32" height="26" rx="5" fill="#F43F5E" fill-opacity="0.85"/>'
    '<rect x="2" y="32" width="8" height="22" rx="3" fill="#FB7185"/><rect x="44" y="32" width="8" height="22" rx="3" fill="#FB7185"/>'
    '<rect x="15" y="10" width="24" height="20" rx="6" fill="#E2E8F0"/>'
    '<line x1="20" y1="18" x2="24" y2="18" stroke="#0F172A" stroke-width="1.8" stroke-linecap="round"/>'
    '<line x1="30" y1="18" x2="34" y2="18" stroke="#0F172A" stroke-width="1.8" stroke-linecap="round"/>'
    '<circle cx="27" cy="24.5" r="2" fill="#0F172A"/>'
    '<text x="38" y="10" fill="#FDA4AF" font-size="8" font-family="Nunito,sans-serif" font-weight="700">Zzz</text>'
    '<text x="27" y="106" text-anchor="middle" fill="#FDA4AF" font-size="8.2" font-family="Nunito,sans-serif" font-weight="600">Lost</text>'
    '</g>'
    '</svg>'
)

ROBLOX_SEG_AVATARS = {
    "Champions": (
        '<svg width="40" height="40" viewBox="0 0 40 40" fill="none" xmlns="http://www.w3.org/2000/svg" style="flex-shrink:0;">'
        '<rect x="1" y="1" width="38" height="38" rx="11" fill="#1E3A8A" fill-opacity="0.45" stroke="#3B82F6" stroke-opacity="0.6"/>'
        '<rect x="11" y="28" width="18" height="9" rx="3" fill="#3B82F6"/>'
        '<rect x="12" y="12" width="16" height="15" rx="4.5" fill="#FDE047" stroke="#0F172A" stroke-width="1.2"/>'
        '<path d="M12 13 L14.5 5.5 L18 9.5 L20 4.5 L22 9.5 L25.5 5.5 L28 13 Z" fill="#FBBF24" stroke="#0F172A" stroke-width="1"/>'
        '<circle cx="17" cy="18.5" r="1.5" fill="#0F172A"/><circle cx="23" cy="18.5" r="1.5" fill="#0F172A"/>'
        '<path d="M17.5 23 Q20 25 22.5 23" stroke="#0F172A" stroke-width="1.4" stroke-linecap="round"/>'
        '</svg>'
    ),
    "Loyal Customers": (
        '<svg width="40" height="40" viewBox="0 0 40 40" fill="none" xmlns="http://www.w3.org/2000/svg" style="flex-shrink:0;">'
        '<rect x="1" y="1" width="38" height="38" rx="11" fill="#0C4A6E" fill-opacity="0.45" stroke="#38BDF8" stroke-opacity="0.6"/>'
        '<rect x="11" y="28" width="18" height="9" rx="3" fill="#38BDF8"/>'
        '<rect x="12" y="11" width="16" height="16" rx="4.5" fill="#FDE68A" stroke="#0F172A" stroke-width="1.2"/>'
        '<rect x="13.5" y="14.5" width="13" height="5" rx="2" fill="#0F172A" stroke="#38BDF8" stroke-width="0.9"/>'
        '<path d="M17.5 23 Q20 25.2 22.5 23" stroke="#0F172A" stroke-width="1.4" stroke-linecap="round"/>'
        '<circle cx="31" cy="9" r="3.5" fill="#38BDF8"/>'
        '</svg>'
    ),
    "Potential Loyalists": (
        '<svg width="40" height="40" viewBox="0 0 40 40" fill="none" xmlns="http://www.w3.org/2000/svg" style="flex-shrink:0;">'
        '<rect x="1" y="1" width="38" height="38" rx="11" fill="#064E3B" fill-opacity="0.45" stroke="#10B981" stroke-opacity="0.6"/>'
        '<rect x="11" y="28" width="18" height="9" rx="3" fill="#10B981"/>'
        '<rect x="12" y="12" width="16" height="15" rx="4.5" fill="#FDE047" stroke="#0F172A" stroke-width="1.2"/>'
        '<rect x="11" y="8" width="18" height="5.5" rx="2.5" fill="#059669"/><rect x="22" y="10.5" width="9" height="2.8" rx="1.2" fill="#34D399"/>'
        '<circle cx="17" cy="18.5" r="1.5" fill="#0F172A"/><circle cx="23" cy="18.5" r="1.5" fill="#0F172A"/>'
        '<path d="M17.5 23 Q20 25 22.5 23" stroke="#0F172A" stroke-width="1.4" stroke-linecap="round"/>'
        '</svg>'
    ),
    "At Risk": (
        '<svg width="40" height="40" viewBox="0 0 40 40" fill="none" xmlns="http://www.w3.org/2000/svg" style="flex-shrink:0;">'
        '<rect x="1" y="1" width="38" height="38" rx="11" fill="#78350F" fill-opacity="0.42" stroke="#F59E0B" stroke-opacity="0.6"/>'
        '<rect x="11" y="28" width="18" height="9" rx="3" fill="#F59E0B"/>'
        '<rect x="12" y="12" width="16" height="15" rx="4.5" fill="#FDE68A" stroke="#0F172A" stroke-width="1.2"/>'
        '<circle cx="17" cy="18" r="1.5" fill="#0F172A"/><circle cx="23" cy="18" r="1.5" fill="#0F172A"/>'
        '<line x1="17" y1="23" x2="23" y2="23" stroke="#0F172A" stroke-width="1.5" stroke-linecap="round"/>'
        '<circle cx="31" cy="10" r="5" fill="#F59E0B"/><text x="29.6" y="12.8" fill="#0F172A" font-size="7.5" font-family="Nunito,sans-serif" font-weight="800">!</text>'
        '</svg>'
    ),
    "Lost Customers": (
        '<svg width="40" height="40" viewBox="0 0 40 40" fill="none" xmlns="http://www.w3.org/2000/svg" style="flex-shrink:0;">'
        '<rect x="1" y="1" width="38" height="38" rx="11" fill="#881337" fill-opacity="0.42" stroke="#F43F5E" stroke-opacity="0.6"/>'
        '<rect x="11" y="28" width="18" height="9" rx="3" fill="#F43F5E"/>'
        '<rect x="12" y="12" width="16" height="15" rx="4.5" fill="#E2E8F0" stroke="#0F172A" stroke-width="1.2"/>'
        '<line x1="15.5" y1="18" x2="18.5" y2="18" stroke="#0F172A" stroke-width="1.5" stroke-linecap="round"/>'
        '<line x1="21.5" y1="18" x2="24.5" y2="18" stroke="#0F172A" stroke-width="1.5" stroke-linecap="round"/>'
        '<circle cx="20" cy="22.8" r="1.6" fill="#0F172A"/>'
        '<text x="26" y="11" fill="#FDA4AF" font-size="7" font-family="Nunito,sans-serif" font-weight="700">Zzz</text>'
        '</svg>'
    ),
    "Others": (
        '<svg width="40" height="40" viewBox="0 0 40 40" fill="none" xmlns="http://www.w3.org/2000/svg" style="flex-shrink:0;">'
        '<rect x="1" y="1" width="38" height="38" rx="11" fill="#1E293B" stroke="#94A3B8" stroke-opacity="0.5"/>'
        '<rect x="11" y="28" width="18" height="9" rx="3" fill="#64748B"/>'
        '<rect x="12" y="12" width="16" height="15" rx="4.5" fill="#CBD5E1" stroke="#0F172A" stroke-width="1.2"/>'
        '<circle cx="17" cy="18.5" r="1.4" fill="#0F172A"/><circle cx="23" cy="18.5" r="1.4" fill="#0F172A"/>'
        '<line x1="17.5" y1="23" x2="22.5" y2="23" stroke="#0F172A" stroke-width="1.4" stroke-linecap="round"/>'
        '</svg>'
    ),
}

ROBLOX_MARKET_SVG = (
    '<svg width="68" height="68" viewBox="0 0 68 68" fill="none" xmlns="http://www.w3.org/2000/svg" style="flex-shrink:0;">'
    '<defs><linearGradient id="rbxMkBg" x1="0" y1="0" x2="68" y2="68" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#38BDF8" stop-opacity="0.28"/><stop offset="100%" stop-color="#6366F1" stop-opacity="0.2"/>'
    '</linearGradient></defs>'
    '<rect x="2" y="2" width="64" height="64" rx="18" fill="url(#rbxMkBg)" stroke="#7DD3FC" stroke-opacity="0.48" stroke-width="1.3"/>'
    # Blocky Builder Avatar + Globe
    '<circle cx="48" cy="22" r="10" fill="#0F172A" stroke="#5EEAD4" stroke-width="1.6"/>'
    '<ellipse cx="48" cy="22" rx="4.5" ry="10" stroke="#5EEAD4" stroke-width="1.2"/>'
    '<line x1="38" y1="22" x2="58" y2="22" stroke="#5EEAD4" stroke-width="1.2"/>'
    '<rect x="14" y="42" width="22" height="18" rx="4" fill="#3B82F6" stroke="#0F172A" stroke-width="1.4"/>'
    '<rect x="16" y="24" width="18" height="17" rx="5" fill="#FDE047" stroke="#0F172A" stroke-width="1.4"/>'
    '<path d="M13 25 C13 17 37 17 37 25 Z" fill="#F59E0B" stroke="#0F172A" stroke-width="1.3"/>'
    '<rect x="11" y="24" width="28" height="3.5" rx="1.7" fill="#FBBF24"/>'
    '<circle cx="22" cy="31" r="1.6" fill="#0F172A"/><circle cx="28" cy="31" r="1.6" fill="#0F172A"/>'
    '<path d="M22 36 Q25 38.5 28 36" stroke="#0F172A" stroke-width="1.4" stroke-linecap="round"/>'
    '</svg>'
)

ROBLOX_SHOP_SVG = (
    '<svg width="68" height="68" viewBox="0 0 68 68" fill="none" xmlns="http://www.w3.org/2000/svg" style="flex-shrink:0;">'
    '<defs><linearGradient id="rbxShBg" x1="0" y1="0" x2="68" y2="68" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#818CF8" stop-opacity="0.28"/><stop offset="100%" stop-color="#34D399" stop-opacity="0.2"/>'
    '</linearGradient></defs>'
    '<rect x="2" y="2" width="64" height="64" rx="18" fill="url(#rbxShBg)" stroke="#A5B4FC" stroke-opacity="0.48" stroke-width="1.3"/>'
    # Blocky Roblox Gift Crate + Avatar
    '<rect x="35" y="34" width="22" height="22" rx="5" fill="#F59E0B" stroke="#0F172A" stroke-width="1.4"/>'
    '<line x1="46" y1="34" x2="46" y2="56" stroke="#FEF08A" stroke-width="3"/>'
    '<line x1="35" y1="45" x2="57" y2="45" stroke="#FEF08A" stroke-width="3"/>'
    '<rect x="11" y="40" width="22" height="19" rx="4" fill="#10B981" stroke="#0F172A" stroke-width="1.4"/>'
    '<rect x="13" y="21" width="18" height="18" rx="5" fill="#FDE68A" stroke="#0F172A" stroke-width="1.4"/>'
    '<circle cx="19" cy="29" r="1.6" fill="#0F172A"/><circle cx="25" cy="29" r="1.6" fill="#0F172A"/>'
    '<path d="M19 34 Q22 36.5 25 34" stroke="#0F172A" stroke-width="1.4" stroke-linecap="round"/>'
    '<polygon points="48,12 54,16 54,23 48,27 42,23 42,16" fill="#FDE047" stroke="#0F172A" stroke-width="1.2"/>'
    '</svg>'
)

ROBLOX_RFM_BASEPLATE_SVG = (
    '<svg viewBox="0 0 240 138" fill="none" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;">'
    '<defs><linearGradient id="rbxBpBg" x1="0" y1="0" x2="240" y2="138" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#172554" stop-opacity="0.72"/><stop offset="100%" stop-color="#0B1222"/>'
    '</linearGradient></defs>'
    '<rect x="2" y="2" width="236" height="134" rx="16" fill="url(#rbxBpBg)" stroke="#60A5FA" stroke-opacity="0.38"/>'
    '<text x="16" y="22" fill="#BAE6FD" font-size="8.4" font-family="Nunito,sans-serif" font-weight="600">MÔ HÌNH PHÂN KHÚC RFM</text>'
    # Studded tile floor
    '<rect x="16" y="102" width="208" height="16" rx="5" fill="#1E293B" stroke="#3B82F6" stroke-opacity="0.45"/>'
    '<rect x="26" y="98" width="12" height="4" rx="1.5" fill="#3B82F6"/><rect x="52" y="98" width="12" height="4" rx="1.5" fill="#38BDF8"/>'
    '<rect x="78" y="98" width="12" height="4" rx="1.5" fill="#10B981"/><rect x="104" y="98" width="12" height="4" rx="1.5" fill="#3B82F6"/>'
    '<rect x="130" y="98" width="12" height="4" rx="1.5" fill="#F59E0B"/><rect x="156" y="98" width="12" height="4" rx="1.5" fill="#F43F5E"/>'
    '<rect x="182" y="98" width="12" height="4" rx="1.5" fill="#818CF8"/><rect x="206" y="98" width="10" height="4" rx="1.5" fill="#5EEAD4"/>'
    # 3 Mini Blocky Characters on studs
    # Left (Green Potential)
    '<rect x="34" y="76" width="8" height="22" rx="2" fill="#065F46"/><rect x="44" y="76" width="8" height="22" rx="2" fill="#065F46"/>'
    '<rect x="32" y="56" width="22" height="22" rx="4" fill="#10B981"/>'
    '<rect x="35" y="40" width="16" height="15" rx="4" fill="#FDE047"/>'
    '<circle cx="40" cy="46" r="1.4" fill="#0F172A"/><circle cx="46" cy="46" r="1.4" fill="#0F172A"/>'
    # Center (Blue Crowned Champion)
    '<rect x="106" y="72" width="10" height="26" rx="2.5" fill="#1E3A8A"/><rect x="118" y="72" width="10" height="26" rx="2.5" fill="#1E3A8A"/>'
    '<rect x="103" y="48" width="28" height="26" rx="5" fill="#3B82F6"/>'
    '<rect x="107" y="31" width="20" height="17" rx="5" fill="#FDE047"/>'
    '<path d="M107 32 L110 24 L114 28 L117 22 L120 28 L124 24 L127 32 Z" fill="#FBBF24"/>'
    '<circle cx="113" cy="38" r="1.6" fill="#0F172A"/><circle cx="121" cy="38" r="1.6" fill="#0F172A"/>'
    # Right (Amber At Risk)
    '<rect x="176" y="76" width="8" height="22" rx="2" fill="#78350F"/><rect x="186" y="76" width="8" height="22" rx="2" fill="#78350F"/>'
    '<rect x="174" y="56" width="22" height="22" rx="4" fill="#F59E0B"/>'
    '<rect x="177" y="40" width="16" height="15" rx="4" fill="#FDE68A"/>'
    '<circle cx="182" cy="46" r="1.4" fill="#0F172A"/><circle cx="188" cy="46" r="1.4" fill="#0F172A"/>'
    '</svg>'
)

ROBLOX_VALIDATION_SVG = (
    '<svg viewBox="0 0 240 144" fill="none" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;">'
    '<defs><linearGradient id="rbxValBg" x1="0" y1="0" x2="240" y2="144" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#064E3B" stop-opacity="0.5"/><stop offset="100%" stop-color="#0B1222"/>'
    '</linearGradient></defs>'
    '<rect x="2" y="2" width="236" height="140" rx="16" fill="url(#rbxValBg)" stroke="#34D399" stroke-opacity="0.4"/>'
    '<text x="16" y="22" fill="#A7F3D0" font-size="8.2" font-family="Nunito,sans-serif" font-weight="600">KIỂM CHỨNG THỰC NGHIỆM NĂM 2</text>'
    # Mini ROC board on right
    '<rect x="114" y="34" width="110" height="86" rx="12" fill="#090F1E" stroke="#34D399" stroke-opacity="0.45"/>'
    '<line x1="126" y1="106" x2="212" y2="106" stroke="#334155"/><line x1="126" y1="48" x2="126" y2="106" stroke="#334155"/>'
    '<line x1="126" y1="106" x2="212" y2="48" stroke="#64748B" stroke-dasharray="3 3"/>'
    '<path d="M126 106 C138 64 170 52 212 48" stroke="#34D399" stroke-width="2.5" stroke-linecap="round"/>'
    '<circle cx="158" cy="64" r="4" fill="#34D399"/>'
    '<text x="150" y="96" fill="#6EE7B7" font-size="9" font-family="Nunito,sans-serif" font-weight="700">AUC 0.78</text>'
    # Roblox Scientist Avatar (white coat + glasses) pointing right
    '<rect x="44" y="96" width="12" height="28" rx="3" fill="#1E293B"/><rect x="58" y="96" width="12" height="28" rx="3" fill="#1E293B"/>'
    '<rect x="40" y="66" width="34" height="32" rx="5" fill="#F8FAFC" stroke="#0F172A" stroke-width="1.4"/>'
    '<rect x="53" y="68" width="8" height="26" rx="2" fill="#38BDF8"/>'
    '<rect x="29" y="68" width="10" height="26" rx="3" fill="#E2E8F0" stroke="#0F172A" stroke-width="1.2"/>'
    '<g transform="rotate(-40 82 76)"><rect x="74" y="68" width="10" height="28" rx="3" fill="#E2E8F0" stroke="#0F172A" stroke-width="1.2"/></g>'
    '<rect x="45" y="42" width="24" height="22" rx="6" fill="#FDE047" stroke="#0F172A" stroke-width="1.5"/>'
    '<rect x="48" y="49" width="7" height="5" rx="1.5" fill="#0F172A" stroke="#38BDF8" stroke-width="0.9"/>'
    '<rect x="59" y="49" width="7" height="5" rx="1.5" fill="#0F172A" stroke="#38BDF8" stroke-width="0.9"/>'
    '<line x1="55" y1="51.5" x2="59" y2="51.5" stroke="#38BDF8" stroke-width="1"/>'
    '<path d="M53 59 Q57 62 61 59" stroke="#0F172A" stroke-width="1.4" stroke-linecap="round"/>'
    '</svg>'
)

ROBLOX_CRM_AGENT_SVG = (
    '<svg viewBox="0 0 240 144" fill="none" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;">'
    '<defs><linearGradient id="rbxCrmBg" x1="0" y1="0" x2="240" y2="144" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#312E81" stop-opacity="0.58"/><stop offset="100%" stop-color="#0B1222"/>'
    '</linearGradient></defs>'
    '<rect x="2" y="2" width="236" height="140" rx="16" fill="url(#rbxCrmBg)" stroke="#818CF8" stroke-opacity="0.4"/>'
    '<text x="16" y="22" fill="#E0E7FF" font-size="8.2" font-family="Nunito,sans-serif" font-weight="600">HỖ TRỢ CSKH · CUSTOMER 360°</text>'
    # Roblox Agent with Headset
    '<rect x="34" y="84" width="38" height="36" rx="6" fill="#6366F1" stroke="#0F172A" stroke-width="1.5"/>'
    '<rect x="40" y="54" width="26" height="27" rx="7" fill="#FDE68A" stroke="#0F172A" stroke-width="1.5"/>'
    '<path d="M38 66 C38 46 68 46 68 66" stroke="#38BDF8" stroke-width="3" fill="none"/>'
    '<rect x="34" y="61" width="6" height="11" rx="3" fill="#38BDF8"/><rect x="66" y="61" width="6" height="11" rx="3" fill="#38BDF8"/>'
    '<path d="M68 70 Q64 76 56 76" stroke="#7DD3FC" stroke-width="1.6" fill="none"/>'
    '<circle cx="48" cy="65" r="1.8" fill="#0F172A"/><circle cx="58" cy="65" r="1.8" fill="#0F172A"/>'
    '<path d="M49 73 Q53 76 57 73" stroke="#0F172A" stroke-width="1.5" stroke-linecap="round"/>'
    # Customer 360 card on right
    '<rect x="92" y="40" width="132" height="82" rx="13" fill="#090F1E" stroke="#60A5FA" stroke-opacity="0.5"/>'
    '<rect x="104" y="52" width="24" height="24" rx="7" fill="#1E3A8A"/>'
    '<rect x="110" y="57" width="12" height="11" rx="3" fill="#FDE047"/>'
    '<text x="136" y="62" fill="#F8FAFC" font-size="9" font-family="Nunito,sans-serif" font-weight="600">KH #18102</text>'
    '<text x="136" y="74" fill="#5EEAD4" font-size="7.6" font-family="Nunito,sans-serif">VIP • 5-5-5</text>'
    '<rect x="104" y="86" width="108" height="8" rx="4" fill="#1E293B"/><rect x="104" y="86" width="88" height="8" rx="4" fill="#38BDF8"/>'
    '<rect x="104" y="102" width="108" height="8" rx="4" fill="#1E293B"/><rect x="104" y="102" width="96" height="8" rx="4" fill="#34D399"/>'
    '</svg>'
)

ROBLOX_VIP_PODIUM_SVG = (
    '<svg viewBox="0 0 240 138" fill="none" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;">'
    '<defs><linearGradient id="rbxPodBg" x1="0" y1="0" x2="240" y2="138" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#78350F" stop-opacity="0.46"/><stop offset="100%" stop-color="#0B1222"/>'
    '</linearGradient></defs>'
    '<rect x="2" y="2" width="236" height="134" rx="16" fill="url(#rbxPodBg)" stroke="#F59E0B" stroke-opacity="0.42"/>'
    '<text x="16" y="22" fill="#FDE68A" font-size="8.4" font-family="Nunito,sans-serif" font-weight="600">BỤC VINH DANH TOP KHÁCH VIP</text>'
    # Podium blocks (#2 Silver, #1 Gold, #3 Bronze)
    '<rect x="26" y="88" width="56" height="36" rx="6" fill="#475569" stroke="#94A3B8"/>'
    '<text x="48" y="112" fill="#E2E8F0" font-size="13" font-family="Nunito,sans-serif" font-weight="700">#2</text>'
    '<rect x="90" y="70" width="60" height="54" rx="6" fill="#D97706" stroke="#FCD34D"/>'
    '<text x="112" y="104" fill="#FEF08A" font-size="15" font-family="Nunito,sans-serif" font-weight="700">#1</text>'
    '<rect x="158" y="96" width="56" height="28" rx="6" fill="#7C2D12" stroke="#FB923C"/>'
    '<text x="180" y="115" fill="#FED7AA" font-size="12" font-family="Nunito,sans-serif" font-weight="700">#3</text>'
    # Crowned Roblox Avatar standing on #1 Podium
    '<rect x="108" y="50" width="24" height="20" rx="4" fill="#3B82F6" stroke="#0F172A" stroke-width="1.2"/>'
    '<rect x="111" y="33" width="18" height="16" rx="4.5" fill="#FDE047" stroke="#0F172A" stroke-width="1.2"/>'
    '<path d="M111 34 L114 26 L118 30 L120 24 L122 30 L126 26 L129 34 Z" fill="#FBBF24"/>'
    '<circle cx="117" cy="40" r="1.4" fill="#0F172A"/><circle cx="123" cy="40" r="1.4" fill="#0F172A"/>'
    # Mini avatar on #2
    '<rect x="44" y="71" width="20" height="17" rx="3.5" fill="#38BDF8"/>'
    '<rect x="47" y="57" width="14" height="13" rx="3.5" fill="#FDE68A"/>'
    # Mini avatar on #3
    '<rect x="176" y="79" width="20" height="17" rx="3.5" fill="#10B981"/>'
    '<rect x="179" y="65" width="14" height="13" rx="3.5" fill="#FDE047"/>'
    '</svg>'
)

ROBLOX_VAULT_KNIGHT_SVG = (
    '<svg viewBox="0 0 240 144" fill="none" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;">'
    '<defs><linearGradient id="rbxKnBg" x1="0" y1="0" x2="240" y2="144" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#0C4A6E" stop-opacity="0.56"/><stop offset="100%" stop-color="#0B1222"/>'
    '</linearGradient></defs>'
    '<rect x="2" y="2" width="236" height="140" rx="16" fill="url(#rbxKnBg)" stroke="#38BDF8" stroke-opacity="0.4"/>'
    '<text x="16" y="22" fill="#BAE6FD" font-size="8.2" font-family="Nunito,sans-serif" font-weight="600">BẢO VỆ &amp; KIỂM ĐỊNH DỮ LIỆU</text>'
    # Roblox Knight Avatar (Left)
    '<rect x="40" y="96" width="12" height="24" rx="3" fill="#1E293B"/><rect x="54" y="96" width="12" height="24" rx="3" fill="#1E293B"/>'
    '<rect x="36" y="64" width="34" height="34" rx="5" fill="#2563EB" stroke="#0F172A" stroke-width="1.4"/>'
    '<rect x="41" y="40" width="24" height="23" rx="6" fill="#CBD5E1" stroke="#0F172A" stroke-width="1.5"/>'
    '<rect x="44" y="48" width="18" height="6" rx="2" fill="#0F172A"/><line x1="48" y1="51" x2="58" y2="51" stroke="#38BDF8" stroke-width="2" stroke-linecap="round"/>'
    '<path d="M53 30 L58 40 H48 Z" fill="#38BDF8"/>'
    # Cyber Shield held by knight
    '<path d="M98 44 L126 54 V78 C126 96 114 108 98 114 C82 108 70 96 70 78 V54 L98 44 Z" fill="#0F172A" stroke="#38BDF8" stroke-width="2.2"/>'
    '<path d="M88 78 L95 85 L109 69" stroke="#5EEAD4" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
    # Stacked File Stud Blocks on right
    '<rect x="148" y="44" width="70" height="22" rx="7" fill="#0F172A" stroke="#38BDF8" stroke-opacity="0.6"/><text x="168" y="58.5" fill="#7DD3FC" font-size="9" font-family="Nunito,sans-serif" font-weight="600">.CSV</text>'
    '<rect x="148" y="72" width="70" height="22" rx="7" fill="#0F172A" stroke="#34D399" stroke-opacity="0.6"/><text x="164" y="86.5" fill="#6EE7B7" font-size="9" font-family="Nunito,sans-serif" font-weight="600">.XLSX</text>'
    '<rect x="148" y="100" width="70" height="22" rx="7" fill="#0F172A" stroke="#A5B4FC" stroke-opacity="0.6"/><text x="169" y="114.5" fill="#C4B5FD" font-size="9" font-family="Nunito,sans-serif" font-weight="600">.ZIP</text>'
    '</svg>'
)

ROBLOX_PHONE_GUY_SVG = (
    '<svg width="166" height="114" viewBox="0 0 180 120" fill="none" xmlns="http://www.w3.org/2000/svg" style="flex-shrink:0;">'
    '<circle cx="90" cy="60" r="50" fill="#1E3A8A" fill-opacity="0.22" stroke="#38BDF8" stroke-opacity="0.26" stroke-dasharray="4 4"/>'
    # Blocky Roblox character waving
    '<rect x="40" y="64" width="32" height="36" rx="5" fill="#38BDF8" stroke="#0F172A" stroke-width="1.5"/>'
    '<rect x="44" y="38" width="24" height="24" rx="6" fill="#FDE047" stroke="#0F172A" stroke-width="1.5"/>'
    '<circle cx="51" cy="48" r="1.8" fill="#0F172A"/><circle cx="61" cy="48" r="1.8" fill="#0F172A"/>'
    '<path d="M52 55 Q56 58 60 55" stroke="#0F172A" stroke-width="1.5" stroke-linecap="round"/>'
    '<g transform="rotate(-28 36 68)"><rect x="26" y="54" width="11" height="28" rx="3.5" fill="#FDE047" stroke="#0F172A" stroke-width="1.4"/></g>'
    # Smartphone on right
    '<rect x="92" y="22" width="46" height="76" rx="11" fill="#0F172A" stroke="#60A5FA" stroke-width="1.8"/>'
    '<rect x="107" y="28" width="16" height="3" rx="1.5" fill="#334155"/>'
    '<rect x="104" y="42" width="22" height="18" rx="5" fill="#FDE047"/>'
    '<circle cx="111" cy="49" r="1.5" fill="#0F172A"/><circle cx="119" cy="49" r="1.5" fill="#0F172A"/>'
    '<rect x="100" y="68" width="30" height="5" rx="2.5" fill="#38BDF8"/>'
    '<rect x="104" y="78" width="22" height="4" rx="2" fill="#475569"/>'
    '<circle cx="144" cy="34" r="12" fill="#064E3B" stroke="#34D399" stroke-width="1.8"/>'
    '<path d="M139 34 L142.5 37.5 L149 30.5" stroke="#6EE7B7" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'
    '</svg>'
)

NEXT_TAB_ICON_B64 = (
    'iVBORw0KGgoAAAANSUhEUgAAAIAAAACACAIAAABMXPacAAAVUElEQVR42u1de3hU1bXfe59z5px5ZzJJIIEEAkGEgCBWVIrABSpJVer1VkUEVHpbFRWB3lq8ghV6CUJb+hLEXqlfQfS2FlBU5KG1rQXCywACChJCEvKezGSSmTnPvff9Y4dhTALkxctvr2+++QY4j7XXb7322nsvoGZYgNOVI8RFwAHgAHDiAHAAOHEAOACcOAAcAE4cAA4AJw4AB4ATB4ADwIkDwAHgxAHgAHDiAHAAOHEAOACcOAAcAE4cAA4AJw4AB4ATB+AbQWJ3PYhSGv9OJAhh/Puao9aDah5M9w2nGwAghFBKRVGURNSaL0wBIRRjzC47yz+8qrChlMZlTSkFECCIIESCICAEEQRxFikAmADTNCmlCKGuM99VADDGDsUGANB0s7SyIhQKGYYBIQQUyIrsdDrdLrfT5XQ47K2dnUVAHJi4lrXGptODjD+zxY/Ed0EIEUKiKAoIwFaqE43GVFWNRiIWtiilEEBJkpJ8Pp/XzS7QdEPoGgyw0ydkCCEQQsUmniw+9erqV7Zv315aWtrU1EQIYRcIgqAoisvl8nq9KSkpGRkZvXr3zs7ul5mZmZ6enpqaluTzud0uWTqvEhAAMG62HkEQ2il0xhiECCH2BRJVuDUZFolEIqFgfW1tbXV1dWnp6dMlJaVlZVWVlYFAIBKJxKJRC+NmhRVFv99//fXXT578ve/fd19qil83MSEEIXRZAcAYyzabgMDLL6988cWf1dfXt3D6bcaDRHK5nElJPr/fn8ooLS0tLS0lJTUlJcXn83m9XrfH43K6nC6Xx+2EAGiGdVFFowBIoiDAZv01DFPXNV3TY7FYJBKJRJoaGxsbGhqCwfr6+mB9faC2tjZQVxcIBAKBQDAYjEQiHRJC3759586d9/gTT9gkMaYZ7VSRbgDAsiynXa4LBJ6cNevtt99megEhpJRiTCg9ZwGwVbxiGhq3kvOyBaGiKE6n0+Px9O6dOfuZZ+6999813byAolFKRQEFAvW//OXyo0eOhEKhSCQSiUQ0TY1FY6qmWdbFR4oQint29s08ZDyAIYTYuAgh7IFjx45b/erq6wcOjKq6KIqXHAAm/aKig9OnTzt69KgkSQAA0zTjF0iSBCFkYeoCg2zTtbNgEB9tgrm4Pj96LCuzt2Hi89kBIUS2idMeeuitt946H6hnHVPL0ELPUutXNysTQhAhNvzEkbKx9+jR44031k+cOCGmGR2NzB0AgFJKKHXI0jvvvvvoI480NDTIsqzrOgDAblduHzM2Py/vxhE3Jfv9EEJNVaurq8vKysrKSstKSysqKqqrq+vq6sINDeSCrgkmEEOLAmAaxoGigyOGD1PPYwSUUiQIpqHnDrq+qqpKEASM8TnJAkC/HuovQHa7PTk5OT09PatPn5z+OTk5OZl9+qSlpYmiCCitCwQO7N+3fdu2Tz/91DAMAIDNJhuGLsvy6tWrH3nkkZhuINgBDNoLAIszsiSsWPHrZ5/9CQsDAAC/3z9z5swZDz88JDf3wt45GlWDwfra2tqqqqqKijMVFRXVVVU1tbWBQCBYXx8OhyORSCwWa9M75eXlvfPuZgDRhTlUZOmxxx773z/84fzoAkWxOxwOt9vtdrt9vmSfz+f3+1NSU9PS0tIz0tN7pvfsmZ6SmpqUlCQJFxJi0cFDr/9xzdq1a8PhMIQQCQK2rIKCpc89N183LEJpO8NyuwCglMo20TStH8+b9/LLv2d/6fP5Zs6c+eRTT2f37QMAUHXzbPoBWyTXzPAFQRCENkRIAYipeiwajUQijY2NjY2NkUhTKBTSVNUwTYxxUpI3L/+7Xq/XsvAFNItSKiCkadr69etOnDjhcrpsNpvb43a7PU6n0+v12h0Ot8vl9nicTqfT6ZJlWbG17bJZfowxbjFxiQ8KCYLdJgIAThYX//Y3v1mzZo2qqqIoWpY1e/bsFb/+DUTQaEfW0C4AKKUIwarKiicef+LDD7cwjzxz5synnp49IKc/E1+zW794Vk4p/Row8ZAgCOgCyaJFgGW1azwIoQtrbjy7JWfzgXjCFo8N7Zl/sFTCaZcBAAcPHfr54sUbN25k/3Tffff/7ve/S/anEEIvyvPFAWBTrRkzZqxbty45Ofnee++dM3de7uBBFICYZrBUu+XEmBDavglUm1MkQRAYWvGZf/sjW+tAyh6BzybyLYTL/nTRZ56PB/YuNhV9/4MPlhYU7Nq1CwAwc+YP1qx5rT25abssQBTQ8eMnioo+Gzly5HUDcgAA0bZEzwZvV2xdnJ6bBBCMBUEwTbPTExwmHWYTEEKb2NWyo2ERy7LaFCh7kV2WTAtv2rjx6LFjD06dmtO/v4VJN1gAI1lqfnFMM2Ar0TMmBEGwieh0Wfn2bduKij4L1gdNy2xWSZJQaYBAEAQmFwEJgigghERBlGxSampa3759/+P733c6XaqqJnlcWvs8aZt6w1y8bmJC8NIlS04WnxQEgRACKLCwhTEGFFBACSaEEABBM5MQIIgAAIIoMK56ZfQaP2HC+PHjJVGIaSZCbRfjMMaCIMQFpZu4m7OguCW28W5CFJtkWdYLCxcsW7YMANC3Tx9fcjJCgiAwy4Xo65U65l+YJ2XumFJgYSvF73/7r3/duXPXU0/OWv/m/90+elRMN4UO2gGhVLGJx459eaaifOKEiaZpPjN79sGDRZIkxX0RABAAyuaPjMP4FDI+WzRN0zCMmprqUKhh0KBBv/rVivz8PCaxNjGIO0A2WWsXr5phdfETVXVCaU1N7ahRowAAzy9YUH6mgnaBMKWVVdV9+/bNyspqCIcNE6u62X5+VN00LFwXqO/Vq9eECRMopapudoUf0yJ/++STm2++GQCwYMFCSqlh4phmdF10mmF1QzXUrtiqq6vvuvNO0zT37t03bPjwcLixuKRU17VzdUemMfHQB2B8eBAhSRQVRfEmeT0up6qbGJP0nj2WLV/+wP33f/DBlqkPTjE1q/2VFoyJYhNXrFhRUVHx5lt/ZkyqOrXLUqihMRgKmoaZULODFFDGEgDMJwEAm1M1CCEE0Ol0jhs3bu/evUsKChY8/3xx8ck1a/4o2WTTsroSorrBApjuV9fUMu0YNWpUv379IIRMWAghWZZlm02WZVmWlbNkt9tFUZBlm6IoDofDJkl2u93ldCYnJy9avNjCJKbpFiZVNXU2m236jBmU0qiqd0j9o6qW2bt37uBc08KaYWmGqenGs8/+1OvxxAeuKIlcnWNPURRWx3U6nXZFkSRRkkS32z158uQjR4/9+c9/AQDccccd0VjMtEi0y3YgdkX3HYqtLhC487v5Bw4c8Hg8uq5PmjRp8OBct9udlOTdu29fwZIlbd6bmpra1NSkaVp+fv6LixZFY6plGDt27PjZCy+kp2f88D9/ENWM1BR/VlZWcXFxh5YEKKWSgEpKzpSfOfP443eJAoqpMY/L8ae165YvXzb1oYfyJuUpdrvDYV+4YEFRUVGbD0lOTg4Gg/n5+Utfeikcbmxqajqwf99rr702JHfwK6tf3fHRx/l5k+6+6673P9his9kMw+xcHbRLFhDTDEppZVX1sGHDIIQ/nT//y+PHW7jOhS+8ACFkhVJGLDTl5ubW1NRu3PSOIAjZ2dkxVY/f8vTTs/0p/qZoTDcxpfSGG24YM2YMpbT9DpcxdvjzowCARYsWU0qbYhomdNiw4SNG3BR/UU1dwOvxxLP7RPaeeWbOmYqKESNG9OrVy8QkfoumG4sX/xwA8Nhjj+/cuSs5OXnsuHHRWIxSGutIiGrx6QwAqm6aFi4+VZKd3a9nz56FhXsopRahkZjGPk1R1bKs7955J5tVJU5TAQC33nobpXTvvv2iKEqSWHTwEMa4MRLTdCPYEE7yen/9299SSqtq6kRRXLb8F5TSSEzrAG+YBBvCdrv9qaefppRiQo8c/QIAsOaPrxNCgg2NlmVtfu/91obFWC1Y+hKl9NGZMwEAXx7/CmPcFFUjMY3pxI6PPk5LSxs9evRHH32ckdFr+PDhxadOdTRNSPygzk1wRAG9sHChy+Xcs3fvLbeMjKq6AIHTLjOFYpUfsZVhsrhXWLj7O9/5zoNTHrAsSxQlUZLYoqBFqM/rWfrSsk0bNgAASkpO3XPPPbNmzTIt0n4bhxAahunzep586qn9+/cTShEE77232WazTf7eZItQm83GZiGtAWDsFSz5n/z8/LfefNPhsEN0diyiaJpmTDMmThj/6af/yh0yxJ+SUnTwIABg5qOPUkA6vyrZOdx0E5ecLovENEKpYVqnTpfefffdW7dtZ9aq6ibGeM6cuS0soMWSGQAgMzOzrj6o6mZU1WOaEdMMTTdPfFWsm5jljoZFVL3DBqqbOKrqhw5/HtMMQui6N9b/4he/ZK4squoWxkeOfSFeDNSBAweGG5vYLUz9KaU//q+fDB48iFXmMaUxzSg5Xaab+LK6IPYhlOomiWmGZpiqps+fP1+W5fHjJ7zzzrv1oQZK6clTJUlJSYIgMI1LJEmSZFkWBGFJQUGLyKFbhFAaF2WnTZuJjP3GZ6cX1jmXTqdMmSIIQtwg4iQIgqwooiiufvXV+MUxTd+yZcvw4Te6Xa4NGzbqRrPG6CaOc9u5T+cX5RMriKxWcfjzz5csWfLe5s2KogwdOnTY8OEbN2yoqKi4wEOmz5gh22yBQCAUCkWjkf79B6xc9Yrb425PHbE9O00QQpRSQUB1tXWPPDz91KlTHrdbVpS0tLTKysr9+/ef73ZJkubMnWsYRm1NbWVlRXFxcSgUuueeewoKlmZlZcYLJC2EcFl3RZxvf0r5mcoPP9zyj3/8/eRXXxFKo9GooetMEPE9IJIkKYoCIQKAulzu5GRfWlqP9IyMoUOHjp8wURSFdqxcdWSQAFiWVVi4u6TkVHV1TW1NTV2gLhqJUErD4bBlWaZlGbpuGIZlWYxPt9ttmqbH40lNTcvMyhxx44jxEyZmZfaiAKidXX+/tADE60WJ1VACgK6blmU2l/ohYNmeIIiCAGFbhWDDIrR7xX828JyvIEoBIBRgTDC2MMaUAgihLMst1hWY6M9XDbsqAGhRkIpnROeWkwAAiRvQElbDm/NUCFH3KVeb+tFiV1bCwsC5P1IKKCWJkalDaxJXGIDzLbmcLxG6euhryziXi0PxUr/gGtqWe0VY5dvTrzBxADgAHABOHAAOAKcuJK/xPXRXYxr6DZc+ABBCh2KjABjt24fCLaA7dR8CiiB4fsGCwj17JRFd9NwDB6A7iRAiS+KCBc8XLFmCrU5uIOMAdJJY9XfLh9uWL1s2f/5zo789StU7s5ES8v/GqnO6L4lCfX39sBuGZmZm/mvnTgARK6PyIHyZSBTQk7NmBYPBj//2iU2yqbopCJ1xJxyATjqfdW+s37Dhr6tWrc4dPKhzx/O4C+q886mtrc0dPOhb37p5x47tnXP9PAh3yfnMn//TSCSy6pVXSJcX7zgAHXM+dlnaXbhn3dq1Cxe+MCCnfxfVn7ugDs+8bJIw5vbby8vKjn7xpc0mE9rV3Rs8CHc08d+6c+fOP61d53I6oqohil1dweYW0Hakbe1YKKU2SRx1262hUOjwkSPd5b25BbThZ+yy1GJ3DDuHsnPn7j179qx5/XVZkrqSevIgfCHpS5J47Isvm7seJfoKAFa+/PsePXrcf98DHdovzAFoL1mWpdjEbVu33nTj8PLyctvZ6ialVJGl6praTZs2/vBHP3I57YZpdtcWCg7AOek77XJpWfn0aQ/dPHJkTr9szWg+AoYxRhBu2rRJ1/Vp02cQCrpxcxwPwueaDlRWVt0x6Y7ysrJ9+/bnDBigG805PiHULoujR4+2LKuwsLDTR5evIgtoT8+mS+3rWcclFnKddvkf//znqFGjThw/vmHDxuuuG6DpBpM+a1RSXlG5Z8+eB6dOBYAmnDS+NgGgACiyZJelyy9xjLFlWRhjhBCTu2ITD3z22bRp08aNHQsA/dsnf2d9l+IxlhCCIPj7J59YlpWffycF3bw5V7z8qicK6NSp0w3hhmE33NCebgodfT74+ubf5gN4oigJ595kmPjI0WPbt297+y9/KSwsBADMmzdv/nP/nZrib7PDxrZtWwcOHJiT098w8bUNAAAAITj1wQf69eu3fv16wzBYNp0IQ2tIElPyNn/H9zazzjetG9aoull5prq4+OThw4cLd+/avXt3eXk5AGDAgAGLFi2aPuPh7L59MAWtpS8IAiZ0186dk/LyEASWZXVL+n9lAGBNrUrLyvfu3XvbbaMQQh6Xo7WDos0b2ZsP1sOL9pNJIMPEoVBDMFhfXVVVVlZ2+nTJya++On7ixOmSkurqanZNSkrKzSNHzpkz99/Gjx8yZKgkIsBa7yDUQvqM4bLyM2VlpWPHjgOXYAPv5bYACEAsGrUrysqVLx87duyWW2/J7pud0auXx+P1ej2yorDjY81mTgEF1DRM1pnOMIympkbTNMPhcCwWC4fD4XA4FAwGg0HWerK2tqa+vj4QCCQ2EfT7/ZmZmWPGjBk8ODd3yJBBgwdnZ2c7FLkZMItEVb216OMWBgE48vkRjMmwYcOueQAghJiAHj16OJzO1NRUhOCqlStDoVCLXU2SKELE2pdQ8PWWjG0MQBQdDke8N+yIm27K7J2ZmZWVkZGRkdErLS3Nl+xzOeyJt5iYsvPc7MzFBVwKY+DQoSK/PzmrTx8T02seAMM0/cm+gQOv1zR169atqm7W1tYE6+sbGhoCgYCqqsFgUNd1Q9cN0yCECEiwOxySJCGEkpK8DodTlmWfL1lWZK/Hq9gVl8vlcDgUxd7mASQKgIWpZljxdjvxQ/HtZ/vY0aPZ2f2ddkXVLYSucRfEevI8MWvW9GkP7dxd+O3bbu3du3efzN6djysAYAwwIZZFEpuVwcTebx2UeEK+gAAAp0+fzhmQc5Z54doGQBBE3cRTpjywatXKjRs2fPu2W2IxTRTF1o222zIgEI/H8d+Jh7yEbj1fxnwUoaCmunrsuHHgYs2Yr5k0lFIKANq8+f1oNGpiyjrtXp1VCoSQqmrhxsaePXpeoldcAQAghBYmST5fst9nmvhqPkSGEIypMUPXU9PSwKU5RHZlFmQghKwJ81V+hA9BoGt6JBr1JHR6+iYAAK6R05OEApss5+XlDbjuuu6tQp+TAy9HX1RR4n3sv1EWcK1Q4mH5S+LluIivrMPkAFzpOM9FwAHgAHDiAHAAOHEAOACcOAAcAE4cAA4AJw4AB4ATB4ADwIkDwAHgxAHgAHDiAHAAOHEAOACcOAAcAE7dS/8PwLptqXRw4DIAAAAASUVORK5CYII='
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


def brick_towers_svg(items: list, unit: float, max_bricks: int = 16, alt: str = "") -> str:
    """items = [(nhãn, giá trị, chữ hiển thị, màu)]. Mỗi viên gạch tương ứng `unit` đơn vị giá trị."""
    step, w, bh = 104, 33, 15
    counts = [min(max_bricks, max(1, int(round(float(v) / unit)))) for _, v, _, _ in items]
    base_y = max(counts) * bh + 62
    width, height = step * len(items), base_y + 74
    body = ""
    for i, ((label, _, shown, color), n) in enumerate(zip(items, counts)):
        cx = step * i + step / 2
        body += _iso_block(cx, base_y, 47, 9, "#3FA34D", studs=0)
        body += _iso_tower(cx, base_y, w, n, bh, color)
        top = base_y - n * bh - w / 2 - 14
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


@st.cache_data(show_spinner=False)
def build_block_world_bg() -> str:
    """Hình nền: bầu trời hoàng hôn, mây gạch, đảo bay có núm và sàn gạch. Trả về SVG dạng base64."""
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
        '<stop offset="0" stop-color="#151D52"/><stop offset=".42" stop-color="#2F3C97"/>'
        '<stop offset=".68" stop-color="#7660BE"/><stop offset=".86" stop-color="#E58BA0"/>'
        '<stop offset="1" stop-color="#FFC48A"/></linearGradient></defs>'
        '<rect width="1600" height="900" fill="url(#s)"/>'
    )
    stars = "".join(
        f'<rect x="{(i * i * 73 + i * 211) % 1590}" y="{(i * 89) % 240}" width="{2 + i % 2}" height="{2 + i % 2}" fill="#fff" opacity="{0.25 + (i % 4) * 0.12:.2f}"/>'
        for i in range(50)
    )
    sun = '<rect x="752" y="612" width="104" height="104" rx="14" fill="#FFE3A3" opacity=".9"/>'
    heights = [70, 120, 90, 160, 110, 60, 140, 190, 100, 80, 150, 120, 60, 100, 170, 130, 70, 110, 150, 90]
    skyline = "".join(
        f'<path d="M{i*82} 830V{830-h}h14v-9h16v9h20v-9h16v9h16V830Z" fill="#54408F" opacity=".72"/>'
        for i, h in enumerate(heights)
    )
    c1 = [(0, 0, 0), (1, 0, 0), (2, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 1)]
    clouds = (
        cloud(1530, 236, 26, c1) + cloud(800, 262, 13, c1[:5], "#7F8CD6")
    )
    islands = (
        island(70, 760, 4, 30, "#4DB85C", tree(30, 752, 26, "#2F9E62") + tree(112, 770, 22, "#F2A03D"))
        + island(1530, 752, 4, 30, "#4DB85C", tree(1566, 752, 26, "#2F9E62") + _iso_tower(1490, 756, 18, 3, 15, "#FFC93C"))
    )
    floor = "".join(
        f'<rect x="{x}" y="806" width="26" height="12" rx="3" fill="#62CE70"/>' for x in range(12, 1600, 50)
    ) + (
        '<rect y="816" width="1600" height="84" fill="#3FA34D"/><rect y="816" width="1600" height="8" fill="#62CE70"/>'
        '<path d="M0 858H1600M200 824V858M600 824V858M1000 824V858M1400 824V858M400 858V900M800 858V900M1200 858V900" stroke="#2F823C" stroke-width="4"/>'
    )
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMax slice">'
        f'{sky}{stars}{sun}{skyline}{clouds}{islands}{floor}</svg>'
    )
    return base64.b64encode(svg.encode("utf-8")).decode("ascii")


# ==============================================================================
# GIAO DIỆN (CSS) — KHỐI GẠCH ĐẶC TRÊN NỀN TRỜI HOÀNG HÔN
# ==============================================================================
APP_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Baloo+2:wght@500;600;700;800&family=Nunito:wght@400;600;700;800&display=swap');

/* ---------- 1. Màu & chữ ---------- */
:root {
    --font-display: 'Baloo 2', 'Nunito', system-ui, sans-serif;
    --font-body: 'Nunito', system-ui, sans-serif;
    --font-num: 'Baloo 2', 'Nunito', system-ui, sans-serif;
    --panel: #18214A;
    --inset: #10183A;
    --line: #34427F;
    --edge: #0A1030;
    --text: #F5F7FF;
    --muted: #BAC4EA;
    --gold: #FFC93C;
    --gold-edge: #C68A00;
    --ink: #2B1D00;
}
html, body, .stApp { font-family: var(--font-body); font-size: 16px; }
.stApp, .stApp p, .stApp li, .stApp label { color: var(--text); font-family: var(--font-body); }
.stApp {
    background: #151D52 url("data:image/svg+xml;base64,__BG__") center bottom / cover no-repeat fixed !important;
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
    border: 2px solid var(--line) !important;
    border-radius: 14px !important;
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
.crm-footer { margin-top: 26px; font-size: 0.92rem; color: var(--muted); }
.crm-footer b { color: var(--text); }

/* ---------- 4. Nút bấm: khối nổi, bấm thì lún xuống ---------- */
.stButton button, .stDownloadButton button, .stFormSubmitButton button {
    border-radius: 10px !important; border: 0 !important; min-height: 44px; padding: 0.45rem 0.8rem !important;
    transition: transform 0.08s ease, box-shadow 0.08s ease !important;
}
.stButton button p, .stDownloadButton button p, .stFormSubmitButton button p {
    font-family: var(--font-display) !important; font-size: 1rem !important; font-weight: 600 !important;
    color: inherit !important; white-space: nowrap;
}
.stButton button[kind="secondary"] {
    background: #2A3670 !important; color: var(--text) !important; box-shadow: 0 4px 0 var(--edge) !important;
}
.stButton button[kind="secondary"]:hover { background: #384791 !important; }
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
    background: #2A3670 !important; border-radius: 10px !important; padding: 7px 16px !important; height: auto !important;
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
    background: var(--inset) !important; border: 2px solid var(--line) !important; border-radius: 10px !important;
}
.stTextInput input, .stNumberInput input, .stSelectbox input { background: transparent !important; color: var(--text) !important; font-family: var(--font-body); }
.stTextInput input::placeholder { color: #93A0D0 !important; opacity: 1; }
[data-testid="stWidgetLabel"] p { font-size: 0.94rem !important; font-weight: 700; }
[data-testid="stFileUploaderDropzone"] { background: var(--inset) !important; border: 2px dashed #5A6BB5 !important; border-radius: 12px !important; }
[data-testid="stExpander"] details { background: var(--inset); border: 2px solid var(--line) !important; border-radius: 12px !important; }
[data-testid="stDataFrame"] { border-radius: 10px; overflow: hidden; }
.stRadio [role="radiogroup"] { gap: 6px 18px; }

/* ---------- 7. Phần mở đầu: chữ và tháp gạch đặt thẳng trên nền trời ---------- */
.world-hero { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1.05fr); gap: 40px; align-items: center; padding: 26px 8px 22px; }
.world-hero.is-section { grid-template-columns: minmax(0, 1.25fr) minmax(0, 1fr); gap: 24px; padding: 4px 4px 12px; }
.stApp h1.hero-h1 { font-family: var(--font-display); font-size: clamp(2.2rem, 4vw, 3.5rem); font-weight: 800; line-height: 1.08; letter-spacing: -0.01em; margin: 0 0 14px; padding: 0; color: #fff; text-wrap: balance; }
.stApp h2.banner-h2, .stApp .banner-h2 { font-family: var(--font-display); font-size: 1.95rem; font-weight: 700; line-height: 1.16; margin: 0 0 10px; padding: 0; color: #fff; text-wrap: balance; }
.stApp .hero-p { font-size: 1.06rem; line-height: 1.6; margin: 0 0 16px; color: #E8ECFF; max-width: 60ch; }
.hero-tags { display: flex; gap: 6px 20px; flex-wrap: wrap; }
.hero-tag-item { font-weight: 700; font-size: 0.95rem; color: #fff; display: inline-flex; align-items: center; gap: 8px; }
.hero-tag-item::before { content: ""; width: 12px; height: 9px; border-radius: 2px; background: var(--gold); box-shadow: 0 3px 0 var(--gold-edge); }
.hero-art { text-align: center; }
.brick-towers { width: 100%; max-height: 380px; display: block; }
.is-section .brick-towers { max-height: 250px; }
.bt-val { font-family: var(--font-num); font-size: 21px; font-weight: 800; fill: #fff; }
.bt-lbl { font-family: var(--font-body); font-size: 15px; font-weight: 800; fill: #fff; }
.stApp p.art-note { font-size: 0.92rem; color: #E8ECFF; margin: 4px 0 0; }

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
    background: var(--inset); border-radius: 10px; padding: 11px 13px;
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
.gf-bar-track, .persona-bar-track { height: 10px; border-radius: 3px; background: #2A3670; overflow: hidden; margin: 7px 0; }
.gf-bar-fill, .persona-bar-fill { height: 100%; border-radius: 3px; }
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
.sample-pill { display: inline-block; font-family: var(--font-num); font-weight: 600; background: #2A3670; border-radius: 7px; padding: 2px 10px; margin: 4px 6px 0 0; }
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

/* ---------- 15. Màn hình nhỏ & người dùng tắt chuyển động ---------- */
@media (max-width: 1100px) {
    .world-hero, .world-hero.is-section, .intro-top-grid, .intro-feat-grid { grid-template-columns: 1fr; }
    .kpi-grid-4, .seg-mini-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
@media (max-width: 640px) {
    .block-container { padding: 1rem 0.8rem !important; }
    .kpi-grid-3, .gf-stat-grid { grid-template-columns: 1fr; }
    .kpi-val { font-size: 1.5rem; }
    .empty-state-box, .export-cta { flex-direction: column; align-items: flex-start; }
}
@media (prefers-reduced-motion: reduce) { * { transition: none !important; animation: none !important; } }
"""
st.markdown(
    "<style>" + APP_CSS.replace("__BG__", build_block_world_bg()).replace("__NEXT__", NEXT_TAB_ICON_B64) + "</style>",
    unsafe_allow_html=True,
)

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
            bgcolor="#0A1030",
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


def render_kpi_grid(cards_html: list, cols: int = 4):
    cls = "kpi-grid-3" if cols == 3 else "kpi-grid-4"
    st.markdown(f'<div class="{cls}">{"".join(cards_html)}</div>', unsafe_allow_html=True)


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
        f'{ROBLOX_SQUAD_BANNER_SVG}'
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
    ico = ROBLOX_SEG_AVATARS.get(seg_name, ROBLOX_SEG_AVATARS["Others"])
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
            f'{ROBLOX_MARKET_SVG}'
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
            f'{ROBLOX_SHOP_SVG}'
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
            ico = ROBLOX_SEG_AVATARS.get(seg, ROBLOX_SEG_AVATARS["Others"])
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
            f'{ROBLOX_SEG_AVATARS["Others"]}'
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
    ico = ROBLOX_SEG_AVATARS.get(seg_name, ROBLOX_SEG_AVATARS["Others"])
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

# ==============================================================================
# HEADER BAR + THANH MENU 5 TÍNH NĂNG 1 HÀNG GỌN ĐẸP (KHÔNG RỚT DÒNG)
# ==============================================================================
status_txt = f"{len(df_clean):,} dòng sạch" if df_clean is not None else "Chờ nạp dữ liệu"
st.markdown(
    f'<div class="crm-topbar">'
    f'<div class="crm-brand">'
    f'{BRAND_LOGO_SVG}'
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
            st.markdown(ROBLOX_RFM_BASEPLATE_SVG, unsafe_allow_html=True)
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
            ico = ROBLOX_SEG_AVATARS.get(row.Segment, ROBLOX_SEG_AVATARS["Others"])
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
                    color_continuous_scale=["#10183A", "#24449C", "#2563EB", "#3B82F6"],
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
            st.markdown(ROBLOX_VALIDATION_SVG, unsafe_allow_html=True)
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
                    unit=10, alt="Tỷ lệ mua lại Năm 2 của 5 phân khúc",
                ),
                note="Tỷ lệ mua lại ở Năm 2, mỗi viên gạch khoảng 10%",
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
                card_header_with_svg(BUDGET_SIM_SVG, "Bộ mô phỏng phân bổ ngân sách Marketing", "Tự động tính ngân sách và chi phí tối ưu trên từng khách hàng theo mục tiêu chiến dịch")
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
                    sim_df, use_container_width=True, hide_index=True,
                    column_config={
                        "Tỷ trọng": st.column_config.ProgressColumn("Tỷ trọng", format="%d%%", min_value=0, max_value=50),
                        "Ngân sách (£)": st.column_config.NumberColumn(format="£%,.0f"),
                        "Chi phí / KH (£)": st.column_config.NumberColumn(format="£%.2f"),
                    },
                )
            with tb_str:
                for row in val_sum.itertuples():
                    fg = SEG_COLORS.get(row.Segment, "#3B82F6")
                    bg = SEG_BG.get(row.Segment, "rgba(59,130,246,0.16)")
                    ico = ROBLOX_SEG_AVATARS.get(row.Segment, ROBLOX_SEG_AVATARS["Others"])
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
            st.markdown(ROBLOX_CRM_AGENT_SVG, unsafe_allow_html=True)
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
            st.markdown(ROBLOX_VIP_PODIUM_SVG, unsafe_allow_html=True)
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
                    unit=max(float(top5["Monetary"].max()) / 9, 1), alt="Chi tiêu Năm 1 của 5 khách hàng lớn nhất",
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
                raw_phone_in = st.text_input(
                    "Nhập số điện thoại khách hàng:", placeholder="Ví dụ: 0901234567 hoặc 0988 111 222",
                    key="phone_search_input", help="Tự động bỏ khoảng trắng và dấu gạch ngang",
                )

                norm_phone = _normalize_phone(raw_phone_in)
                phone_df = st.session_state["phone_directory"]

                if not raw_phone_in.strip():
                    st.markdown(
                        f'<div class="empty-state-box">{ROBLOX_PHONE_GUY_SVG}'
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
                        row_m = matched.iloc[0]
                        st.info(f"✅ **Đã có khách hàng trong hệ thống** với SĐT `{norm_phone}`.")
                        st.markdown(
                            f'<div class="profile-box">'
                            f'<div class="profile-top">'
                            f'<span class="profile-id">{row_m["HoTen"]} · {row_m["SDT"]}</span>'
                            f'<span class="seg-badge" style="background:#10B981;">{row_m["PhanKhuc"] or "Khách hàng"}</span>'
                            f'</div>'
                            f'<div class="strat-desc">Email: <b style="color:#F8FAFC;">{row_m["Email"] or "Chưa cập nhật"}</b> · '
                            f'Mã RFM: <b style="color:#F8FAFC;">{row_m["CustomerID"] or "Chưa liên kết"}</b> · '
                            f'Ngày tạo: <b style="color:#F8FAFC;">{row_m["NgayTao"]}</b><br>Ghi chú: {row_m["GhiChu"] or "Không có"}</div>'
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
                                        "SDT": norm_phone, "HoTen": new_name.strip(), "Email": new_email.strip(),
                                        "CustomerID": new_cid.strip(), "PhanKhuc": new_seg, "GhiChu": new_note.strip(),
                                        "NgayTao": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M"),
                                    }])
                                    _save_phone_directory(pd.concat([phone_df, new_row], ignore_index=True))
                                    st.success(f"Đã thêm thành công khách hàng **{new_name.strip()}** (SĐT: `{norm_phone}`)!")
                                    st.rerun()

            st.write("")
            with glass_card():
                h_l, h_r = st.columns([2, 1])
                with h_l:
                    card_header("Danh bạ khách hàng đã lưu", f"Tổng cộng {len(st.session_state['phone_directory']):,} khách hàng trong hệ thống")
                with h_r:
                    csv_phone = st.session_state["phone_directory"].to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig")
                    st.download_button("Tải danh bạ SĐT (.csv)", data=csv_phone, file_name="danh_ba_khach_hang_sdt.csv", mime="text/csv", use_container_width=True)
                st.dataframe(
                    st.session_state["phone_directory"].rename(columns={
                        "SDT": "Số điện thoại", "HoTen": "Họ và tên", "Email": "Email",
                        "CustomerID": "Mã CustomerID", "PhanKhuc": "Phân khúc", "GhiChu": "Ghi chú", "NgayTao": "Ngày tạo",
                    }),
                    use_container_width=True, hide_index=True,
                )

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
                scolor = SEG_COLORS.get(crow["Segment"], "#3B82F6")

                st.write("")
                meters_html = (
                    score_dots_html("Recency (R)", crow["R_Score"], "#60A5FA")
                    + score_dots_html("Frequency (F)", crow["F_Score"], "#38BDF8")
                    + score_dots_html("Monetary (M)", crow["M_Score"], "#34D399")
                )
                st.markdown(
                    f'<div class="profile-box">'
                    f'<div class="profile-top">'
                    f'<span class="profile-id">Khách hàng #{selected_cid}</span>'
                    f'<span class="seg-badge" style="background:{scolor};">{crow["Segment"]} · RFM {crow["RFM_Score"]}</span>'
                    f'</div>'
                    f'<div class="strat-desc">Chiến lược chăm sóc khuyến nghị: <b style="color:#F8FAFC;">{STRATEGIES.get(crow["Segment"], "Theo dõi thêm chu kỳ mua hàng.")}</b></div>'
                    f'<div class="meter-row">{meters_html}</div>'
                    f'</div>',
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
                                bgcolor="#10183A",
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
            st.markdown(ROBLOX_VAULT_KNIGHT_SVG, unsafe_allow_html=True)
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

st.markdown(
    '<div class="crm-footer">'
    '<span><b>RFM Enterprise CRM</b>, đồ án Lập trình căn bản Python</span>'
    '<span>Nhóm 07, Khoa Kinh tế, HCM-UTE</span>'
    '</div>',
    unsafe_allow_html=True,
)
