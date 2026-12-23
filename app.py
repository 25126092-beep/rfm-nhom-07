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

# ==============================================================================
# BỘ HÌNH MINH HỌA VECTOR (SVG) — SẮC NÉT, NHẸ NHÀNG, KHÔNG RỐI MẮT
# ==============================================================================


BRAND_LOGO_SVG = (
    '<svg width="42" height="42" viewBox="0 0 42 42" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<defs>'
    '<linearGradient id="logoGrad" x1="0" y1="0" x2="42" y2="42" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#3B82F6"/><stop offset="55%" stop-color="#6366F1"/><stop offset="100%" stop-color="#06B6D4"/>'
    '</linearGradient>'
    '<linearGradient id="logoInner" x1="8" y1="8" x2="34" y2="34" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.95"/><stop offset="100%" stop-color="#DBEAFE" stop-opacity="0.8"/>'
    '</linearGradient>'
    '</defs>'
    '<rect width="42" height="42" rx="12" fill="url(#logoGrad)"/>'
    '<rect x="1" y="1" width="40" height="40" rx="11" stroke="#FFFFFF" stroke-opacity="0.22" stroke-width="1"/>'
    '<rect x="9.5" y="22.5" width="4.8" height="10" rx="2.4" fill="url(#logoInner)" fill-opacity="0.72"/>'
    '<rect x="17.6" y="16.5" width="4.8" height="16" rx="2.4" fill="url(#logoInner)" fill-opacity="0.9"/>'
    '<rect x="25.7" y="10.5" width="4.8" height="22" rx="2.4" fill="#FFFFFF"/>'
    '<path d="M11.5 18.5 L19.8 12.8 L28.2 8.2" stroke="#67E8F9" stroke-width="2" stroke-linecap="round"/>'
    '<circle cx="28.2" cy="8.2" r="2.6" fill="#67E8F9"/>'
    '</svg>'
)

INTRO_WEB_SVG = (
    '<svg viewBox="0 0 380 235" fill="none" xmlns="http://www.w3.org/2000/svg" style="width:100%;max-width:375px;height:auto;display:block;">'
    '<defs>'
    '<linearGradient id="iwFrame" x1="0" y1="0" x2="380" y2="235" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#1E293B" stop-opacity="0.9"/><stop offset="100%" stop-color="#0B1325" stop-opacity="0.96"/>'
    '</linearGradient>'
    '<linearGradient id="iwHalo" x1="0" y1="0" x2="1" y2="1">'
    '<stop offset="0%" stop-color="#818CF8" stop-opacity="0.32"/><stop offset="100%" stop-color="#38BDF8" stop-opacity="0"/>'
    '</linearGradient>'
    '<linearGradient id="iwWave" x1="0" y1="120" x2="0" y2="196" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#5EEAD4" stop-opacity="0.32"/><stop offset="100%" stop-color="#5EEAD4" stop-opacity="0"/>'
    '</linearGradient>'
    '<linearGradient id="iwBtn" x1="0" y1="0" x2="1" y2="0">'
    '<stop offset="0%" stop-color="#38BDF8"/><stop offset="100%" stop-color="#818CF8"/>'
    '</linearGradient>'
    '</defs>'
    '<rect x="8" y="8" width="364" height="219" rx="24" fill="url(#iwFrame)" stroke="#334155" stroke-opacity="0.65" stroke-width="1.2"/>'
    '<circle cx="320" cy="48" r="54" fill="url(#iwHalo)"/>'
    '<circle cx="58" cy="192" r="42" fill="#5EEAD4" fill-opacity="0.09"/>'
    '<rect x="24" y="24" width="332" height="187" rx="18" fill="#0B1222" stroke="#334155" stroke-opacity="0.7"/>'
    '<rect x="24" y="24" width="332" height="30" rx="18" fill="#131E35"/>'
    '<rect x="24" y="42" width="332" height="12" fill="#131E35"/>'
    '<circle cx="43" cy="39" r="4" fill="#FDA4AF"/><circle cx="57" cy="39" r="4" fill="#FCD34D"/><circle cx="71" cy="39" r="4" fill="#6EE7B7"/>'
    '<rect x="92" y="33" width="142" height="12" rx="6" fill="#0B1222" stroke="#334155" stroke-width="0.8"/>'
    '<text x="104" y="41.5" fill="#94A3B8" font-size="7.5" font-family="Nunito,sans-serif" font-weight="600">rfm-enterprise-crm.app</text>'
    '<rect x="284" y="32" width="58" height="14" rx="7" fill="url(#iwBtn)" fill-opacity="0.24" stroke="#7DD3FC" stroke-opacity="0.45"/>'
    '<text x="295" y="41.5" fill="#BAE6FD" font-size="7.2" font-family="Lexend,sans-serif" font-weight="600">ONLINE</text>'
    '<rect x="38" y="66" width="96" height="56" rx="12" fill="#131F36" stroke="#38BDF8" stroke-opacity="0.32"/>'
    '<circle cx="56" cy="84" r="9" fill="#38BDF8" fill-opacity="0.2"/>'
    '<circle cx="56" cy="82" r="3" fill="#7DD3FC"/><path d="M51 89 C51 86.2 61 86.2 61 89" stroke="#7DD3FC" stroke-width="1.5" stroke-linecap="round"/>'
    '<text x="70" y="83" fill="#94A3B8" font-size="7.2" font-family="Nunito,sans-serif" font-weight="600">Khách hàng</text>'
    '<text x="70" y="95" fill="#F8FAFC" font-size="10.5" font-family="Lexend,sans-serif" font-weight="700">5.833 KH</text>'
    '<rect x="48" y="106" width="76" height="5" rx="2.5" fill="#0B1222"/><rect x="48" y="106" width="56" height="5" rx="2.5" fill="#38BDF8"/>'
    '<rect x="142" y="66" width="96" height="56" rx="12" fill="#131F36" stroke="#818CF8" stroke-opacity="0.32"/>'
    '<circle cx="160" cy="84" r="9" fill="#818CF8" fill-opacity="0.22"/>'
    '<path d="M156 86 L159 83 L161.5 85 L165 80.5" stroke="#A5B4FC" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>'
    '<text x="174" y="83" fill="#94A3B8" font-size="7.2" font-family="Nunito,sans-serif" font-weight="600">Độ chính xác</text>'
    '<text x="174" y="95" fill="#F8FAFC" font-size="10.5" font-family="Lexend,sans-serif" font-weight="700">AUC 0.78</text>'
    '<rect x="152" y="106" width="76" height="5" rx="2.5" fill="#0B1222"/><rect x="152" y="106" width="60" height="5" rx="2.5" fill="#818CF8"/>'
    '<rect x="246" y="66" width="96" height="56" rx="12" fill="#131F36" stroke="#34D399" stroke-opacity="0.32"/>'
    '<circle cx="264" cy="84" r="9" fill="#34D399" fill-opacity="0.2"/>'
    '<path d="M260.5 84 L263 86.5 L268 81.5" stroke="#6EE7B7" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
    '<text x="278" y="83" fill="#94A3B8" font-size="7.2" font-family="Nunito,sans-serif" font-weight="600">VIP Quay lại</text>'
    '<text x="278" y="95" fill="#6EE7B7" font-size="10.5" font-family="Lexend,sans-serif" font-weight="700">91.3%</text>'
    '<rect x="256" y="106" width="76" height="5" rx="2.5" fill="#0B1222"/><rect x="256" y="106" width="69" height="5" rx="2.5" fill="#34D399"/>'
    '<rect x="38" y="132" width="304" height="68" rx="13" fill="#0E172B" stroke="#1E293B"/>'
    '<text x="52" y="149" fill="#CBD5E1" font-size="8.2" font-family="Lexend,sans-serif" font-weight="600">Hành trình tự động hóa dữ liệu CRM</text>'
    '<path d="M52 188 C86 184 102 162 142 166 C182 170 202 148 248 152 C282 155 304 140 328 138 L328 192 L52 192 Z" fill="url(#iwWave)"/>'
    '<path d="M52 188 C86 184 102 162 142 166 C182 170 202 148 248 152 C282 155 304 140 328 138" stroke="#5EEAD4" stroke-width="2.4" stroke-linecap="round"/>'
    '<circle cx="142" cy="166" r="3.8" fill="#0B1222" stroke="#7DD3FC" stroke-width="2"/>'
    '<circle cx="248" cy="152" r="3.8" fill="#0B1222" stroke="#A5B4FC" stroke-width="2"/>'
    '<circle cx="328" cy="138" r="4.5" fill="#5EEAD4" stroke="#0B1222" stroke-width="2"/>'
    '</svg>'
)

RFM_PILLARS_SVG = (
    '<svg viewBox="0 0 360 110" fill="none" xmlns="http://www.w3.org/2000/svg" style="width:100%;max-width:350px;height:auto;display:block;">'
    '<defs>'
    '<linearGradient id="rpFrame" x1="0" y1="0" x2="360" y2="110" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#131E35"/><stop offset="100%" stop-color="#0B1222"/>'
    '</linearGradient>'
    '</defs>'
    '<rect x="2" y="2" width="356" height="106" rx="16" fill="url(#rpFrame)" stroke="#334155" stroke-opacity="0.65"/>'
    '<rect x="14" y="16" width="102" height="78" rx="12" fill="#0F172A" stroke="#60A5FA" stroke-opacity="0.4"/>'
    '<circle cx="34" cy="37" r="11" fill="#3B82F6" fill-opacity="0.2"/><text x="29.5" y="41" fill="#93C5FD" font-size="11" font-family="Lexend,sans-serif" font-weight="700">R</text>'
    '<text x="51" y="36" fill="#F1F5F9" font-size="9.5" font-family="Lexend,sans-serif" font-weight="600">Recency</text>'
    '<text x="51" y="48" fill="#94A3B8" font-size="7.6" font-family="Nunito,sans-serif">Độ gần nhất</text>'
    '<text x="23" y="76" fill="#BAE6FD" font-size="7.8" font-family="Nunito,sans-serif">Mua càng gần → điểm cao</text>'
    '<rect x="129" y="16" width="102" height="78" rx="12" fill="#0F172A" stroke="#38BDF8" stroke-opacity="0.4"/>'
    '<circle cx="149" cy="37" r="11" fill="#38BDF8" fill-opacity="0.2"/><text x="145" y="41" fill="#7DD3FC" font-size="11" font-family="Lexend,sans-serif" font-weight="700">F</text>'
    '<text x="166" y="36" fill="#F1F5F9" font-size="9.5" font-family="Lexend,sans-serif" font-weight="600">Frequency</text>'
    '<text x="166" y="48" fill="#94A3B8" font-size="7.6" font-family="Nunito,sans-serif">Tần suất mua</text>'
    '<text x="138" y="76" fill="#BAE6FD" font-size="7.8" font-family="Nunito,sans-serif">Số đơn nhiều → trung thành</text>'
    '<rect x="244" y="16" width="102" height="78" rx="12" fill="#0F172A" stroke="#5EEAD4" stroke-opacity="0.4"/>'
    '<circle cx="264" cy="37" r="11" fill="#10B981" fill-opacity="0.2"/><text x="258.5" y="41" fill="#6EE7B7" font-size="11" font-family="Lexend,sans-serif" font-weight="700">M</text>'
    '<text x="281" y="36" fill="#F1F5F9" font-size="9.5" font-family="Lexend,sans-serif" font-weight="600">Monetary</text>'
    '<text x="281" y="48" fill="#94A3B8" font-size="7.6" font-family="Nunito,sans-serif">Giá trị chi</text>'
    '<text x="253" y="76" fill="#A7F3D0" font-size="7.8" font-family="Nunito,sans-serif">Chi tiêu lớn → đóng góp cao</text>'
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
    '<text x="42.5" y="23.5" fill="#A7F3D0" font-size="10.5" font-family="Lexend,sans-serif" font-weight="700">£</text>'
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

PHONE_READY_SVG = (
    '<svg width="160" height="110" viewBox="0 0 180 120" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<circle cx="90" cy="60" r="50" fill="#1E3A8A" fill-opacity="0.2" stroke="#3B82F6" stroke-opacity="0.25" stroke-dasharray="4 4"/>'
    '<circle cx="90" cy="60" r="34" fill="#0F172A" stroke="#38BDF8" stroke-opacity="0.4"/>'
    '<rect x="66" y="20" width="48" height="80" rx="12" fill="#111827" stroke="#60A5FA" stroke-width="1.8"/>'
    '<rect x="82" y="26" width="16" height="3" rx="1.5" fill="#334155"/>'
    '<circle cx="90" cy="52" r="11" fill="#1E3A8A"/>'
    '<circle cx="90" cy="49" r="3.6" fill="#93C5FD"/>'
    '<path d="M83 58 C83 54.5 97 54.5 97 58" stroke="#93C5FD" stroke-width="1.8" stroke-linecap="round"/>'
    '<rect x="74" y="70" width="32" height="5" rx="2.5" fill="#38BDF8" fill-opacity="0.8"/>'
    '<rect x="78" y="80" width="24" height="4" rx="2" fill="#475569"/>'
    '<circle cx="128" cy="36" r="13" fill="#064E3B" stroke="#10B981" stroke-width="1.8"/>'
    '<path d="M123 36 L126.5 39.5 L133.5 32.5" stroke="#34D399" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'
    '</svg>'
)

UPLOAD_WELCOME_SVG = (
    '<svg width="170" height="120" viewBox="0 0 190 130" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<rect x="12" y="16" width="166" height="98" rx="20" fill="#0F172A" stroke="#334155" stroke-dasharray="5 5" stroke-width="1.5"/>'
    '<circle cx="95" cy="58" r="26" fill="#1E3A8A" fill-opacity="0.4" stroke="#3B82F6" stroke-width="1.6"/>'
    '<path d="M95 70 V48 M86 56 L95 47 L104 56" stroke="#60A5FA" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>'
    '<rect x="46" y="94" width="28" height="11" rx="5.5" fill="#1E293B"/><text x="51" y="102" fill="#7DD3FC" font-size="6.8" font-family="Lexend,sans-serif" font-weight="700">CSV</text>'
    '<rect x="81" y="94" width="28" height="11" rx="5.5" fill="#1E293B"/><text x="85" y="102" fill="#6EE7B7" font-size="6.8" font-family="Lexend,sans-serif" font-weight="700">XLSX</text>'
    '<rect x="116" y="94" width="28" height="11" rx="5.5" fill="#1E293B"/><text x="122" y="102" fill="#C4B5FD" font-size="6.8" font-family="Lexend,sans-serif" font-weight="700">ZIP</text>'
    '</svg>'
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

WORKFLOW_MINI_SVG = (
    '<svg viewBox="0 0 240 128" fill="none" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;">'
    '<defs>'
    '<linearGradient id="wfBg" x1="0" y1="0" x2="240" y2="128" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#131F36"/><stop offset="100%" stop-color="#0B1222"/>'
    '</linearGradient>'
    '<linearGradient id="wfLine" x1="20" y1="64" x2="220" y2="64" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#38BDF8"/><stop offset="50%" stop-color="#818CF8"/><stop offset="100%" stop-color="#34D399"/>'
    '</linearGradient>'
    '</defs>'
    '<rect x="2" y="2" width="236" height="124" rx="16" fill="url(#wfBg)" stroke="#334155" stroke-opacity="0.6"/>'
    '<text x="16" y="24" fill="#94A3B8" font-size="8.5" font-family="Lexend,sans-serif" font-weight="600">LUỒNG DỮ LIỆU PYTHON</text>'
    '<line x1="28" y1="64" x2="212" y2="64" stroke="url(#wfLine)" stroke-width="2" stroke-dasharray="4 3"/>'
    '<circle cx="32" cy="64" r="14" fill="#0F172A" stroke="#38BDF8" stroke-width="1.8"/>'
    '<text x="27" y="67.5" fill="#7DD3FC" font-size="9" font-family="Lexend,sans-serif" font-weight="700">B1</text>'
    '<circle cx="76" cy="64" r="14" fill="#0F172A" stroke="#60A5FA" stroke-width="1.8"/>'
    '<text x="70.5" y="67.5" fill="#93C5FD" font-size="9" font-family="Lexend,sans-serif" font-weight="700">B2</text>'
    '<circle cx="120" cy="64" r="14" fill="#0F172A" stroke="#818CF8" stroke-width="1.8"/>'
    '<text x="114.5" y="67.5" fill="#A5B4FC" font-size="9" font-family="Lexend,sans-serif" font-weight="700">B3</text>'
    '<circle cx="164" cy="64" r="14" fill="#0F172A" stroke="#2DD4BF" stroke-width="1.8"/>'
    '<text x="158.5" y="67.5" fill="#5EEAD4" font-size="9" font-family="Lexend,sans-serif" font-weight="700">B4</text>'
    '<circle cx="208" cy="64" r="14" fill="#064E3B" stroke="#34D399" stroke-width="1.8"/>'
    '<text x="202.5" y="67.5" fill="#6EE7B7" font-size="9" font-family="Lexend,sans-serif" font-weight="700">B5</text>'
    '<text x="18" y="96" fill="#CBD5E1" font-size="7.4" font-family="Nunito,sans-serif" font-weight="600">Làm sạch</text>'
    '<text x="65" y="96" fill="#CBD5E1" font-size="7.4" font-family="Nunito,sans-serif" font-weight="600">RFM</text>'
    '<text x="103" y="96" fill="#CBD5E1" font-size="7.4" font-family="Nunito,sans-serif" font-weight="600">Năm 2</text>'
    '<text x="148" y="96" fill="#CBD5E1" font-size="7.4" font-family="Nunito,sans-serif" font-weight="600">360°</text>'
    '<text x="192" y="96" fill="#6EE7B7" font-size="7.4" font-family="Nunito,sans-serif" font-weight="700">Báo cáo</text>'
    '<rect x="16" y="106" width="208" height="10" rx="5" fill="#090F1E"/>'
    '<rect x="16" y="106" width="208" height="10" rx="5" fill="url(#wfLine)" fill-opacity="0.32"/>'
    '</svg>'
)

# ==============================================================================
# DESIGN SYSTEM — BỐ CỤC 3 PHẦN (TRÁI: QUY TRÌNH | GIỮA: CHÍNH | PHẢI: PHÂN KHÚC)
# FONT NHẸ NHÀNG: LEXEND + NUNITO
# ==============================================================================

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Lexend:wght@300;400;500;600;700&family=Nunito:wght@400;500;600;700&display=swap');

:root {
    --font-display: 'Lexend', 'Nunito', -apple-system, BlinkMacSystemFont, sans-serif;
    --font-body: 'Nunito', 'Lexend', -apple-system, BlinkMacSystemFont, sans-serif;
    --font-num: 'Lexend', 'Nunito', -apple-system, sans-serif;
    --bg-base: #080E1E;
    --bg-card: rgba(17, 26, 46, 0.85);
    --border-subtle: rgba(148, 163, 184, 0.16);
    --border-bright: rgba(125, 211, 252, 0.45);
    --text-primary: #F1F5F9;
    --text-secondary: #94A3B8;
}

html, body, [class*="css"] {
    font-family: var(--font-body) !important;
    font-size: 15.5px;
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
}

.stApp {
    background-color: var(--bg-base) !important;
    background-image:
        radial-gradient(ellipse 70% 42% at 8% -4%, rgba(56, 189, 248, 0.14), transparent 58%),
        radial-gradient(ellipse 60% 40% at 94% 6%, rgba(129, 140, 248, 0.14), transparent 55%),
        radial-gradient(rgba(148, 163, 184, 0.045) 1px, transparent 1px) !important;
    background-size: 100% 100%, 100% 100%, 28px 28px !important;
    color: var(--text-primary) !important;
}

section[data-testid="stSidebar"],
button[data-testid="collapsedControl"],
#MainMenu, footer, header {
    display: none !important;
    visibility: hidden !important;
}

/* Rộng rãi để bố cục 3 phần thoáng đẹp, phần giữa chiếm nhiều nhất */
.block-container {
    padding: 0.9rem 1.35rem 2.4rem 1.35rem !important;
    max-width: 1720px !important;
}

label, .stMarkdown p, .stSelectbox label, .stTextInput label, .stNumberInput label, .stRadio label {
    font-family: var(--font-body) !important;
    font-size: 0.95rem !important;
}

/* Glass Containers */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: linear-gradient(180deg, rgba(18, 27, 48, 0.88) 0%, rgba(12, 20, 38, 0.93) 100%) !important;
    border: 1px solid var(--border-subtle) !important;
    border-radius: 18px !important;
    padding: 18px 20px !important;
    box-shadow: 0 8px 26px rgba(0, 0, 0, 0.28), inset 0 1px 0 rgba(255, 255, 255, 0.05) !important;
}

/* Slim Topbar */
.crm-topbar {
    background: linear-gradient(90deg, rgba(17, 26, 46, 0.94) 0%, rgba(20, 31, 56, 0.9) 100%);
    border: 1px solid rgba(148, 163, 184, 0.18);
    border-radius: 18px;
    padding: 10px 20px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 12px;
    margin-bottom: 14px;
    box-shadow: 0 6px 22px rgba(0, 0, 0, 0.26);
}
.crm-brand { display: flex; align-items: center; gap: 12px; }
.crm-brand-title {
    font-family: var(--font-display);
    font-size: 1.24rem;
    font-weight: 600;
    color: #F8FAFC;
    letter-spacing: -0.015em;
    display: flex;
    align-items: center;
    gap: 8px;
}
.crm-ver-tag {
    font-family: var(--font-num);
    font-size: 0.68rem;
    font-weight: 600;
    color: #BAE6FD;
    background: rgba(56, 189, 248, 0.16);
    border: 1px solid rgba(125, 211, 252, 0.35);
    padding: 2px 8px;
    border-radius: 999px;
}
.crm-brand-sub { font-size: 0.85rem; color: #94A3B8; margin-top: 1px; }
.crm-badges { display: flex; align-items: center; gap: 9px; flex-wrap: wrap; }
.crm-pill {
    display: inline-flex; align-items: center; gap: 7px;
    background: rgba(30, 41, 59, 0.72); color: #E2E8F0;
    border: 1px solid rgba(148, 163, 184, 0.22);
    border-radius: 999px; padding: 6px 13px; font-size: 0.83rem; font-weight: 600;
}
.crm-pill-live {
    background: rgba(45, 212, 191, 0.12);
    color: #5EEAD4;
    border-color: rgba(94, 234, 212, 0.36);
    font-family: var(--font-num);
    font-variant-numeric: tabular-nums;
}
@keyframes pulseDot {
    0%, 100% { transform: scale(1); opacity: 1; }
    50% { transform: scale(1.3); opacity: 0.65; }
}
.crm-dot {
    width: 7px; height: 7px; border-radius: 50%;
    background: #2DD4BF;
    box-shadow: 0 0 9px #2DD4BF;
    animation: pulseDot 2.2s ease-in-out infinite;
}

/* Panel Section Titles (Left & Right Rails) */
.rail-kicker {
    font-family: var(--font-display);
    font-size: 0.76rem;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: #7DD3FC;
    margin-bottom: 4px;
}
.rail-title {
    font-family: var(--font-display);
    font-size: 1.08rem;
    font-weight: 600;
    color: #F8FAFC;
    margin: 0 0 4px 0;
}
.rail-sub {
    font-size: 0.84rem;
    color: #94A3B8;
    line-height: 1.48;
    margin: 0 0 12px 0;
}
.step-meta-note {
    font-size: 0.8rem;
    color: #94A3B8;
    margin: -4px 0 9px 4px;
    line-height: 1.4;
}
.step-meta-note b { color: #CBD5E1; font-weight: 600; }

/* Center Column Step Header & Progress Bar */
.step-header-card {
    background: linear-gradient(125deg, rgba(16, 25, 48, 0.96) 0%, rgba(27, 43, 88, 0.88) 65%, rgba(14, 26, 50, 0.96) 100%);
    border: 1px solid rgba(125, 211, 252, 0.28);
    border-radius: 20px;
    padding: 18px 22px;
    margin-bottom: 16px;
    box-shadow: 0 12px 32px rgba(0, 0, 0, 0.34), inset 0 1px 0 rgba(255, 255, 255, 0.07);
}
.step-badge-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
    margin-bottom: 8px;
}
.step-chip {
    display: inline-flex; align-items: center; gap: 6px;
    background: rgba(56, 189, 248, 0.16); color: #BAE6FD;
    border: 1px solid rgba(125, 211, 252, 0.35);
    font-family: var(--font-display);
    font-size: 0.78rem; font-weight: 600;
    padding: 4px 12px; border-radius: 999px;
}
.step-mod-chip {
    font-family: var(--font-num);
    font-size: 0.78rem;
    color: #5EEAD4;
    background: rgba(45, 212, 191, 0.11);
    border: 1px solid rgba(94, 234, 212, 0.3);
    padding: 3px 10px;
    border-radius: 8px;
}
.step-h1 {
    font-family: var(--font-display);
    font-size: 1.62rem;
    font-weight: 600;
    color: #F8FAFC;
    margin: 0 0 6px 0;
    line-height: 1.25;
    letter-spacing: -0.015em;
}
.step-desc {
    font-size: 0.96rem;
    color: #CBD5E1;
    margin: 0 0 12px 0;
    line-height: 1.62;
}
.step-prog-track {
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 6px;
}
.step-prog-seg {
    height: 6px;
    border-radius: 999px;
    background: rgba(30, 41, 59, 0.95);
}

/* Compact Intro Card inside Step 1 */
.intro-compact {
    display: grid;
    grid-template-columns: minmax(250px, 1.35fr) minmax(220px, 0.95fr);
    gap: 20px;
    align-items: center;
}
@media (max-width: 1120px) {
    .intro-compact { grid-template-columns: 1fr; }
}
.intro-title {
    font-family: var(--font-display);
    font-size: 1.26rem;
    font-weight: 600;
    color: #F8FAFC;
    margin: 0 0 8px 0;
    line-height: 1.32;
}
.intro-text {
    font-size: 0.96rem;
    color: #CBD5E1;
    line-height: 1.7;
    margin: 0 0 10px 0;
}
.intro-pills { display: flex; flex-wrap: wrap; gap: 7px; }
.intro-pill {
    font-size: 0.8rem;
    font-weight: 600;
    color: #BAE6FD;
    background: rgba(56, 189, 248, 0.11);
    border: 1px solid rgba(125, 211, 252, 0.25);
    border-radius: 9px;
    padding: 4px 10px;
}

/* Responsive 4-KPI CSS Grid (Always crisp inside Center Panel) */
.kpi-grid-4 {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 12px;
    margin-bottom: 14px;
}
@media (max-width: 1280px) {
    .kpi-grid-4 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
.crm-kpi {
    background: linear-gradient(180deg, rgba(18, 27, 48, 0.92) 0%, rgba(12, 20, 38, 0.95) 100%);
    border: 1px solid var(--border-subtle);
    border-radius: 16px;
    padding: 15px 16px;
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.24);
    transition: transform 0.2s ease, border-color 0.2s ease;
}
.crm-kpi:hover { transform: translateY(-2px); border-color: var(--border-bright); }
.kpi-row { display: flex; justify-content: space-between; align-items: flex-start; gap: 8px; }
.kpi-icon-box {
    width: 38px; height: 38px; border-radius: 11px;
    display: flex; align-items: center; justify-content: center; flex-shrink: 0;
}
.kpi-label { font-size: 0.82rem; font-weight: 600; color: #94A3B8; margin-bottom: 5px; }
.kpi-val {
    font-family: var(--font-num);
    font-size: 1.48rem; font-weight: 600; color: #F8FAFC;
    letter-spacing: -0.02em; font-variant-numeric: tabular-nums; line-height: 1.15;
}
.kpi-meta { margin-top: 8px; font-size: 0.81rem; color: #94A3B8; line-height: 1.4; }
.kpi-meta b { color: #E2E8F0; font-weight: 700; }

/* Right Panel: 2x2 Mini Stats & Compact Segment Cards */
.right-stat-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 8px;
    margin-bottom: 12px;
}
.right-stat-box {
    background: rgba(8, 14, 30, 0.76);
    border: 1px solid rgba(148, 163, 184, 0.14);
    border-radius: 12px;
    padding: 9px 11px;
}
.right-stat-lbl { font-size: 0.74rem; color: #94A3B8; margin-bottom: 2px; }
.right-stat-val {
    font-family: var(--font-num);
    font-size: 1.05rem;
    font-weight: 600;
    color: #F8FAFC;
    font-variant-numeric: tabular-nums;
}
.right-seg-card {
    background: rgba(11, 18, 34, 0.82);
    border: 1px solid rgba(148, 163, 184, 0.14);
    border-left-width: 4px;
    border-radius: 13px;
    padding: 10px 12px;
    margin-bottom: 6px;
}
.right-seg-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 6px;
    margin-bottom: 4px;
}
.right-seg-name {
    font-family: var(--font-display);
    font-size: 0.89rem;
    font-weight: 600;
    color: #F8FAFC;
}
.right-seg-count {
    font-family: var(--font-num);
    font-size: 0.8rem;
    font-weight: 600;
    font-variant-numeric: tabular-nums;
}
.right-seg-bar {
    height: 5px;
    border-radius: 999px;
    background: rgba(30, 41, 59, 0.95);
    overflow: hidden;
    margin: 5px 0;
}
.right-seg-fill { height: 100%; border-radius: 999px; }
.right-seg-meta {
    font-size: 0.76rem;
    color: #94A3B8;
    display: flex;
    justify-content: space-between;
}

/* Persona Cards (Step 2) */
.persona-card {
    background: linear-gradient(180deg, rgba(17, 26, 46, 0.92) 0%, rgba(11, 18, 34, 0.95) 100%);
    border: 1px solid rgba(148, 163, 184, 0.16);
    border-radius: 15px;
    padding: 13px 14px;
    margin-bottom: 7px;
}
.persona-top { display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; }
.persona-ico { width: 32px; height: 32px; border-radius: 9px; display: flex; align-items: center; justify-content: center; }
.persona-pct { font-family: var(--font-num); font-size: 0.76rem; font-weight: 600; padding: 2px 8px; border-radius: 999px; }
.persona-name { font-family: var(--font-display); font-size: 0.9rem; font-weight: 600; color: #F8FAFC; margin-bottom: 2px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.persona-count { font-family: var(--font-num); font-size: 1.2rem; font-weight: 600; color: #FFFFFF; margin-bottom: 7px; font-variant-numeric: tabular-nums; }
.persona-bar-track { height: 6px; border-radius: 999px; background: rgba(30, 41, 59, 0.9); overflow: hidden; margin-bottom: 6px; }
.persona-bar-fill { height: 100%; border-radius: 999px; }
.persona-foot { font-size: 0.77rem; color: #94A3B8; font-family: var(--font-num); }

/* Card Headers */
.card-title {
    font-family: var(--font-display);
    font-size: 1.12rem; font-weight: 600; color: #F8FAFC;
    margin: 0 0 3px 0;
}
.card-sub { font-size: 0.89rem; color: #94A3B8; margin: 0 0 12px 0; line-height: 1.5; }
.card-head-art { display: flex; align-items: center; gap: 14px; margin-bottom: 10px; }

/* Strategy Cards */
.strat-card {
    background: rgba(11, 18, 34, 0.78);
    border: 1px solid rgba(148, 163, 184, 0.15);
    border-left-width: 4px;
    border-radius: 14px;
    padding: 13px 15px;
    margin-bottom: 10px;
    display: flex;
    gap: 13px;
    align-items: flex-start;
}
.strat-icon { width: 36px; height: 36px; border-radius: 10px; display: flex; align-items: center; justify-content: center; flex-shrink: 0; margin-top: 2px; }
.strat-body { flex: 1; }
.strat-head { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 6px; margin-bottom: 4px; }
.strat-name { font-family: var(--font-display); font-size: 0.98rem; font-weight: 600; color: #F8FAFC; }
.strat-badge {
    font-family: var(--font-num);
    font-size: 0.78rem; font-weight: 600; padding: 2px 10px; border-radius: 999px;
    background: rgba(56, 189, 248, 0.14); color: #BAE6FD;
    border: 1px solid rgba(125, 211, 252, 0.3);
}
.strat-desc { font-size: 0.9rem; color: #CBD5E1; line-height: 1.58; }

/* Profile Box & RFM Dot Meters */
.profile-box {
    background: linear-gradient(125deg, rgba(17, 26, 48, 0.96) 0%, rgba(26, 41, 86, 0.86) 100%);
    border: 1px solid rgba(125, 211, 252, 0.28);
    border-left: 5px solid #38BDF8;
    border-radius: 18px;
    padding: 18px 22px;
    margin-bottom: 14px;
}
.profile-top { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; margin-bottom: 8px; }
.profile-id { font-family: var(--font-display); font-size: 1.28rem; font-weight: 600; color: #F8FAFC; }
.seg-badge {
    font-family: var(--font-num);
    font-size: 0.8rem; font-weight: 600; padding: 5px 12px; border-radius: 999px; color: #FFFFFF;
}
.meter-row { display: flex; gap: 18px; flex-wrap: wrap; margin-top: 12px; padding-top: 12px; border-top: 1px solid rgba(148, 163, 184, 0.15); }
.meter-item { display: flex; align-items: center; gap: 8px; }
.meter-lbl { font-family: var(--font-num); font-size: 0.82rem; font-weight: 600; color: #CBD5E1; }
.meter-dots { display: flex; gap: 4px; }
.m-dot { width: 15px; height: 6px; border-radius: 999px; background: rgba(51, 65, 85, 0.9); }

/* 2 Khung Thông Tin Nhóm KH */
.group-frame {
    background: linear-gradient(180deg, rgba(17, 26, 48, 0.93) 0%, rgba(11, 18, 34, 0.96) 100%);
    border: 1px solid rgba(148, 163, 184, 0.17);
    border-radius: 18px;
    padding: 18px 20px;
    height: 100%;
}
.group-frame-growth { border-top: 3px solid #38BDF8; }
.group-frame-risk { border-top: 3px solid #F59E0B; }
.gf-header { display: flex; align-items: center; gap: 14px; margin-bottom: 14px; }
.gf-kicker { font-family: var(--font-display); font-size: 0.74rem; font-weight: 600; letter-spacing: 0.05em; text-transform: uppercase; margin-bottom: 3px; }
.gf-title { font-family: var(--font-display); font-size: 1.12rem; font-weight: 600; color: #F8FAFC; line-height: 1.25; }
.gf-sub { font-size: 0.85rem; color: #94A3B8; margin-top: 3px; line-height: 1.45; }
.gf-stat-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 9px; margin-bottom: 12px; }
.gf-stat-box { background: rgba(8, 14, 30, 0.72); border: 1px solid rgba(148, 163, 184, 0.15); border-radius: 12px; padding: 10px 11px; }
.gf-stat-lbl { font-size: 0.76rem; color: #94A3B8; margin-bottom: 3px; }
.gf-stat-val { font-family: var(--font-num); font-size: 1.1rem; font-weight: 600; color: #F8FAFC; font-variant-numeric: tabular-nums; }
.gf-seg-row { background: rgba(16, 25, 45, 0.78); border: 1px solid rgba(148, 163, 184, 0.14); border-left-width: 4px; border-radius: 13px; padding: 11px 13px; margin-bottom: 9px; }
.gf-seg-top { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 6px; margin-bottom: 5px; }
.gf-seg-left { display: flex; align-items: center; gap: 8px; }
.gf-seg-ico { width: 28px; height: 28px; border-radius: 8px; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
.gf-seg-name { font-family: var(--font-display); font-size: 0.94rem; font-weight: 600; color: #F8FAFC; }
.gf-rule-tag { font-family: var(--font-num); font-size: 0.72rem; font-weight: 500; color: #CBD5E1; background: rgba(30, 41, 59, 0.85); border: 1px solid rgba(148, 163, 184, 0.22); border-radius: 7px; padding: 2px 8px; }
.gf-seg-nums { font-family: var(--font-num); font-size: 0.83rem; font-weight: 600; color: #E2E8F0; }
.gf-bar-track { height: 6px; border-radius: 999px; background: rgba(30, 41, 59, 0.95); overflow: hidden; margin: 6px 0; }
.gf-bar-fill { height: 100%; border-radius: 999px; }
.gf-seg-meta { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 6px; font-size: 0.81rem; color: #94A3B8; }
.gf-seg-meta b { color: #E2E8F0; font-family: var(--font-num); font-weight: 600; }
.gf-foot-note { margin-top: 6px; padding: 10px 13px; border-radius: 12px; background: rgba(30, 41, 59, 0.42); border: 1px dashed rgba(148, 163, 184, 0.25); font-size: 0.82rem; color: #94A3B8; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 6px; }
.gf-foot-note b { color: #E2E8F0; font-family: var(--font-num); font-weight: 600; }

/* Dual Spotlight Cards */
.spot-card { background: linear-gradient(180deg, rgba(17, 26, 48, 0.94) 0%, rgba(11, 18, 34, 0.96) 100%); border: 1px solid rgba(148, 163, 184, 0.17); border-radius: 17px; padding: 16px 18px; }
.spot-head { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px; padding-bottom: 10px; margin-bottom: 11px; border-bottom: 1px solid rgba(148, 163, 184, 0.14); }
.spot-metrics { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px; margin-bottom: 11px; }
.spot-m { background: rgba(8, 14, 30, 0.72); border: 1px solid rgba(148, 163, 184, 0.14); border-radius: 11px; padding: 9px 11px; }
.spot-m-lbl { font-size: 0.77rem; color: #94A3B8; margin-bottom: 3px; }
.spot-m-val { font-family: var(--font-num); font-size: 1.02rem; font-weight: 600; color: #F8FAFC; font-variant-numeric: tabular-nums; }
.spot-top-list { display: flex; flex-wrap: wrap; gap: 6px; margin: 7px 0 11px 0; }
.spot-cust-pill { font-family: var(--font-num); font-size: 0.78rem; font-weight: 600; color: #E2E8F0; background: rgba(30, 41, 59, 0.82); border: 1px solid rgba(148, 163, 184, 0.24); border-radius: 8px; padding: 4px 9px; }
.spot-action { font-size: 0.88rem; color: #CBD5E1; line-height: 1.55; padding: 10px 12px; border-radius: 11px; background: rgba(11, 18, 34, 0.76); border-left: 3px solid #38BDF8; }

/* Segment Customer Explorer Drawer */
.seg-click-hint { font-size: 0.84rem; color: #94A3B8; margin: 8px 0 6px 0; }
.seg-drawer-banner {
    background: linear-gradient(125deg, rgba(16, 25, 48, 0.96) 0%, rgba(24, 38, 76, 0.88) 100%);
    border: 1px solid rgba(125, 211, 252, 0.3);
    border-left-width: 5px;
    border-radius: 16px;
    padding: 15px 18px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 12px;
}
.seg-drawer-left { display: flex; align-items: center; gap: 13px; flex: 1; min-width: 220px; }
.seg-drawer-ico { width: 42px; height: 42px; border-radius: 12px; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
.seg-drawer-title { font-family: var(--font-display); font-size: 1.18rem; font-weight: 600; color: #F8FAFC; display: flex; align-items: center; flex-wrap: wrap; gap: 8px; }
.seg-drawer-sub { font-size: 0.88rem; color: #CBD5E1; margin-top: 3px; line-height: 1.48; }
.seg-mini-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 10px; margin-bottom: 14px; }
@media (max-width: 1180px) { .seg-mini-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
.seg-mini-box { background: rgba(8, 14, 30, 0.74); border: 1px solid rgba(148, 163, 184, 0.15); border-radius: 12px; padding: 10px 12px; }
.seg-mini-lbl { font-size: 0.78rem; color: #94A3B8; margin-bottom: 3px; }
.seg-mini-val { font-family: var(--font-num); font-size: 1.14rem; font-weight: 600; color: #F8FAFC; font-variant-numeric: tabular-nums; }
.seg-mini-sub { font-size: 0.77rem; color: #94A3B8; margin-top: 2px; }
.seg-quick-box { background: rgba(9, 15, 30, 0.78); border: 1px solid rgba(148, 163, 184, 0.18); border-radius: 14px; padding: 14px 16px; margin: 8px 0 10px 0; }
.seg-prod-chip { display: inline-block; font-size: 0.8rem; color: #E2E8F0; background: rgba(30, 41, 59, 0.82); border: 1px solid rgba(148, 163, 184, 0.24); border-radius: 8px; padding: 3px 10px; margin: 4px 5px 2px 0; }

/* Empty State & Export */
.empty-state-box { display: flex; align-items: center; gap: 20px; flex-wrap: wrap; background: rgba(11, 18, 34, 0.72); border: 1px dashed rgba(125, 211, 252, 0.34); border-radius: 16px; padding: 16px 20px; margin-top: 8px; }
.sample-pill { display: inline-block; font-family: var(--font-num); font-size: 0.84rem; font-weight: 600; color: #BAE6FD; background: rgba(56, 189, 248, 0.12); border: 1px solid rgba(125, 211, 252, 0.34); border-radius: 9px; padding: 3px 10px; margin-right: 6px; margin-top: 6px; }
.export-cta { display: flex; align-items: center; gap: 16px; }

/* Streamlit Buttons & Tabs */
.stTabs [data-baseweb="tab-list"] { gap: 7px; background: rgba(17, 26, 46, 0.74); padding: 5px; border-radius: 13px; border: 1px solid rgba(148, 163, 184, 0.16); }
.stTabs [data-baseweb="tab"] { border-radius: 10px !important; font-family: var(--font-display) !important; font-weight: 600 !important; font-size: 0.9rem !important; color: #94A3B8 !important; padding: 8px 15px !important; }
.stTabs [aria-selected="true"] { background: linear-gradient(135deg, #3B82F6 0%, #6366F1 100%) !important; color: #FFFFFF !important; }
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] { display: none !important; }

.stDownloadButton > button, .stFormSubmitButton > button, .stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #3B82F6 0%, #6366F1 100%) !important;
    color: #FFFFFF !important;
    border: 1px solid rgba(186, 230, 253, 0.32) !important;
    border-radius: 12px !important;
    font-family: var(--font-display) !important;
    font-weight: 600 !important;
    font-size: 0.9rem !important;
    padding: 0.58rem 1rem !important;
    box-shadow: 0 5px 16px rgba(59, 130, 246, 0.3) !important;
    transition: transform 0.16s ease, filter 0.16s ease !important;
}
.stDownloadButton > button:hover, .stFormSubmitButton > button:hover, .stButton > button[kind="primary"]:hover {
    filter: brightness(1.09);
    transform: translateY(-1px);
}
.stButton > button[kind="secondary"] {
    background: rgba(17, 26, 48, 0.88) !important;
    color: #E2E8F0 !important;
    border: 1px solid rgba(148, 163, 184, 0.22) !important;
    border-radius: 12px !important;
    font-family: var(--font-display) !important;
    font-weight: 500 !important;
    font-size: 0.87rem !important;
    padding: 0.52rem 0.85rem !important;
    transition: transform 0.16s ease, border-color 0.16s ease, background 0.16s ease !important;
}
.stButton > button[kind="secondary"]:hover {
    background: rgba(30, 46, 82, 0.95) !important;
    border-color: rgba(125, 211, 252, 0.52) !important;
    color: #FFFFFF !important;
    transform: translateY(-1px);
}

div[data-testid="stFileUploaderDropzone"] {
    background: rgba(11, 18, 34, 0.72) !important;
    border: 1.5px dashed rgba(125, 211, 252, 0.42) !important;
    border-radius: 14px !important;
}

.crm-footer {
    margin-top: 1.8rem;
    padding-top: 1rem;
    border-top: 1px solid rgba(148, 163, 184, 0.14);
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 10px;
    color: #94A3B8;
    font-size: 0.85rem;
}
.crm-footer b { color: #E2E8F0; font-family: var(--font-display); font-weight: 600; }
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
    "Champions": "👑 Champions",
    "Loyal Customers": "⭐ Loyal",
    "Potential Loyalists": "📈 Potential",
    "At Risk": "⚠️ At Risk",
    "Lost Customers": "🛑 Lost",
    "Others": "👤 Others",
}

REQUIRED_BASE_COLS = {"InvoiceNo", "InvoiceDate", "Quantity", "UnitPrice", "CustomerID"}

WORKFLOW_STEPS = [
    {
        "num": 1,
        "key": "step1",
        "btn": "Bước 1 · Nạp & Làm sạch",
        "title": "Nạp Dữ liệu & Làm sạch 6 bước",
        "module": "data_cleaning.py",
        "short": "Đọc dữ liệu gốc, lọc đơn hủy/trùng lặp và kiểm toán chất lượng",
        "desc": "Giới thiệu nền tảng và chạy quy trình làm sạch 6 bước tự động biến hơn 1 triệu dòng hóa đơn thô thành dữ liệu sạch sẵn sàng phân tích.",
    },
    {
        "num": 2,
        "key": "step2",
        "btn": "Bước 2 · Phân khúc RFM",
        "title": "Phân tích & Phân khúc Khách hàng RFM",
        "module": "rfm_segmentation.py",
        "short": "Chấm điểm phân vị R-F-M (1–5) & chia 5 nhóm mục tiêu",
        "desc": "Tính toán 3 chỉ số Recency – Frequency – Monetary trên dữ liệu Năm 1, phân loại thành 5 phân khúc và cho phép bấm xem trực tiếp danh sách từng nhóm.",
    },
    {
        "num": 3,
        "key": "step3",
        "btn": "Bước 3 · Kiểm chứng & Chiến lược",
        "title": "Kiểm chứng Năm 2 & Hoạch định Ngân sách",
        "module": "validation_and_risk.py",
        "short": "Đo tỷ lệ mua lại Năm 2, chỉ số AUC & mô phỏng ngân sách",
        "desc": "Đối chiếu phân khúc Năm 1 sang hành vi mua hàng thực tế Năm 2 để kiểm chứng độ chính xác (AUC) và phân bổ ngân sách Marketing tối ưu.",
    },
    {
        "num": 4,
        "key": "step4",
        "btn": "Bước 4 · Tra cứu 360° & SĐT",
        "title": "Tra cứu Hồ sơ Customer 360° & Danh bạ SĐT",
        "module": "app.py (CRM)",
        "short": "Kiểm tra/đăng ký SĐT & xem Radar R-F-M từng khách hàng",
        "desc": "Nhận diện nhanh khách hàng cũ/mới theo số điện thoại, xem điểm R-F-M chi tiết, biểu đồ Radar so sánh trung bình và 20 giao dịch gần nhất.",
    },
    {
        "num": 5,
        "key": "step5",
        "btn": "Bước 5 · Tổng hợp & Báo cáo",
        "title": "Tổng hợp Điều hành & Xuất Báo cáo",
        "module": "main.py / Excel Export",
        "short": "2 Khung nhóm KH, xu hướng tháng & tải Excel 4 sheet",
        "desc": "Nhìn toàn cảnh 2 nhóm Tăng trưởng vs. Rủi ro, theo dõi xu hướng doanh thu toàn kỳ và tải trọn bộ báo cáo Excel 4 sheet hoặc CSV từng phân khúc.",
    },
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
# CÁC COMPONENT GIAO DIỆN CHUYÊN NGHIỆP CHO BỐ CỤC 3 PHẦN
# ==============================================================================

def style_dark_chart(fig, height=310, show_ygrid=True):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Nunito, Lexend, sans-serif", color="#CBD5E1", size=13),
        height=height,
        margin=dict(l=8, r=14, t=12, b=10),
        xaxis=dict(showgrid=False, zeroline=False, linecolor="rgba(148, 163, 184, 0.18)"),
        yaxis=dict(
            showgrid=show_ygrid,
            gridcolor="rgba(148, 163, 184, 0.11)",
            griddash="dot",
            zeroline=False,
            linecolor="rgba(148, 163, 184, 0.18)",
        ),
        hoverlabel=dict(
            bgcolor="#0B1224",
            bordercolor="#3B82F6",
            font_color="#F8FAFC",
            font_family="Nunito, sans-serif",
            font_size=12.5,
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


def render_kpi_grid_4(cards_html: list):
    st.markdown(f'<div class="kpi-grid-4">{"".join(cards_html)}</div>', unsafe_allow_html=True)


def card_header(title, subtitle):
    st.markdown(f'<p class="card-title">{title}</p><p class="card-sub">{subtitle}</p>', unsafe_allow_html=True)


def score_dots_html(label, score, color):
    s = max(0, min(5, int(score)))
    dots = "".join(
        f'<span class="m-dot" style="background:{color if i < s else "rgba(51,65,85,0.85)"};"></span>'
        for i in range(5)
    )
    return f'<div class="meter-item"><span class="meter-lbl">{label} {s}/5</span><div class="meter-dots">{dots}</div></div>'


def render_step_header(step_idx: int):
    info = WORKFLOW_STEPS[step_idx]
    segs = []
    for i in range(5):
        if i < step_idx:
            bg = "#34D399"
        elif i == step_idx:
            bg = "linear-gradient(90deg, #38BDF8, #6366F1)"
        else:
            bg = "rgba(30, 41, 59, 0.95)"
        segs.append(f'<div class="step-prog-seg" style="background:{bg};"></div>')
    st.markdown(
        f'<div class="step-header-card">'
        f'<div class="step-badge-row">'
        f'<span class="step-chip">✦ BƯỚC {info["num"]} / 5 · QUY TRÌNH PHÂN TÍCH</span>'
        f'<span class="step-mod-chip">Module: {info["module"]}</span>'
        f'</div>'
        f'<h1 class="step-h1">{info["title"]}</h1>'
        f'<p class="step-desc">{info["desc"]}</p>'
        f'<div class="step-prog-track">{"".join(segs)}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )


def render_step_footer_nav(step_idx: int):
    st.write("")
    n_left, n_mid, n_right = st.columns([1.2, 1.4, 1.2])
    with n_left:
        if step_idx > 0:
            prev_s = WORKFLOW_STEPS[step_idx - 1]
            if st.button(f"← Bước {prev_s['num']}", key=f"nav_prev_{step_idx}", use_container_width=True, type="secondary"):
                st.session_state["current_step"] = step_idx - 1
                st.rerun()
    with n_mid:
        st.markdown(
            f'<div style="text-align:center;color:#94A3B8;font-size:0.86rem;padding-top:8px;">'
            f'Đang ở <b style="color:#F8FAFC;">Bước {step_idx + 1} / 5</b> · {WORKFLOW_STEPS[step_idx]["btn"].split("·")[-1].strip()}'
            f'</div>',
            unsafe_allow_html=True,
        )
    with n_right:
        if step_idx < len(WORKFLOW_STEPS) - 1:
            next_s = WORKFLOW_STEPS[step_idx + 1]
            if st.button(f"Sang Bước {next_s['num']} →", key=f"nav_next_{step_idx}", use_container_width=True, type="primary"):
                st.session_state["current_step"] = step_idx + 1
                st.rerun()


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


def _toggle_active_segment(seg_name: str):
    if st.session_state.get("active_segment") == seg_name:
        st.session_state["active_segment"] = None
    else:
        st.session_state["active_segment"] = seg_name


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
    key_prefix: str = "global_exp",
):
    if not seg_name or rfm_df is None or rfm_df.empty:
        return

    src_df = val_df if (val_df is not None and not val_df.empty) else rfm_df
    seg_df = src_df[src_df["Segment"] == seg_name].copy()

    fg = ALL_SEG_COLORS.get(seg_name, "#38BDF8")
    bg = ALL_SEG_BG.get(seg_name, "rgba(56,189,248,0.16)")
    ico = SEG_ICONS.get(seg_name, KPI_ICONS["users"])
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

    with st.container(border=True):
        h_left, h_right = st.columns([5.5, 1.2])
        with h_left:
            st.markdown(
                f'<div class="seg-drawer-banner" style="border-left-color:{fg};">'
                f'<div class="seg-drawer-left">'
                f'<div class="seg-drawer-ico" style="background:{bg};color:{fg};">{ico}</div>'
                f'<div>'
                f'<div class="seg-drawer-title">Khách hàng phân khúc · {seg_name} '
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
                st.session_state["active_segment"] = None
                st.rerun()

        st.write("")
        st.markdown(
            f'<div class="seg-mini-grid">'
            f'<div class="seg-mini-box"><div class="seg-mini-lbl">Số khách hàng</div><div class="seg-mini-val" style="color:{fg};">{seg_kh:,}</div><div class="seg-mini-sub">Chiếm {seg_kh_pct:.1f}% tập KH</div></div>'
            f'<div class="seg-mini-box"><div class="seg-mini-lbl">Doanh thu Năm 1</div><div class="seg-mini-val">£{seg_dt/1e6:,.2f}M</div><div class="seg-mini-sub">Đóng góp {seg_dt_pct:.1f}% tổng DT</div></div>'
            f'<div class="seg-mini-box"><div class="seg-mini-lbl">R · F · M trung bình</div><div class="seg-mini-val" style="font-size:0.98rem;">{avg_r:.0f}d · {avg_f:.1f}đ · £{avg_m:,.0f}</div><div class="seg-mini-sub">Hành vi trung bình nhóm</div></div>'
            f'<div class="seg-mini-box"><div class="seg-mini-lbl">Quay lại Năm 2</div><div class="seg-mini-val" style="color:#5EEAD4;">{ret_rate:.1f}%</div><div class="seg-mini-sub">DT Năm 2: £{y2_rev/1e6:,.2f}M</div></div>'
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
            q_txt = st.text_input("Tìm Mã KH / Quốc gia:", placeholder="VD: 18102, UK...", key=f"{key_prefix}_search_{seg_name}")
        with fc2:
            y2_filter = st.selectbox("Năm 2:", ["Tất cả", "Đã quay lại", "Chưa quay lại"], key=f"{key_prefix}_y2f_{seg_name}")
        with fc3:
            sort_opt = st.selectbox(
                "Sắp xếp:",
                ["Chi tiêu Y1 ↓", "Tần suất mua ↓", "Mua gần nhất ↑", "Doanh thu Y2 ↓"],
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

        if y2_filter == "Đã quay lại":
            view_df = view_df[view_df["Returned_Y2"] == 1]
        elif y2_filter == "Chưa quay lại":
            view_df = view_df[view_df["Returned_Y2"] == 0]

        sort_map = {
            "Chi tiêu Y1 ↓": ("Monetary", False),
            "Tần suất mua ↓": ("Frequency", False),
            "Mua gần nhất ↑": ("Recency", True),
            "Doanh thu Y2 ↓": ("Y2_Monetary", False),
        }
        s_col, s_asc = sort_map[sort_opt]
        view_df = view_df.sort_values(s_col, ascending=s_asc).reset_index(drop=True)

        tb_l, tb_r = st.columns([2, 1.1])
        with tb_l:
            st.caption(f"Hiển thị **{len(view_df):,} / {seg_kh:,}** khách hàng thuộc nhóm **{seg_name}**")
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
            st.warning("Không tìm thấy khách hàng nào khớp với bộ lọc.")
            return

        display_tbl = view_df.assign(
            TrangThaiY2=np.where(view_df["Returned_Y2"] == 1, "✅ Quay lại", "⭕ Chưa"),
            DiemRFM=view_df["R_Score"].astype(str) + "-" + view_df["F_Score"].astype(str) + "-" + view_df["M_Score"].astype(str),
        )[
            ["CustomerID", "QuocGia", "LanMuaCuoi", "Recency", "Frequency", "Monetary", "DiemRFM", "TrangThaiY2", "Y2_Monetary"]
        ].rename(columns={
            "CustomerID": "Mã KH",
            "QuocGia": "Quốc gia",
            "LanMuaCuoi": "Mua cuối",
            "Recency": "R (ngày)",
            "Frequency": "F (đơn)",
            "Monetary": "Chi tiêu Y1 (£)",
            "DiemRFM": "R-F-M",
            "TrangThaiY2": "Năm 2",
            "Y2_Monetary": "DT Y2 (£)",
        })

        st.dataframe(
            display_tbl,
            use_container_width=True,
            hide_index=True,
            height=300,
            column_config={
                "R (ngày)": st.column_config.NumberColumn(format="%d"),
                "F (đơn)": st.column_config.NumberColumn(format="%d"),
                "Chi tiêu Y1 (£)": st.column_config.NumberColumn(format="£%,.2f"),
                "DT Y2 (£)": st.column_config.NumberColumn(format="£%,.2f"),
            },
        )

        cid_choices = view_df["CustomerID"].astype(str).tolist()
        sel_c = st.selectbox(
            f"🔍 Xem nhanh hồ sơ & sản phẩm đã mua của 1 khách hàng trong nhóm {seg_name}:",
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
                top_prods = [(str(r.Description)[:34], int(r.Quantity)) for r in tp.itertuples()]
            prod_html = (
                "".join(f'<span class="seg-prod-chip">{name} · <b>{qty:,} cái</b></span>' for name, qty in top_prods)
                if top_prods
                else '<span class="seg-prod-chip">Chưa có mô tả sản phẩm</span>'
            )
            y2_status_txt = f"Đã quay lại (£{cr['Y2_Monetary']:,.0f})" if cr["Returned_Y2"] == 1 else "Chưa quay lại Năm 2"
            st.markdown(
                f'<div class="seg-quick-box" style="border-left:4px solid {fg};">'
                f'<div class="profile-top" style="margin-bottom:5px;">'
                f'<span class="profile-id" style="font-size:1.1rem;">Khách hàng #{sel_c} · {cr["QuocGia"]}</span>'
                f'<span class="seg-badge" style="background:{fg};">{seg_name} · RFM {cr["RFM_Score"]}</span>'
                f'</div>'
                f'<div class="strat-desc">Mua cuối: <b style="color:#F8FAFC;">{cr["LanMuaCuoi"]}</b> ({int(cr["Recency"])} ngày trước) · '
                f'<b style="color:#F8FAFC;">{int(cr["Frequency"])} đơn</b> · Chi tiêu Y1: <b style="color:#5EEAD4;">£{cr["Monetary"]:,.2f}</b> · '
                f'Năm 2: <b style="color:#BAE6FD;">{y2_status_txt}</b></div>'
                f'<div class="meter-row" style="margin-top:9px;padding-top:9px;">{meters_inline}</div>'
                f'<div style="margin-top:8px;"><span class="gf-stat-lbl">Sản phẩm mua nhiều nhất:</span><br>{prod_html}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

            if not cust_tx.empty:
                with st.expander(f"Xem 10 giao dịch gần nhất của khách hàng #{sel_c}", expanded=False):
                    recent10 = cust_tx[["InvoiceNo", "InvoiceDate", "StockCode", "Description", "Quantity", "UnitPrice", "TotalPrice"]].head(10).rename(columns={
                        "InvoiceNo": "Mã hóa đơn",
                        "InvoiceDate": "Ngày mua",
                        "StockCode": "Mã SP",
                        "Description": "Mô tả sản phẩm",
                        "Quantity": "Số lượng",
                        "UnitPrice": "Đơn giá (£)",
                        "TotalPrice": "Thành tiền (£)",
                    })
                    st.dataframe(
                        recent10,
                        use_container_width=True,
                        hide_index=True,
                        column_config={
                            "Đơn giá (£)": st.column_config.NumberColumn(format="£%.2f"),
                            "Thành tiền (£)": st.column_config.NumberColumn(format="£%,.2f"),
                        },
                    )


def render_dual_customer_group_frames(rfm_df: pd.DataFrame, val_df: pd.DataFrame):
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
            ico = SEG_ICONS.get(seg, "")
            rule = SEG_RULES.get(seg, "")
            top1 = _top_customers_in_segment(rfm_df, seg, n=1)
            top_txt = f"Top: <b>#{top1[0][0]}</b> (£{top1[0][1]:,.0f})" if top1 else "—"
            if bar_mode == "rev":
                bar_w = min(100.0, max(4.0, float(srow["Ty_Trong_DT"])))
                right_stat = f"{int(srow['So_KH']):,} KH · <span style='color:{fg};'>{srow['Ty_Trong_DT']:.1f}% DT</span>"
            else:
                bar_w = min(100.0, max(4.0, float(vrow["Ty_Le_Mua_Lai"])))
                right_stat = f"{int(srow['So_KH']):,} KH · <span style='color:{fg};'>Mua lại {vrow['Ty_Le_Mua_Lai']:.1f}%</span>"

            rows_html.append(
                f'<div class="gf-seg-row" style="border-left-color:{fg};">'
                f'<div class="gf-seg-top">'
                f'<div class="gf-seg-left">'
                f'<div class="gf-seg-ico" style="background:{bg};color:{fg};">{ico}</div>'
                f'<span class="gf-seg-name">{seg}</span>'
                f'<span class="gf-rule-tag">{rule}</span>'
                f'</div>'
                f'<div class="gf-seg-nums">{right_stat}</div>'
                f'</div>'
                f'<div class="gf-bar-track"><div class="gf-bar-fill" style="width:{bar_w}%;background:{fg};"></div></div>'
                f'<div class="gf-seg-meta">'
                f'<span>R: <b>{srow["Recency_TB"]:.0f}d</b> · F: <b>{srow["Frequency_TB"]:.1f}đ</b> · M: <b>£{srow["Monetary_TB"]:,.0f}</b></span>'
                f'<span>{top_txt}</span>'
                f'</div>'
                f'</div>'
            )
        return "".join(rows_html)

    c_l, c_r = st.columns(2)
    with c_l:
        st.markdown(
            f'<div class="group-frame group-frame-growth">'
            f'<div class="gf-header">'
            f'{GROUP_GROWTH_SVG}'
            f'<div>'
            f'<div class="gf-kicker" style="color:#38BDF8;">KHUNG 01 · NHÓM TĂNG TRƯỞNG &amp; CỐT LÕI</div>'
            f'<div class="gf-title">Khách hàng Giá trị cao &amp; Tiềm năng</div>'
            f'<div class="gf-sub">Champions, Loyal Customers &amp; Potential Loyalists</div>'
            f'</div>'
            f'</div>'
            f'<div class="gf-stat-grid">'
            f'<div class="gf-stat-box"><div class="gf-stat-lbl">Tổng KH</div><div class="gf-stat-val" style="color:#60A5FA;">{g_kh:,}</div></div>'
            f'<div class="gf-stat-box"><div class="gf-stat-lbl">Đóng góp DT</div><div class="gf-stat-val" style="color:#34D399;">{g_dt_pct:.1f}%</div></div>'
            f'<div class="gf-stat-box"><div class="gf-stat-lbl">Mua lại Y2</div><div class="gf-stat-val" style="color:#38BDF8;">{g_ret:.1f}%</div></div>'
            f'</div>'
            f'{_build_seg_rows(growth_segs, bar_mode="rev")}'
            f'<div class="gf-foot-note"><span>Giá trị Y1: <b>£{g_dt/1e6:,.2f}M</b></span><span style="color:#6EE7B7;">✦ Giữ chân VIP</span></div>'
            f'</div>',
            unsafe_allow_html=True,
        )
        gb1, gb2, gb3 = st.columns(3)
        for btn_col, seg in zip((gb1, gb2, gb3), growth_segs):
            is_act = st.session_state.get("active_segment") == seg
            lbl = f"✓ {SEG_BTN_SHORT[seg]}" if is_act else SEG_BTN_SHORT[seg]
            if btn_col.button(lbl, key=f"s5_gf_btn_{seg}", use_container_width=True, type="primary" if is_act else "secondary"):
                _toggle_active_segment(seg)
                st.rerun()

    with c_r:
        st.markdown(
            f'<div class="group-frame group-frame-risk">'
            f'<div class="gf-header">'
            f'{GROUP_RISK_SVG}'
            f'<div>'
            f'<div class="gf-kicker" style="color:#FBBF24;">KHUNG 02 · RỦI RO &amp; TÁI KÍCH HOẠT</div>'
            f'<div class="gf-title">Khách hàng Giảm tương tác &amp; Rời bỏ</div>'
            f'<div class="gf-sub">At Risk, Lost Customers &amp; nhóm trung tính Others</div>'
            f'</div>'
            f'</div>'
            f'<div class="gf-stat-grid">'
            f'<div class="gf-stat-box"><div class="gf-stat-lbl">KH cần chú ý</div><div class="gf-stat-val" style="color:#FBBF24;">{r_kh:,}</div></div>'
            f'<div class="gf-stat-box"><div class="gf-stat-lbl">Doanh thu Y1</div><div class="gf-stat-val" style="color:#FB7185;">{r_dt_pct:.1f}%</div></div>'
            f'<div class="gf-stat-box"><div class="gf-stat-lbl">Mua lại Y2</div><div class="gf-stat-val" style="color:#FDA4AF;">{r_ret:.1f}%</div></div>'
            f'</div>'
            f'{_build_seg_rows(risk_segs, bar_mode="ret")}'
            f'<div class="gf-seg-row" style="border-left-color:#64748B;">'
            f'<div class="gf-seg-top">'
            f'<div class="gf-seg-left">'
            f'<div class="gf-seg-ico" style="background:rgba(100,116,139,0.2);color:#94A3B8;">{KPI_ICONS["users"]}</div>'
            f'<span class="gf-seg-name">Nhóm còn lại (Others)</span>'
            f'<span class="gf-rule-tag">Trung tính</span>'
            f'</div>'
            f'<div class="gf-seg-nums">{others_kh:,} KH ({others_pct:.1f}%)</div>'
            f'</div>'
            f'<div class="gf-seg-meta"><span>Chưa đạt ngưỡng phân hóa mạnh</span><span>Nuôi dưỡng định kỳ</span></div>'
            f'</div>'
            f'<div class="gf-foot-note"><span>DT cần bảo vệ: <b>£{r_dt/1e6:,.2f}M</b></span><span style="color:#FDE68A;">⚡ Cảnh báo sớm</span></div>'
            f'</div>',
            unsafe_allow_html=True,
        )
        rb1, rb2, rb3 = st.columns(3)
        for btn_col, seg in zip((rb1, rb2, rb3), ["At Risk", "Lost Customers", "Others"]):
            is_act = st.session_state.get("active_segment") == seg
            lbl = f"✓ {SEG_BTN_SHORT[seg]}" if is_act else SEG_BTN_SHORT[seg]
            if btn_col.button(lbl, key=f"s5_gf_btn_{seg}", use_container_width=True, type="primary" if is_act else "secondary"):
                _toggle_active_segment(seg)
                st.rerun()


def render_segment_spotlight_card(seg_name: str, summary_df: pd.DataFrame, val_sum_df: pd.DataFrame, rfm_df: pd.DataFrame):
    srow = summary_df.set_index("Segment").loc[seg_name]
    vrow = val_sum_df.set_index("Segment").loc[seg_name]
    fg = SEG_COLORS.get(seg_name, "#3B82F6")
    bg = SEG_BG.get(seg_name, "rgba(59,130,246,0.16)")
    ico = SEG_ICONS.get(seg_name, "")
    rule = SEG_RULES.get(seg_name, "")
    top3 = _top_customers_in_segment(rfm_df, seg_name, n=3)
    top_pills = (
        "".join(f'<span class="spot-cust-pill">#{cid} · £{mon:,.0f} · {freq}đ</span>' for cid, mon, freq in top3)
        if top3
        else '<span class="spot-cust-pill">Chưa có dữ liệu</span>'
    )
    st.markdown(
        f'<div class="spot-card" style="border-top:3px solid {fg};">'
        f'<div class="spot-head">'
        f'<div class="gf-seg-left">'
        f'<div class="persona-ico" style="background:{bg};color:{fg};">{ico}</div>'
        f'<div><div class="gf-title" style="font-size:1.05rem;">{seg_name}</div>'
        f'<div style="font-size:0.82rem;color:#94A3B8;">{SEG_SHORT_ACTION.get(seg_name, "")}</div></div>'
        f'</div>'
        f'<span class="persona-pct" style="background:{bg};color:{fg};border:1px solid {fg}55;">{rule}</span>'
        f'</div>'
        f'<div class="spot-metrics">'
        f'<div class="spot-m"><div class="spot-m-lbl">Số khách hàng</div><div class="spot-m-val">{int(srow["So_KH"]):,} <span style="font-size:0.75rem;color:{fg};">({srow["Ty_Trong_KH"]:.1f}%)</span></div></div>'
        f'<div class="spot-m"><div class="spot-m-lbl">Doanh thu Năm 1</div><div class="spot-m-val">£{srow["Tong_Doanh_Thu"]/1e6:,.2f}M <span style="font-size:0.75rem;color:#34D399;">({srow["Ty_Trong_DT"]:.1f}%)</span></div></div>'
        f'<div class="spot-m"><div class="spot-m-lbl">R · F · M TB</div><div class="spot-m-val" style="font-size:0.9rem;">{srow["Recency_TB"]:.0f}d · {srow["Frequency_TB"]:.1f}đ · £{srow["Monetary_TB"]:,.0f}</div></div>'
        f'<div class="spot-m"><div class="spot-m-lbl">Mua lại Năm 2</div><div class="spot-m-val" style="color:{fg};">{vrow["Ty_Le_Mua_Lai"]:.1f}% <span style="font-size:0.74rem;color:#94A3B8;">({vrow["Pct_DT_Y2"]:.1f}% DT)</span></div></div>'
        f'</div>'
        f'<div class="gf-stat-lbl">Top 3 khách hàng tiêu biểu:</div>'
        f'<div class="spot-top-list">{top_pills}</div>'
        f'<div class="spot-action" style="border-left-color:{fg};"><b style="color:#F8FAFC;">Đề xuất:</b> {STRATEGIES.get(seg_name, "")}</div>'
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
# KHỞI TẠO TRẠNG THÁI & NẠP NGUỒN DỮ LIỆU AN TOÀN
# ==============================================================================
if "custom_file_bytes" not in st.session_state:
    st.session_state["custom_file_bytes"] = None
    st.session_state["custom_file_name"] = None
if "current_step" not in st.session_state:
    st.session_state["current_step"] = 0
if "active_segment" not in st.session_state:
    st.session_state["active_segment"] = None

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

rfm_df = val_df = None
if df_clean is not None and load_error is None:
    try:
        rfm_df, val_df = compute_rfm_and_validation(df_clean)
    except Exception as exc:
        load_error = f"Lỗi khi tính toán phân khúc RFM: {exc}"

# ==============================================================================
# THANH TIÊU ĐỀ GỌN GÀNG TRÊN CÙNG (SLIM TOPBAR)
# ==============================================================================
status_txt = f"{len(df_clean):,} dòng sạch" if df_clean is not None else "Chờ nạp dữ liệu"
st.markdown(
    f'<div class="crm-topbar">'
    f'<div class="crm-brand">'
    f'{BRAND_LOGO_SVG}'
    f'<div><div class="crm-brand-title">RFM Enterprise CRM <span class="crm-ver-tag">PRO</span></div>'
    f'<div class="crm-brand-sub">Hệ thống Tự động Phân tích &amp; Phân khúc Khách hàng • Nhóm 07 · Khoa Kinh tế · HCM-UTE</div></div>'
    f'</div>'
    f'<div class="crm-badges">'
    f'<span class="crm-pill crm-pill-live"><span class="crm-dot"></span>{status_txt}</span>'
    f'<span class="crm-pill">GVHD: TS. Trần Vũ Hoàng</span>'
    f'</div>'
    f'</div>',
    unsafe_allow_html=True,
)

# ==============================================================================
# BỐ CỤC 3 PHẦN — TRÁI (QUY TRÌNH 5 BƯỚC) | GIỮA (LỚN NHẤT) | PHẢI (PHÂN KHÚC)
# ==============================================================================
col_left, col_center, col_right = st.columns([1.15, 3.35, 1.25], gap="medium")

step_idx = int(st.session_state.get("current_step", 0))
step_idx = max(0, min(len(WORKFLOW_STEPS) - 1, step_idx))

# ------------------------------------------------------------------------------
# PHẦN 1 (TRÁI): QUY TRÌNH CHẠY 5 BƯỚC & TRẠNG THÁI NGUỒN DỮ LIỆU
# ------------------------------------------------------------------------------
with col_left:
    with st.container(border=True):
        st.markdown(
            '<div class="rail-kicker">LỘ TRÌNH HỆ THỐNG</div>'
            '<div class="rail-title">Quy trình chạy 5 bước</div>'
            '<div class="rail-sub">Đi lần lượt từ Bước 1 → Bước 5 để theo dõi toàn bộ luồng xử lý của phần mềm.</div>',
            unsafe_allow_html=True,
        )
        for idx, s_info in enumerate(WORKFLOW_STEPS):
            is_cur = idx == step_idx
            is_done = idx < step_idx
            prefix = "● " if is_cur else ("✓ " if is_done else "○ ")
            if st.button(
                f"{prefix}{s_info['btn']}",
                key=f"left_step_btn_{idx}",
                use_container_width=True,
                type="primary" if is_cur else "secondary",
            ):
                st.session_state["current_step"] = idx
                st.rerun()
            st.markdown(
                f'<div class="step-meta-note"><b>{s_info["module"]}</b> — {s_info["short"]}</div>',
                unsafe_allow_html=True,
            )

    st.write("")
    with st.container(border=True):
        st.markdown(WORKFLOW_MINI_SVG, unsafe_allow_html=True)
        st.write("")
        if active_source and df_clean is not None:
            keep_pct_l = len(df_clean) / max(raw_rows or 1, 1) * 100
            st.markdown(
                f'<div class="rail-kicker">NGUỒN DỮ LIỆU</div>'
                f'<div style="font-size:0.86rem;color:#F1F5F9;font-weight:600;word-break:break-word;">📄 {active_source}</div>'
                f'<div style="font-size:0.81rem;color:#94A3B8;margin-top:4px;">Giữ <b style="color:#5EEAD4;">{keep_pct_l:.1f}%</b> ({len(df_clean):,} / {raw_rows:,} dòng)</div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                '<div class="rail-kicker">NGUỒN DỮ LIỆU</div>'
                '<div style="font-size:0.84rem;color:#FBBF24;">Chưa nạp tập dữ liệu nguồn</div>',
                unsafe_allow_html=True,
            )

# ------------------------------------------------------------------------------
# PHẦN 3 (PHẢI): TÓM TẮT NHANH & 5 PHÂN KHÚC BẤM XEM KHÁCH HÀNG MỌI LÚC
# ------------------------------------------------------------------------------
with col_right:
    if df_clean is not None and rfm_df is not None and val_df is not None and load_error is None:
        summary_r = _safe_summary_5_segments(rfm_df)
        val_sum_r = _safe_validation_5_segments(val_df)
        score_sum_r = val_df["R_Score"] + val_df["F_Score"] + val_df["M_Score"]
        auc_r = _compute_auc_safe(val_df["Returned_Y2"], score_sum_r)

        with st.container(border=True):
            st.markdown(
                '<div class="rail-kicker">CHỈ SỐ CỐT LÕI</div>'
                '<div class="rail-title">Tóm tắt nhanh</div>',
                unsafe_allow_html=True,
            )
            st.markdown(
                f'<div class="right-stat-grid">'
                f'<div class="right-stat-box"><div class="right-stat-lbl">Khách hàng</div><div class="right-stat-val" style="color:#7DD3FC;">{df_clean["CustomerID"].nunique():,}</div></div>'
                f'<div class="right-stat-box"><div class="right-stat-lbl">Doanh thu</div><div class="right-stat-val" style="color:#5EEAD4;">£{df_clean["TotalPrice"].sum()/1e6:,.2f}M</div></div>'
                f'<div class="right-stat-box"><div class="right-stat-lbl">AUC Năm 2</div><div class="right-stat-val" style="color:#A5B4FC;">{auc_r:.3f}</div></div>'
                f'<div class="right-stat-box"><div class="right-stat-lbl">Hóa đơn</div><div class="right-stat-val">{df_clean["InvoiceNo"].nunique():,}</div></div>'
                f'</div>',
                unsafe_allow_html=True,
            )

        st.write("")
        with st.container(border=True):
            st.markdown(
                '<div class="rail-kicker">KHÁM PHÁ PHÂN KHÚC</div>'
                '<div class="rail-title">5 Nhóm Khách hàng</div>'
                '<div class="rail-sub">Bấm vào bất kỳ nhóm nào để xem ngay danh sách khách hàng ở khung giữa.</div>',
                unsafe_allow_html=True,
            )
            for row in summary_r.itertuples():
                fg = SEG_COLORS.get(row.Segment, "#38BDF8")
                bar_w = min(100.0, max(5.0, float(row.Ty_Trong_DT)))
                is_act = st.session_state.get("active_segment") == row.Segment
                glow = f"box-shadow:0 0 0 1.5px {fg};" if is_act else ""
                st.markdown(
                    f'<div class="right-seg-card" style="border-left-color:{fg};{glow}">'
                    f'<div class="right-seg-top">'
                    f'<span class="right-seg-name">{row.Segment}</span>'
                    f'<span class="right-seg-count" style="color:{fg};">{int(row.So_KH):,} KH</span>'
                    f'</div>'
                    f'<div class="right-seg-bar"><div class="right-seg-fill" style="width:{bar_w}%;background:{fg};"></div></div>'
                    f'<div class="right-seg-meta"><span>{row.Ty_Trong_DT:.1f}% DT</span><span>TB £{row.Monetary_TB:,.0f}</span></div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
                b_lbl = "✓ Đang mở danh sách" if is_act else f"Xem KH {row.Segment.split()[0]} ›"
                if st.button(b_lbl, key=f"right_seg_btn_{row.Segment}", use_container_width=True, type="primary" if is_act else "secondary"):
                    _toggle_active_segment(row.Segment)
                    st.rerun()

        st.write("")
        with st.container(border=True):
            st.markdown(
                f'<div class="export-cta" style="margin-bottom:10px;">{REPORT_SVG}'
                f'<div><div class="rail-title" style="font-size:0.98rem;">Báo cáo Excel</div>'
                f'<div style="font-size:0.8rem;color:#94A3B8;line-height:1.4;">Trọn bộ 4 sheet tự động cho thuyết trình</div>'
                f'</div></div>',
                unsafe_allow_html=True,
            )
            excel_quick = build_excel_report(raw_rows, df_clean, log_df, rfm_df, val_df)
            st.download_button(
                "Tải Báo cáo (.xlsx)",
                data=excel_quick,
                file_name="Bao_Cao_Tong_Hop_RFM_Nhom07.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
                key="dl_excel_right_rail",
            )
    else:
        with st.container(border=True):
            st.markdown(
                '<div class="rail-kicker">TRẠNG THÁI HỆ THỐNG</div>'
                '<div class="rail-title">Chờ nạp dữ liệu</div>'
                '<div class="rail-sub">Sau khi tải lên tệp dữ liệu giao dịch ở khung giữa, 5 nhóm phân khúc RFM và nút xuất báo cáo nhanh sẽ tự động xuất hiện tại đây.</div>',
                unsafe_allow_html=True,
            )

# ------------------------------------------------------------------------------
# PHẦN 2 (GIỮA — CHIẾM DIỆN TÍCH LỚN NHẤT): NỘI DUNG CHÍNH THEO TỪNG BƯỚC
# ------------------------------------------------------------------------------
with col_center:
    # Xử lý lỗi dữ liệu hoặc trạng thái chưa có file
    if load_error is not None:
        with st.container(border=True):
            card_header("Phát hiện lỗi khi xử lý dữ liệu", "Hệ thống đã chặn lỗi an toàn để bảo vệ phiên làm việc")
            st.error(load_error)
            if st.session_state["custom_file_bytes"] is not None:
                if st.button("Gỡ file lỗi & thử lại", key="err_reset_btn", type="primary"):
                    st.session_state["custom_file_bytes"] = None
                    st.session_state["custom_file_name"] = None
                    st.cache_data.clear()
                    st.rerun()
        st.stop()

    if df_clean is None:
        with st.container(border=True):
            st.markdown(
                f'<div class="empty-state-box" style="margin-top:0;margin-bottom:14px;">'
                f'{UPLOAD_WELCOME_SVG}'
                f'<div>'
                f'<div class="step-chip" style="margin-bottom:8px;">BƯỚC 1 · NẠP DỮ LIỆU ĐẦU VÀO</div>'
                f'<div class="intro-title">Chào mừng đến với RFM Enterprise CRM</div>'
                f'<p class="intro-text" style="margin:0;">Chưa tìm thấy tệp mặc định trên server. Hãy kéo thả <b>online_retail_II.csv.zip</b> (hoặc <b>.csv / .xlsx</b>) vào khung dưới để hệ thống tự động chạy đủ 5 bước phân tích.</p>'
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

    # Thanh tiêu đề bước hiện tại (Step X / 5 + Progress bar)
    render_step_header(step_idx)

    # Nếu người dùng bấm chọn 1 phân khúc ở Cột Phải (hoặc bất kỳ nút phân khúc nào) -> hiện ngay Danh sách KH chi tiết ở đầu Cột Giữa!
    if st.session_state.get("active_segment"):
        render_segment_customer_explorer(
            st.session_state["active_segment"],
            rfm_df,
            val_df,
            df_clean,
            key_prefix=f"step{step_idx}_exp",
        )
        st.write("")

    # ==========================================================================
    # BƯỚC 1: GIỚI THIỆU, NẠP & LÀM SẠCH DỮ LIỆU 6 BƯỚC
    # ==========================================================================
    if step_idx == 0:
        with st.container(border=True):
            st.markdown(
                f'<div class="intro-compact">'
                f'<div>'
                f'<div class="rail-kicker" style="color:#5EEAD4;">GIỚI THIỆU NỀN TẢNG WEB</div>'
                f'<div class="intro-title">Tự động hóa phân khúc khách hàng TMĐT bằng Python &amp; RFM</div>'
                f'<p class="intro-text">'
                f'<b>RFM Enterprise CRM</b> chuyển hóa <b>{raw_rows:,} dòng giao dịch thô</b> thành <b>{len(df_clean):,} dòng dữ liệu chuẩn</b> '
                f'({df_clean["CustomerID"].nunique():,} khách hàng), giúp doanh nghiệp nhận diện rõ nhóm VIP mang lại lợi nhuận cốt lõi và nhóm có nguy cơ rời bỏ thay vì khuyến mãi đại trà.'
                f'</p>'
                f'<div class="intro-pills">'
                f'<span class="intro-pill">✓ Làm sạch 6 bước</span>'
                f'<span class="intro-pill">✓ Phân vị RFM 1–5</span>'
                f'<span class="intro-pill">✓ Kiểm chứng Năm 2</span>'
                f'<span class="intro-pill">✓ Tra cứu 360° &amp; SĐT</span>'
                f'</div>'
                f'</div>'
                f'<div>{INTRO_WEB_SVG}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

        st.write("")
        avg_order = df_clean.groupby("InvoiceNo")["TotalPrice"].sum().mean() if df_clean["InvoiceNo"].nunique() > 0 else 0.0
        render_kpi_grid_4([
            kpi_card_html("Dòng dữ liệu sạch", f"{len(df_clean):,}", f"Giữ <b>{len(df_clean)/max(raw_rows,1)*100:.1f}%</b> từ {raw_rows:,} gốc", "data", "#60A5FA", "rgba(59,130,246,0.16)"),
            kpi_card_html("Khách hàng", f"{df_clean['CustomerID'].nunique():,}", f"Trên <b>{df_clean['InvoiceNo'].nunique():,}</b> hóa đơn", "users", "#38BDF8", "rgba(56,189,248,0.16)"),
            kpi_card_html("Doanh thu sạch", f"£{df_clean['TotalPrice'].sum()/1e6:,.2f}M", f"TB <b>£{avg_order:,.0f}</b> / đơn", "revenue", "#34D399", "rgba(16,185,129,0.16)"),
            kpi_card_html("Thị trường", f"{df_clean['Country'].nunique()} QG", "Giai đoạn <b>12/09–12/11</b>", "globe", "#FBBF24", "rgba(245,158,11,0.16)"),
        ])

        with st.container(border=True):
            card_header("Phễu làm sạch dữ liệu 6 bước (data_cleaning.py)", "Mỗi bước lọc tự động loại bỏ bản ghi thiếu CustomerID, trùng lặp, đơn hủy và mã dịch vụ")
            fig_funnel = go.Figure(
                go.Funnel(
                    y=log_df["Bước"],
                    x=log_df["Số dòng còn lại"],
                    textposition="inside",
                    textinfo="value+percent initial",
                    textfont=dict(color="#FFFFFF", size=12, family="Lexend, sans-serif"),
                    marker=dict(color=["#1E40AF", "#2563EB", "#3B82F6", "#0284C7", "#0EA5E9", "#14B8A6", "#10B981"][:len(log_df)]),
                    hovertemplate="<b>%{y}</b><br>Còn lại: %{x:,.0f} dòng<extra></extra>",
                )
            )
            st.plotly_chart(style_dark_chart(fig_funnel, height=320, show_ygrid=False), use_container_width=True)

        st.write("")
        with st.container(border=True):
            t1, t2, t3 = st.tabs(["📋 Nhật ký làm sạch 6 bước", "👀 Xem trước 20 dòng sạch", "⬆️ Nạp / Đổi tập dữ liệu"])
            with t1:
                st.dataframe(log_df, use_container_width=True, hide_index=True)
            with t2:
                st.dataframe(df_clean.head(20), use_container_width=True, hide_index=True)
            with t3:
                if active_source:
                    st.success(f"Đang sử dụng: **`{active_source}`** — {len(df_clean):,} dòng sạch / {raw_rows:,} dòng gốc ({len(df_clean)/raw_rows*100:.1f}%)")
                new_up = st.file_uploader("Tải lên bộ dữ liệu khác (CSV / XLSX / ZIP):", type=["csv", "xlsx", "xls", "zip"], key="step1_up")
                cb1, cb2 = st.columns([1, 1.8])
                if new_up is not None and cb1.button("Áp dụng dữ liệu mới", type="primary"):
                    try:
                        b_val = new_up.getvalue()
                        _ = load_and_clean_from_bytes(b_val, new_up.name)
                        st.session_state["custom_file_bytes"] = b_val
                        st.session_state["custom_file_name"] = new_up.name
                        st.rerun()
                    except Exception as exc:
                        st.error(f"File không hợp lệ: {exc}")
                if st.session_state["custom_file_bytes"] is not None and cb2.button("Khôi phục dữ liệu mặc định", type="secondary"):
                    st.session_state["custom_file_bytes"] = None
                    st.session_state["custom_file_name"] = None
                    st.rerun()

    # ==========================================================================
    # BƯỚC 2: PHÂN TÍCH & PHÂN KHÚC KHÁCH HÀNG RFM (NĂM 1)
    # ==========================================================================
    elif step_idx == 1:
        summary = _safe_summary_5_segments(rfm_df)
        val_sum_s2 = _safe_validation_5_segments(val_df)

        with st.container(border=True):
            c_txt, c_svg = st.columns([1.1, 1.2])
            with c_txt:
                card_header("Nguyên lý chấm điểm RFM (Năm 1)", "Mỗi khách hàng được chấm điểm phân vị 1–5 theo Độ gần nhất (R), Tần suất (F) và Giá trị chi tiêu (M). Bấm vào từng thẻ bên dưới để xem danh sách KH.")
            with c_svg:
                st.markdown(RFM_PILLARS_SVG, unsafe_allow_html=True)

            st.write("")
            p_cols = st.columns(5)
            for col_box, row in zip(p_cols, summary.itertuples()):
                fg = SEG_COLORS.get(row.Segment, "#3B82F6")
                bg = SEG_BG.get(row.Segment, "rgba(59,130,246,0.16)")
                ico = SEG_ICONS.get(row.Segment, "")
                bar_w = min(100.0, max(5.0, float(row.Ty_Trong_DT)))
                is_act = st.session_state.get("active_segment") == row.Segment
                glow = f"box-shadow:0 0 0 2px {fg};" if is_act else ""
                col_box.markdown(
                    f'<div class="persona-card" style="border-top:3px solid {fg};{glow}">'
                    f'<div class="persona-top">'
                    f'<div class="persona-ico" style="background:{bg};color:{fg};">{ico}</div>'
                    f'<span class="persona-pct" style="background:{bg};color:{fg};">{row.Ty_Trong_KH:.1f}%</span>'
                    f'</div>'
                    f'<div class="persona-name">{row.Segment}</div>'
                    f'<div class="persona-count">{int(row.So_KH):,}</div>'
                    f'<div class="persona-bar-track"><div class="persona-bar-fill" style="width:{bar_w}%;background:{fg};"></div></div>'
                    f'<div class="persona-foot">{row.Ty_Trong_DT:.1f}% DT</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
                lbl = "✓ Đang xem" if is_act else "Xem KH ›"
                if col_box.button(lbl, key=f"s2_p_btn_{row.Segment}", use_container_width=True, type="primary" if is_act else "secondary"):
                    _toggle_active_segment(row.Segment)
                    st.rerun()

        st.write("")
        ch_l, ch_r = st.columns([1.05, 1])
        with ch_l:
            with st.container(border=True):
                card_header("Ma trận mật độ (R × F)", "Số lượng khách hàng theo điểm Recency (dọc) và Frequency (ngang)")
                heat = rfm_df.pivot_table(index="R_Score", columns="F_Score", values="CustomerID", aggfunc="count", fill_value=0).sort_index(ascending=False)
                fig_heat = px.imshow(
                    heat, text_auto=True,
                    color_continuous_scale=["#0B1224", "#1E3A8A", "#2563EB", "#38BDF8"],
                    labels=dict(x="Điểm F", y="Điểm R", color="Số KH"),
                )
                fig_heat.update_traces(hovertemplate="R=%{y} · F=%{x}<br>Số lượng: <b>%{z:,} KH</b><extra></extra>")
                fig_heat.update_layout(coloraxis_showscale=False)
                st.plotly_chart(style_dark_chart(fig_heat, height=310, show_ygrid=False), use_container_width=True)

        with ch_r:
            with st.container(border=True):
                card_header("So sánh chỉ số 5 phân khúc", "Chọn tiêu chí bên dưới để đối chiếu trực quan")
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
                    textfont=dict(family="Lexend, sans-serif", size=11),
                    hovertemplate=f"<b>%{{x}}</b><br>{hov_fmt}<extra></extra>",
                )
                fig_bar.update_layout(showlegend=False, xaxis_title="", yaxis_title="")
                st.plotly_chart(style_dark_chart(fig_bar, height=270), use_container_width=True)

        st.write("")
        with st.container(border=True):
            t_tbl, t_cmp = st.tabs(["📊 Bảng tổng hợp 5 phân khúc", "⚖️ So sánh trực tiếp 2 nhóm A vs B"])
            with t_tbl:
                display_sum = summary.rename(columns={
                    "Segment": "Phân khúc",
                    "So_KH": "Số KH",
                    "Ty_Trong_KH": "% KH",
                    "Recency_TB": "R TB (ngày)",
                    "Frequency_TB": "F TB (đơn)",
                    "Monetary_TB": "M TB (£)",
                    "Tong_Doanh_Thu": "Tổng DT (£)",
                    "Ty_Trong_DT": "% DT",
                })[["Phân khúc", "Số KH", "% KH", "R TB (ngày)", "F TB (đơn)", "M TB (£)", "Tổng DT (£)", "% DT"]]
                st.dataframe(
                    display_sum,
                    use_container_width=True,
                    hide_index=True,
                    column_config={
                        "% KH": st.column_config.ProgressColumn("% KH", format="%.1f%%", min_value=0, max_value=100),
                        "% DT": st.column_config.ProgressColumn("% DT", format="%.1f%%", min_value=0, max_value=100),
                        "R TB (ngày)": st.column_config.NumberColumn(format="%.1f"),
                        "F TB (đơn)": st.column_config.NumberColumn(format="%.1f"),
                        "M TB (£)": st.column_config.NumberColumn(format="£%,.0f"),
                        "Tổng DT (£)": st.column_config.NumberColumn(format="£%,.0f"),
                    },
                )
            with t_cmp:
                sp1, sp2 = st.columns(2)
                with sp1:
                    seg_a = st.selectbox("Nhóm A:", SEG_ORDER, index=0, key="s2_spot_a")
                    render_segment_spotlight_card(seg_a, summary, val_sum_s2, rfm_df)
                    if st.button(f"Xem danh sách KH {seg_a} ›", key="s2_open_a", use_container_width=True, type="secondary"):
                        st.session_state["active_segment"] = seg_a
                        st.rerun()
                with sp2:
                    seg_b = st.selectbox("Nhóm B:", SEG_ORDER, index=3, key="s2_spot_b")
                    render_segment_spotlight_card(seg_b, summary, val_sum_s2, rfm_df)
                    if st.button(f"Xem danh sách KH {seg_b} ›", key="s2_open_b", use_container_width=True, type="secondary"):
                        st.session_state["active_segment"] = seg_b
                        st.rerun()

    # ==========================================================================
    # BƯỚC 3: KIỂM CHỨNG NĂM 2 & CHIẾN LƯỢC MARKETING
    # ==========================================================================
    elif step_idx == 2:
        val_sum = _safe_validation_5_segments(val_df)
        score_sum = val_df["R_Score"] + val_df["F_Score"] + val_df["M_Score"]
        auc_score = _compute_auc_safe(val_df["Returned_Y2"], score_sum)
        champ_row = val_sum[val_sum["Segment"] == "Champions"].iloc[0]
        lost_row = val_sum[val_sum["Segment"] == "Lost Customers"].iloc[0]
        ret_gap = float(champ_row["Ty_Le_Mua_Lai"]) - float(lost_row["Ty_Le_Mua_Lai"])

        render_kpi_grid_4([
            kpi_card_html("Chỉ số AUC", f"{auc_score:.3f}", "Khả năng dự báo <b>Năm 2</b>", "spark", "#34D399", "rgba(16,185,129,0.16)"),
            kpi_card_html("VIP quay lại Y2", f"{champ_row['Ty_Le_Mua_Lai']:.1f}%", f"Hơn Lost <b>+{ret_gap:.1f} điểm %</b>", "check", "#60A5FA", "rgba(59,130,246,0.16)"),
            kpi_card_html("DT VIP Năm 2", f"{champ_row['Pct_DT_Y2']:.1f}%", f"Đạt <b>£{champ_row['Doanh_Thu_Y2']/1e6:,.2f}M</b>", "revenue", "#38BDF8", "rgba(56,189,248,0.16)"),
            kpi_card_html("Lost quay lại", f"{lost_row['Ty_Le_Mua_Lai']:.1f}%", f"Chỉ tạo <b>{lost_row['Pct_DT_Y2']:.1f}%</b> DT Y2", "filter", "#FB7185", "rgba(244,63,94,0.16)"),
        ])

        v1, v2 = st.columns(2)
        with v1:
            with st.container(border=True):
                card_header("Tỷ lệ mua lại thực tế Năm 2 (%)", "Tỷ lệ khách Năm 1 quay lại mua trong Năm 2")
                fig_ret = px.bar(
                    val_sum[::-1], x="Ty_Le_Mua_Lai", y="Segment", orientation="h",
                    color="Segment", color_discrete_map=SEG_COLORS, text="Ty_Le_Mua_Lai",
                )
                fig_ret.update_traces(
                    texttemplate="%{text:.1f}%", textposition="outside",
                    textfont=dict(family="Lexend, sans-serif", size=11.5),
                    hovertemplate="<b>%{y}</b><br>Tỷ lệ mua lại: %{x:.1f}%<extra></extra>",
                )
                fig_ret.update_layout(showlegend=False, xaxis_title="", yaxis_title="", xaxis_range=[0, 114])
                st.plotly_chart(style_dark_chart(fig_ret, height=285, show_ygrid=False), use_container_width=True)

        with v2:
            with st.container(border=True):
                card_header("Đóng góp doanh thu Năm 2 (%)", "Tỷ trọng doanh thu Năm 2 theo nhóm Năm 1")
                fig_rev = px.bar(
                    val_sum, x="Segment", y="Pct_DT_Y2",
                    color="Segment", color_discrete_map=SEG_COLORS, text="Pct_DT_Y2",
                )
                fig_rev.update_traces(
                    texttemplate="%{text:.1f}%", textposition="outside",
                    textfont=dict(family="Lexend, sans-serif", size=11.5),
                    hovertemplate="<b>%{x}</b><br>Đóng góp DT Y2: %{y:.1f}%<extra></extra>",
                )
                fig_rev.update_layout(showlegend=False, xaxis_title="", yaxis_title="", yaxis_range=[0, 88])
                st.plotly_chart(style_dark_chart(fig_rev, height=285), use_container_width=True)

        st.write("")
        with st.container(border=True):
            tb_bud, tb_str = st.tabs(["💰 Mô phỏng Phân bổ Ngân sách", "🎯 Chiến lược Marketing 5 Phân khúc"])
            with tb_bud:
                st.markdown(
                    f'<div class="card-head-art">{BUDGET_SIM_SVG}'
                    f'<div><p class="card-title" style="margin-bottom:2px;">Bộ mô phỏng phân bổ ngân sách Marketing</p>'
                    f'<p class="card-sub" style="margin:0;">Tự động tính ngân sách và chi phí tối ưu trên từng khách hàng theo mục tiêu</p>'
                    f'</div></div>',
                    unsafe_allow_html=True,
                )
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
            with tb_str:
                for row in val_sum.itertuples():
                    fg = SEG_COLORS.get(row.Segment, "#3B82F6")
                    bg = SEG_BG.get(row.Segment, "rgba(59,130,246,0.16)")
                    ico = SEG_ICONS.get(row.Segment, "")
                    st.markdown(
                        f'<div class="strat-card" style="border-left-color:{fg};">'
                        f'<div class="strat-icon" style="background:{bg};color:{fg};">{ico}</div>'
                        f'<div class="strat-body">'
                        f'<div class="strat-head"><span class="strat-name">{row.Segment}</span>'
                        f'<span class="strat-badge">Mua lại {row.Ty_Le_Mua_Lai}% · {row.Pct_DT_Y2}% DT</span></div>'
                        f'<div class="strat-desc">{STRATEGIES.get(row.Segment, "")}</div>'
                        f'</div></div>',
                        unsafe_allow_html=True,
                    )
                st.markdown('<div class="seg-click-hint">👆 Bấm vào phân khúc để mở danh sách khách hàng triển khai chiến dịch:</div>', unsafe_allow_html=True)
                scols = st.columns(5)
                for cb, seg in zip(scols, SEG_ORDER):
                    is_act = st.session_state.get("active_segment") == seg
                    lbl = f"✓ {SEG_BTN_SHORT[seg]}" if is_act else SEG_BTN_SHORT[seg]
                    if cb.button(lbl, key=f"s3_seg_btn_{seg}", use_container_width=True, type="primary" if is_act else "secondary"):
                        _toggle_active_segment(seg)
                        st.rerun()

    # ==========================================================================
    # BƯỚC 4: TRA CỨU KHÁCH HÀNG (CUSTOMER 360°) & QUẢN LÝ SĐT
    # ==========================================================================
    elif step_idx == 3:
        _init_phone_directory(rfm_df)
        sub_rfm, sub_phone = st.tabs(["🔍 Tra cứu RFM (Customer 360°)", "📱 Kiểm tra SĐT & Thêm khách hàng"])

        with sub_rfm:
            with st.container(border=True):
                card_header("Tra cứu hồ sơ khách hàng chi tiết", "Lọc theo phân khúc và chọn mã CustomerID để xem điểm R-F-M, biểu đồ Radar và lịch sử mua hàng")
                cf1, cf2 = st.columns([1, 1.5])
                with cf1:
                    seg_filter = st.selectbox("Lọc theo phân khúc:", ["Tất cả"] + SEG_ORDER)
                pool = rfm_df if seg_filter == "Tất cả" else rfm_df[rfm_df["Segment"] == seg_filter]
                cust_list = pool.sort_values("Monetary", ascending=False)["CustomerID"].tolist()
                with cf2:
                    selected_cid = st.selectbox("Chọn hoặc gõ mã CustomerID:", cust_list)

            if not cust_list:
                st.warning("Không có khách hàng nào khớp với bộ lọc hiện tại.")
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
                    f'<div class="profile-box" style="border-left-color:{scolor};">'
                    f'<div class="profile-top">'
                    f'<span class="profile-id">Khách hàng #{selected_cid}</span>'
                    f'<span class="seg-badge" style="background:{scolor};">{crow["Segment"]} · RFM {crow["RFM_Score"]}</span>'
                    f'</div>'
                    f'<div class="strat-desc">Chiến lược chăm sóc: <b style="color:#F8FAFC;">{STRATEGIES.get(crow["Segment"], "Theo dõi chu kỳ mua.")}</b></div>'
                    f'<div class="meter-row">{meters_html}</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )

                ret_lbl = "Đã quay lại" if y2_row["Returned_Y2"] == 1 else "Chưa quay lại"
                ret_fg = "#34D399" if y2_row["Returned_Y2"] == 1 else "#FB7185"
                ret_bg = "rgba(16,185,129,0.16)" if y2_row["Returned_Y2"] == 1 else "rgba(244,63,94,0.16)"
                render_kpi_grid_4([
                    kpi_card_html("Recency", f"{int(crow['Recency'])} ngày", f"Điểm <b>R = {int(crow['R_Score'])}/5</b>", "clock", "#60A5FA", "rgba(59,130,246,0.16)"),
                    kpi_card_html("Frequency", f"{int(crow['Frequency'])} đơn", f"Điểm <b>F = {int(crow['F_Score'])}/5</b>", "bag", "#38BDF8", "rgba(56,189,248,0.16)"),
                    kpi_card_html("Monetary", f"£{crow['Monetary']:,.0f}", f"Điểm <b>M = {int(crow['M_Score'])}/5</b>", "revenue", "#34D399", "rgba(16,185,129,0.16)"),
                    kpi_card_html("Năm 2", ret_lbl, f"DT Y2: <b>£{y2_row['Y2_Monetary']:,.0f}</b>", "check", ret_fg, ret_bg),
                ])

                r_col, h_col = st.columns([0.95, 1.45])
                with r_col:
                    with st.container(border=True):
                        card_header("Radar điểm R-F-M", f"KH #{selected_cid} vs. trung bình")
                        avg_r = float(rfm_df["R_Score"].mean())
                        avg_f = float(rfm_df["F_Score"].mean())
                        avg_m = float(rfm_df["M_Score"].mean())
                        cats = ["Recency (R)", "Frequency (F)", "Monetary (M)", "Recency (R)"]
                        fig_radar = go.Figure()
                        fig_radar.add_trace(go.Scatterpolar(
                            r=[avg_r, avg_f, avg_m, avg_r], theta=cats, fill="toself",
                            name="Trung bình", line=dict(color="#64748B", width=1.8, dash="dot"),
                            fillcolor="rgba(148, 163, 184, 0.14)",
                        ))
                        fig_radar.add_trace(go.Scatterpolar(
                            r=[int(crow["R_Score"]), int(crow["F_Score"]), int(crow["M_Score"]), int(crow["R_Score"])],
                            theta=cats, fill="toself", name=f"KH #{selected_cid}",
                            line=dict(color=scolor, width=2.5),
                            fillcolor=SEG_BG.get(crow["Segment"], "rgba(59,130,246,0.22)"),
                        ))
                        fig_radar.update_layout(
                            template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                            font=dict(family="Nunito, Lexend, sans-serif", color="#CBD5E1", size=12),
                            height=300, margin=dict(l=30, r=30, t=18, b=34),
                            polar=dict(
                                bgcolor="rgba(9, 15, 30, 0.55)",
                                radialaxis=dict(visible=True, range=[0, 5], tickvals=[1, 2, 3, 4, 5], gridcolor="rgba(148,163,184,0.18)"),
                                angularaxis=dict(gridcolor="rgba(148,163,184,0.18)"),
                            ),
                            legend=dict(orientation="h", y=-0.14, x=0.5, xanchor="center", font=dict(size=10.5)),
                        )
                        st.plotly_chart(fig_radar, use_container_width=True)

                with h_col:
                    with st.container(border=True):
                        card_header("Lịch sử giao dịch gần nhất", f"Tối đa 20 dòng gần nhất của KH #{selected_cid}")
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
                            hist, use_container_width=True, hide_index=True, height=300,
                            column_config={
                                "Đơn giá (£)": st.column_config.NumberColumn(format="£%.2f"),
                                "Thành tiền (£)": st.column_config.NumberColumn(format="£%,.2f"),
                            },
                        )

        with sub_phone:
            with st.container(border=True):
                card_header("Kiểm tra SĐT & Đăng ký khách hàng mới", "Nhập SĐT để nhận diện khách cũ hoặc mở form thêm khách hàng mới")
                raw_phone_in = st.text_input("Nhập số điện thoại khách hàng:", placeholder="Ví dụ: 0901234567 hoặc 0988 111 222", key="phone_search_input")
                norm_phone = _normalize_phone(raw_phone_in)
                phone_df = st.session_state["phone_directory"]

                if not raw_phone_in.strip():
                    st.markdown(
                        f'<div class="empty-state-box">{PHONE_READY_SVG}'
                        f'<div><p class="card-title" style="margin-bottom:4px;">Sẵn sàng tra cứu danh bạ CRM</p>'
                        f'<p class="card-sub" style="margin-bottom:6px;">Thử ngay với các SĐT mẫu đã có trong hệ thống:</p>'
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
                            f'<div class="profile-box" style="border-left-color:#10B981;">'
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
                        st.warning(f"🆕 **Chưa có khách hàng** với SĐT `{norm_phone}`. Nhập thông tin bên dưới để thêm mới:")
                        with st.form("add_customer_phone_form", clear_on_submit=True):
                            f1, f2 = st.columns(2)
                            with f1:
                                new_name = st.text_input("Họ và tên khách hàng *:", placeholder="Nguyễn Văn A")
                                new_email = st.text_input("Email:", placeholder="nguyenvana@gmail.com")
                            with f2:
                                new_cid = st.text_input("Mã CustomerID (nếu có):", placeholder="Để trống nếu khách mới")
                                new_seg = st.selectbox("Phân khúc khởi tạo:", ["Potential Loyalists", "Champions", "Loyal Customers", "At Risk", "Lost Customers"])
                            new_note = st.text_input("Ghi chú:", placeholder="Nguồn khách / Nhu cầu...")
                            submitted = st.form_submit_button("Lưu khách hàng mới", use_container_width=True)
                            if submitted:
                                if not new_name.strip():
                                    st.error("Vui lòng nhập Họ và tên khách hàng.")
                                else:
                                    new_row = pd.DataFrame([{
                                        "SDT": norm_phone, "HoTen": new_name.strip(), "Email": new_email.strip(),
                                        "CustomerID": new_cid.strip(), "PhanKhuc": new_seg, "GhiChu": new_note.strip(),
                                        "NgayTao": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M"),
                                    }])
                                    _save_phone_directory(pd.concat([phone_df, new_row], ignore_index=True))
                                    st.success(f"Đã thêm thành công **{new_name.strip()}** (SĐT: `{norm_phone}`)!")
                                    st.rerun()

            st.write("")
            with st.container(border=True):
                hl, hr = st.columns([2, 1])
                with hl:
                    card_header("Danh bạ khách hàng đã lưu", f"Tổng {len(st.session_state['phone_directory']):,} khách hàng")
                with hr:
                    csv_p = st.session_state["phone_directory"].to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig")
                    st.download_button("Tải danh bạ (.csv)", data=csv_p, file_name="danh_ba_khach_hang_sdt.csv", mime="text/csv", use_container_width=True)
                st.dataframe(
                    st.session_state["phone_directory"].rename(columns={
                        "SDT": "Số điện thoại", "HoTen": "Họ và tên", "Email": "Email",
                        "CustomerID": "Mã CustomerID", "PhanKhuc": "Phân khúc", "GhiChu": "Ghi chú", "NgayTao": "Ngày tạo",
                    }),
                    use_container_width=True,
                    hide_index=True,
                )

    # ==========================================================================
    # BƯỚC 5: TỔNG HỢP ĐIỀU HÀNH (2 KHUNG NHÓM KH) & XUẤT BÁO CÁO
    # ==========================================================================
    else:
        render_dual_customer_group_frames(rfm_df, val_df)

        st.write("")
        ch5_l, ch5_r = st.columns([1.35, 1])
        with ch5_l:
            with st.container(border=True):
                st.markdown(
                    f'<div class="card-head-art">{CHART_TREND_SVG}'
                    f'<div><p class="card-title" style="margin-bottom:2px;">Xu hướng doanh thu theo tháng</p>'
                    f'<p class="card-sub" style="margin:0;">Tổng doanh thu sạch (£) toàn kỳ 12/2009 – 12/2011</p>'
                    f'</div></div>',
                    unsafe_allow_html=True,
                )
                monthly = df_clean.assign(Thang=df_clean["InvoiceDate"].dt.to_period("M").astype(str)).groupby("Thang", as_index=False)["TotalPrice"].sum()
                fig_rev_m = px.area(monthly, x="Thang", y="TotalPrice")
                fig_rev_m.update_traces(
                    line=dict(color="#38BDF8", width=2.5),
                    fillcolor="rgba(56, 189, 248, 0.16)",
                    hovertemplate="<b>Tháng %{x}</b><br>Doanh thu: £%{y:,.0f}<extra></extra>",
                )
                fig_rev_m.update_layout(xaxis_title="", yaxis_title="")
                st.plotly_chart(style_dark_chart(fig_rev_m, height=285), use_container_width=True)

        with ch5_r:
            with st.container(border=True):
                card_header("Cơ cấu 5 phân khúc (Năm 1)", "Tỷ trọng khách hàng 5 nhóm mục tiêu")
                rfm_5_cnt = rfm_df[rfm_df["Segment"].isin(SEG_ORDER)]["Segment"].value_counts().reindex(SEG_ORDER).fillna(0).reset_index()
                rfm_5_cnt.columns = ["Phân khúc", "Số KH"]
                fig_donut = px.pie(rfm_5_cnt, names="Phân khúc", values="Số KH", color="Phân khúc", color_discrete_map=SEG_COLORS, hole=0.66)
                fig_donut.update_traces(
                    textinfo="percent", textposition="inside", textfont=dict(color="#FFFFFF", size=11, family="Lexend, sans-serif"),
                    hovertemplate="<b>%{label}</b><br>%{value:,} KH (%{percent})<extra></extra>",
                )
                fig_donut.update_layout(
                    showlegend=True,
                    legend=dict(orientation="h", y=-0.18, x=0.5, xanchor="center", font=dict(size=10)),
                    annotations=[dict(
                        text=f"<b>{int(rfm_5_cnt['Số KH'].sum()):,}</b><br><span style='font-size:11px;color:#94A3B8'>khách hàng</span>",
                        x=0.5, y=0.5, font_size=16, showarrow=False, font_color="#F8FAFC",
                    )],
                )
                st.plotly_chart(style_dark_chart(fig_donut, height=285, show_ygrid=False), use_container_width=True)

        st.write("")
        with st.container(border=True):
            ex_l, ex_r = st.columns([1.8, 1])
            with ex_l:
                st.markdown(
                    f'<div class="export-cta">{REPORT_SVG}'
                    f'<div><p class="card-title" style="margin-bottom:3px;">Xuất Báo cáo Tổng hợp (Excel 4 Sheet) &amp; Danh sách CSV</p>'
                    f'<p class="card-sub" style="margin:0;">Tải đầy đủ Nhật ký làm sạch, Thống kê 5 phân khúc RFM, Kiểm chứng Năm 2 &amp; Chiến lược, và Danh sách khách hàng.</p>'
                    f'</div></div>',
                    unsafe_allow_html=True,
                )
            with ex_r:
                st.write("")
                excel_s5 = build_excel_report(raw_rows, df_clean, log_df, rfm_df, val_df)
                st.download_button(
                    "Tải Báo cáo Excel (.xlsx)",
                    data=excel_s5,
                    file_name="Bao_Cao_Tong_Hop_RFM_Nhom07.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True,
                    key="dl_report_step5",
                )

            st.write("")
            cs1, cs2 = st.columns([1.4, 1])
            with cs1:
                export_seg = st.selectbox("Hoặc xuất nhanh CSV danh sách khách hàng theo phân khúc:", SEG_ORDER, key="step5_csv_seg")
            filt_s5 = rfm_df[rfm_df["Segment"] == export_seg].sort_values("Monetary", ascending=False)
            with cs2:
                st.write("")
                if filt_s5.empty:
                    st.caption(f"Không có KH nhóm {export_seg}.")
                else:
                    csv_s5 = filt_s5.to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig")
                    st.download_button(
                        f"Tải CSV {export_seg} ({len(filt_s5):,} KH)",
                        data=csv_s5,
                        file_name=f"rfm_{export_seg.lower().replace(' ', '_')}.csv",
                        mime="text/csv",
                        use_container_width=True,
                        key="dl_csv_step5",
                    )

    # Thanh chuyển bước trước / bước sau ở cuối khung giữa
    render_step_footer_nav(step_idx)

st.markdown(
    '<div class="crm-footer">'
    '<span><b>RFM Enterprise CRM</b> · Đồ án Lập trình căn bản Python</span>'
    '<span>Nhóm 07 · Khoa Kinh tế · HCM-UTE</span>'
    '</div>',
    unsafe_allow_html=True,
)
