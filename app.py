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
    page_title="RFM Enterprise CRM • Nhóm 07",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ==============================================================================
# BỘ HÌNH MINH HỌA VECTOR (SVG) ĐỘC QUYỀN — SẮC NÉT TRÊN MỌI MÀN HÌNH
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

HERO_SVG = (
    '<svg viewBox="0 0 420 240" fill="none" xmlns="http://www.w3.org/2000/svg" style="width:100%;max-width:410px;height:auto;display:block;">'
    '<defs>'
    '<linearGradient id="heroCardBg" x1="0" y1="0" x2="420" y2="240" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#1E293B" stop-opacity="0.88"/><stop offset="100%" stop-color="#0B1224" stop-opacity="0.95"/>'
    '</linearGradient>'
    '<linearGradient id="heroGlowA" x1="0" y1="0" x2="1" y2="1">'
    '<stop offset="0%" stop-color="#3B82F6" stop-opacity="0.45"/><stop offset="100%" stop-color="#06B6D4" stop-opacity="0"/>'
    '</linearGradient>'
    '<linearGradient id="heroBarBlue" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0%" stop-color="#60A5FA"/><stop offset="100%" stop-color="#2563EB"/>'
    '</linearGradient>'
    '<linearGradient id="heroBarCyan" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0%" stop-color="#38BDF8"/><stop offset="100%" stop-color="#0284C7"/>'
    '</linearGradient>'
    '<linearGradient id="heroBarEmerald" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0%" stop-color="#34D399"/><stop offset="100%" stop-color="#059669"/>'
    '</linearGradient>'
    '<linearGradient id="heroArea" x1="0" y1="60" x2="0" y2="178" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#38BDF8" stop-opacity="0.32"/><stop offset="100%" stop-color="#38BDF8" stop-opacity="0"/>'
    '</linearGradient>'
    '<linearGradient id="heroPill" x1="0" y1="0" x2="1" y2="0">'
    '<stop offset="0%" stop-color="#2563EB"/><stop offset="100%" stop-color="#4F46E5"/>'
    '</linearGradient>'
    '</defs>'
    # Outer glass frame & ambient halos
    '<rect x="10" y="10" width="400" height="220" rx="24" fill="url(#heroCardBg)" stroke="#334155" stroke-opacity="0.7" stroke-width="1.2"/>'
    '<circle cx="362" cy="48" r="56" fill="url(#heroGlowA)"/>'
    '<circle cx="62" cy="196" r="44" fill="#10B981" fill-opacity="0.1"/>'
    # Subtle grid lines
    '<g stroke="#1E293B" stroke-width="1">'
    '<line x1="36" y1="84" x2="252" y2="84" stroke-dasharray="3 4"/>'
    '<line x1="36" y1="116" x2="252" y2="116" stroke-dasharray="3 4"/>'
    '<line x1="36" y1="148" x2="252" y2="148" stroke-dasharray="3 4"/>'
    '</g>'
    # Main terminal window
    '<rect x="26" y="28" width="240" height="176" rx="18" fill="#090F1E" stroke="#334155" stroke-opacity="0.8" stroke-width="1.2"/>'
    '<circle cx="44" cy="45" r="4" fill="#F43F5E"/><circle cx="57" cy="45" r="4" fill="#F59E0B"/><circle cx="70" cy="45" r="4" fill="#10B981"/>'
    '<rect x="88" y="40" width="92" height="10" rx="5" fill="#1E293B"/>'
    '<rect x="192" y="40" width="58" height="10" rx="5" fill="#1E3A8A" fill-opacity="0.85"/>'
    '<text x="202" y="47.5" fill="#93C5FD" font-size="7" font-family="Lexend,sans-serif" font-weight="700">RFM LIVE</text>'
    # Area under trend line
    '<path d="M54 148 L92 126 L130 134 L168 96 L206 76 L236 86 L236 178 L54 178 Z" fill="url(#heroArea)"/>'
    # Baseline & 5 RFM bars
    '<line x1="42" y1="178" x2="250" y2="178" stroke="#334155" stroke-width="1.4"/>'
    '<rect x="48" y="144" width="24" height="34" rx="6" fill="url(#heroBarCyan)" fill-opacity="0.85"/>'
    '<rect x="84" y="124" width="24" height="54" rx="6" fill="url(#heroBarBlue)"/>'
    '<rect x="120" y="132" width="24" height="46" rx="6" fill="url(#heroBarCyan)"/>'
    '<rect x="156" y="96" width="24" height="82" rx="6" fill="url(#heroBarBlue)"/>'
    '<rect x="192" y="76" width="24" height="102" rx="6" fill="url(#heroBarEmerald)"/>'
    '<rect x="228" y="108" width="16" height="70" rx="5" fill="#6366F1" fill-opacity="0.8"/>'
    # Trend spline
    '<path d="M60 132 L96 112 L132 120 L168 84 L204 64 L236 94" stroke="#7DD3FC" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'
    '<circle cx="60" cy="132" r="4" fill="#090F1E" stroke="#7DD3FC" stroke-width="2.2"/>'
    '<circle cx="96" cy="112" r="4" fill="#090F1E" stroke="#7DD3FC" stroke-width="2.2"/>'
    '<circle cx="132" cy="120" r="4" fill="#090F1E" stroke="#7DD3FC" stroke-width="2.2"/>'
    '<circle cx="168" cy="84" r="4.2" fill="#090F1E" stroke="#7DD3FC" stroke-width="2.2"/>'
    '<circle cx="204" cy="64" r="5" fill="#34D399" stroke="#090F1E" stroke-width="2.2"/>'
    # Floating Card 1: Retention Radar
    '<rect x="252" y="34" width="144" height="76" rx="16" fill="#131F36" stroke="#3B82F6" stroke-opacity="0.45" stroke-width="1.2"/>'
    '<circle cx="282" cy="64" r="17" fill="#0F172A" stroke="#1E3A8A" stroke-width="4"/>'
    '<path d="M282 47 A17 17 0 1 1 266.5 71" stroke="#34D399" stroke-width="4" stroke-linecap="round"/>'
    '<text x="271.5" y="67.5" fill="#F8FAFC" font-size="8.5" font-family="Lexend,sans-serif" font-weight="700">91%</text>'
    '<text x="307" y="57" fill="#94A3B8" font-size="8" font-family="Lexend,sans-serif" font-weight="600">CHAMPIONS Y2</text>'
    '<text x="307" y="72" fill="#FFFFFF" font-size="12" font-family="Lexend,sans-serif" font-weight="700">PARETO VIP</text>'
    '<rect x="266" y="92" width="116" height="7" rx="3.5" fill="#0B1120"/>'
    '<rect x="266" y="92" width="84" height="7" rx="3.5" fill="url(#heroBarEmerald)"/>'
    # Floating Card 2: Data Shield
    '<rect x="278" y="122" width="118" height="44" rx="13" fill="#0F172A" stroke="#334155" stroke-width="1.2"/>'
    '<circle cx="299" cy="144" r="11" fill="#1E3A8A" fill-opacity="0.8"/>'
    '<path d="M294.5 144 L297.8 147.2 L304 140.5" stroke="#60A5FA" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'
    '<text x="316" y="140" fill="#F8FAFC" font-size="9.5" font-family="Lexend,sans-serif" font-weight="700">6-Step Clean</text>'
    '<text x="316" y="153" fill="#64748B" font-size="8" font-family="Lexend,sans-serif">AUTO VERIFIED</text>'
    # Floating Pill 3: RFM Engine
    '<rect x="256" y="176" width="140" height="40" rx="13" fill="url(#heroPill)"/>'
    '<text x="270" y="193" fill="#BFDBFE" font-size="8" font-family="Lexend,sans-serif" font-weight="600">RFM QUANTILE 1-5</text>'
    '<text x="270" y="207" fill="#FFFFFF" font-size="11.5" font-family="Lexend,sans-serif" font-weight="800">5 PHÂN KHÚC MỤC TIÊU</text>'
    '</svg>'
)

HERO_LEFT_SVG = (
    '<svg viewBox="0 0 280 230" fill="none" xmlns="http://www.w3.org/2000/svg" style="width:100%;max-width:268px;height:auto;display:block;">'
    '<defs>'
    '<linearGradient id="hlCardBg" x1="0" y1="0" x2="280" y2="230" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#1E293B" stop-opacity="0.88"/><stop offset="100%" stop-color="#0B1224" stop-opacity="0.95"/>'
    '</linearGradient>'
    '<linearGradient id="hlGlow" x1="0" y1="0" x2="1" y2="1">'
    '<stop offset="0%" stop-color="#6366F1" stop-opacity="0.45"/><stop offset="100%" stop-color="#38BDF8" stop-opacity="0"/>'
    '</linearGradient>'
    '<linearGradient id="hlRing" x1="60" y1="50" x2="170" y2="160" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#38BDF8"/><stop offset="50%" stop-color="#3B82F6"/><stop offset="100%" stop-color="#10B981"/>'
    '</linearGradient>'
    '</defs>'
    '<rect x="8" y="8" width="264" height="214" rx="22" fill="url(#hlCardBg)" stroke="#334155" stroke-opacity="0.72" stroke-width="1.2"/>'
    '<circle cx="62" cy="48" r="46" fill="url(#hlGlow)"/>'
    '<circle cx="222" cy="186" r="36" fill="#3B82F6" fill-opacity="0.12"/>'
    '<rect x="24" y="22" width="114" height="22" rx="11" fill="#0F172A" stroke="#3B82F6" stroke-opacity="0.45"/>'
    '<circle cx="37" cy="33" r="4" fill="#38BDF8"/>'
    '<text x="47" y="36.5" fill="#BAE6FD" font-size="8" font-family="Lexend,sans-serif" font-weight="700">CUSTOMER GRAPH</text>'
    '<circle cx="114" cy="118" r="56" stroke="#334155" stroke-width="1.2" stroke-dasharray="4 4"/>'
    '<circle cx="114" cy="118" r="38" stroke="url(#hlRing)" stroke-opacity="0.55" stroke-width="1.6"/>'
    '<circle cx="114" cy="118" r="22" fill="#0F172A" stroke="#60A5FA" stroke-width="2"/>'
    '<circle cx="114" cy="112" r="6.5" fill="#93C5FD"/>'
    '<path d="M103 128 C103 121.5 125 121.5 125 128" stroke="#93C5FD" stroke-width="2.3" stroke-linecap="round"/>'
    '<circle cx="114" cy="62" r="10" fill="#1E3A8A" stroke="#3B82F6" stroke-width="1.6"/>'
    '<text x="106.5" y="65.2" fill="#DBEAFE" font-size="7.8" font-family="Lexend,sans-serif" font-weight="800">VIP</text>'
    '<circle cx="166" cy="96" r="9.5" fill="#0C4A6E" stroke="#38BDF8" stroke-width="1.6"/>'
    '<text x="163" y="99.2" fill="#E0F2FE" font-size="8.5" font-family="Lexend,sans-serif" font-weight="800">L</text>'
    '<circle cx="152" cy="158" r="9.5" fill="#064E3B" stroke="#10B981" stroke-width="1.6"/>'
    '<text x="149" y="161.2" fill="#D1FAE5" font-size="8.5" font-family="Lexend,sans-serif" font-weight="800">P</text>'
    '<circle cx="72" cy="156" r="9.5" fill="#78350F" stroke="#F59E0B" stroke-width="1.6"/>'
    '<text x="68.5" y="159.2" fill="#FEF3C7" font-size="8.5" font-family="Lexend,sans-serif" font-weight="800">R</text>'
    '<circle cx="62" cy="96" r="9.5" fill="#881337" stroke="#F43F5E" stroke-width="1.6"/>'
    '<text x="58.5" y="99.2" fill="#FFE4E6" font-size="8.5" font-family="Lexend,sans-serif" font-weight="800">X</text>'
    '<rect x="180" y="54" width="80" height="44" rx="12" fill="#0F172A" stroke="#334155"/>'
    '<text x="190" y="70" fill="#94A3B8" font-size="7.2" font-family="Lexend,sans-serif" font-weight="700">CLEAN DATA</text>'
    '<text x="190" y="86" fill="#34D399" font-size="11.5" font-family="Lexend,sans-serif" font-weight="800">72.1% OK</text>'
    '<rect x="180" y="108" width="80" height="44" rx="12" fill="#0F172A" stroke="#334155"/>'
    '<text x="190" y="124" fill="#94A3B8" font-size="7.2" font-family="Lexend,sans-serif" font-weight="700">SEGMENTS</text>'
    '<text x="190" y="140" fill="#60A5FA" font-size="11.5" font-family="Lexend,sans-serif" font-weight="800">5 GROUPS</text>'
    '<rect x="24" y="182" width="232" height="26" rx="10" fill="#090F1E" stroke="#1E293B"/>'
    '<text x="34" y="198" fill="#CBD5E1" font-size="7.8" font-family="Lexend,sans-serif" font-weight="700">ONLINE RETAIL II</text>'
    '<rect x="122" y="191" width="122" height="7" rx="3.5" fill="#1E293B"/>'
    '<rect x="122" y="191" width="90" height="7" rx="3.5" fill="#38BDF8"/>'
    '</svg>'
)

SIDE_DECO_LEFT_SVG = (
    '<svg width="74" height="520" viewBox="0 0 74 520" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<defs>'
    '<linearGradient id="sdlLine" x1="37" y1="0" x2="37" y2="520" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#3B82F6" stop-opacity="0"/><stop offset="25%" stop-color="#38BDF8" stop-opacity="0.55"/>'
    '<stop offset="75%" stop-color="#6366F1" stop-opacity="0.55"/><stop offset="100%" stop-color="#10B981" stop-opacity="0"/>'
    '</linearGradient>'
    '</defs>'
    '<line x1="37" y1="12" x2="37" y2="508" stroke="url(#sdlLine)" stroke-width="1.5" stroke-dasharray="4 6"/>'
    '<rect x="12" y="62" width="50" height="50" rx="14" fill="#0F172A" fill-opacity="0.88" stroke="#3B82F6" stroke-opacity="0.45"/>'
    '<rect x="22" y="90" width="6" height="12" rx="2" fill="#38BDF8"/>'
    '<rect x="34" y="82" width="6" height="20" rx="2" fill="#3B82F6"/>'
    '<rect x="46" y="74" width="6" height="28" rx="2" fill="#10B981"/>'
    '<circle cx="37" cy="212" r="24" fill="#0F172A" fill-opacity="0.82" stroke="#38BDF8" stroke-opacity="0.35"/>'
    '<circle cx="37" cy="212" r="14" stroke="#60A5FA" stroke-opacity="0.6" stroke-dasharray="3 3"/>'
    '<circle cx="37" cy="212" r="5" fill="#38BDF8"/>'
    '<rect x="15" y="308" width="44" height="84" rx="14" fill="#0F172A" fill-opacity="0.88" stroke="#334155"/>'
    '<circle cx="37" cy="328" r="9" fill="#3B82F6" fill-opacity="0.22"/><text x="33.5" y="331.5" fill="#60A5FA" font-size="9" font-family="Lexend,sans-serif" font-weight="800">R</text>'
    '<circle cx="37" cy="350" r="9" fill="#38BDF8" fill-opacity="0.22"/><text x="33.8" y="353.5" fill="#38BDF8" font-size="9" font-family="Lexend,sans-serif" font-weight="800">F</text>'
    '<circle cx="37" cy="372" r="9" fill="#10B981" fill-opacity="0.22"/><text x="33" y="375.5" fill="#34D399" font-size="9" font-family="Lexend,sans-serif" font-weight="800">M</text>'
    '<circle cx="37" cy="456" r="16" fill="#10B981" fill-opacity="0.1" stroke="#10B981" stroke-opacity="0.4"/>'
    '<circle cx="37" cy="456" r="6" fill="#34D399"/>'
    '</svg>'
)

SIDE_DECO_RIGHT_SVG = (
    '<svg width="74" height="520" viewBox="0 0 74 520" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<defs>'
    '<linearGradient id="sdrLine" x1="37" y1="0" x2="37" y2="520" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#10B981" stop-opacity="0"/><stop offset="25%" stop-color="#10B981" stop-opacity="0.5"/>'
    '<stop offset="75%" stop-color="#3B82F6" stop-opacity="0.5"/><stop offset="100%" stop-color="#6366F1" stop-opacity="0"/>'
    '</linearGradient>'
    '</defs>'
    '<line x1="37" y1="12" x2="37" y2="508" stroke="url(#sdrLine)" stroke-width="1.5" stroke-dasharray="4 6"/>'
    '<rect x="12" y="68" width="50" height="50" rx="14" fill="#0F172A" fill-opacity="0.88" stroke="#10B981" stroke-opacity="0.45"/>'
    '<path d="M37 80 L49 85 V95 C49 102 44 107 37 110 C30 107 25 102 25 95 V85 L37 80 Z" fill="#10B981" fill-opacity="0.2" stroke="#34D399" stroke-width="1.6"/>'
    '<path d="M33 95 L36 98 L42 91" stroke="#6EE7B7" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
    '<rect x="12" y="182" width="50" height="56" rx="14" fill="#0F172A" fill-opacity="0.88" stroke="#334155"/>'
    '<path d="M20 222 L29 211 L37 216 L46 200 L54 194" stroke="#38BDF8" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
    '<circle cx="54" cy="194" r="3" fill="#34D399"/>'
    '<text x="23" y="232" fill="#94A3B8" font-size="7" font-family="Lexend,sans-serif" font-weight="700">Y2+%</text>'
    '<rect x="16" y="302" width="42" height="92" rx="14" fill="#0F172A" fill-opacity="0.88" stroke="#334155"/>'
    '<circle cx="37" cy="318" r="4.5" fill="#3B82F6"/>'
    '<circle cx="37" cy="333" r="4.5" fill="#38BDF8"/>'
    '<circle cx="37" cy="348" r="4.5" fill="#10B981"/>'
    '<circle cx="37" cy="363" r="4.5" fill="#F59E0B"/>'
    '<circle cx="37" cy="378" r="4.5" fill="#F43F5E"/>'
    '<circle cx="37" cy="456" r="18" fill="#1E3A8A" fill-opacity="0.35" stroke="#60A5FA" stroke-opacity="0.5"/>'
    '<polygon points="37,446 39.8,452.2 46.5,453 41.5,457.6 42.9,464.2 37,460.8 31.1,464.2 32.5,457.6 27.5,453 34.2,452.2" fill="#60A5FA"/>'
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

SEGMENT_BANNER_SVG = (
    '<svg viewBox="0 0 360 155" fill="none" xmlns="http://www.w3.org/2000/svg" style="width:100%;max-width:350px;height:auto;display:block;">'
    '<defs>'
    '<linearGradient id="segBg" x1="0" y1="0" x2="360" y2="155" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#172554" stop-opacity="0.65"/><stop offset="100%" stop-color="#0F172A" stop-opacity="0.9"/>'
    '</linearGradient>'
    '</defs>'
    '<rect x="4" y="4" width="352" height="147" rx="18" fill="url(#segBg)" stroke="#334155" stroke-opacity="0.7"/>'
    # 3 RFM input badges on left
    '<rect x="18" y="20" width="84" height="32" rx="9" fill="#0B1120" stroke="#3B82F6" stroke-opacity="0.6"/>'
    '<circle cx="34" cy="36" r="7" fill="#3B82F6" fill-opacity="0.22"/><text x="30.5" y="39.5" fill="#60A5FA" font-size="9.5" font-family="Lexend,sans-serif" font-weight="800">R</text>'
    '<text x="47" y="39.5" fill="#E2E8F0" font-size="9.5" font-family="Lexend,sans-serif" font-weight="700">Recency</text>'
    '<rect x="18" y="61" width="84" height="32" rx="9" fill="#0B1120" stroke="#38BDF8" stroke-opacity="0.6"/>'
    '<circle cx="34" cy="77" r="7" fill="#38BDF8" fill-opacity="0.22"/><text x="30.8" y="80.5" fill="#38BDF8" font-size="9.5" font-family="Lexend,sans-serif" font-weight="800">F</text>'
    '<text x="47" y="80.5" fill="#E2E8F0" font-size="9.5" font-family="Lexend,sans-serif" font-weight="700">Frequency</text>'
    '<rect x="18" y="102" width="84" height="32" rx="9" fill="#0B1120" stroke="#10B981" stroke-opacity="0.6"/>'
    '<circle cx="34" cy="118" r="7" fill="#10B981" fill-opacity="0.22"/><text x="30" y="121.5" fill="#34D399" font-size="9.5" font-family="Lexend,sans-serif" font-weight="800">M</text>'
    '<text x="47" y="121.5" fill="#E2E8F0" font-size="9.5" font-family="Lexend,sans-serif" font-weight="700">Monetary</text>'
    # Connectors to 5x5 matrix
    '<path d="M102 36 C125 36 125 77 146 77" stroke="#3B82F6" stroke-width="1.6" stroke-dasharray="3 3"/>'
    '<path d="M102 77 L146 77" stroke="#38BDF8" stroke-width="1.8"/>'
    '<path d="M102 118 C125 118 125 77 146 77" stroke="#10B981" stroke-width="1.6" stroke-dasharray="3 3"/>'
    # 5x5 Color Matrix visual
    '<rect x="148" y="22" width="112" height="112" rx="14" fill="#090F1E" stroke="#334155"/>'
    # Row 1 (R=5)
    '<rect x="158" y="32" width="16" height="16" rx="4" fill="#334155"/><rect x="177" y="32" width="16" height="16" rx="4" fill="#10B981"/>'
    '<rect x="196" y="32" width="16" height="16" rx="4" fill="#10B981"/><rect x="215" y="32" width="16" height="16" rx="4" fill="#3B82F6"/>'
    '<rect x="234" y="32" width="16" height="16" rx="4" fill="#2563EB"/>'
    # Row 2 (R=4)
    '<rect x="158" y="51" width="16" height="16" rx="4" fill="#334155"/><rect x="177" y="51" width="16" height="16" rx="4" fill="#10B981"/>'
    '<rect x="196" y="51" width="16" height="16" rx="4" fill="#10B981"/><rect x="215" y="51" width="16" height="16" rx="4" fill="#3B82F6"/>'
    '<rect x="234" y="51" width="16" height="16" rx="4" fill="#2563EB"/>'
    # Row 3 (R=3)
    '<rect x="158" y="70" width="16" height="16" rx="4" fill="#334155"/><rect x="177" y="70" width="16" height="16" rx="4" fill="#334155"/>'
    '<rect x="196" y="70" width="16" height="16" rx="4" fill="#334155"/><rect x="215" y="70" width="16" height="16" rx="4" fill="#38BDF8"/>'
    '<rect x="234" y="70" width="16" height="16" rx="4" fill="#0EA5E9"/>'
    # Row 4 (R=2)
    '<rect x="158" y="89" width="16" height="16" rx="4" fill="#F43F5E"/><rect x="177" y="89" width="16" height="16" rx="4" fill="#F43F5E"/>'
    '<rect x="196" y="89" width="16" height="16" rx="4" fill="#F59E0B"/><rect x="215" y="89" width="16" height="16" rx="4" fill="#F59E0B"/>'
    '<rect x="234" y="89" width="16" height="16" rx="4" fill="#F59E0B"/>'
    # Row 5 (R=1)
    '<rect x="158" y="108" width="16" height="16" rx="4" fill="#E11D48"/><rect x="177" y="108" width="16" height="16" rx="4" fill="#E11D48"/>'
    '<rect x="196" y="108" width="16" height="16" rx="4" fill="#D97706"/><rect x="215" y="108" width="16" height="16" rx="4" fill="#D97706"/>'
    '<rect x="234" y="108" width="16" height="16" rx="4" fill="#D97706"/>'
    # Right legend pills
    '<rect x="272" y="24" width="72" height="18" rx="6" fill="#3B82F6" fill-opacity="0.22"/><circle cx="282" cy="33" r="3.5" fill="#3B82F6"/><text x="290" y="36" fill="#DBEAFE" font-size="8" font-family="Lexend,sans-serif" font-weight="700">Champions</text>'
    '<rect x="272" y="47" width="72" height="18" rx="6" fill="#38BDF8" fill-opacity="0.22"/><circle cx="282" cy="56" r="3.5" fill="#38BDF8"/><text x="290" y="59" fill="#E0F2FE" font-size="8" font-family="Lexend,sans-serif" font-weight="700">Loyal</text>'
    '<rect x="272" y="70" width="72" height="18" rx="6" fill="#10B981" fill-opacity="0.22"/><circle cx="282" cy="79" r="3.5" fill="#10B981"/><text x="290" y="82" fill="#D1FAE5" font-size="8" font-family="Lexend,sans-serif" font-weight="700">Potential</text>'
    '<rect x="272" y="93" width="72" height="18" rx="6" fill="#F59E0B" fill-opacity="0.22"/><circle cx="282" cy="102" r="3.5" fill="#F59E0B"/><text x="290" y="105" fill="#FEF3C7" font-size="8" font-family="Lexend,sans-serif" font-weight="700">At Risk</text>'
    '<rect x="272" y="116" width="72" height="18" rx="6" fill="#F43F5E" fill-opacity="0.22"/><circle cx="282" cy="125" r="3.5" fill="#F43F5E"/><text x="290" y="128" fill="#FFE4E6" font-size="8" font-family="Lexend,sans-serif" font-weight="700">Lost</text>'
    '</svg>'
)

VALIDATION_BANNER_SVG = (
    '<svg viewBox="0 0 360 155" fill="none" xmlns="http://www.w3.org/2000/svg" style="width:100%;max-width:350px;height:auto;display:block;">'
    '<defs>'
    '<linearGradient id="valBg" x1="0" y1="0" x2="360" y2="155" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#064E3B" stop-opacity="0.45"/><stop offset="100%" stop-color="#0F172A" stop-opacity="0.92"/>'
    '</linearGradient>'
    '<linearGradient id="rocFill" x1="0" y1="30" x2="0" y2="128" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#10B981" stop-opacity="0.38"/><stop offset="100%" stop-color="#10B981" stop-opacity="0.02"/>'
    '</linearGradient>'
    '</defs>'
    '<rect x="4" y="4" width="352" height="147" rx="18" fill="url(#valBg)" stroke="#334155" stroke-opacity="0.7"/>'
    # ROC Curve panel
    '<rect x="18" y="18" width="154" height="119" rx="14" fill="#090F1E" stroke="#1E293B"/>'
    '<text x="30" y="34" fill="#94A3B8" font-size="8" font-family="Lexend,sans-serif" font-weight="700">ROC / AUC VALIDATION</text>'
    '<line x1="34" y1="122" x2="154" y2="122" stroke="#334155" stroke-width="1.2"/>'
    '<line x1="34" y1="44" x2="34" y2="122" stroke="#334155" stroke-width="1.2"/>'
    '<line x1="34" y1="122" x2="154" y2="44" stroke="#475569" stroke-width="1.2" stroke-dasharray="3 3"/>'
    '<path d="M34 122 C44 68 82 48 154 44 L154 122 Z" fill="url(#rocFill)"/>'
    '<path d="M34 122 C44 68 82 48 154 44" stroke="#34D399" stroke-width="2.6" stroke-linecap="round"/>'
    '<circle cx="72" cy="64" r="4.5" fill="#10B981" stroke="#090F1E" stroke-width="2"/>'
    '<rect x="86" y="72" width="60" height="22" rx="7" fill="#064E3B" stroke="#10B981" stroke-opacity="0.5"/>'
    '<text x="95" y="86" fill="#6EE7B7" font-size="9" font-family="Lexend,sans-serif" font-weight="700">Y1 → Y2</text>'
    # Right side: Retention Bridge & Pareto card
    '<rect x="186" y="18" width="156" height="54" rx="13" fill="#0F172A" stroke="#334155"/>'
    '<text x="198" y="35" fill="#94A3B8" font-size="8" font-family="Lexend,sans-serif" font-weight="700">QUY LUẬT PARETO (20/80)</text>'
    '<rect x="198" y="44" width="132" height="10" rx="5" fill="#1E293B"/>'
    '<rect x="198" y="44" width="94" height="10" rx="5" fill="#3B82F6"/>'
    '<rect x="296" y="44" width="34" height="10" rx="5" fill="#38BDF8" fill-opacity="0.45"/>'
    '<text x="198" y="65" fill="#93C5FD" font-size="7.8" font-family="Lexend,sans-serif">VIP DRIVE MAJORITY Y2 REV</text>'
    '<rect x="186" y="82" width="156" height="55" rx="13" fill="#0F172A" stroke="#334155"/>'
    '<circle cx="208" cy="109" r="13" fill="#3B82F6" fill-opacity="0.18"/>'
    '<path d="M203 112 L207 108 L210 111 L215 104" stroke="#60A5FA" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
    '<text x="228" y="104" fill="#F8FAFC" font-size="9.5" font-family="Lexend,sans-serif" font-weight="700">Mô phỏng ngân sách</text>'
    '<text x="228" y="119" fill="#94A3B8" font-size="8" font-family="Nunito,sans-serif">Tối ưu ROI theo từng nhóm</text>'
    '</svg>'
)

CRM360_BANNER_SVG = (
    '<svg viewBox="0 0 360 155" fill="none" xmlns="http://www.w3.org/2000/svg" style="width:100%;max-width:350px;height:auto;display:block;">'
    '<defs>'
    '<linearGradient id="crmBg" x1="0" y1="0" x2="360" y2="155" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#312E81" stop-opacity="0.52"/><stop offset="100%" stop-color="#0F172A" stop-opacity="0.92"/>'
    '</linearGradient>'
    '</defs>'
    '<rect x="4" y="4" width="352" height="147" rx="18" fill="url(#crmBg)" stroke="#334155" stroke-opacity="0.7"/>'
    # Concentric 360 rings
    '<circle cx="84" cy="78" r="52" stroke="#6366F1" stroke-opacity="0.22" stroke-width="1.2" stroke-dasharray="4 4"/>'
    '<circle cx="84" cy="78" r="36" stroke="#38BDF8" stroke-opacity="0.35" stroke-width="1.4"/>'
    '<circle cx="84" cy="78" r="22" fill="#1E293B" stroke="#60A5FA" stroke-width="2"/>'
    # User icon in center
    '<circle cx="84" cy="72" r="7" fill="#93C5FD"/>'
    '<path d="M72 90 C72 83 96 83 96 90" stroke="#93C5FD" stroke-width="2.5" stroke-linecap="round"/>'
    # Orbiting nodes
    '<circle cx="122" cy="48" r="7" fill="#10B981"/><text x="119" y="51" fill="#FFFFFF" font-size="8" font-family="Lexend,sans-serif" font-weight="800">R</text>'
    '<circle cx="132" cy="96" r="7" fill="#3B82F6"/><text x="129" y="99" fill="#FFFFFF" font-size="8" font-family="Lexend,sans-serif" font-weight="800">F</text>'
    '<circle cx="44" cy="48" r="7" fill="#F59E0B"/><text x="40.5" y="51" fill="#FFFFFF" font-size="8" font-family="Lexend,sans-serif" font-weight="800">M</text>'
    # Right profile card preview
    '<rect x="160" y="20" width="182" height="115" rx="14" fill="#090F1E" stroke="#334155"/>'
    '<rect x="174" y="34" width="34" height="34" rx="10" fill="#1E3A8A"/>'
    '<path d="M185 45 L189 45 C190 45 190.5 45.8 190.8 47 L191.5 50 C191.7 50.8 191.2 51.4 190.5 51.8 L189.2 52.6 C190.3 54.6 191.8 56.1 193.8 57.2 L194.6 55.9 C195 55.2 195.6 54.7 196.4 54.9 L199.4 55.6 C200.6 55.9 201.4 56.4 201.4 57.4 L201.4 61 C201.4 62 200.5 62.8 199.4 62.7 C190.2 62 183 54.8 182.3 45.6 C182.2 44.5 183 43.6 184 43.6 Z" fill="#60A5FA" transform="translate(-1,-2) scale(0.95)"/>'
    '<text x="218" y="47" fill="#F8FAFC" font-size="10" font-family="Lexend,sans-serif" font-weight="700">Customer 360°</text>'
    '<text x="218" y="61" fill="#34D399" font-size="8.2" font-family="Lexend,sans-serif" font-weight="700">SĐT • RFM • HISTORY</text>'
    '<rect x="174" y="80" width="154" height="18" rx="6" fill="#131F36"/>'
    '<rect x="180" y="86" width="82" height="6" rx="3" fill="#3B82F6"/>'
    '<rect x="272" y="86" width="48" height="6" rx="3" fill="#10B981"/>'
    '<rect x="174" y="105" width="154" height="18" rx="6" fill="#131F36"/>'
    '<rect x="180" y="111" width="58" height="6" rx="3" fill="#38BDF8"/>'
    '<rect x="248" y="111" width="72" height="6" rx="3" fill="#6366F1"/>'
    '</svg>'
)

DATA_VAULT_SVG = (
    '<svg viewBox="0 0 360 155" fill="none" xmlns="http://www.w3.org/2000/svg" style="width:100%;max-width:350px;height:auto;display:block;">'
    '<defs>'
    '<linearGradient id="vaultBg" x1="0" y1="0" x2="360" y2="155" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#0C4A6E" stop-opacity="0.52"/><stop offset="100%" stop-color="#0F172A" stop-opacity="0.92"/>'
    '</linearGradient>'
    '<linearGradient id="shieldGrad" x1="150" y1="28" x2="210" y2="126" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#38BDF8"/><stop offset="100%" stop-color="#2563EB"/>'
    '</linearGradient>'
    '</defs>'
    '<rect x="4" y="4" width="352" height="147" rx="18" fill="url(#vaultBg)" stroke="#334155" stroke-opacity="0.7"/>'
    # File chips left
    '<rect x="20" y="24" width="76" height="28" rx="8" fill="#090F1E" stroke="#38BDF8" stroke-opacity="0.55"/>'
    '<text x="38" y="41.5" fill="#7DD3FC" font-size="10" font-family="Lexend,sans-serif" font-weight="700">.CSV</text>'
    '<rect x="20" y="63" width="76" height="28" rx="8" fill="#090F1E" stroke="#10B981" stroke-opacity="0.55"/>'
    '<text x="34" y="80.5" fill="#6EE7B7" font-size="10" font-family="Lexend,sans-serif" font-weight="700">.XLSX</text>'
    '<rect x="20" y="102" width="76" height="28" rx="8" fill="#090F1E" stroke="#A78BFA" stroke-opacity="0.55"/>'
    '<text x="38" y="119.5" fill="#C4B5FD" font-size="10" font-family="Lexend,sans-serif" font-weight="700">.ZIP</text>'
    # Flow arrows into shield
    '<path d="M96 38 L142 74" stroke="#38BDF8" stroke-width="1.5" stroke-dasharray="3 3"/>'
    '<path d="M96 77 L142 77" stroke="#10B981" stroke-width="1.8"/>'
    '<path d="M96 116 L142 80" stroke="#A78BFA" stroke-width="1.5" stroke-dasharray="3 3"/>'
    # Center Audit Shield
    '<path d="M180 30 L214 44 V78 C214 102 199 118 180 126 C161 118 146 102 146 78 V44 L180 30 Z" fill="url(#shieldGrad)" fill-opacity="0.22" stroke="#38BDF8" stroke-width="2"/>'
    '<path d="M169 78 L177 86 L193 68" stroke="#67E8F9" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>'
    '<text x="155" y="142" fill="#94A3B8" font-size="7.5" font-family="Lexend,sans-serif" font-weight="700">6-STEP AUDIT</text>'
    # Flow arrow to clean DB cylinder
    '<path d="M216 77 L254 77" stroke="#34D399" stroke-width="2"/>'
    '<polygon points="254,73 262,77 254,81" fill="#34D399"/>'
    # Clean database cylinder right
    '<ellipse cx="302" cy="48" rx="34" ry="11" fill="#1E3A8A" stroke="#60A5FA" stroke-width="1.6"/>'
    '<path d="M268 48 V108 C268 114 283 119 302 119 C321 119 336 114 336 108 V48" fill="#0F172A" stroke="#60A5FA" stroke-width="1.6"/>'
    '<path d="M268 68 C268 74 283 79 302 79 C321 79 336 74 336 68" stroke="#38BDF8" stroke-opacity="0.6" stroke-width="1.4"/>'
    '<path d="M268 88 C268 94 283 99 302 99 C321 99 336 94 336 88" stroke="#34D399" stroke-opacity="0.6" stroke-width="1.4"/>'
    '<text x="281" y="136" fill="#6EE7B7" font-size="8" font-family="Lexend,sans-serif" font-weight="700">CLEAN DB</text>'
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

# ==============================================================================
# DESIGN SYSTEM & TYPOGRAPHY (PLUS JAKARTA SANS + BE VIETNAM PRO + JETBRAINS MONO)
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
    --bg-card: rgba(17, 26, 46, 0.82);
    --bg-elevated: #111C33;
    --border-subtle: rgba(148, 163, 184, 0.16);
    --border-bright: rgba(125, 211, 252, 0.42);
    --text-primary: #F1F5F9;
    --text-secondary: #94A3B8;
    --accent-blue: #60A5FA;
    --accent-cyan: #38BDF8;
    --accent-mint: #5EEAD4;
}

html, body, [class*="css"] {
    font-family: var(--font-body) !important;
    font-size: 16px;
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
}

.stApp {
    background-color: var(--bg-base) !important;
    background-image:
        radial-gradient(ellipse 75% 45% at 10% -5%, rgba(56, 189, 248, 0.15), transparent 60%),
        radial-gradient(ellipse 65% 42% at 92% 6%, rgba(129, 140, 248, 0.15), transparent 56%),
        radial-gradient(ellipse 50% 35% at 50% 95%, rgba(45, 212, 191, 0.08), transparent 60%),
        radial-gradient(rgba(148, 163, 184, 0.05) 1px, transparent 1px) !important;
    background-size: 100% 100%, 100% 100%, 100% 100%, 28px 28px !important;
    color: var(--text-primary) !important;
}

section[data-testid="stSidebar"],
button[data-testid="collapsedControl"],
#MainMenu, footer, header {
    display: none !important;
    visibility: hidden !important;
}

.block-container {
    padding-top: 1.25rem !important;
    padding-bottom: 3rem !important;
    max-width: 1380px !important;
}

/* Native Streamlit Widget Typography (larger & gentler) */
label, .stMarkdown p, .stSelectbox label, .stTextInput label, .stNumberInput label, .stRadio label {
    font-family: var(--font-body) !important;
    font-size: 0.96rem !important;
}
.stCaption, small {
    font-size: 0.86rem !important;
}

/* Glass Containers */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: linear-gradient(180deg, rgba(18, 27, 48, 0.88) 0%, rgba(12, 20, 38, 0.92) 100%) !important;
    border: 1px solid var(--border-subtle) !important;
    border-radius: 20px !important;
    padding: 22px 26px !important;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3), inset 0 1px 0 rgba(255, 255, 255, 0.06) !important;
    backdrop-filter: blur(12px);
}

/* Top Navigation Bar */
.crm-topbar {
    background: linear-gradient(90deg, rgba(17, 26, 46, 0.92) 0%, rgba(20, 30, 54, 0.88) 100%);
    border: 1px solid rgba(148, 163, 184, 0.18);
    border-radius: 20px;
    padding: 14px 24px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 14px;
    margin-bottom: 16px;
    box-shadow: 0 8px 26px rgba(0, 0, 0, 0.28), inset 0 1px 0 rgba(255, 255, 255, 0.06);
}
.crm-brand { display: flex; align-items: center; gap: 14px; }
.crm-brand-title {
    font-family: var(--font-display);
    font-size: 1.3rem;
    font-weight: 600;
    color: #F8FAFC;
    letter-spacing: -0.015em;
    line-height: 1.2;
    display: flex;
    align-items: center;
    gap: 9px;
}
.crm-ver-tag {
    font-family: var(--font-num);
    font-size: 0.7rem;
    font-weight: 600;
    color: #BAE6FD;
    background: rgba(56, 189, 248, 0.16);
    border: 1px solid rgba(125, 211, 252, 0.35);
    padding: 2px 9px;
    border-radius: 999px;
    letter-spacing: 0.04em;
}
.crm-brand-sub { font-size: 0.88rem; color: #94A3B8; font-weight: 500; margin-top: 2px; }
.crm-badges { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
.crm-pill {
    display: inline-flex; align-items: center; gap: 8px;
    background: rgba(30, 41, 59, 0.72); color: #E2E8F0;
    border: 1px solid rgba(148, 163, 184, 0.22);
    border-radius: 999px; padding: 7px 15px; font-size: 0.85rem; font-weight: 600;
}
.crm-pill-live {
    background: rgba(45, 212, 191, 0.12);
    color: #5EEAD4;
    border-color: rgba(94, 234, 212, 0.36);
    font-family: var(--font-num);
    font-size: 0.84rem;
    font-variant-numeric: tabular-nums;
}
@keyframes pulseDot {
    0%, 100% { transform: scale(1); opacity: 1; }
    50% { transform: scale(1.32); opacity: 0.65; }
}
.crm-dot {
    width: 8px; height: 8px; border-radius: 50%;
    background: #2DD4BF;
    box-shadow: 0 0 10px #2DD4BF;
    animation: pulseDot 2.2s ease-in-out infinite;
}

/* Fixed Ambient Side Illustrations on Wide Monitors (>= 1520px) */
.side-deco {
    position: fixed;
    top: 120px;
    width: 74px;
    pointer-events: none;
    z-index: 0;
    opacity: 0.85;
    display: none;
}
.side-deco-left { left: 10px; }
.side-deco-right { right: 10px; }
@media (min-width: 1520px) {
    .side-deco { display: block; }
}

/* Symmetrical 3-Column Hero Banner */
.crm-hero-dual {
    background: linear-gradient(125deg, rgba(16, 25, 48, 0.96) 0%, rgba(28, 43, 89, 0.88) 50%, rgba(14, 27, 52, 0.96) 100%);
    border: 1px solid rgba(125, 211, 252, 0.28);
    border-radius: 26px;
    padding: 28px 30px;
    margin-bottom: 20px;
    display: grid;
    grid-template-columns: minmax(210px, 0.82fr) minmax(320px, 1.38fr) minmax(240px, 0.98fr);
    align-items: center;
    gap: 24px;
    position: relative;
    overflow: hidden;
    box-shadow: 0 18px 46px rgba(0, 0, 0, 0.42), inset 0 1px 0 rgba(255, 255, 255, 0.08);
}
@media (max-width: 1080px) {
    .crm-hero-dual { grid-template-columns: 1fr; text-align: center; }
    .hero-side-art { justify-content: center !important; }
    .hero-center-tags { justify-content: center !important; }
}
.hero-side-art { display: flex; align-items: center; justify-content: center; }
.hero-center-col { text-align: center; display: flex; flex-direction: column; align-items: center; }
.hero-center-tags { display: flex; gap: 9px; flex-wrap: wrap; justify-content: center; }

/* Section Banners (Tabs 2-5) */
.crm-section-banner {
    background: linear-gradient(120deg, rgba(17, 26, 48, 0.95) 0%, rgba(24, 38, 76, 0.88) 60%, rgba(13, 21, 40, 0.95) 100%);
    border: 1px solid rgba(148, 163, 184, 0.2);
    border-radius: 22px;
    padding: 24px 28px;
    margin-bottom: 20px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 26px;
    flex-wrap: wrap;
    box-shadow: 0 12px 32px rgba(0, 0, 0, 0.34), inset 0 1px 0 rgba(255, 255, 255, 0.06);
}
.hero-left { flex: 1.3; min-width: 280px; }
.hero-right { flex: 0.95; min-width: 250px; display: flex; justify-content: flex-end; }
.hero-chip {
    display: inline-flex; align-items: center; gap: 6px;
    background: rgba(56, 189, 248, 0.14); color: #BAE6FD;
    border: 1px solid rgba(125, 211, 252, 0.34);
    font-family: var(--font-display);
    font-size: 0.78rem; font-weight: 500;
    padding: 5px 14px; border-radius: 999px;
    margin-bottom: 12px; letter-spacing: 0.04em;
}
.hero-h1 {
    font-family: var(--font-display);
    font-size: 2.18rem; font-weight: 600; color: #F8FAFC;
    margin: 0 0 12px 0; line-height: 1.24; letter-spacing: -0.02em;
}
.hero-h1 span.grad-text {
    background: linear-gradient(90deg, #93C5FD 0%, #67E8F9 52%, #6EE7B7 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.banner-h2 {
    font-family: var(--font-display);
    font-size: 1.66rem; font-weight: 600; color: #F8FAFC;
    margin: 0 0 9px 0; line-height: 1.26; letter-spacing: -0.015em;
}
.hero-p { font-size: 1.03rem; color: #CBD5E1; margin: 0 0 16px 0; line-height: 1.72; max-width: 660px; font-weight: 400; }
.hero-tags { display: flex; gap: 9px; flex-wrap: wrap; }
.hero-tag-item {
    background: rgba(11, 18, 34, 0.72); border: 1px solid rgba(148, 163, 184, 0.22);
    color: #E2E8F0; font-size: 0.85rem; font-weight: 600;
    padding: 7px 14px; border-radius: 12px;
}

/* Website Introduction Section (Đoạn Giới Thiệu Web) */
.web-intro-box {
    background: linear-gradient(135deg, rgba(17, 26, 48, 0.94) 0%, rgba(22, 34, 66, 0.88) 55%, rgba(13, 24, 44, 0.95) 100%);
    border: 1px solid rgba(125, 211, 252, 0.24);
    border-radius: 24px;
    padding: 26px 30px;
    margin-bottom: 20px;
    box-shadow: 0 14px 38px rgba(0, 0, 0, 0.34), inset 0 1px 0 rgba(255, 255, 255, 0.07);
}
.intro-top-grid {
    display: grid;
    grid-template-columns: minmax(300px, 1.38fr) minmax(260px, 0.92fr);
    gap: 28px;
    align-items: center;
    margin-bottom: 22px;
}
@media (max-width: 980px) {
    .intro-top-grid { grid-template-columns: 1fr; }
}
.intro-kicker {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    font-family: var(--font-display);
    font-size: 0.8rem;
    font-weight: 500;
    color: #5EEAD4;
    background: rgba(45, 212, 191, 0.12);
    border: 1px solid rgba(94, 234, 212, 0.32);
    border-radius: 999px;
    padding: 5px 14px;
    margin-bottom: 12px;
}
.intro-title {
    font-family: var(--font-display);
    font-size: 1.56rem;
    font-weight: 600;
    color: #F8FAFC;
    line-height: 1.3;
    letter-spacing: -0.015em;
    margin: 0 0 12px 0;
}
.intro-text {
    font-size: 1.02rem;
    color: #CBD5E1;
    line-height: 1.78;
    margin: 0 0 12px 0;
}
.intro-text b { color: #F1F5F9; font-weight: 700; }
.intro-pills { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 14px; }
.intro-pill {
    font-size: 0.84rem;
    font-weight: 600;
    color: #BAE6FD;
    background: rgba(56, 189, 248, 0.11);
    border: 1px solid rgba(125, 211, 252, 0.26);
    border-radius: 10px;
    padding: 5px 12px;
}
.intro-art-wrap {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 12px;
}
.intro-feat-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 14px;
    padding-top: 18px;
    border-top: 1px solid rgba(148, 163, 184, 0.15);
}
@media (max-width: 900px) {
    .intro-feat-grid { grid-template-columns: 1fr; }
}
.intro-feat-card {
    background: rgba(10, 17, 34, 0.72);
    border: 1px solid rgba(148, 163, 184, 0.15);
    border-radius: 16px;
    padding: 16px 18px;
    display: flex;
    align-items: flex-start;
    gap: 14px;
    transition: transform 0.2s ease, border-color 0.2s ease;
}
.intro-feat-card:hover {
    transform: translateY(-2px);
    border-color: rgba(125, 211, 252, 0.42);
}
.intro-feat-title {
    font-family: var(--font-display);
    font-size: 1.02rem;
    font-weight: 600;
    color: #F8FAFC;
    margin: 0 0 5px 0;
    line-height: 1.3;
}
.intro-feat-desc {
    font-size: 0.91rem;
    color: #94A3B8;
    line-height: 1.58;
    margin: 0;
}

/* 5-Step Pipeline Visual Strip */
.pipeline-strip {
    display: grid;
    grid-template-columns: repeat(5, minmax(0, 1fr));
    gap: 12px;
    margin-bottom: 20px;
}
@media (max-width: 980px) {
    .pipeline-strip { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
.pipe-step {
    background: rgba(17, 26, 46, 0.82);
    border: 1px solid rgba(148, 163, 184, 0.15);
    border-radius: 16px;
    padding: 14px 16px;
    display: flex;
    align-items: center;
    gap: 12px;
    transition: border-color 0.2s ease, transform 0.2s ease;
}
.pipe-step:hover { border-color: rgba(125, 211, 252, 0.45); transform: translateY(-2px); }
.pipe-num {
    font-family: var(--font-num);
    font-size: 0.84rem;
    font-weight: 600;
    width: 32px; height: 32px;
    border-radius: 10px;
    display: flex; align-items: center; justify-content: center;
    flex-shrink: 0;
}
.pipe-title { font-family: var(--font-display); font-size: 0.94rem; font-weight: 600; color: #F1F5F9; line-height: 1.25; }
.pipe-sub { font-size: 0.82rem; color: #94A3B8; margin-top: 2px; line-height: 1.35; }

/* KPI Cards */
.crm-kpi {
    background: linear-gradient(180deg, rgba(18, 27, 48, 0.9) 0%, rgba(12, 20, 38, 0.94) 100%);
    border: 1px solid var(--border-subtle);
    border-radius: 18px;
    padding: 20px 22px;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.28), inset 0 1px 0 rgba(255, 255, 255, 0.05);
    transition: transform 0.22s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.22s ease, box-shadow 0.22s ease;
    height: 100%;
}
.crm-kpi:hover {
    transform: translateY(-3px);
    border-color: var(--border-bright);
    box-shadow: 0 14px 32px rgba(56, 189, 248, 0.16);
}
.kpi-row { display: flex; justify-content: space-between; align-items: flex-start; gap: 12px; }
.kpi-icon-box {
    width: 46px; height: 46px; border-radius: 14px;
    display: flex; align-items: center; justify-content: center; flex-shrink: 0;
    border: 1px solid rgba(255, 255, 255, 0.08);
}
.kpi-label { font-size: 0.88rem; font-weight: 600; color: #94A3B8; margin-bottom: 8px; }
.kpi-val {
    font-family: var(--font-num);
    font-size: 1.86rem; font-weight: 600; color: #F8FAFC;
    letter-spacing: -0.02em; font-variant-numeric: tabular-nums; line-height: 1.15;
}
.kpi-meta { margin-top: 12px; font-size: 0.87rem; color: #94A3B8; font-weight: 500; line-height: 1.45; }
.kpi-meta b { color: #E2E8F0; font-weight: 700; }

/* Persona Mini-Cards (Tab 2) */
.persona-card {
    background: linear-gradient(180deg, rgba(17, 26, 46, 0.92) 0%, rgba(11, 18, 34, 0.95) 100%);
    border: 1px solid rgba(148, 163, 184, 0.16);
    border-radius: 17px;
    padding: 16px 17px;
    transition: transform 0.2s ease, border-color 0.2s ease;
}
.persona-card:hover { transform: translateY(-3px); border-color: rgba(125, 211, 252, 0.45); }
.persona-top { display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; }
.persona-ico { width: 36px; height: 36px; border-radius: 11px; display: flex; align-items: center; justify-content: center; }
.persona-pct { font-family: var(--font-num); font-size: 0.82rem; font-weight: 600; padding: 3px 9px; border-radius: 999px; font-variant-numeric: tabular-nums; }
.persona-name { font-family: var(--font-display); font-size: 0.98rem; font-weight: 600; color: #F8FAFC; margin-bottom: 4px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.persona-count { font-family: var(--font-num); font-size: 1.36rem; font-weight: 600; color: #FFFFFF; margin-bottom: 9px; font-variant-numeric: tabular-nums; }
.persona-bar-track { height: 7px; border-radius: 999px; background: rgba(30, 41, 59, 0.9); overflow: hidden; margin-bottom: 8px; }
.persona-bar-fill { height: 100%; border-radius: 999px; }
.persona-foot { font-size: 0.82rem; color: #94A3B8; font-family: var(--font-num); font-variant-numeric: tabular-nums; }

/* Card Headers */
.card-title {
    font-family: var(--font-display);
    font-size: 1.18rem; font-weight: 600; color: #F8FAFC;
    margin: 0 0 4px 0; letter-spacing: -0.01em;
}
.card-sub { font-size: 0.93rem; color: #94A3B8; margin: 0 0 15px 0; line-height: 1.55; }
.card-head-art {
    display: flex; align-items: center; gap: 15px; margin-bottom: 12px;
}

/* Strategy Cards */
.strat-card {
    background: rgba(11, 18, 34, 0.78);
    border: 1px solid rgba(148, 163, 184, 0.15);
    border-left-width: 4px;
    border-radius: 16px;
    padding: 15px 18px;
    margin-bottom: 12px;
    display: flex;
    gap: 15px;
    align-items: flex-start;
    transition: border-color 0.2s ease, background 0.2s ease, transform 0.2s ease;
}
.strat-card:hover { background: rgba(22, 34, 58, 0.9); transform: translateX(3px); }
.strat-icon { width: 40px; height: 40px; border-radius: 12px; display: flex; align-items: center; justify-content: center; flex-shrink: 0; margin-top: 2px; }
.strat-body { flex: 1; }
.strat-head { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px; margin-bottom: 6px; }
.strat-name { font-family: var(--font-display); font-size: 1.04rem; font-weight: 600; color: #F8FAFC; }
.strat-badge {
    font-family: var(--font-num);
    font-size: 0.81rem; font-weight: 600; padding: 3px 11px; border-radius: 999px;
    background: rgba(56, 189, 248, 0.14); color: #BAE6FD;
    border: 1px solid rgba(125, 211, 252, 0.3); font-variant-numeric: tabular-nums;
}
.strat-desc { font-size: 0.94rem; color: #CBD5E1; line-height: 1.64; }

/* Profile Box & RFM Dot Meters */
.profile-box {
    background: linear-gradient(125deg, rgba(17, 26, 48, 0.96) 0%, rgba(26, 41, 86, 0.86) 100%);
    border: 1px solid rgba(125, 211, 252, 0.28);
    border-left: 5px solid #38BDF8;
    border-radius: 20px;
    padding: 22px 26px;
    margin-bottom: 18px;
    box-shadow: 0 10px 28px rgba(0, 0, 0, 0.32);
}
.profile-top { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px; margin-bottom: 10px; }
.profile-id { font-family: var(--font-display); font-size: 1.42rem; font-weight: 600; color: #F8FAFC; letter-spacing: -0.015em; }
.seg-badge {
    font-family: var(--font-num);
    font-size: 0.84rem; font-weight: 600; padding: 6px 14px; border-radius: 999px; color: #FFFFFF;
}
.meter-row { display: flex; gap: 20px; flex-wrap: wrap; margin-top: 14px; padding-top: 14px; border-top: 1px solid rgba(148, 163, 184, 0.15); }
.meter-item { display: flex; align-items: center; gap: 9px; }
.meter-lbl { font-family: var(--font-num); font-size: 0.85rem; font-weight: 600; color: #CBD5E1; }
.meter-dots { display: flex; gap: 5px; }
.m-dot { width: 16px; height: 7px; border-radius: 999px; background: rgba(51, 65, 85, 0.9); }

/* Export CTA Banner */
.export-cta {
    display: flex; align-items: center; gap: 20px;
}

/* Ready State / Sample Phone Pills */
.empty-state-box {
    display: flex; align-items: center; gap: 24px; flex-wrap: wrap;
    background: rgba(11, 18, 34, 0.72);
    border: 1px dashed rgba(125, 211, 252, 0.34);
    border-radius: 18px;
    padding: 20px 24px;
    margin-top: 10px;
}
.sample-pill {
    display: inline-block;
    font-family: var(--font-num);
    font-size: 0.86rem;
    font-weight: 600;
    color: #BAE6FD;
    background: rgba(56, 189, 248, 0.12);
    border: 1px solid rgba(125, 211, 252, 0.34);
    border-radius: 10px;
    padding: 4px 11px;
    margin-right: 8px;
    margin-top: 7px;
    font-variant-numeric: tabular-nums;
}

/* 2 Khung Thông Tin Khách Hàng Các Nhóm */
.group-frame {
    background: linear-gradient(180deg, rgba(17, 26, 48, 0.93) 0%, rgba(11, 18, 34, 0.96) 100%);
    border: 1px solid rgba(148, 163, 184, 0.17);
    border-radius: 22px;
    padding: 22px 24px;
    height: 100%;
    position: relative;
    overflow: hidden;
    box-shadow: 0 14px 36px rgba(0, 0, 0, 0.34), inset 0 1px 0 rgba(255, 255, 255, 0.06);
}
.group-frame-growth {
    border-top: 3px solid #38BDF8;
    background-image: radial-gradient(circle at 0% 0%, rgba(56, 189, 248, 0.13), transparent 46%);
}
.group-frame-risk {
    border-top: 3px solid #F59E0B;
    background-image: radial-gradient(circle at 100% 0%, rgba(245, 158, 11, 0.13), transparent 46%);
}
.gf-header {
    display: flex;
    align-items: center;
    gap: 16px;
    margin-bottom: 18px;
}
.gf-kicker {
    font-family: var(--font-display);
    font-size: 0.78rem;
    font-weight: 600;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    margin-bottom: 4px;
}
.gf-title {
    font-family: var(--font-display);
    font-size: 1.24rem;
    font-weight: 600;
    color: #F8FAFC;
    line-height: 1.26;
    letter-spacing: -0.015em;
}
.gf-sub { font-size: 0.9rem; color: #94A3B8; margin-top: 4px; line-height: 1.48; }
.gf-stat-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 11px;
    margin-bottom: 16px;
}
.gf-stat-box {
    background: rgba(8, 14, 30, 0.72);
    border: 1px solid rgba(148, 163, 184, 0.15);
    border-radius: 14px;
    padding: 12px 14px;
}
.gf-stat-lbl { font-size: 0.8rem; color: #94A3B8; font-weight: 600; margin-bottom: 4px; }
.gf-stat-val {
    font-family: var(--font-num);
    font-size: 1.22rem;
    font-weight: 600;
    color: #F8FAFC;
    font-variant-numeric: tabular-nums;
}
.gf-seg-row {
    background: rgba(16, 25, 45, 0.78);
    border: 1px solid rgba(148, 163, 184, 0.14);
    border-left-width: 4px;
    border-radius: 15px;
    padding: 13px 16px;
    margin-bottom: 11px;
    transition: transform 0.18s ease, border-color 0.18s ease, background 0.18s ease;
}
.gf-seg-row:hover {
    background: rgba(24, 37, 62, 0.92);
    transform: translateX(3px);
}
.gf-seg-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
    margin-bottom: 7px;
}
.gf-seg-left { display: flex; align-items: center; gap: 10px; }
.gf-seg-ico {
    width: 32px; height: 32px; border-radius: 10px;
    display: flex; align-items: center; justify-content: center; flex-shrink: 0;
}
.gf-seg-name { font-family: var(--font-display); font-size: 1.02rem; font-weight: 600; color: #F8FAFC; }
.gf-rule-tag {
    font-family: var(--font-num);
    font-size: 0.76rem;
    font-weight: 500;
    color: #CBD5E1;
    background: rgba(30, 41, 59, 0.85);
    border: 1px solid rgba(148, 163, 184, 0.22);
    border-radius: 8px;
    padding: 2px 9px;
}
.gf-seg-nums {
    font-family: var(--font-num);
    font-size: 0.88rem;
    font-weight: 600;
    color: #E2E8F0;
    font-variant-numeric: tabular-nums;
}
.gf-bar-track {
    height: 7px;
    border-radius: 999px;
    background: rgba(30, 41, 59, 0.95);
    overflow: hidden;
    margin: 8px 0;
}
.gf-bar-fill { height: 100%; border-radius: 999px; }
.gf-seg-meta {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
    font-size: 0.85rem;
    color: #94A3B8;
}
.gf-seg-meta b { color: #E2E8F0; font-family: var(--font-num); font-weight: 600; }
.gf-foot-note {
    margin-top: 6px;
    padding: 12px 15px;
    border-radius: 14px;
    background: rgba(30, 41, 59, 0.42);
    border: 1px dashed rgba(148, 163, 184, 0.26);
    font-size: 0.86rem;
    color: #94A3B8;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
}
.gf-foot-note b { color: #E2E8F0; font-family: var(--font-num); font-weight: 600; }

/* Dual Segment Spotlight Comparison Cards (Tab 2) */
.spot-card {
    background: linear-gradient(180deg, rgba(17, 26, 48, 0.94) 0%, rgba(11, 18, 34, 0.96) 100%);
    border: 1px solid rgba(148, 163, 184, 0.17);
    border-radius: 20px;
    padding: 20px 22px;
    box-shadow: 0 12px 30px rgba(0, 0, 0, 0.32);
}
.spot-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 10px;
    padding-bottom: 13px;
    margin-bottom: 14px;
    border-bottom: 1px solid rgba(148, 163, 184, 0.14);
}
.spot-metrics {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 10px;
    margin-bottom: 14px;
}
.spot-m {
    background: rgba(8, 14, 30, 0.72);
    border: 1px solid rgba(148, 163, 184, 0.14);
    border-radius: 12px;
    padding: 11px 14px;
}
.spot-m-lbl { font-size: 0.81rem; color: #94A3B8; margin-bottom: 4px; }
.spot-m-val { font-family: var(--font-num); font-size: 1.12rem; font-weight: 600; color: #F8FAFC; font-variant-numeric: tabular-nums; }
.spot-top-list { display: flex; flex-wrap: wrap; gap: 7px; margin: 9px 0 14px 0; }
.spot-cust-pill {
    font-family: var(--font-num);
    font-size: 0.82rem;
    font-weight: 600;
    color: #E2E8F0;
    background: rgba(30, 41, 59, 0.82);
    border: 1px solid rgba(148, 163, 184, 0.24);
    border-radius: 9px;
    padding: 5px 11px;
    font-variant-numeric: tabular-nums;
}
.spot-action {
    font-size: 0.92rem;
    color: #CBD5E1;
    line-height: 1.6;
    padding: 12px 14px;
    border-radius: 13px;
    background: rgba(11, 18, 34, 0.76);
    border-left: 3px solid #38BDF8;
}

/* Streamlit Native Widget Polish */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    background: rgba(17, 26, 46, 0.74);
    padding: 6px;
    border-radius: 15px;
    border: 1px solid rgba(148, 163, 184, 0.16);
}
.stTabs [data-baseweb="tab"] {
    border-radius: 11px !important;
    font-family: var(--font-display) !important;
    font-weight: 600 !important;
    font-size: 0.94rem !important;
    color: #94A3B8 !important;
    padding: 9px 18px !important;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, #3B82F6 0%, #6366F1 100%) !important;
    color: #FFFFFF !important;
}
.stTabs [data-baseweb="tab-highlight"],
.stTabs [data-baseweb="tab-border"] {
    display: none !important;
}

.stDownloadButton > button, .stFormSubmitButton > button, .stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #3B82F6 0%, #6366F1 100%) !important;
    color: #FFFFFF !important;
    border: 1px solid rgba(186, 230, 253, 0.32) !important;
    border-radius: 12px !important;
    font-family: var(--font-display) !important;
    font-weight: 600 !important;
    font-size: 0.92rem !important;
    padding: 0.62rem 1.15rem !important;
    box-shadow: 0 6px 18px rgba(59, 130, 246, 0.32) !important;
    transition: transform 0.18s ease, filter 0.18s ease, box-shadow 0.18s ease !important;
}
.stDownloadButton > button:hover, .stFormSubmitButton > button:hover, .stButton > button[kind="primary"]:hover {
    filter: brightness(1.09);
    transform: translateY(-1px);
    box-shadow: 0 10px 24px rgba(56, 189, 248, 0.38) !important;
}
.stButton > button[kind="secondary"] {
    background: rgba(17, 26, 48, 0.88) !important;
    color: #E2E8F0 !important;
    border: 1px solid rgba(148, 163, 184, 0.24) !important;
    border-radius: 12px !important;
    font-family: var(--font-display) !important;
    font-weight: 500 !important;
    font-size: 0.89rem !important;
    padding: 0.56rem 0.9rem !important;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.22) !important;
    transition: transform 0.18s ease, border-color 0.18s ease, background 0.18s ease, color 0.18s ease !important;
}
.stButton > button[kind="secondary"]:hover {
    background: rgba(30, 46, 82, 0.95) !important;
    border-color: rgba(125, 211, 252, 0.55) !important;
    color: #FFFFFF !important;
    transform: translateY(-1px);
}

/* Interactive Segment Customer Explorer Drawer */
.seg-click-hint {
    font-size: 0.85rem;
    color: #94A3B8;
    margin: 10px 0 6px 0;
    display: flex;
    align-items: center;
    gap: 6px;
}
.seg-drawer-banner {
    background: linear-gradient(125deg, rgba(16, 25, 48, 0.96) 0%, rgba(24, 38, 76, 0.88) 100%);
    border: 1px solid rgba(125, 211, 252, 0.28);
    border-left-width: 5px;
    border-radius: 18px;
    padding: 18px 22px;
    margin-bottom: 16px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 14px;
}
.seg-drawer-left { display: flex; align-items: center; gap: 14px; flex: 1; min-width: 240px; }
.seg-drawer-ico {
    width: 46px; height: 46px; border-radius: 14px;
    display: flex; align-items: center; justify-content: center; flex-shrink: 0;
}
.seg-drawer-title {
    font-family: var(--font-display);
    font-size: 1.28rem; font-weight: 600; color: #F8FAFC;
    display: flex; align-items: center; flex-wrap: wrap; gap: 9px;
}
.seg-drawer-sub { font-size: 0.92rem; color: #CBD5E1; margin-top: 4px; line-height: 1.5; }
.seg-mini-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 12px;
    margin-bottom: 16px;
}
@media (max-width: 900px) {
    .seg-mini-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
.seg-mini-box {
    background: rgba(8, 14, 30, 0.72);
    border: 1px solid rgba(148, 163, 184, 0.15);
    border-radius: 14px;
    padding: 12px 15px;
}
.seg-mini-lbl { font-size: 0.82rem; color: #94A3B8; margin-bottom: 4px; }
.seg-mini-val {
    font-family: var(--font-num);
    font-size: 1.24rem; font-weight: 600; color: #F8FAFC;
    font-variant-numeric: tabular-nums;
}
.seg-mini-sub { font-size: 0.8rem; color: #94A3B8; margin-top: 3px; }
.seg-quick-box {
    background: rgba(9, 15, 30, 0.76);
    border: 1px solid rgba(148, 163, 184, 0.18);
    border-radius: 16px;
    padding: 16px 18px;
    margin-top: 10px;
    margin-bottom: 12px;
}
.seg-prod-chip {
    display: inline-block;
    font-size: 0.83rem;
    color: #E2E8F0;
    background: rgba(30, 41, 59, 0.82);
    border: 1px solid rgba(148, 163, 184, 0.24);
    border-radius: 9px;
    padding: 4px 11px;
    margin: 4px 6px 2px 0;
}

div[data-testid="stFileUploaderDropzone"] {
    background: rgba(11, 18, 34, 0.72) !important;
    border: 1.5px dashed rgba(125, 211, 252, 0.42) !important;
    border-radius: 16px !important;
}

.crm-footer {
    margin-top: 2.4rem;
    padding-top: 1.2rem;
    border-top: 1px solid rgba(148, 163, 184, 0.15);
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 10px;
    color: #94A3B8;
    font-size: 0.88rem;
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
NAV_OPTIONS = ["Tổng quan", "Phân khúc RFM", "Kiểm chứng & Chiến lược", "Tra cứu khách hàng", "Quản lý dữ liệu"]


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
# CÁC COMPONENT GIAO DIỆN CHUYÊN NGHIỆP (CHARTS, CARDS, BANNERS, METERS)
# ==============================================================================

def style_dark_chart(fig, height=320, show_ygrid=True):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Nunito, Lexend, sans-serif", color="#CBD5E1", size=13.5),
        height=height,
        margin=dict(l=10, r=16, t=14, b=10),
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
            font_size=13,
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


def card_header(title, subtitle):
    st.markdown(f'<p class="card-title">{title}</p><p class="card-sub">{subtitle}</p>', unsafe_allow_html=True)


def section_banner_html(chip, title, desc, svg_art, tags=None):
    tags_html = ""
    if tags:
        items = "".join(f'<span class="hero-tag-item">{t}</span>' for t in tags)
        tags_html = f'<div class="hero-tags">{items}</div>'
    return (
        f'<div class="crm-section-banner">'
        f'<div class="hero-left">'
        f'<div class="hero-chip">{chip}</div>'
        f'<h2 class="banner-h2">{title}</h2>'
        f'<p class="hero-p" style="margin-bottom:{12 if tags else 0}px;">{desc}</p>'
        f'{tags_html}'
        f'</div>'
        f'<div class="hero-right">{svg_art}</div>'
        f'</div>'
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
        f'<div class="intro-kicker">✦ Giới thiệu nền tảng Web • RFM Enterprise CRM</div>'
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
        f'<div class="intro-pills">'
        f'<span class="intro-pill">🎯 Bộ phận Marketing &amp; CSKH</span>'
        f'<span class="intro-pill">🛍️ Doanh nghiệp bán lẻ TMĐT</span>'
        f'<span class="intro-pill">⚡ Tự động hóa 100% bằng Python</span>'
        f'<span class="intro-pill">📊 Trực quan tương tác Plotly</span>'
        f'</div>'
        f'</div>'
        f'<div class="intro-art-wrap">'
        f'{INTRO_WEB_SVG}'
        f'{RFM_PILLARS_SVG}'
        f'</div>'
        f'</div>'
        f'<div class="intro-feat-grid">'
        f'<div class="intro-feat-card">'
        f'{FEAT_CLEAN_SVG}'
        f'<div>'
        f'<p class="intro-feat-title">Làm sạch &amp; Kiểm toán 6 bước</p>'
        f'<p class="intro-feat-desc">Tự động lọc đơn hủy, dòng trùng lặp và bản ghi thiếu mã khách hàng, kèm nhật ký đối chiếu minh bạch từng bước.</p>'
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


def render_pipeline_strip():
    steps = [
        ("01", "Dữ liệu thô", "CSV / XLSX / ZIP", "#60A5FA", "rgba(59,130,246,0.16)"),
        ("02", "Làm sạch 6 bước", "Lọc hủy & trùng lặp", "#38BDF8", "rgba(56,189,248,0.16)"),
        ("03", "Phân vị RFM", "Chấm điểm 1–5", "#818CF8", "rgba(129,140,248,0.16)"),
        ("04", "Kiểm chứng Y2", "Đo mua lại & AUC", "#34D399", "rgba(16,185,129,0.16)"),
        ("05", "Chiến lược CRM", "Ngân sách & Báo cáo", "#FBBF24", "rgba(245,158,11,0.16)"),
    ]
    cards = "".join(
        f'<div class="pipe-step">'
        f'<div class="pipe-num" style="background:{bg};color:{fg};border:1px solid {fg}44;">{num}</div>'
        f'<div><div class="pipe-title">{title}</div><div class="pipe-sub">{sub}</div></div>'
        f'</div>'
        for num, title, sub, fg, bg in steps
    )
    st.markdown(f'<div class="pipeline-strip">{cards}</div>', unsafe_allow_html=True)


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
        h_left, h_right = st.columns([6.2, 1.1])
        with h_left:
            st.markdown(
                f'<div class="seg-drawer-banner" style="border-left-color:{fg};margin-bottom:0;">'
                f'<div class="seg-drawer-left">'
                f'<div class="seg-drawer-ico" style="background:{bg};color:{fg};">{ico}</div>'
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
            f'<div class="seg-mini-box"><div class="seg-mini-lbl">Hành vi R · F · M TB</div><div class="seg-mini-val" style="font-size:1.05rem;">{avg_r:.0f}d · {avg_f:.1f}đ · £{avg_m:,.0f}</div><div class="seg-mini-sub">Trung bình mỗi khách hàng</div></div>'
            f'<div class="seg-mini-box"><div class="seg-mini-lbl">Quay lại Năm 2</div><div class="seg-mini-val" style="color:#5EEAD4;">{ret_rate:.1f}%</div><div class="seg-mini-sub">Doanh thu Y2: £{y2_rev/1e6:,.2f}M</div></div>'
            f'</div>',
            unsafe_allow_html=True,
        )

        if seg_df.empty:
            st.info(f"Hiện không có khách hàng nào trong phân khúc **{seg_name}**.")
            return

        # Enrich with customer metadata (Country, LastPurchase, TotalItems, UniqueProducts)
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

        # Search, Filter & Sort Controls
        fc1, fc2, fc3 = st.columns([1.4, 1.1, 1.3])
        with fc1:
            q_txt = st.text_input(
                "Tìm theo Mã KH hoặc Quốc gia:",
                placeholder="Ví dụ: 18102 hoặc United Kingdom...",
                key=f"{key_prefix}_search_{seg_name}",
            )
        with fc2:
            y2_filter = st.selectbox(
                "Trạng thái Năm 2:",
                ["Tất cả", "Đã quay lại Năm 2", "Chưa quay lại Năm 2"],
                key=f"{key_prefix}_y2f_{seg_name}",
            )
        with fc3:
            sort_opt = st.selectbox(
                "Sắp xếp theo:",
                [
                    "Chi tiêu Năm 1 (cao → thấp)",
                    "Tần suất mua (cao → thấp)",
                    "Mua gần nhất (R nhỏ → lớn)",
                    "Doanh thu Năm 2 (cao → thấp)",
                ],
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

        # Toolbar: count + CSV export
        tb_l, tb_r = st.columns([2.2, 1])
        with tb_l:
            st.caption(f"Đang hiển thị **{len(view_df):,} / {seg_kh:,}** khách hàng thuộc phân khúc **{seg_name}**")
        with tb_r:
            csv_seg = view_df[
                ["CustomerID", "QuocGia", "LanMuaCuoi", "Recency", "Frequency", "Monetary", "RFM_Score", "Returned_Y2", "Y2_Monetary", "SoMatHang"]
            ].to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig")
            st.download_button(
                f"Tải danh sách lọc ({len(view_df):,} KH)",
                data=csv_seg,
                file_name=f"khach_hang_{seg_name.lower().replace(' ', '_')}.csv",
                mime="text/csv",
                use_container_width=True,
                key=f"{key_prefix}_dl_{seg_name}",
            )

        if view_df.empty:
            st.warning("Không tìm thấy khách hàng nào khớp với từ khóa hoặc bộ lọc hiện tại.")
            return

        display_tbl = view_df.assign(
            TrangThaiY2=np.where(view_df["Returned_Y2"] == 1, "✅ Quay lại", "⭕ Chưa quay lại"),
            DiemRFM=view_df["R_Score"].astype(str) + "-" + view_df["F_Score"].astype(str) + "-" + view_df["M_Score"].astype(str),
        )[
            ["CustomerID", "QuocGia", "LanMuaCuoi", "Recency", "Frequency", "Monetary", "DiemRFM", "TrangThaiY2", "Y2_Monetary", "SoMatHang"]
        ].rename(columns={
            "CustomerID": "Mã KH",
            "QuocGia": "Quốc gia",
            "LanMuaCuoi": "Lần mua cuối",
            "Recency": "Recency (ngày)",
            "Frequency": "Frequency (đơn)",
            "Monetary": "Chi tiêu Y1 (£)",
            "DiemRFM": "Điểm R-F-M",
            "TrangThaiY2": "Năm 2",
            "Y2_Monetary": "Doanh thu Y2 (£)",
            "SoMatHang": "Số mã SP",
        })

        st.dataframe(
            display_tbl,
            use_container_width=True,
            hide_index=True,
            height=340,
            column_config={
                "Recency (ngày)": st.column_config.NumberColumn(format="%d"),
                "Frequency (đơn)": st.column_config.NumberColumn(format="%d"),
                "Chi tiêu Y1 (£)": st.column_config.NumberColumn(format="£%,.2f"),
                "Doanh thu Y2 (£)": st.column_config.NumberColumn(format="£%,.2f"),
                "Số mã SP": st.column_config.NumberColumn(format="%d"),
            },
        )

        # Inline Quick Customer Inspector inside the segment drawer
        st.write("")
        cid_choices = view_df["CustomerID"].astype(str).tolist()
        sel_c = st.selectbox(
            f"🔍 Xem nhanh hồ sơ & lịch sử mua hàng của 1 khách hàng trong nhóm {seg_name}:",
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
                f'<div class="seg-quick-box" style="border-left:4px solid {fg};">'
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


def _top_customers_in_segment(rfm_df: pd.DataFrame, seg_name: str, n: int = 3):
    if rfm_df is None or rfm_df.empty:
        return []
    sub = rfm_df[rfm_df["Segment"] == seg_name].sort_values("Monetary", ascending=False).head(n)
    out = []
    for r in sub.itertuples():
        out.append((str(r.CustomerID), float(r.Monetary), int(r.Frequency)))
    return out


def render_dual_customer_group_frames(rfm_df: pd.DataFrame, val_df: pd.DataFrame, df_clean: pd.DataFrame):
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
            top_txt = f"Top KH: <b>#{top1[0][0]}</b> (£{top1[0][1]:,.0f})" if top1 else "Chưa có giao dịch"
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
            f'<div class="gf-kicker" style="color:#38BDF8;">KHUNG 01 · NHÓM TĂNG TRƯỞNG &amp; CỐT LÕI</div>'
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
            f'<span style="color:#6EE7B7;">✦ Ưu tiên giữ chân VIP &amp; nâng hạng</span>'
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
            f'<div class="gf-kicker" style="color:#FBBF24;">KHUNG 02 · CẢNH BÁO RỦI RO &amp; TÁI KÍCH HOẠT</div>'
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
            f'<div class="gf-seg-row" style="border-left-color:#64748B;">'
            f'<div class="gf-seg-top">'
            f'<div class="gf-seg-left">'
            f'<div class="gf-seg-ico" style="background:rgba(100,116,139,0.2);color:#94A3B8;">{KPI_ICONS["users"]}</div>'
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
            f'<span style="color:#FDE68A;">⚡ Cảnh báo sớm theo chu kỳ mua</span>'
            f'</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    if "tab1_active_seg" not in st.session_state:
        st.session_state["tab1_active_seg"] = None

    with col_left:
        st.markdown('<div class="seg-click-hint">👆 Bấm vào phân khúc bên dưới để xem thông tin khách hàng:</div>', unsafe_allow_html=True)
        gb1, gb2, gb3 = st.columns(3)
        for btn_col, seg in zip((gb1, gb2, gb3), growth_segs):
            is_act = st.session_state.get("tab1_active_seg") == seg
            lbl = f"✓ {SEG_BTN_SHORT[seg]}" if is_act else SEG_BTN_SHORT[seg]
            if btn_col.button(lbl, key=f"t1_seg_btn_{seg}", use_container_width=True, type="primary" if is_act else "secondary"):
                _toggle_segment_state("tab1_active_seg", seg)
                st.rerun()

    with col_right:
        st.markdown('<div class="seg-click-hint">👆 Bấm vào phân khúc bên dưới để xem thông tin khách hàng:</div>', unsafe_allow_html=True)
        rb1, rb2, rb3 = st.columns(3)
        for btn_col, seg in zip((rb1, rb2, rb3), ["At Risk", "Lost Customers", "Others"]):
            is_act = st.session_state.get("tab1_active_seg") == seg
            lbl = f"✓ {SEG_BTN_SHORT[seg]}" if is_act else SEG_BTN_SHORT[seg]
            if btn_col.button(lbl, key=f"t1_seg_btn_{seg}", use_container_width=True, type="primary" if is_act else "secondary"):
                _toggle_segment_state("tab1_active_seg", seg)
                st.rerun()

    if st.session_state.get("tab1_active_seg"):
        st.write("")
        render_segment_customer_explorer(
            st.session_state["tab1_active_seg"],
            rfm_df,
            val_df,
            df_clean,
            state_key="tab1_active_seg",
            key_prefix="tab1_exp",
        )


def render_segment_spotlight_card(seg_name: str, summary_df: pd.DataFrame, val_sum_df: pd.DataFrame, rfm_df: pd.DataFrame):
    srow = summary_df.set_index("Segment").loc[seg_name]
    vrow = val_sum_df.set_index("Segment").loc[seg_name]
    fg = SEG_COLORS.get(seg_name, "#3B82F6")
    bg = SEG_BG.get(seg_name, "rgba(59,130,246,0.16)")
    ico = SEG_ICONS.get(seg_name, "")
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
        f'<div class="persona-ico" style="background:{bg};color:{fg};">{ico}</div>'
        f'<div><div class="gf-title" style="font-size:1.14rem;">{seg_name}</div>'
        f'<div style="font-size:0.86rem;color:#94A3B8;">{SEG_SHORT_ACTION.get(seg_name, "")}</div></div>'
        f'</div>'
        f'<span class="persona-pct" style="background:{bg};color:{fg};border:1px solid {fg}55;">{rule}</span>'
        f'</div>'
        f'<div class="spot-metrics">'
        f'<div class="spot-m"><div class="spot-m-lbl">Số khách hàng</div><div class="spot-m-val">{int(srow["So_KH"]):,} <span style="font-size:0.75rem;color:{fg};">({srow["Ty_Trong_KH"]:.1f}%)</span></div></div>'
        f'<div class="spot-m"><div class="spot-m-lbl">Doanh thu Năm 1</div><div class="spot-m-val">£{srow["Tong_Doanh_Thu"]/1e6:,.2f}M <span style="font-size:0.75rem;color:#34D399;">({srow["Ty_Trong_DT"]:.1f}%)</span></div></div>'
        f'<div class="spot-m"><div class="spot-m-lbl">R · F · M trung bình</div><div class="spot-m-val" style="font-size:0.96rem;">{srow["Recency_TB"]:.0f}d · {srow["Frequency_TB"]:.1f}đ · £{srow["Monetary_TB"]:,.0f}</div></div>'
        f'<div class="spot-m"><div class="spot-m-lbl">Tỷ lệ mua lại Năm 2</div><div class="spot-m-val" style="color:{fg};">{vrow["Ty_Le_Mua_Lai"]:.1f}% <span style="font-size:0.74rem;color:#94A3B8;">({vrow["Pct_DT_Y2"]:.1f}% DT Y2)</span></div></div>'
        f'</div>'
        f'<div class="gf-stat-lbl" style="margin-bottom:2px;">Top 3 khách hàng tiêu biểu trong nhóm:</div>'
        f'<div class="spot-top-list">{top_pills}</div>'
        f'<div class="spot-action" style="border-left-color:{fg};"><b style="color:#F8FAFC;">Hành động khuyến nghị:</b> {STRATEGIES.get(seg_name, "")}</div>'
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
# HEADER BAR + NAVBAR AN TOÀN
# ==============================================================================
st.markdown(
    f'<div class="side-deco side-deco-left">{SIDE_DECO_LEFT_SVG}</div>'
    f'<div class="side-deco side-deco-right">{SIDE_DECO_RIGHT_SVG}</div>',
    unsafe_allow_html=True,
)

status_txt = f"{len(df_clean):,} dòng sạch" if df_clean is not None else "Chờ nạp dữ liệu"
st.markdown(
    f'<div class="crm-topbar">'
    f'<div class="crm-brand">'
    f'{BRAND_LOGO_SVG}'
    f'<div><div class="crm-brand-title">RFM Enterprise CRM <span class="crm-ver-tag">PRO</span></div>'
    f'<div class="crm-brand-sub">Nền tảng Phân tích &amp; Phân khúc Khách hàng Tự động • Nhóm 07 · HCM-UTE</div></div>'
    f'</div>'
    f'<div class="crm-badges">'
    f'<span class="crm-pill crm-pill-live"><span class="crm-dot"></span>{status_txt}</span>'
    f'<span class="crm-pill">GVHD: TS. Trần Vũ Hoàng</span>'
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
                    "padding": "6px",
                    "background-color": "rgba(15, 23, 42, 0.9)",
                    "border": "1px solid rgba(148, 163, 184, 0.16)",
                    "border-radius": "15px",
                    "margin-bottom": "18px",
                    "font-family": "'Lexend', 'Nunito', sans-serif",
                },
                "icon": {"color": "#94A3B8", "font-size": "14px"},
                "nav-link": {
                    "font-size": "14.5px",
                    "font-weight": "600",
                    "color": "#94A3B8",
                    "text-align": "center",
                    "border-radius": "10px",
                    "padding": "9px 10px",
                    "--hover-color": "rgba(30, 41, 59, 0.9)",
                },
                "nav-link-selected": {
                    "background": "linear-gradient(135deg, #3B82F6 0%, #6366F1 100%)",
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
        card_header("Phát hiện lỗi khi xử lý dữ liệu", "Hệ thống đã chặn lỗi an toàn để bảo vệ phiên làm việc")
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
    with st.container(border=True):
        st.markdown(
            f'<div class="empty-state-box" style="margin-top:0;margin-bottom:14px;">'
            f'{UPLOAD_WELCOME_SVG}'
            f'<div>'
            f'<div class="hero-chip" style="margin-bottom:6px;">DATA INGESTION READY</div>'
            f'<div class="banner-h2" style="font-size:1.25rem;">Chào mừng đến với RFM Enterprise CRM</div>'
            f'<p class="hero-p" style="margin:0;">Chưa tìm thấy tệp dữ liệu mặc định trên server. Hãy kéo thả tệp <b>online_retail_II.csv.zip</b> (hoặc <b>.csv / .xlsx</b>) bên dưới để tự động chạy quy trình làm sạch 6 bước và phân khúc RFM.</p>'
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
# TAB 1: TỔNG QUAN
# ==============================================================================
if selected_page == "Tổng quan":
    st.markdown(
        f'<div class="crm-hero-dual">'
        f'<div class="hero-side-art">{HERO_LEFT_SVG}</div>'
        f'<div class="hero-center-col">'
        f'<div class="hero-chip">✦ Customer Intelligence Platform • Level 3</div>'
        f'<h1 class="hero-h1">Hệ thống Tự động <span class="grad-text">Phân khúc Khách hàng RFM</span></h1>'
        f'<p class="hero-p" style="text-align:center;">Chuyển hóa hơn 1 triệu dòng giao dịch bán lẻ thô từ <b>Online Retail II</b> thành chân dung 5 nhóm khách hàng mục tiêu, kiểm chứng thực nghiệm sang Năm 2 và tối ưu ngân sách giữ chân khách hàng.</p>'
        f'<div class="hero-center-tags">'
        f'<span class="hero-tag-item">✓ Làm sạch 6 bước tự động</span>'
        f'<span class="hero-tag-item">✓ Phân vị RFM 1–5</span>'
        f'<span class="hero-tag-item">✓ Kiểm chứng Năm 1 → Năm 2</span>'
        f'<span class="hero-tag-item">✓ Báo cáo Excel 4 Sheet</span>'
        f'</div>'
        f'</div>'
        f'<div class="hero-side-art">{HERO_SVG}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    render_web_intro_section(raw_rows, df_clean)

    render_pipeline_strip()

    c1, c2, c3, c4 = st.columns(4)
    avg_order = df_clean.groupby("InvoiceNo")["TotalPrice"].sum().mean() if df_clean["InvoiceNo"].nunique() > 0 else 0.0
    c1.markdown(kpi_card_html("Dòng dữ liệu sạch", f"{len(df_clean):,}", f"Giữ lại <b>{len(df_clean)/max(raw_rows,1)*100:.1f}%</b> từ {max(raw_rows,1):,} gốc", "data", "#60A5FA", "rgba(59,130,246,0.16)"), unsafe_allow_html=True)
    c2.markdown(kpi_card_html("Khách hàng định danh", f"{df_clean['CustomerID'].nunique():,}", f"Trên <b>{df_clean['InvoiceNo'].nunique():,}</b> hóa đơn hợp lệ", "users", "#38BDF8", "rgba(56,189,248,0.16)"), unsafe_allow_html=True)
    c3.markdown(kpi_card_html("Tổng doanh thu sạch", f"£{df_clean['TotalPrice'].sum()/1e6:,.2f}M", f"Trung bình <b>£{avg_order:,.0f}</b> / hóa đơn", "revenue", "#34D399", "rgba(16,185,129,0.16)"), unsafe_allow_html=True)
    c4.markdown(kpi_card_html("Phạm vi thị trường", f"{df_clean['Country'].nunique()} quốc gia", "Giai đoạn <b>12/2009 – 12/2011</b>", "globe", "#FBBF24", "rgba(245,158,11,0.16)"), unsafe_allow_html=True)

    st.write("")
    render_dual_customer_group_frames(rfm_df, val_df, df_clean)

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
                    textfont=dict(color="#FFFFFF", size=12, family="Lexend, sans-serif"),
                    marker=dict(color=["#1E40AF", "#2563EB", "#3B82F6", "#0284C7", "#0EA5E9", "#14B8A6", "#10B981"][:len(log_df)]),
                    hovertemplate="<b>%{y}</b><br>Còn lại: %{x:,.0f} dòng<extra></extra>",
                )
            )
            st.plotly_chart(style_dark_chart(fig_funnel, height=345, show_ygrid=False), use_container_width=True)

    with right:
        with st.container(border=True):
            card_header("Cơ cấu 5 phân khúc RFM (Năm 1)", "Tỷ trọng khách hàng trong 5 nhóm mục tiêu cốt lõi")
            rfm_5_cnt = rfm_df[rfm_df["Segment"].isin(SEG_ORDER)]["Segment"].value_counts().reindex(SEG_ORDER).fillna(0).reset_index()
            rfm_5_cnt.columns = ["Phân khúc", "Số KH"]
            fig_donut = px.pie(
                rfm_5_cnt, names="Phân khúc", values="Số KH",
                color="Phân khúc", color_discrete_map=SEG_COLORS, hole=0.67,
            )
            fig_donut.update_traces(
                textinfo="percent", textposition="inside", textfont=dict(color="#FFFFFF", size=11.5, family="Lexend, sans-serif"),
                hovertemplate="<b>%{label}</b><br>Số lượng: %{value:,} KH (%{percent})<extra></extra>",
            )
            fig_donut.update_layout(
                showlegend=True,
                legend=dict(orientation="h", y=-0.16, x=0.5, xanchor="center", font=dict(size=10.5)),
                annotations=[dict(
                    text=f"<b>{int(rfm_5_cnt['Số KH'].sum()):,}</b><br><span style='font-size:11px;color:#94A3B8'>khách hàng</span>",
                    x=0.5, y=0.5, font_size=17, showarrow=False, font_color="#F8FAFC",
                )],
            )
            st.plotly_chart(style_dark_chart(fig_donut, height=345, show_ygrid=False), use_container_width=True)

    st.write("")
    with st.container(border=True):
        st.markdown(
            f'<div class="card-head-art">{CHART_TREND_SVG}'
            f'<div><p class="card-title" style="margin-bottom:3px;">Xu hướng doanh thu theo tháng</p>'
            f'<p class="card-sub" style="margin:0;">Tổng doanh thu sạch (£) toàn hệ thống từ 12/2009 đến 12/2011 theo dõi mùa vụ bán lẻ</p>'
            f'</div></div>',
            unsafe_allow_html=True,
        )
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
    with st.container(border=True):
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
# TAB 2: PHÂN KHÚC RFM
# ==============================================================================
elif selected_page == "Phân khúc RFM":
    summary = _safe_summary_5_segments(rfm_df)

    st.markdown(
        section_banner_html(
            "RFM SEGMENTATION ENGINE",
            "Phân khúc Khách hàng Năm 1 theo Ma trận R × F",
            "Chấm điểm phân vị 5 mức (1–5) cho Recency, Frequency, Monetary và phân loại tự động vào 5 nhóm chân dung mục tiêu phục vụ chiến dịch Marketing cá nhân hóa.",
            SEGMENT_BANNER_SVG,
            tags=["Ma trận phân vị 5×5", "So sánh đa chỉ số R-F-M", "Xuất CSV từng phân khúc"],
        ),
        unsafe_allow_html=True,
    )

    if "tab2_active_seg" not in st.session_state:
        st.session_state["tab2_active_seg"] = None

    # 5 Persona Mini-Cards trực quan + nút bấm xem chi tiết KH từng phân khúc
    p_cols = st.columns(5)
    for col_box, row in zip(p_cols, summary.itertuples()):
        fg = SEG_COLORS.get(row.Segment, "#3B82F6")
        bg = SEG_BG.get(row.Segment, "rgba(59,130,246,0.16)")
        ico = SEG_ICONS.get(row.Segment, "")
        bar_w = min(100.0, max(4.0, float(row.Ty_Trong_DT)))
        is_act = st.session_state.get("tab2_active_seg") == row.Segment
        active_glow = f"box-shadow:0 0 0 2px {fg}, 0 10px 26px rgba(0,0,0,0.38);" if is_act else ""
        col_box.markdown(
            f'<div class="persona-card" style="border-top:3px solid {fg};margin-bottom:8px;{active_glow}">'
            f'<div class="persona-top">'
            f'<div class="persona-ico" style="background:{bg};color:{fg};">{ico}</div>'
            f'<span class="persona-pct" style="background:{bg};color:{fg};">{row.Ty_Trong_KH:.1f}% KH</span>'
            f'</div>'
            f'<div class="persona-name">{row.Segment}</div>'
            f'<div class="persona-count">{int(row.So_KH):,}</div>'
            f'<div class="persona-bar-track"><div class="persona-bar-fill" style="width:{bar_w}%;background:{fg};"></div></div>'
            f'<div class="persona-foot">{row.Ty_Trong_DT:.1f}% DT · TB £{row.Monetary_TB:,.0f}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )
        btn_lbl = "✓ Đang xem KH" if is_act else f"Xem {int(row.So_KH):,} KH ›"
        if col_box.button(btn_lbl, key=f"t2_persona_btn_{row.Segment}", use_container_width=True, type="primary" if is_act else "secondary"):
            _toggle_segment_state("tab2_active_seg", row.Segment)
            st.rerun()

    if st.session_state.get("tab2_active_seg"):
        st.write("")
        render_segment_customer_explorer(
            st.session_state["tab2_active_seg"],
            rfm_df,
            val_df,
            df_clean,
            state_key="tab2_active_seg",
            key_prefix="tab2_exp",
        )

    st.write("")
    val_sum_tab2 = _safe_validation_5_segments(val_df)
    with st.container(border=True):
        card_header(
            "Hai khung thông tin đối chiếu trực tiếp nhóm khách hàng",
            "Chọn bất kỳ 2 phân khúc nào để so sánh nhanh quy mô, doanh thu, hành vi R-F-M, Top 3 khách hàng tiêu biểu và chiến lược hành động",
        )
        sp_col1, sp_col2 = st.columns(2)
        with sp_col1:
            seg_a = st.selectbox("Khung trái — Chọn nhóm khách hàng A:", SEG_ORDER, index=0, key="spot_seg_a")
            render_segment_spotlight_card(seg_a, summary, val_sum_tab2, rfm_df)
            st.write("")
            if st.button(f"Xem danh sách KH nhóm {seg_a} ›", key="spot_open_a", use_container_width=True, type="secondary"):
                st.session_state["tab2_active_seg"] = seg_a
                st.rerun()
        with sp_col2:
            seg_b = st.selectbox("Khung phải — Chọn nhóm khách hàng B:", SEG_ORDER, index=3, key="spot_seg_b")
            render_segment_spotlight_card(seg_b, summary, val_sum_tab2, rfm_df)
            st.write("")
            if st.button(f"Xem danh sách KH nhóm {seg_b} ›", key="spot_open_b", use_container_width=True, type="secondary"):
                st.session_state["tab2_active_seg"] = seg_b
                st.rerun()

    st.write("")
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
                color_continuous_scale=["#0B1224", "#1E3A8A", "#2563EB", "#38BDF8"],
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
                textfont=dict(family="Lexend, sans-serif", size=11.5),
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
    score_sum = val_df["R_Score"] + val_df["F_Score"] + val_df["M_Score"] if (val_df is not None and not val_df.empty) else pd.Series(dtype=float)
    auc_score = _compute_auc_safe(val_df["Returned_Y2"], score_sum) if (val_df is not None and not val_df.empty) else 0.0

    champ_row = val_sum[val_sum["Segment"] == "Champions"].iloc[0]
    lost_row = val_sum[val_sum["Segment"] == "Lost Customers"].iloc[0]
    ret_gap = float(champ_row["Ty_Le_Mua_Lai"]) - float(lost_row["Ty_Le_Mua_Lai"])

    st.markdown(
        section_banner_html(
            "PREDICTIVE VALIDATION • YEAR 1 → YEAR 2",
            "Kiểm chứng Thực nghiệm & Hoạch định Chiến lược Marketing",
            "Đối chiếu tập phân khúc Năm 1 sang toàn bộ hành vi mua hàng Năm 2 để đo sức mạnh dự báo (AUC), kiểm chứng quy luật Pareto và mô phỏng phân bổ ngân sách tối ưu.",
            VALIDATION_BANNER_SVG,
            tags=[f"Chỉ số AUC = {auc_score:.3f}", f"VIP mua lại {champ_row['Ty_Le_Mua_Lai']:.1f}%", f"VIP tạo {champ_row['Pct_DT_Y2']:.1f}% DT Năm 2"],
        ),
        unsafe_allow_html=True,
    )

    vk1, vk2, vk3, vk4 = st.columns(4)
    vk1.markdown(kpi_card_html("Chỉ số phân tách AUC", f"{auc_score:.3f}", "Độ chính xác dự báo <b>quay lại Năm 2</b>", "spark", "#34D399", "rgba(16,185,129,0.16)"), unsafe_allow_html=True)
    vk2.markdown(kpi_card_html("Champions quay lại Y2", f"{champ_row['Ty_Le_Mua_Lai']:.1f}%", f"Cao hơn Lost Customers <b>+{ret_gap:.1f} điểm %</b>", "check", "#60A5FA", "rgba(59,130,246,0.16)"), unsafe_allow_html=True)
    vk3.markdown(kpi_card_html("Đóng góp DT Champions", f"{champ_row['Pct_DT_Y2']:.1f}%", f"Tương đương <b>£{champ_row['Doanh_Thu_Y2']/1e6:,.2f}M</b> doanh thu Y2", "revenue", "#38BDF8", "rgba(56,189,248,0.16)"), unsafe_allow_html=True)
    vk4.markdown(kpi_card_html("Lost Customers quay lại", f"{lost_row['Ty_Le_Mua_Lai']:.1f}%", f"Chỉ đóng góp <b>{lost_row['Pct_DT_Y2']:.1f}%</b> DT Năm 2", "filter", "#FB7185", "rgba(244,63,94,0.16)"), unsafe_allow_html=True)

    st.write("")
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
                textfont=dict(family="Lexend, sans-serif", size=11.5),
                hovertemplate="<b>%{y}</b><br>Tỷ lệ mua lại: %{x:.1f}%<extra></extra>",
            )
            fig_ret.update_layout(showlegend=False, xaxis_title="", yaxis_title="", xaxis_range=[0, 114])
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
                textfont=dict(family="Lexend, sans-serif", size=11.5),
                hovertemplate="<b>%{x}</b><br>Đóng góp DT Năm 2: %{y:.1f}%<extra></extra>",
            )
            fig_rev.update_layout(showlegend=False, xaxis_title="", yaxis_title="", yaxis_range=[0, 88])
            st.plotly_chart(style_dark_chart(fig_rev, height=310), use_container_width=True)

    st.write("")
    s_left, s_right = st.columns([1.08, 1])
    with s_left:
        with st.container(border=True):
            st.markdown(
                f'<div class="card-head-art">{BUDGET_SIM_SVG}'
                f'<div><p class="card-title" style="margin-bottom:3px;">Bộ mô phỏng phân bổ ngân sách Marketing</p>'
                f'<p class="card-sub" style="margin:0;">Tự động tính ngân sách và chi phí tối ưu trên từng khách hàng theo mục tiêu chiến dịch</p>'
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

    with s_right:
        with st.container(border=True):
            card_header("Chiến lược Marketing đề xuất", "Hành động khuyến nghị tương ứng với kết quả kiểm chứng Năm 2")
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

            if "tab3_active_seg" not in st.session_state:
                st.session_state["tab3_active_seg"] = None
            st.markdown('<div class="seg-click-hint">👆 Bấm vào phân khúc để mở danh sách khách hàng triển khai chiến dịch:</div>', unsafe_allow_html=True)
            t3_cols = st.columns(5)
            for c_btn, seg in zip(t3_cols, SEG_ORDER):
                is_act = st.session_state.get("tab3_active_seg") == seg
                lbl = f"✓ {SEG_BTN_SHORT[seg]}" if is_act else SEG_BTN_SHORT[seg]
                if c_btn.button(lbl, key=f"t3_seg_btn_{seg}", use_container_width=True, type="primary" if is_act else "secondary"):
                    _toggle_segment_state("tab3_active_seg", seg)
                    st.rerun()

    if st.session_state.get("tab3_active_seg"):
        st.write("")
        render_segment_customer_explorer(
            st.session_state["tab3_active_seg"],
            rfm_df,
            val_df,
            df_clean,
            state_key="tab3_active_seg",
            key_prefix="tab3_exp",
        )

    st.write("")
    with st.container(border=True):
        ex3_l, ex3_r = st.columns([2.2, 1])
        with ex3_l:
            st.markdown(
                f'<div class="export-cta">{REPORT_SVG}'
                f'<div><p class="card-title" style="margin-bottom:4px;">Xuất Báo cáo Tổng hợp cho buổi Thuyết trình</p>'
                f'<p class="card-sub" style="margin:0;">Bao gồm toàn bộ số liệu kiểm chứng Năm 2, đề xuất chiến lược Marketing và danh sách khách hàng RFM định dạng Excel chuyên nghiệp.</p>'
                f'</div></div>',
                unsafe_allow_html=True,
            )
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

    st.markdown(
        section_banner_html(
            "CUSTOMER 360° & DIRECTORY",
            "Tra cứu Hồ sơ Khách hàng & Quản lý Danh bạ SĐT",
            "Nhận diện tức thì khách hàng cũ/mới qua số điện thoại, đồng thời khai thác toàn diện chân dung R-F-M, biểu đồ Radar so sánh trung bình và lịch sử giao dịch gần nhất.",
            CRM360_BANNER_SVG,
            tags=["Kiểm tra SĐT tức thì", "Hồ sơ Customer 360°", "Biểu đồ Radar R-F-M"],
        ),
        unsafe_allow_html=True,
    )

    sub_tab_phone, sub_tab_rfm = st.tabs(["📱 Kiểm tra SĐT & Thêm khách hàng", "🔍 Tra cứu RFM (Customer 360)"])

    with sub_tab_phone:
        with st.container(border=True):
            card_header(
                "Kiểm tra Số điện thoại & Đăng ký khách hàng mới",
                "Nhập SĐT khách hàng: nếu đã có hệ thống sẽ hiển thị thẻ hồ sơ ngay; nếu chưa có sẽ tự động mở form đăng ký mới"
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
                st.caption("Tự động chuẩn hóa, bỏ khoảng trắng & dấu gạch ngang")

            norm_phone = _normalize_phone(raw_phone_in)
            phone_df = st.session_state["phone_directory"]

            if not raw_phone_in.strip():
                st.markdown(
                    f'<div class="empty-state-box">'
                    f'{PHONE_READY_SVG}'
                    f'<div>'
                    f'<p class="card-title" style="margin-bottom:4px;">Sẵn sàng tra cứu danh bạ CRM</p>'
                    f'<p class="card-sub" style="margin-bottom:6px;">Nhập bất kỳ SĐT 9–11 chữ số nào để kiểm tra trùng lặp hoặc tạo hồ sơ mới. Bạn có thể thử ngay với các SĐT mẫu đã có sẵn trong hệ thống:</p>'
                    f'<div>'
                    f'<span class="sample-pill">0901234567</span>'
                    f'<span class="sample-pill">0912345678</span>'
                    f'<span class="sample-pill">0987654321</span>'
                    f'</div></div></div>',
                    unsafe_allow_html=True,
                )
            else:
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
            card_header("Tra cứu hồ sơ khách hàng (Customer 360)", "Chọn phân khúc và mã CustomerID để xem điểm R-F-M, biểu đồ Radar và lịch sử mua hàng")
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
            f'<div class="strat-desc">Chiến lược chăm sóc khuyến nghị: <b style="color:#F8FAFC;">{STRATEGIES.get(crow["Segment"], "Theo dõi thêm chu kỳ mua hàng.")}</b></div>'
            f'<div class="meter-row">{meters_html}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

        k1, k2, k3, k4 = st.columns(4)
        k1.markdown(kpi_card_html("Recency (Gần nhất)", f"{int(crow['Recency'])} ngày", f"Điểm thành phần: <b>R = {int(crow['R_Score'])}/5</b>", "clock", "#60A5FA", "rgba(59,130,246,0.16)"), unsafe_allow_html=True)
        k2.markdown(kpi_card_html("Frequency (Tần suất)", f"{int(crow['Frequency'])} đơn", f"Điểm thành phần: <b>F = {int(crow['F_Score'])}/5</b>", "bag", "#38BDF8", "rgba(56,189,248,0.16)"), unsafe_allow_html=True)
        k3.markdown(kpi_card_html("Monetary (Chi tiêu)", f"£{crow['Monetary']:,.0f}", f"Điểm thành phần: <b>M = {int(crow['M_Score'])}/5</b>", "revenue", "#34D399", "rgba(16,185,129,0.16)"), unsafe_allow_html=True)
        ret_lbl = "Đã quay lại" if y2_row["Returned_Y2"] == 1 else "Chưa quay lại"
        ret_fg = "#34D399" if y2_row["Returned_Y2"] == 1 else "#FB7185"
        ret_bg = "rgba(16,185,129,0.16)" if y2_row["Returned_Y2"] == 1 else "rgba(244,63,94,0.16)"
        k4.markdown(kpi_card_html("Trạng thái Năm 2", ret_lbl, f"Doanh thu Năm 2: <b>£{y2_row['Y2_Monetary']:,.0f}</b>", "check", ret_fg, ret_bg), unsafe_allow_html=True)

        st.write("")
        r_col, h_col = st.columns([0.95, 1.45])
        with r_col:
            with st.container(border=True):
                card_header("Biểu đồ Radar điểm R-F-M", f"Đối chiếu KH #{selected_cid} với trung bình toàn hệ thống")
                avg_r = float(rfm_df["R_Score"].mean())
                avg_f = float(rfm_df["F_Score"].mean())
                avg_m = float(rfm_df["M_Score"].mean())
                cats = ["Recency (R)", "Frequency (F)", "Monetary (M)", "Recency (R)"]
                fig_radar = go.Figure()
                fig_radar.add_trace(go.Scatterpolar(
                    r=[avg_r, avg_f, avg_m, avg_r],
                    theta=cats,
                    fill="toself",
                    name="Trung bình hệ thống",
                    line=dict(color="#64748B", width=1.8, dash="dot"),
                    fillcolor="rgba(148, 163, 184, 0.14)",
                ))
                fig_radar.add_trace(go.Scatterpolar(
                    r=[int(crow["R_Score"]), int(crow["F_Score"]), int(crow["M_Score"]), int(crow["R_Score"])],
                    theta=cats,
                    fill="toself",
                    name=f"KH #{selected_cid}",
                    line=dict(color=scolor, width=2.6),
                    fillcolor=SEG_BG.get(crow["Segment"], "rgba(59,130,246,0.22)"),
                ))
                fig_radar.update_layout(
                    template="plotly_dark",
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(family="Nunito, Lexend, sans-serif", color="#CBD5E1", size=13),
                    height=330,
                    margin=dict(l=34, r=34, t=20, b=36),
                    polar=dict(
                        bgcolor="rgba(9, 15, 30, 0.55)",
                        radialaxis=dict(visible=True, range=[0, 5], tickvals=[1, 2, 3, 4, 5], gridcolor="rgba(148,163,184,0.18)"),
                        angularaxis=dict(gridcolor="rgba(148,163,184,0.18)"),
                    ),
                    legend=dict(orientation="h", y=-0.12, x=0.5, xanchor="center", font=dict(size=11)),
                )
                st.plotly_chart(fig_radar, use_container_width=True)

        with h_col:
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
                    height=330,
                    column_config={
                        "Đơn giá (£)": st.column_config.NumberColumn(format="£%.2f"),
                        "Thành tiền (£)": st.column_config.NumberColumn(format="£%,.2f"),
                    },
                )


# ==============================================================================
# TAB 5: QUẢN LÝ DỮ LIỆU & KIỂM TOÁN
# ==============================================================================
else:
    st.markdown(
        section_banner_html(
            "DATA GOVERNANCE & 6-STEP AUDIT",
            "Quản lý Nguồn Dữ liệu & Kiểm toán Chất lượng",
            "Tải lên linh hoạt tập dữ liệu giao dịch mới (.csv, .xlsx, .zip) với cơ chế tự động kiểm tra định dạng, bảng mã ký tự, cột bắt buộc và ghi nhật ký làm sạch minh bạch.",
            DATA_VAULT_SVG,
            tags=["Hỗ trợ CSV / XLSX / ZIP", "Tự nhận diện bảng mã", "Nhật ký kiểm toán 6 bước"],
        ),
        unsafe_allow_html=True,
    )

    if df_clean is not None and raw_rows:
        removed_rows = max(0, int(raw_rows) - len(df_clean))
        keep_pct = len(df_clean) / max(raw_rows, 1) * 100
        dq1, dq2, dq3 = st.columns(3)
        dq1.markdown(kpi_card_html("Tổng dòng dữ liệu nguồn", f"{raw_rows:,}", f"Tệp đang chạy: <b>{active_source or 'N/A'}</b>", "data", "#60A5FA", "rgba(59,130,246,0.16)"), unsafe_allow_html=True)
        dq2.markdown(kpi_card_html("Nhiễu đã lọc bỏ", f"{removed_rows:,}", f"Chiếm <b>{100 - keep_pct:.1f}%</b> dữ liệu thô ban đầu", "filter", "#FBBF24", "rgba(245,158,11,0.16)"), unsafe_allow_html=True)
        dq3.markdown(kpi_card_html("Tỷ lệ dữ liệu sạch", f"{keep_pct:.1f}%", f"Đạt chuẩn phân tích: <b>{len(df_clean):,} dòng</b>", "shield", "#34D399", "rgba(16,185,129,0.16)"), unsafe_allow_html=True)
        st.write("")

    with st.container(border=True):
        card_header("Thay đổi hoặc khôi phục nguồn dữ liệu", "Tải lên bộ dữ liệu khác (CSV / XLSX / ZIP) hoặc khôi phục bộ dữ liệu mặc định trên server")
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
    '<div class="crm-footer">'
    '<span><b>RFM Enterprise CRM</b> · Đồ án Lập trình căn bản Python</span>'
    '<span>Nhóm 07 · Khoa Kinh tế · HCM-UTE</span>'
    '</div>',
    unsafe_allow_html=True,
)
