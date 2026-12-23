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
# BỘ 33 HÌNH MINH HỌA VECTOR (SVG) & 15 ICON — SẮC NÉT, NHẸ NHÀNG, CHUYÊN NGHIỆP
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

# ==============================================================================
# BỘ HÌNH MINH HỌA PHONG CÁCH ROBLOX (BLOCKY AVATARS, STUDS, VIP CROWN, ROBUX)
# ==============================================================================

ROBLOX_HERO_LEFT_SVG = (
    '<svg viewBox="0 0 290 240" fill="none" xmlns="http://www.w3.org/2000/svg" style="width:100%;max-width:280px;height:auto;display:block;">'
    '<defs>'
    '<linearGradient id="rbxHlBg" x1="0" y1="0" x2="290" y2="240" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#1E293B" stop-opacity="0.9"/><stop offset="100%" stop-color="#0B1224" stop-opacity="0.96"/>'
    '</linearGradient>'
    '<linearGradient id="rbxNoobTorso" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0%" stop-color="#38BDF8"/><stop offset="100%" stop-color="#2563EB"/>'
    '</linearGradient>'
    '<linearGradient id="rbxNoobHead" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0%" stop-color="#FDE047"/><stop offset="100%" stop-color="#FACC15"/>'
    '</linearGradient>'
    '<linearGradient id="rbxNoobLeg" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0%" stop-color="#4ADE80"/><stop offset="100%" stop-color="#16A34A"/>'
    '</linearGradient>'
    '<linearGradient id="rbxBase1" x1="0" y1="0" x2="1" y2="0">'
    '<stop offset="0%" stop-color="#1E3A8A"/><stop offset="100%" stop-color="#312E81"/>'
    '</linearGradient>'
    '</defs>'
    '<rect x="6" y="6" width="278" height="228" rx="24" fill="url(#rbxHlBg)" stroke="#38BDF8" stroke-opacity="0.32" stroke-width="1.3"/>'
    '<circle cx="70" cy="54" r="46" fill="#38BDF8" fill-opacity="0.12"/>'
    '<circle cx="226" cy="186" r="40" fill="#818CF8" fill-opacity="0.14"/>'
    # Classic Roblox Stud Baseplate
    '<rect x="26" y="196" width="238" height="18" rx="6" fill="url(#rbxBase1)" stroke="#60A5FA" stroke-opacity="0.4"/>'
    '<rect x="40" y="191" width="16" height="5" rx="2" fill="#3B82F6"/>'
    '<rect x="72" y="191" width="16" height="5" rx="2" fill="#3B82F6"/>'
    '<rect x="104" y="191" width="16" height="5" rx="2" fill="#3B82F6"/>'
    '<rect x="136" y="191" width="16" height="5" rx="2" fill="#3B82F6"/>'
    '<rect x="168" y="191" width="16" height="5" rx="2" fill="#3B82F6"/>'
    '<rect x="200" y="191" width="16" height="5" rx="2" fill="#3B82F6"/>'
    '<rect x="232" y="191" width="16" height="5" rx="2" fill="#3B82F6"/>'
    # Top badge (tilted Roblox cube + text)
    '<rect x="22" y="20" width="136" height="24" rx="12" fill="#0F172A" stroke="#38BDF8" stroke-opacity="0.45"/>'
    '<g transform="rotate(14 36 32)"><rect x="30" y="26" width="12" height="12" rx="2.5" fill="#F8FAFC"/><rect x="34" y="30" width="4" height="4" rx="0.8" fill="#1E3A8A"/></g>'
    '<text x="50" y="35.5" fill="#BAE6FD" font-size="8.2" font-family="Lexend,sans-serif" font-weight="600">DATA ANALYST PRO</text>'
    # Classic Blocky Roblox Noob Avatar (Left-Center)
    # Legs (green)
    '<rect x="76" y="148" width="21" height="44" rx="4" fill="url(#rbxNoobLeg)" stroke="#0F172A" stroke-width="1.6"/>'
    '<rect x="100" y="148" width="21" height="44" rx="4" fill="url(#rbxNoobLeg)" stroke="#0F172A" stroke-width="1.6"/>'
    # Left arm waving up (yellow)
    '<g transform="rotate(-24 62 110)"><rect x="46" y="96" width="19" height="48" rx="5" fill="url(#rbxNoobHead)" stroke="#0F172A" stroke-width="1.6"/></g>'
    # Torso (blue with mini bar chart emblem)
    '<rect x="74" y="98" width="49" height="52" rx="6" fill="url(#rbxNoobTorso)" stroke="#0F172A" stroke-width="1.8"/>'
    '<rect x="85" y="128" width="6" height="12" rx="2" fill="#E0F2FE"/>'
    '<rect x="95" y="120" width="6" height="20" rx="2" fill="#BAE6FD"/>'
    '<rect x="105" y="113" width="6" height="27" rx="2" fill="#5EEAD4"/>'
    # Right arm holding RFM Tablet (yellow)
    '<g transform="rotate(-18 134 114)"><rect x="124" y="98" width="19" height="46" rx="5" fill="url(#rbxNoobHead)" stroke="#0F172A" stroke-width="1.6"/></g>'
    # Head (classic yellow Roblox head + cool cyber visor + smile)
    '<rect x="81" y="56" width="35" height="38" rx="9" fill="url(#rbxNoobHead)" stroke="#0F172A" stroke-width="1.8"/>'
    '<rect x="85" y="66" width="27" height="10" rx="4" fill="#0F172A" stroke="#38BDF8" stroke-width="1.2"/>'
    '<line x1="89" y1="71" x2="96" y2="71" stroke="#38BDF8" stroke-width="2" stroke-linecap="round"/>'
    '<line x1="101" y1="71" x2="108" y2="71" stroke="#38BDF8" stroke-width="2" stroke-linecap="round"/>'
    '<path d="M92 83 Q98.5 88 105 83" stroke="#0F172A" stroke-width="2" stroke-linecap="round" fill="none"/>'
    # Floating RFM Hologram Card held on right
    '<rect x="150" y="72" width="118" height="84" rx="14" fill="#0F172A" stroke="#60A5FA" stroke-opacity="0.65" stroke-width="1.4"/>'
    '<text x="162" y="91" fill="#7DD3FC" font-size="8.2" font-family="Lexend,sans-serif" font-weight="600">DATA CLEAN 6X</text>'
    '<rect x="162" y="100" width="94" height="8" rx="4" fill="#1E293B"/><rect x="162" y="100" width="72" height="8" rx="4" fill="#34D399"/>'
    '<text x="162" y="123" fill="#CBD5E1" font-size="8" font-family="Nunito,sans-serif">5 Nhóm RFM Ready</text>'
    '<rect x="162" y="131" width="20" height="15" rx="4" fill="#3B82F6"/>'
    '<rect x="186" y="131" width="20" height="15" rx="4" fill="#38BDF8"/>'
    '<rect x="210" y="131" width="20" height="15" rx="4" fill="#10B981"/>'
    '<rect x="234" y="131" width="22" height="15" rx="4" fill="#F59E0B"/>'
    # Floating Robux-style Gold Hexagon Token
    '<polygon points="244,32 257,39 257,53 244,60 231,53 231,39" fill="#F59E0B" fill-opacity="0.24" stroke="#FCD34D" stroke-width="1.8"/>'
    '<rect x="239" y="41" width="10" height="10" rx="2" fill="#FDE047"/>'
    '</svg>'
)

ROBLOX_HERO_RIGHT_SVG = (
    '<svg viewBox="0 0 330 240" fill="none" xmlns="http://www.w3.org/2000/svg" style="width:100%;max-width:320px;height:auto;display:block;">'
    '<defs>'
    '<linearGradient id="rbxHrBg" x1="0" y1="0" x2="330" y2="240" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#1E293B" stop-opacity="0.9"/><stop offset="100%" stop-color="#0B1224" stop-opacity="0.96"/>'
    '</linearGradient>'
    '<linearGradient id="rbxVipSuit" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0%" stop-color="#6366F1"/><stop offset="100%" stop-color="#1E3A8A"/>'
    '</linearGradient>'
    '<linearGradient id="rbxGoldCrown" x1="0" y1="0" x2="1" y2="1">'
    '<stop offset="0%" stop-color="#FEF08A"/><stop offset="100%" stop-color="#F59E0B"/>'
    '</linearGradient>'
    '<linearGradient id="rbxBar3d" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0%" stop-color="#5EEAD4"/><stop offset="100%" stop-color="#0EA5E9"/>'
    '</linearGradient>'
    '</defs>'
    '<rect x="6" y="6" width="318" height="228" rx="24" fill="url(#rbxHrBg)" stroke="#818CF8" stroke-opacity="0.34" stroke-width="1.3"/>'
    '<circle cx="264" cy="52" r="50" fill="#F59E0B" fill-opacity="0.12"/>'
    '<circle cx="72" cy="184" r="40" fill="#34D399" fill-opacity="0.1"/>'
    # Blocky 3D Bar Chart Window (Left side)
    '<rect x="22" y="30" width="166" height="162" rx="16" fill="#090F1E" stroke="#334155" stroke-width="1.2"/>'
    '<circle cx="38" cy="46" r="3.6" fill="#FDA4AF"/><circle cx="50" cy="46" r="3.6" fill="#FCD34D"/><circle cx="62" cy="46" r="3.6" fill="#6EE7B7"/>'
    '<rect x="114" y="40" width="60" height="13" rx="6.5" fill="#1E3A8A"/><text x="122" y="49" fill="#BAE6FD" font-size="7" font-family="Lexend,sans-serif" font-weight="600">VIP PARETO</text>'
    '<line x1="34" y1="168" x2="174" y2="168" stroke="#334155" stroke-width="1.4"/>'
    # Studded blocky bars
    '<rect x="40" y="136" width="22" height="32" rx="5" fill="#F43F5E"/>'
    '<rect x="70" y="120" width="22" height="48" rx="5" fill="#F59E0B"/>'
    '<rect x="100" y="106" width="22" height="62" rx="5" fill="#38BDF8"/>'
    '<rect x="130" y="76" width="34" height="92" rx="6" fill="url(#rbxBar3d)"/>'
    '<rect x="136" y="71" width="9" height="5" rx="2" fill="#5EEAD4"/><rect x="150" y="71" width="9" height="5" rx="2" fill="#5EEAD4"/>'
    '<path d="M51 124 L81 108 L111 94 L147 64" stroke="#FDE047" stroke-width="2.4" stroke-linecap="round"/>'
    '<circle cx="147" cy="64" r="4.5" fill="#FDE047" stroke="#090F1E" stroke-width="1.8"/>'
    # Stud baseplate right
    '<rect x="196" y="196" width="112" height="16" rx="5" fill="#1E3A8A" stroke="#60A5FA" stroke-opacity="0.45"/>'
    '<rect x="208" y="191" width="14" height="5" rx="2" fill="#60A5FA"/><rect x="234" y="191" width="14" height="5" rx="2" fill="#60A5FA"/>'
    '<rect x="260" y="191" width="14" height="5" rx="2" fill="#60A5FA"/><rect x="286" y="191" width="14" height="5" rx="2" fill="#60A5FA"/>'
    # Roblox VIP Champion Avatar (Right side)
    # Royal Cape behind
    '<path d="M224 104 L208 172 L292 172 L276 104 Z" fill="#4F46E5" fill-opacity="0.45" stroke="#818CF8" stroke-opacity="0.5"/>'
    # Legs
    '<rect x="230" y="150" width="19" height="42" rx="4" fill="#1E293B" stroke="#0F172A" stroke-width="1.6"/>'
    '<rect x="252" y="150" width="19" height="42" rx="4" fill="#1E293B" stroke="#0F172A" stroke-width="1.6"/>'
    # Arms
    '<rect x="206" y="102" width="17" height="46" rx="5" fill="#6366F1" stroke="#0F172A" stroke-width="1.6"/>'
    '<g transform="rotate(-32 286 106)"><rect x="278" y="96" width="17" height="46" rx="5" fill="#6366F1" stroke="#0F172A" stroke-width="1.6"/></g>'
    # Torso (VIP Suit + gold tie/star)
    '<rect x="226" y="100" width="49" height="52" rx="6" fill="url(#rbxVipSuit)" stroke="#0F172A" stroke-width="1.8"/>'
    '<polygon points="250.5,112 254,120 262,121 256,126 257.5,134 250.5,130 243.5,134 245,126 239,121 247,120" fill="#FDE047"/>'
    # Head
    '<rect x="233" y="58" width="35" height="38" rx="9" fill="#FDE68A" stroke="#0F172A" stroke-width="1.8"/>'
    '<circle cx="244" cy="73" r="2.6" fill="#0F172A"/><circle cx="257" cy="73" r="2.6" fill="#0F172A"/>'
    '<path d="M244 83 Q250.5 88 257 83" stroke="#0F172A" stroke-width="2" stroke-linecap="round" fill="none"/>'
    # Golden Roblox Crown on top of head!
    '<path d="M232 60 L236 42 L244 51 L250.5 38 L257 51 L265 42 L269 60 Z" fill="url(#rbxGoldCrown)" stroke="#0F172A" stroke-width="1.6" stroke-linejoin="round"/>'
    '<circle cx="250.5" cy="52" r="2.5" fill="#38BDF8"/>'
    # Floating Badge bottom-left
    '<rect x="22" y="198" width="166" height="24" rx="10" fill="#172554" stroke="#3B82F6" stroke-opacity="0.5"/>'
    '<text x="35" y="213.5" fill="#DBEAFE" font-size="8.4" font-family="Lexend,sans-serif" font-weight="600">★ CHAMPIONS VIP • 91% Y2</text>'
    '</svg>'
)

ROBLOX_SQUAD_BANNER_SVG = (
    '<svg viewBox="0 0 430 148" fill="none" xmlns="http://www.w3.org/2000/svg" style="width:100%;max-width:430px;height:auto;display:block;">'
    '<defs>'
    '<linearGradient id="rbxSqBg" x1="0" y1="0" x2="430" y2="148" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#131F36"/><stop offset="100%" stop-color="#0B1222"/>'
    '</linearGradient>'
    '</defs>'
    '<rect x="2" y="2" width="426" height="144" rx="18" fill="url(#rbxSqBg)" stroke="#334155" stroke-opacity="0.7"/>'
    '<text x="18" y="22" fill="#BAE6FD" font-size="8.8" font-family="Lexend,sans-serif" font-weight="600">BIỆT ĐỘI 5 PHÂN KHÚC KHÁCH HÀNG · RFM SQUAD</text>'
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
    '<text x="27" y="106" text-anchor="middle" fill="#93C5FD" font-size="8.2" font-family="Lexend,sans-serif" font-weight="600">Champions</text>'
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
    '<text x="27" y="106" text-anchor="middle" fill="#7DD3FC" font-size="8.2" font-family="Lexend,sans-serif" font-weight="600">Loyal</text>'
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
    '<text x="27" y="106" text-anchor="middle" fill="#6EE7B7" font-size="8.2" font-family="Lexend,sans-serif" font-weight="600">Potential</text>'
    '</g>'
    # 4. At Risk (Amber + Warning)
    '<g transform="translate(266,32)">'
    '<rect x="14" y="54" width="12" height="26" rx="3" fill="#78350F"/><rect x="28" y="54" width="12" height="26" rx="3" fill="#78350F"/>'
    '<rect x="11" y="30" width="32" height="26" rx="5" fill="#F59E0B"/>'
    '<rect x="2" y="32" width="8" height="22" rx="3" fill="#FBBF24"/><rect x="44" y="32" width="8" height="22" rx="3" fill="#FBBF24"/>'
    '<rect x="15" y="10" width="24" height="20" rx="6" fill="#FDE68A"/>'
    '<circle cx="22" cy="18" r="1.8" fill="#0F172A"/><circle cx="32" cy="18" r="1.8" fill="#0F172A"/>'
    '<line x1="23" y1="25" x2="31" y2="25" stroke="#0F172A" stroke-width="1.6" stroke-linecap="round"/>'
    '<circle cx="43" cy="10" r="6.5" fill="#F59E0B"/><text x="41.2" y="13" fill="#0F172A" font-size="9" font-family="Lexend,sans-serif" font-weight="800">!</text>'
    '<text x="27" y="106" text-anchor="middle" fill="#FCD34D" font-size="8.2" font-family="Lexend,sans-serif" font-weight="600">At Risk</text>'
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
    '<text x="38" y="10" fill="#FDA4AF" font-size="8" font-family="Lexend,sans-serif" font-weight="700">Zzz</text>'
    '<text x="27" y="106" text-anchor="middle" fill="#FDA4AF" font-size="8.2" font-family="Lexend,sans-serif" font-weight="600">Lost</text>'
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
        '<circle cx="31" cy="10" r="5" fill="#F59E0B"/><text x="29.6" y="12.8" fill="#0F172A" font-size="7.5" font-family="Lexend,sans-serif" font-weight="800">!</text>'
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
        '<text x="26" y="11" fill="#FDA4AF" font-size="7" font-family="Lexend,sans-serif" font-weight="700">Zzz</text>'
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
    '<text x="16" y="22" fill="#BAE6FD" font-size="8.4" font-family="Lexend,sans-serif" font-weight="600">MÔ HÌNH PHÂN KHÚC RFM</text>'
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
    '<text x="16" y="22" fill="#A7F3D0" font-size="8.2" font-family="Lexend,sans-serif" font-weight="600">KIỂM CHỨNG THỰC NGHIỆM NĂM 2</text>'
    # Mini ROC board on right
    '<rect x="114" y="34" width="110" height="86" rx="12" fill="#090F1E" stroke="#34D399" stroke-opacity="0.45"/>'
    '<line x1="126" y1="106" x2="212" y2="106" stroke="#334155"/><line x1="126" y1="48" x2="126" y2="106" stroke="#334155"/>'
    '<line x1="126" y1="106" x2="212" y2="48" stroke="#64748B" stroke-dasharray="3 3"/>'
    '<path d="M126 106 C138 64 170 52 212 48" stroke="#34D399" stroke-width="2.5" stroke-linecap="round"/>'
    '<circle cx="158" cy="64" r="4" fill="#34D399"/>'
    '<text x="150" y="96" fill="#6EE7B7" font-size="9" font-family="Lexend,sans-serif" font-weight="700">AUC 0.78</text>'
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
    '<text x="16" y="22" fill="#E0E7FF" font-size="8.2" font-family="Lexend,sans-serif" font-weight="600">HỖ TRỢ CSKH · CUSTOMER 360°</text>'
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
    '<text x="136" y="62" fill="#F8FAFC" font-size="9" font-family="Lexend,sans-serif" font-weight="600">KH #18102</text>'
    '<text x="136" y="74" fill="#5EEAD4" font-size="7.6" font-family="Lexend,sans-serif">VIP • 5-5-5</text>'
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
    '<text x="16" y="22" fill="#FDE68A" font-size="8.4" font-family="Lexend,sans-serif" font-weight="600">BỤC VINH DANH TOP KHÁCH VIP</text>'
    # Podium blocks (#2 Silver, #1 Gold, #3 Bronze)
    '<rect x="26" y="88" width="56" height="36" rx="6" fill="#475569" stroke="#94A3B8"/>'
    '<text x="48" y="112" fill="#E2E8F0" font-size="13" font-family="Lexend,sans-serif" font-weight="700">#2</text>'
    '<rect x="90" y="70" width="60" height="54" rx="6" fill="#D97706" stroke="#FCD34D"/>'
    '<text x="112" y="104" fill="#FEF08A" font-size="15" font-family="Lexend,sans-serif" font-weight="700">#1</text>'
    '<rect x="158" y="96" width="56" height="28" rx="6" fill="#7C2D12" stroke="#FB923C"/>'
    '<text x="180" y="115" fill="#FED7AA" font-size="12" font-family="Lexend,sans-serif" font-weight="700">#3</text>'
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
    '<text x="16" y="22" fill="#BAE6FD" font-size="8.2" font-family="Lexend,sans-serif" font-weight="600">BẢO VỆ &amp; KIỂM ĐỊNH DỮ LIỆU</text>'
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
    '<rect x="148" y="44" width="70" height="22" rx="7" fill="#0F172A" stroke="#38BDF8" stroke-opacity="0.6"/><text x="168" y="58.5" fill="#7DD3FC" font-size="9" font-family="Lexend,sans-serif" font-weight="600">.CSV</text>'
    '<rect x="148" y="72" width="70" height="22" rx="7" fill="#0F172A" stroke="#34D399" stroke-opacity="0.6"/><text x="164" y="86.5" fill="#6EE7B7" font-size="9" font-family="Lexend,sans-serif" font-weight="600">.XLSX</text>'
    '<rect x="148" y="100" width="70" height="22" rx="7" fill="#0F172A" stroke="#A5B4FC" stroke-opacity="0.6"/><text x="169" y="114.5" fill="#C4B5FD" font-size="9" font-family="Lexend,sans-serif" font-weight="600">.ZIP</text>'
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

SUNSET_FOOTER_BG_B64 = (
    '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'
)

MINECRAFT_FOOTER_SVG = (
    '<svg viewBox="0 0 1440 440" preserveAspectRatio="xMidYMax slice" fill="none" xmlns="http://www.w3.org/2000/svg" shape-rendering="crispEdges" style="width:100%;height:100%;display:block;"><defs><linearGradient id="mc10TopVeil" x1="0" y1="0" x2="0" y2="96" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="#080E1E" stop-opacity="0.92"/><stop offset="100%" stop-color="#080E1E" stop-opacity="0"/></linearGradient><radialGradient id="mc10TorchGlow" cx="50%" cy="50%" r="50%"><stop offset="0%" stop-color="#FDE047" stop-opacity="0.62"/><stop offset="55%" stop-color="#F59E0B" stop-opacity="0.22"/><stop offset="100%" stop-color="#F59E0B" stop-opacity="0"/></radialGradient><radialGradient id="mc10SunHaze" cx="50%" cy="50%" r="50%"><stop offset="0%" stop-color="#FEF9C3" stop-opacity="0.28"/><stop offset="100%" stop-color="#FDE047" stop-opacity="0"/></radialGradient><pattern id="mc10GrassPat" width="48" height="12" patternUnits="userSpaceOnUse"><rect x="0" y="0" width="12" height="12" fill="#5AA832"/><rect x="12" y="0" width="12" height="12" fill="#68BA3B"/><rect x="24" y="0" width="12" height="12" fill="#4F982B"/><rect x="36" y="0" width="12" height="12" fill="#73C644"/><rect x="0" y="0" width="48" height="3" fill="#A3E635" fill-opacity="0.6"/><rect x="4" y="5" width="4" height="4" fill="#468A24" fill-opacity="0.45"/><rect x="28" y="4" width="4" height="4" fill="#84CC16" fill-opacity="0.4"/></pattern><pattern id="mc10OverhangPat" width="48" height="12" patternUnits="userSpaceOnUse"><rect x="0" y="0" width="12" height="5" fill="#4A8C29"/><rect x="12" y="0" width="12" height="8" fill="#559D30"/><rect x="24" y="0" width="12" height="4" fill="#3F7B22"/><rect x="36" y="0" width="12" height="7" fill="#5AA832"/><rect x="4" y="5" width="4" height="3" fill="#4A8C29"/><rect x="28" y="4" width="4" height="3" fill="#3F7B22"/></pattern><pattern id="mc10DirtPat" width="48" height="24" patternUnits="userSpaceOnUse"><rect x="0" y="0" width="48" height="24" fill="#755237"/><rect x="0" y="0" width="12" height="12" fill="#6D4B32"/><rect x="24" y="0" width="12" height="12" fill="#865F42"/><rect x="12" y="12" width="12" height="12" fill="#63432B"/><rect x="36" y="12" width="12" height="12" fill="#7E593D"/><rect x="3" y="4" width="4" height="4" fill="#523622"/><rect x="27" y="15" width="4" height="4" fill="#9A785A"/><rect x="39" y="3" width="4" height="4" fill="#523622"/><rect x="16" y="6" width="3" height="3" fill="#8B8B8B" fill-opacity="0.45"/></pattern><pattern id="mc10StonePat" width="48" height="12" patternUnits="userSpaceOnUse"><rect x="0" y="0" width="48" height="12" fill="#3B414D"/><rect x="0" y="0" width="12" height="12" fill="#4B5260"/><rect x="24" y="0" width="12" height="12" fill="#2F343E"/><rect x="36" y="0" width="12" height="12" fill="#434A57"/></pattern></defs><rect x="0" y="0" width="1440" height="96" fill="url(#mc10TopVeil)"/><ellipse cx="745" cy="215" rx="185" ry="95" fill="url(#mc10SunHaze)"/><rect x="42" y="24" width="5" height="5" fill="#E0F2FE" fill-opacity="0.72"/><rect x="118" y="46" width="5" height="5" fill="#E0F2FE" fill-opacity="0.58"/><rect x="210" y="18" width="5" height="5" fill="#E0F2FE" fill-opacity="0.8"/><rect x="312" y="38" width="5" height="5" fill="#E0F2FE" fill-opacity="0.52"/><rect x="560" y="22" width="5" height="5" fill="#E0F2FE" fill-opacity="0.45"/><rect x="860" y="26" width="5" height="5" fill="#E0F2FE" fill-opacity="0.48"/><rect x="1090" y="34" width="5" height="5" fill="#E0F2FE" fill-opacity="0.62"/><rect x="1188" y="18" width="5" height="5" fill="#E0F2FE" fill-opacity="0.78"/><rect x="1276" y="48" width="5" height="5" fill="#E0F2FE" fill-opacity="0.65"/><rect x="1368" y="28" width="5" height="5" fill="#E0F2FE" fill-opacity="0.82"/><rect x="165" y="68" width="5" height="5" fill="#E0F2FE" fill-opacity="0.44"/><rect x="1230" y="74" width="5" height="5" fill="#E0F2FE" fill-opacity="0.46"/><rect x="84" y="52" width="96" height="12" fill="#E2E8F0" fill-opacity="0.13"/><rect x="108" y="40" width="48" height="12" fill="#E2E8F0" fill-opacity="0.13"/><rect x="1164" y="48" width="108" height="12" fill="#E2E8F0" fill-opacity="0.13"/><rect x="1196" y="36" width="52" height="12" fill="#E2E8F0" fill-opacity="0.13"/><rect x="72" y="200" width="12" height="60" fill="#5C3A1E"/><rect x="76" y="200" width="4" height="60" fill="#452A14"/><rect x="60" y="176" width="36" height="12" fill="#357A2B"/><rect x="48" y="188" width="60" height="24" fill="#285F22"/><rect x="60" y="188" width="36" height="12" fill="#469635"/><rect x="60" y="176" width="12" height="12" fill="#65C449" fill-opacity="0.72"/><rect x="1332" y="200" width="12" height="60" fill="#5C3A1E"/><rect x="1336" y="200" width="4" height="60" fill="#452A14"/><rect x="1320" y="176" width="36" height="12" fill="#357A2B"/><rect x="1308" y="188" width="60" height="24" fill="#285F22"/><rect x="1320" y="188" width="36" height="12" fill="#469635"/><rect x="1320" y="176" width="12" height="12" fill="#65C449" fill-opacity="0.72"/><circle cx="158" cy="240" r="34" fill="url(#mc10TorchGlow)"/><rect x="156" y="244" width="5" height="16" fill="#7C5638"/><rect x="156" y="238" width="5" height="7" fill="#FDE047"/><rect x="157" y="240" width="3" height="3" fill="#F97316"/><circle cx="1262" cy="240" r="34" fill="url(#mc10TorchGlow)"/><rect x="1260" y="244" width="5" height="16" fill="#7C5638"/><rect x="1260" y="238" width="5" height="7" fill="#FDE047"/><rect x="1261" y="240" width="3" height="3" fill="#F97316"/><rect x="216" y="248" width="12" height="12" fill="#3DA336"/><rect x="228" y="248" width="12" height="12" fill="#2F8429"/><rect x="216" y="224" width="24" height="24" fill="#4AC441"/><rect x="216" y="200" width="24" height="24" fill="#57D44C"/><rect x="220" y="205" width="5" height="5" fill="#0B1222"/><rect x="231" y="205" width="5" height="5" fill="#0B1222"/><rect x="225" y="210" width="6" height="5" fill="#0B1222"/><rect x="222" y="213" width="4" height="7" fill="#0B1222"/><rect x="230" y="213" width="4" height="7" fill="#0B1222"/><rect x="1180" y="248" width="10" height="12" fill="#D6BFA8"/><rect x="1204" y="248" width="10" height="12" fill="#C4A88D"/><rect x="1180" y="224" width="34" height="24" fill="#F1F5F9"/><rect x="1190" y="224" width="12" height="12" fill="#E2E8F0"/><rect x="1168" y="226" width="12" height="12" fill="#E7CBB5"/><rect x="1170" y="229" width="3" height="3" fill="#0F172A"/><rect x="1175" y="229" width="3" height="3" fill="#0F172A"/><rect x="29" y="386" width="3" height="6" fill="#3F8F29"/><rect x="27" y="382" width="7" height="5" fill="#EF4444"/><rect x="29" y="381" width="3" height="2" fill="#EF4444"/><rect x="107" y="386" width="3" height="6" fill="#3F8F29"/><rect x="105" y="382" width="7" height="5" fill="#FACC15"/><rect x="107" y="381" width="3" height="2" fill="#FACC15"/><rect x="1343" y="386" width="3" height="6" fill="#3F8F29"/><rect x="1341" y="382" width="7" height="5" fill="#EF4444"/><rect x="1343" y="381" width="3" height="2" fill="#EF4444"/><rect x="1409" y="386" width="3" height="6" fill="#3F8F29"/><rect x="1407" y="382" width="7" height="5" fill="#FACC15"/><rect x="1409" y="381" width="3" height="2" fill="#FACC15"/><rect x="12" y="385" width="3" height="7" fill="#52A434"/><rect x="16" y="383" width="3" height="9" fill="#68BC44"/><rect x="20" y="386" width="2" height="6" fill="#3D8526"/><rect x="48" y="385" width="3" height="7" fill="#52A434"/><rect x="52" y="383" width="3" height="9" fill="#68BC44"/><rect x="56" y="386" width="2" height="6" fill="#3D8526"/><rect x="80" y="385" width="3" height="7" fill="#52A434"/><rect x="84" y="383" width="3" height="9" fill="#68BC44"/><rect x="88" y="386" width="2" height="6" fill="#3D8526"/><rect x="128" y="385" width="3" height="7" fill="#52A434"/><rect x="132" y="383" width="3" height="9" fill="#68BC44"/><rect x="136" y="386" width="2" height="6" fill="#3D8526"/><rect x="1296" y="385" width="3" height="7" fill="#52A434"/><rect x="1300" y="383" width="3" height="9" fill="#68BC44"/><rect x="1304" y="386" width="2" height="6" fill="#3D8526"/><rect x="1364" y="385" width="3" height="7" fill="#52A434"/><rect x="1368" y="383" width="3" height="9" fill="#68BC44"/><rect x="1372" y="386" width="2" height="6" fill="#3D8526"/><rect x="1418" y="385" width="3" height="7" fill="#52A434"/><rect x="1422" y="383" width="3" height="9" fill="#68BC44"/><rect x="1426" y="386" width="2" height="6" fill="#3D8526"/><rect x="0" y="404" width="1440" height="24" fill="url(#mc10DirtPat)"/><rect x="0" y="392" width="1440" height="12" fill="url(#mc10GrassPat)"/><rect x="0" y="404" width="1440" height="12" fill="url(#mc10OverhangPat)"/><rect x="0" y="428" width="1440" height="12" fill="url(#mc10StonePat)"/><rect x="72" y="428" width="24" height="6" fill="#6D4B32"/><rect x="288" y="428" width="24" height="6" fill="#6D4B32"/><rect x="552" y="428" width="24" height="6" fill="#6D4B32"/><rect x="840" y="428" width="24" height="6" fill="#6D4B32"/><rect x="1104" y="428" width="24" height="6" fill="#6D4B32"/><rect x="1344" y="428" width="24" height="6" fill="#6D4B32"/><rect x="146" y="430" width="4" height="4" fill="#38BDF8"/><rect x="151" y="433" width="3" height="3" fill="#67E8F9"/><rect x="470" y="430" width="4" height="4" fill="#38BDF8"/><rect x="475" y="433" width="3" height="3" fill="#67E8F9"/><rect x="770" y="430" width="4" height="4" fill="#38BDF8"/><rect x="775" y="433" width="3" height="3" fill="#67E8F9"/><rect x="1022" y="430" width="4" height="4" fill="#38BDF8"/><rect x="1027" y="433" width="3" height="3" fill="#67E8F9"/><rect x="1286" y="430" width="4" height="4" fill="#38BDF8"/><rect x="1291" y="433" width="3" height="3" fill="#67E8F9"/><rect x="339" y="430" width="4" height="4" fill="#34D399"/><rect x="343" y="434" width="3" height="3" fill="#6EE7B7"/><rect x="663" y="430" width="4" height="4" fill="#34D399"/><rect x="667" y="434" width="3" height="3" fill="#6EE7B7"/><rect x="939" y="430" width="4" height="4" fill="#34D399"/><rect x="943" y="434" width="3" height="3" fill="#6EE7B7"/><rect x="1191" y="430" width="4" height="4" fill="#34D399"/><rect x="1195" y="434" width="3" height="3" fill="#6EE7B7"/></svg>'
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

DONUT_ART_SVG = (
    '<svg width="52" height="52" viewBox="0 0 52 52" fill="none" xmlns="http://www.w3.org/2000/svg" style="flex-shrink:0;">'
    '<defs><linearGradient id="da6Bg" x1="0" y1="0" x2="52" y2="52" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#818CF8" stop-opacity="0.24"/><stop offset="100%" stop-color="#34D399" stop-opacity="0.18"/>'
    '</linearGradient></defs>'
    '<rect x="2" y="2" width="48" height="48" rx="14" fill="url(#da6Bg)" stroke="#A5B4FC" stroke-opacity="0.38" stroke-width="1.1"/>'
    '<circle cx="26" cy="26" r="13" stroke="#1E293B" stroke-width="6"/>'
    '<path d="M26 13 A13 13 0 0 1 39 26" stroke="#3B82F6" stroke-width="6" stroke-linecap="round"/>'
    '<path d="M39 26 A13 13 0 0 1 26 39" stroke="#38BDF8" stroke-width="6" stroke-linecap="round"/>'
    '<path d="M26 39 A13 13 0 0 1 13 26" stroke="#34D399" stroke-width="6" stroke-linecap="round"/>'
    '<path d="M13 26 A13 13 0 0 1 23 13.4" stroke="#F59E0B" stroke-width="6" stroke-linecap="round"/>'
    '</svg>'
)

RFM_GUIDE_SVG = (
    '<svg viewBox="0 0 240 142" fill="none" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;">'
    '<defs><linearGradient id="rg6Bg" x1="0" y1="0" x2="240" y2="142" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#16223C"/><stop offset="100%" stop-color="#0B1222"/>'
    '</linearGradient></defs>'
    '<rect x="2" y="2" width="236" height="138" rx="16" fill="url(#rg6Bg)" stroke="#334155" stroke-opacity="0.65"/>'
    '<text x="16" y="24" fill="#7DD3FC" font-size="8.5" font-family="Lexend,sans-serif" font-weight="600">THANG ĐIỂM PHÂN VỊ 1–5</text>'
    '<rect x="16" y="34" width="208" height="28" rx="9" fill="#0F172A" stroke="#3B82F6" stroke-opacity="0.4"/>'
    '<circle cx="32" cy="48" r="9" fill="#3B82F6" fill-opacity="0.22"/><text x="28.5" y="51.2" fill="#93C5FD" font-size="9.5" font-family="Lexend,sans-serif" font-weight="700">R</text>'
    '<text x="48" y="46" fill="#F1F5F9" font-size="8.8" font-family="Lexend,sans-serif" font-weight="600">Recency</text>'
    '<text x="48" y="56.5" fill="#94A3B8" font-size="7.4" font-family="Nunito,sans-serif">Số ngày từ lần mua cuối</text>'
    '<rect x="166" y="43" width="46" height="10" rx="5" fill="#1E293B"/><rect x="166" y="43" width="38" height="10" rx="5" fill="#60A5FA"/>'
    '<rect x="16" y="68" width="208" height="28" rx="9" fill="#0F172A" stroke="#38BDF8" stroke-opacity="0.4"/>'
    '<circle cx="32" cy="82" r="9" fill="#38BDF8" fill-opacity="0.22"/><text x="29" y="85.2" fill="#7DD3FC" font-size="9.5" font-family="Lexend,sans-serif" font-weight="700">F</text>'
    '<text x="48" y="80" fill="#F1F5F9" font-size="8.8" font-family="Lexend,sans-serif" font-weight="600">Frequency</text>'
    '<text x="48" y="90.5" fill="#94A3B8" font-size="7.4" font-family="Nunito,sans-serif">Tổng số hóa đơn hợp lệ</text>'
    '<rect x="166" y="77" width="46" height="10" rx="5" fill="#1E293B"/><rect x="166" y="77" width="32" height="10" rx="5" fill="#38BDF8"/>'
    '<rect x="16" y="102" width="208" height="28" rx="9" fill="#0F172A" stroke="#34D399" stroke-opacity="0.4"/>'
    '<circle cx="32" cy="116" r="9" fill="#10B981" fill-opacity="0.22"/><text x="27.5" y="119.2" fill="#6EE7B7" font-size="9.5" font-family="Lexend,sans-serif" font-weight="700">M</text>'
    '<text x="48" y="114" fill="#F1F5F9" font-size="8.8" font-family="Lexend,sans-serif" font-weight="600">Monetary</text>'
    '<text x="48" y="124.5" fill="#94A3B8" font-size="7.4" font-family="Nunito,sans-serif">Tổng doanh thu đóng góp</text>'
    '<rect x="166" y="111" width="46" height="10" rx="5" fill="#1E293B"/><rect x="166" y="111" width="42" height="10" rx="5" fill="#5EEAD4"/>'
    '</svg>'
)

MATRIX_MINI_SVG = (
    '<svg viewBox="0 0 240 132" fill="none" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;">'
    '<defs><linearGradient id="mm6Bg" x1="0" y1="0" x2="240" y2="132" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#131F36"/><stop offset="100%" stop-color="#0B1222"/>'
    '</linearGradient></defs>'
    '<rect x="2" y="2" width="236" height="128" rx="16" fill="url(#mm6Bg)" stroke="#334155" stroke-opacity="0.65"/>'
    '<text x="16" y="22" fill="#94A3B8" font-size="8.2" font-family="Lexend,sans-serif" font-weight="600">BẢN ĐỒ QUY TẮC R × F</text>'
    '<g transform="translate(18,30)">'
    '<rect x="0" y="0" width="16" height="15" rx="3.5" fill="#334155"/><rect x="19" y="0" width="16" height="15" rx="3.5" fill="#10B981"/><rect x="38" y="0" width="16" height="15" rx="3.5" fill="#10B981"/><rect x="57" y="0" width="16" height="15" rx="3.5" fill="#3B82F6"/><rect x="76" y="0" width="16" height="15" rx="3.5" fill="#2563EB"/>'
    '<rect x="0" y="18" width="16" height="15" rx="3.5" fill="#334155"/><rect x="19" y="18" width="16" height="15" rx="3.5" fill="#10B981"/><rect x="38" y="18" width="16" height="15" rx="3.5" fill="#10B981"/><rect x="57" y="18" width="16" height="15" rx="3.5" fill="#3B82F6"/><rect x="76" y="18" width="16" height="15" rx="3.5" fill="#2563EB"/>'
    '<rect x="0" y="36" width="16" height="15" rx="3.5" fill="#334155"/><rect x="19" y="36" width="16" height="15" rx="3.5" fill="#334155"/><rect x="38" y="36" width="16" height="15" rx="3.5" fill="#334155"/><rect x="57" y="36" width="16" height="15" rx="3.5" fill="#38BDF8"/><rect x="76" y="36" width="16" height="15" rx="3.5" fill="#0EA5E9"/>'
    '<rect x="0" y="54" width="16" height="15" rx="3.5" fill="#F43F5E"/><rect x="19" y="54" width="16" height="15" rx="3.5" fill="#F43F5E"/><rect x="38" y="54" width="16" height="15" rx="3.5" fill="#F59E0B"/><rect x="57" y="54" width="16" height="15" rx="3.5" fill="#F59E0B"/><rect x="76" y="54" width="16" height="15" rx="3.5" fill="#F59E0B"/>'
    '<rect x="0" y="72" width="16" height="15" rx="3.5" fill="#E11D48"/><rect x="19" y="72" width="16" height="15" rx="3.5" fill="#E11D48"/><rect x="38" y="72" width="16" height="15" rx="3.5" fill="#D97706"/><rect x="57" y="72" width="16" height="15" rx="3.5" fill="#D97706"/><rect x="76" y="72" width="16" height="15" rx="3.5" fill="#D97706"/>'
    '</g>'
    '<g transform="translate(122,32)">'
    '<circle cx="6" cy="7" r="4" fill="#3B82F6"/><text x="15" y="10" fill="#E2E8F0" font-size="8" font-family="Nunito,sans-serif" font-weight="600">Champions (R≥4, F≥4)</text>'
    '<circle cx="6" cy="24" r="4" fill="#38BDF8"/><text x="15" y="27" fill="#E2E8F0" font-size="8" font-family="Nunito,sans-serif" font-weight="600">Loyal (R=3, F≥4)</text>'
    '<circle cx="6" cy="41" r="4" fill="#10B981"/><text x="15" y="44" fill="#E2E8F0" font-size="8" font-family="Nunito,sans-serif" font-weight="600">Potential (R≥4, F2–3)</text>'
    '<circle cx="6" cy="58" r="4" fill="#F59E0B"/><text x="15" y="61" fill="#E2E8F0" font-size="8" font-family="Nunito,sans-serif" font-weight="600">At Risk (R≤2, F≥3)</text>'
    '<circle cx="6" cy="75" r="4" fill="#F43F5E"/><text x="15" y="78" fill="#E2E8F0" font-size="8" font-family="Nunito,sans-serif" font-weight="600">Lost (R≤2, F≤2)</text>'
    '</g>'
    '</svg>'
)

PARETO_MINI_SVG = (
    '<svg viewBox="0 0 240 135" fill="none" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;">'
    '<defs>'
    '<linearGradient id="pm6Bg" x1="0" y1="0" x2="240" y2="135" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#172554" stop-opacity="0.72"/><stop offset="100%" stop-color="#0B1222"/>'
    '</linearGradient>'
    '<linearGradient id="pm6Fill" x1="0" y1="36" x2="0" y2="112" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#38BDF8" stop-opacity="0.34"/><stop offset="100%" stop-color="#38BDF8" stop-opacity="0.02"/>'
    '</linearGradient>'
    '</defs>'
    '<rect x="2" y="2" width="236" height="131" rx="16" fill="url(#pm6Bg)" stroke="#3B82F6" stroke-opacity="0.35"/>'
    '<text x="16" y="23" fill="#BAE6FD" font-size="8.5" font-family="Lexend,sans-serif" font-weight="600">QUY LUẬT PARETO 20 / 80</text>'
    '<line x1="20" y1="112" x2="220" y2="112" stroke="#334155" stroke-width="1.2"/>'
    '<rect x="28" y="48" width="32" height="64" rx="6" fill="#3B82F6"/>'
    '<rect x="68" y="88" width="26" height="24" rx="5" fill="#38BDF8" fill-opacity="0.85"/>'
    '<rect x="102" y="96" width="26" height="16" rx="5" fill="#10B981" fill-opacity="0.85"/>'
    '<rect x="136" y="86" width="26" height="26" rx="5" fill="#F59E0B" fill-opacity="0.85"/>'
    '<rect x="170" y="102" width="26" height="10" rx="4" fill="#F43F5E" fill-opacity="0.85"/>'
    '<path d="M44 46 C72 34 118 32 212 31 L212 112 L44 112 Z" fill="url(#pm6Fill)"/>'
    '<path d="M44 46 C72 34 118 32 212 31" stroke="#5EEAD4" stroke-width="2.2" stroke-linecap="round"/>'
    '<circle cx="44" cy="46" r="4.5" fill="#5EEAD4" stroke="#0B1222" stroke-width="2"/>'
    '<rect x="118" y="42" width="96" height="24" rx="8" fill="#0F172A" stroke="#5EEAD4" stroke-opacity="0.45"/>'
    '<text x="128" y="57" fill="#A7F3D0" font-size="8.2" font-family="Lexend,sans-serif" font-weight="600">VIP TẠO ~64% DT</text>'
    '</svg>'
)

INSIGHT_SPARK_SVG = (
    '<svg viewBox="0 0 240 118" fill="none" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;">'
    '<defs><linearGradient id="is6Bg" x1="0" y1="0" x2="240" y2="118" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#1E1B4B" stop-opacity="0.62"/><stop offset="100%" stop-color="#0B1222"/>'
    '</linearGradient></defs>'
    '<rect x="2" y="2" width="236" height="114" rx="16" fill="url(#is6Bg)" stroke="#818CF8" stroke-opacity="0.35"/>'
    '<circle cx="44" cy="59" r="24" fill="#818CF8" fill-opacity="0.16" stroke="#A5B4FC" stroke-opacity="0.45"/>'
    '<path d="M44 44 C37.5 44 33 49 33 55 C33 59.5 35.8 62.4 38 65 V68 H50 V65 C52.2 62.4 55 59.5 55 55 C55 49 50.5 44 44 44 Z" fill="#FDE68A" fill-opacity="0.22" stroke="#FCD34D" stroke-width="1.8"/>'
    '<line x1="39" y1="73" x2="49" y2="73" stroke="#FCD34D" stroke-width="2" stroke-linecap="round"/>'
    '<text x="80" y="42" fill="#E0E7FF" font-size="9.5" font-family="Lexend,sans-serif" font-weight="600">Gợi ý khai thác nhanh</text>'
    '<text x="80" y="59" fill="#CBD5E1" font-size="8" font-family="Nunito,sans-serif">Bấm trực tiếp vào bất kỳ phân</text>'
    '<text x="80" y="72" fill="#CBD5E1" font-size="8" font-family="Nunito,sans-serif">khúc nào để mở danh sách KH,</text>'
    '<text x="80" y="85" fill="#93C5FD" font-size="8" font-family="Nunito,sans-serif" font-weight="700">lọc theo quốc gia &amp; tải CSV.</text>'
    '</svg>'
)

ROC_MINI_SVG = (
    '<svg viewBox="0 0 240 138" fill="none" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;">'
    '<defs>'
    '<linearGradient id="rm6Bg" x1="0" y1="0" x2="240" y2="138" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#064E3B" stop-opacity="0.48"/><stop offset="100%" stop-color="#0B1222"/>'
    '</linearGradient>'
    '<linearGradient id="rm6Area" x1="0" y1="36" x2="0" y2="116" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#34D399" stop-opacity="0.38"/><stop offset="100%" stop-color="#34D399" stop-opacity="0.02"/>'
    '</linearGradient>'
    '</defs>'
    '<rect x="2" y="2" width="236" height="134" rx="16" fill="url(#rm6Bg)" stroke="#10B981" stroke-opacity="0.38"/>'
    '<text x="16" y="23" fill="#6EE7B7" font-size="8.5" font-family="Lexend,sans-serif" font-weight="600">ĐƯỜNG CONG KIỂM CHỨNG ROC</text>'
    '<line x1="24" y1="116" x2="216" y2="116" stroke="#334155" stroke-width="1.2"/>'
    '<line x1="24" y1="36" x2="24" y2="116" stroke="#334155" stroke-width="1.2"/>'
    '<line x1="24" y1="116" x2="216" y2="36" stroke="#64748B" stroke-width="1.2" stroke-dasharray="4 4"/>'
    '<path d="M24 116 C38 62 96 42 216 36 L216 116 Z" fill="url(#rm6Area)"/>'
    '<path d="M24 116 C38 62 96 42 216 36" stroke="#34D399" stroke-width="2.6" stroke-linecap="round"/>'
    '<circle cx="80" cy="59" r="5" fill="#34D399" stroke="#0B1222" stroke-width="2"/>'
    '<rect x="116" y="68" width="88" height="32" rx="9" fill="#0F172A" stroke="#34D399" stroke-opacity="0.45"/>'
    '<text x="126" y="82" fill="#94A3B8" font-size="7.2" font-family="Nunito,sans-serif">Độ phân tách</text>'
    '<text x="126" y="94" fill="#6EE7B7" font-size="10" font-family="Lexend,sans-serif" font-weight="700">AUC ≈ 0.78</text>'
    '</svg>'
)

CAMPAIGN_MINI_SVG = (
    '<svg viewBox="0 0 240 132" fill="none" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;">'
    '<defs><linearGradient id="cm6Bg" x1="0" y1="0" x2="240" y2="132" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#1E3A8A" stop-opacity="0.52"/><stop offset="100%" stop-color="#0B1222"/>'
    '</linearGradient></defs>'
    '<rect x="2" y="2" width="236" height="128" rx="16" fill="url(#cm6Bg)" stroke="#60A5FA" stroke-opacity="0.35"/>'
    '<circle cx="52" cy="66" r="28" stroke="#38BDF8" stroke-opacity="0.35" stroke-width="1.5" stroke-dasharray="3 3"/>'
    '<circle cx="52" cy="66" r="18" stroke="#60A5FA" stroke-opacity="0.65" stroke-width="1.8"/>'
    '<circle cx="52" cy="66" r="7" fill="#34D399"/>'
    '<path d="M52 66 L76 42" stroke="#FCD34D" stroke-width="2.2" stroke-linecap="round"/>'
    '<polygon points="73,39 81,38 79,46" fill="#FCD34D"/>'
    '<text x="96" y="42" fill="#F8FAFC" font-size="9.5" font-family="Lexend,sans-serif" font-weight="600">Chiến dịch trúng đích</text>'
    '<rect x="96" y="52" width="126" height="18" rx="6" fill="#0F172A"/><circle cx="106" cy="61" r="3.5" fill="#3B82F6"/><text x="115" y="64" fill="#CBD5E1" font-size="7.8" font-family="Nunito,sans-serif">VIP: Quà độc quyền</text>'
    '<rect x="96" y="75" width="126" height="18" rx="6" fill="#0F172A"/><circle cx="106" cy="84" r="3.5" fill="#F59E0B"/><text x="115" y="87" fill="#CBD5E1" font-size="7.8" font-family="Nunito,sans-serif">At Risk: Nhắc chu kỳ</text>'
    '<rect x="96" y="98" width="126" height="18" rx="6" fill="#0F172A"/><circle cx="106" cy="107" r="3.5" fill="#F43F5E"/><text x="115" y="110" fill="#CBD5E1" font-size="7.8" font-family="Nunito,sans-serif">Lost: Cắt chi lãng phí</text>'
    '</svg>'
)

CRM_SIDE_SVG = (
    '<svg viewBox="0 0 240 144" fill="none" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;">'
    '<defs><linearGradient id="cs6Bg" x1="0" y1="0" x2="240" y2="144" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#312E81" stop-opacity="0.56"/><stop offset="100%" stop-color="#0B1222"/>'
    '</linearGradient></defs>'
    '<rect x="2" y="2" width="236" height="140" rx="16" fill="url(#cs6Bg)" stroke="#818CF8" stroke-opacity="0.38"/>'
    '<circle cx="120" cy="54" r="34" stroke="#38BDF8" stroke-opacity="0.32" stroke-width="1.4" stroke-dasharray="4 4"/>'
    '<circle cx="120" cy="54" r="22" fill="#0F172A" stroke="#60A5FA" stroke-width="2"/>'
    '<circle cx="120" cy="48" r="6.5" fill="#93C5FD"/>'
    '<path d="M109 64 C109 58 131 58 131 64" stroke="#93C5FD" stroke-width="2.2" stroke-linecap="round"/>'
    '<circle cx="80" cy="42" r="8" fill="#10B981"/><text x="77" y="45" fill="#FFFFFF" font-size="8" font-family="Lexend,sans-serif" font-weight="700">R</text>'
    '<circle cx="160" cy="42" r="8" fill="#3B82F6"/><text x="157" y="45" fill="#FFFFFF" font-size="8" font-family="Lexend,sans-serif" font-weight="700">F</text>'
    '<circle cx="154" cy="76" r="8" fill="#F59E0B"/><text x="150.5" y="79" fill="#FFFFFF" font-size="8" font-family="Lexend,sans-serif" font-weight="700">M</text>'
    '<rect x="24" y="100" width="192" height="28" rx="10" fill="#0F172A" stroke="#334155"/>'
    '<text x="38" y="117.5" fill="#BAE6FD" font-size="8.6" font-family="Lexend,sans-serif" font-weight="600">HỒ SƠ 360° · SĐT · RADAR RFM</text>'
    '</svg>'
)

VIP_TROPHY_SVG = (
    '<svg viewBox="0 0 240 122" fill="none" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;">'
    '<defs><linearGradient id="vt6Bg" x1="0" y1="0" x2="240" y2="122" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#78350F" stop-opacity="0.4"/><stop offset="100%" stop-color="#0B1222"/>'
    '</linearGradient></defs>'
    '<rect x="2" y="2" width="236" height="118" rx="16" fill="url(#vt6Bg)" stroke="#F59E0B" stroke-opacity="0.38"/>'
    '<circle cx="52" cy="61" r="28" fill="#F59E0B" fill-opacity="0.14" stroke="#FBBF24" stroke-opacity="0.45"/>'
    '<path d="M40 46 H64 V57 C64 64 58.6 69 52 69 C45.4 69 40 64 40 57 V46 Z" fill="#FBBF24" fill-opacity="0.28" stroke="#FCD34D" stroke-width="2"/>'
    '<path d="M40 50 H35 C35 56 37 59 40 59 M64 50 H69 C69 56 67 59 64 59" stroke="#FCD34D" stroke-width="1.8" stroke-linecap="round"/>'
    '<line x1="52" y1="69" x2="52" y2="76" stroke="#FCD34D" stroke-width="2"/>'
    '<line x1="44" y1="76" x2="60" y2="76" stroke="#FCD34D" stroke-width="2.2" stroke-linecap="round"/>'
    '<text x="92" y="45" fill="#FDE68A" font-size="9.8" font-family="Lexend,sans-serif" font-weight="600">Top Khách hàng VIP</text>'
    '<text x="92" y="63" fill="#CBD5E1" font-size="8.2" font-family="Nunito,sans-serif">Bảng xếp hạng những khách hàng</text>'
    '<text x="92" y="76" fill="#CBD5E1" font-size="8.2" font-family="Nunito,sans-serif">đóng góp doanh thu lớn nhất hệ</text>'
    '<text x="92" y="89" fill="#5EEAD4" font-size="8.2" font-family="Nunito,sans-serif" font-weight="700">thống trong dữ liệu Năm 1.</text>'
    '</svg>'
)

DATA_SHIELD_SVG = (
    '<svg viewBox="0 0 240 142" fill="none" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;">'
    '<defs><linearGradient id="ds6Bg" x1="0" y1="0" x2="240" y2="142" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#0C4A6E" stop-opacity="0.54"/><stop offset="100%" stop-color="#0B1222"/>'
    '</linearGradient></defs>'
    '<rect x="2" y="2" width="236" height="138" rx="16" fill="url(#ds6Bg)" stroke="#38BDF8" stroke-opacity="0.38"/>'
    '<path d="M120 20 L154 33 V64 C154 88 139 103 120 111 C101 103 86 88 86 64 V33 L120 20 Z" fill="#38BDF8" fill-opacity="0.18" stroke="#7DD3FC" stroke-width="2"/>'
    '<path d="M108 64 L116.5 72.5 L133 54" stroke="#5EEAD4" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>'
    '<rect x="22" y="114" width="54" height="16" rx="6" fill="#0F172A" stroke="#38BDF8" stroke-opacity="0.5"/><text x="36" y="125" fill="#7DD3FC" font-size="8" font-family="Lexend,sans-serif" font-weight="600">.CSV</text>'
    '<rect x="93" y="114" width="54" height="16" rx="6" fill="#0F172A" stroke="#34D399" stroke-opacity="0.5"/><text x="104" y="125" fill="#6EE7B7" font-size="8" font-family="Lexend,sans-serif" font-weight="600">.XLSX</text>'
    '<rect x="164" y="114" width="54" height="16" rx="6" fill="#0F172A" stroke="#A5B4FC" stroke-opacity="0.5"/><text x="179" y="125" fill="#C4B5FD" font-size="8" font-family="Lexend,sans-serif" font-weight="600">.ZIP</text>'
    '</svg>'
)

MARKET_GLOBE_SVG = (
    '<svg width="64" height="64" viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" style="flex-shrink:0;">'
    '<defs>'
    '<linearGradient id="mg7Bg" x1="0" y1="0" x2="64" y2="64" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#38BDF8" stop-opacity="0.3"/><stop offset="100%" stop-color="#6366F1" stop-opacity="0.22"/>'
    '</linearGradient>'
    '<linearGradient id="mg7Line" x1="16" y1="16" x2="48" y2="48" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#7DD3FC"/><stop offset="100%" stop-color="#5EEAD4"/>'
    '</linearGradient>'
    '</defs>'
    '<rect x="2" y="2" width="60" height="60" rx="18" fill="url(#mg7Bg)" stroke="#7DD3FC" stroke-opacity="0.45" stroke-width="1.3"/>'
    '<circle cx="32" cy="32" r="16" stroke="url(#mg7Line)" stroke-width="2"/>'
    '<ellipse cx="32" cy="32" rx="7.5" ry="16" stroke="#7DD3FC" stroke-opacity="0.75" stroke-width="1.6"/>'
    '<line x1="16" y1="32" x2="48" y2="32" stroke="#7DD3FC" stroke-opacity="0.75" stroke-width="1.6"/>'
    '<path d="M19 23.5 C24 25.5 40 25.5 45 23.5" stroke="#5EEAD4" stroke-opacity="0.65" stroke-width="1.4"/>'
    '<path d="M19 40.5 C24 38.5 40 38.5 45 40.5" stroke="#5EEAD4" stroke-opacity="0.65" stroke-width="1.4"/>'
    '<circle cx="44" cy="20" r="4" fill="#34D399" stroke="#080E1E" stroke-width="1.8"/>'
    '</svg>'
)

PRODUCT_STAR_SVG = (
    '<svg width="64" height="64" viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" style="flex-shrink:0;">'
    '<defs>'
    '<linearGradient id="ps7Bg" x1="0" y1="0" x2="64" y2="64" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#818CF8" stop-opacity="0.3"/><stop offset="100%" stop-color="#34D399" stop-opacity="0.22"/>'
    '</linearGradient>'
    '<linearGradient id="ps7Box" x1="18" y1="18" x2="46" y2="48" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#A5B4FC"/><stop offset="100%" stop-color="#5EEAD4"/>'
    '</linearGradient>'
    '</defs>'
    '<rect x="2" y="2" width="60" height="60" rx="18" fill="url(#ps7Bg)" stroke="#A5B4FC" stroke-opacity="0.45" stroke-width="1.3"/>'
    '<path d="M32 16 L46 23.5 V39.5 L32 47 L18 39.5 V23.5 L32 16 Z" fill="url(#ps7Box)" fill-opacity="0.18" stroke="url(#ps7Box)" stroke-width="2" stroke-linejoin="round"/>'
    '<path d="M18 23.5 L32 31 L46 23.5 M32 31 V47" stroke="#BAE6FD" stroke-width="1.8" stroke-linejoin="round"/>'
    '<circle cx="46" cy="18" r="5" fill="#FBBF24" stroke="#080E1E" stroke-width="1.8"/>'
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

HEALTH_GAUGE_SVG = (
    '<svg viewBox="0 0 240 132" fill="none" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;">'
    '<defs>'
    '<linearGradient id="hg6Bg" x1="0" y1="0" x2="240" y2="132" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#064E3B" stop-opacity="0.45"/><stop offset="100%" stop-color="#0B1222"/>'
    '</linearGradient>'
    '<linearGradient id="hg6Arc" x1="46" y1="92" x2="194" y2="92" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#38BDF8"/><stop offset="100%" stop-color="#34D399"/>'
    '</linearGradient>'
    '</defs>'
    '<rect x="2" y="2" width="236" height="128" rx="16" fill="url(#hg6Bg)" stroke="#34D399" stroke-opacity="0.38"/>'
    '<text x="16" y="22" fill="#A7F3D0" font-size="8.2" font-family="Lexend,sans-serif" font-weight="600">CHỈ SỐ SỨC KHỎE DỮ LIỆU</text>'
    '<path d="M50 98 A70 70 0 0 1 190 98" stroke="#1E293B" stroke-width="11" stroke-linecap="round"/>'
    '<path d="M50 98 A70 70 0 0 1 174 54" stroke="url(#hg6Arc)" stroke-width="11" stroke-linecap="round"/>'
    '<circle cx="174" cy="54" r="6" fill="#5EEAD4" stroke="#0B1222" stroke-width="2.2"/>'
    '<text x="90" y="90" fill="#F8FAFC" font-size="16" font-family="Lexend,sans-serif" font-weight="700">SẠCH</text>'
    '<text x="72" y="109" fill="#94A3B8" font-size="8" font-family="Nunito,sans-serif">Đạt chuẩn phân tích RFM</text>'
    '</svg>'
)

# ==============================================================================
# DESIGN SYSTEM — TAB 1 FULL-WIDTH + CÁC TÍNH NĂNG PHÍA SAU CHIA 3 PHẦN
# FONT NHẸ NHÀNG & TO RÕ: LEXEND + NUNITO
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
    --border-subtle: rgba(148, 163, 184, 0.16);
    --border-bright: rgba(125, 211, 252, 0.44);
    --text-primary: #F1F5F9;
    --text-secondary: #94A3B8;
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
        radial-gradient(ellipse 75% 44% at 10% -5%, rgba(56, 189, 248, 0.15), transparent 60%),
        radial-gradient(ellipse 65% 42% at 92% 6%, rgba(129, 140, 248, 0.15), transparent 56%),
        radial-gradient(ellipse 50% 35% at 50% 95%, rgba(45, 212, 191, 0.08), transparent 60%),
        radial-gradient(rgba(148, 163, 184, 0.048) 1px, transparent 1px) !important;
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
    padding: 1rem 1.4rem 0.6rem 1.4rem !important;
    max-width: 1640px !important;
}

label, .stMarkdown p, .stSelectbox label, .stTextInput label, .stNumberInput label, .stRadio label {
    font-family: var(--font-body) !important;
    font-size: 0.96rem !important;
}

/* Glass Containers */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: linear-gradient(180deg, rgba(18, 27, 48, 0.88) 0%, rgba(12, 20, 38, 0.92) 100%) !important;
    border: 1px solid var(--border-subtle) !important;
    border-radius: 20px !important;
    padding: 20px 24px !important;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3), inset 0 1px 0 rgba(255, 255, 255, 0.06) !important;
    backdrop-filter: blur(12px);
}

/* Top Navigation Bar */
.crm-topbar {
    background: linear-gradient(90deg, rgba(17, 26, 46, 0.94) 0%, rgba(20, 30, 54, 0.89) 100%);
    border: 1px solid rgba(148, 163, 184, 0.18);
    border-radius: 20px;
    padding: 12px 22px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 14px;
    margin-bottom: 12px;
    box-shadow: 0 8px 26px rgba(0, 0, 0, 0.28), inset 0 1px 0 rgba(255, 255, 255, 0.06);
}
.crm-brand { display: flex; align-items: center; gap: 14px; }
.crm-brand-title {
    font-family: var(--font-display);
    font-size: 1.28rem;
    font-weight: 600;
    color: #F8FAFC;
    letter-spacing: -0.015em;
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
}
.crm-brand-sub { font-size: 0.87rem; color: #94A3B8; font-weight: 500; margin-top: 2px; }
.crm-badges { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
.crm-pill {
    display: inline-flex; align-items: center; gap: 8px;
    background: rgba(30, 41, 59, 0.72); color: #E2E8F0;
    border: 1px solid rgba(148, 163, 184, 0.22);
    border-radius: 999px; padding: 6px 14px; font-size: 0.84rem; font-weight: 600;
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
    50% { transform: scale(1.32); opacity: 0.65; }
}
.crm-dot {
    width: 8px; height: 8px; border-radius: 50%;
    background: #2DD4BF;
    box-shadow: 0 0 10px #2DD4BF;
    animation: pulseDot 2.2s ease-in-out infinite;
}

/* Fixed Ambient Side Illustrations on Tab 1 for Ultra-Wide Screens */
.side-deco {
    position: fixed;
    top: 130px;
    width: 74px;
    pointer-events: none;
    z-index: 0;
    opacity: 0.82;
    display: none;
}
.side-deco-left { left: 8px; }
.side-deco-right { right: 8px; }
@media (min-width: 1760px) {
    .side-deco { display: block; }
}

/* Tab 1 Symmetrical 3-Column Hero Banner */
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

/* Section Banners (Tabs 2-5 Center Panel) */
.crm-section-banner {
    background: linear-gradient(120deg, rgba(17, 26, 48, 0.95) 0%, rgba(24, 38, 76, 0.88) 60%, rgba(13, 21, 40, 0.95) 100%);
    border: 1px solid rgba(148, 163, 184, 0.2);
    border-radius: 22px;
    padding: 20px 24px;
    margin-bottom: 16px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 20px;
    flex-wrap: wrap;
    box-shadow: 0 12px 32px rgba(0, 0, 0, 0.34), inset 0 1px 0 rgba(255, 255, 255, 0.06);
}
.hero-left { flex: 1.35; min-width: 240px; }
.hero-right { flex: 0.9; min-width: 210px; display: flex; justify-content: flex-end; }
.hero-chip {
    display: inline-flex; align-items: center; gap: 6px;
    background: rgba(56, 189, 248, 0.14); color: #BAE6FD;
    border: 1px solid rgba(125, 211, 252, 0.34);
    font-family: var(--font-display);
    font-size: 0.77rem; font-weight: 500;
    padding: 5px 13px; border-radius: 999px;
    margin-bottom: 10px; letter-spacing: 0.04em;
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
    font-size: 1.54rem; font-weight: 600; color: #F8FAFC;
    margin: 0 0 8px 0; line-height: 1.26; letter-spacing: -0.015em;
}
.hero-p { font-size: 1rem; color: #CBD5E1; margin: 0 0 14px 0; line-height: 1.7; max-width: 660px; }
.hero-tags { display: flex; gap: 8px; flex-wrap: wrap; }
.hero-tag-item {
    background: rgba(11, 18, 34, 0.72); border: 1px solid rgba(148, 163, 184, 0.22);
    color: #E2E8F0; font-size: 0.84rem; font-weight: 600;
    padding: 6px 13px; border-radius: 11px;
}

/* Website Introduction Box (Tab 1) */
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
@media (max-width: 980px) { .intro-top-grid { grid-template-columns: 1fr; } }
.intro-kicker {
    display: inline-flex; align-items: center; gap: 7px;
    font-family: var(--font-display); font-size: 0.8rem; font-weight: 500;
    color: #5EEAD4; background: rgba(45, 212, 191, 0.12);
    border: 1px solid rgba(94, 234, 212, 0.32); border-radius: 999px;
    padding: 5px 14px; margin-bottom: 12px;
}
.intro-title {
    font-family: var(--font-display); font-size: 1.54rem; font-weight: 600;
    color: #F8FAFC; line-height: 1.3; letter-spacing: -0.015em; margin: 0 0 12px 0;
}
.intro-text { font-size: 1.02rem; color: #CBD5E1; line-height: 1.76; margin: 0 0 12px 0; }
.intro-text b { color: #F1F5F9; font-weight: 700; }
.intro-pills { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 14px; }
.intro-pill {
    font-size: 0.84rem; font-weight: 600; color: #BAE6FD;
    background: rgba(56, 189, 248, 0.11); border: 1px solid rgba(125, 211, 252, 0.26);
    border-radius: 10px; padding: 5px 12px;
}
.intro-art-wrap { display: flex; flex-direction: column; align-items: center; gap: 12px; }
.intro-feat-grid {
    display: grid; grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 14px; padding-top: 18px; border-top: 1px solid rgba(148, 163, 184, 0.15);
}
@media (max-width: 900px) { .intro-feat-grid { grid-template-columns: 1fr; } }
.intro-feat-card {
    background: rgba(10, 17, 34, 0.72); border: 1px solid rgba(148, 163, 184, 0.15);
    border-radius: 16px; padding: 16px 18px; display: flex; align-items: flex-start; gap: 14px;
    transition: transform 0.2s ease, border-color 0.2s ease;
}
.intro-feat-card:hover { transform: translateY(-2px); border-color: rgba(125, 211, 252, 0.42); }
.intro-feat-title { font-family: var(--font-display); font-size: 1.02rem; font-weight: 600; color: #F8FAFC; margin: 0 0 5px 0; line-height: 1.3; }
.intro-feat-desc { font-size: 0.91rem; color: #94A3B8; line-height: 1.58; margin: 0; }

/* Left & Right Rail Cards (for Tabs 2-5 3-Part Screen Layout) */
.rail-kicker {
    font-family: var(--font-display); font-size: 0.75rem; font-weight: 600;
    letter-spacing: 0.06em; text-transform: uppercase; color: #7DD3FC; margin-bottom: 4px;
}
.rail-title { font-family: var(--font-display); font-size: 1.06rem; font-weight: 600; color: #F8FAFC; margin: 0 0 4px 0; }
.rail-sub { font-size: 0.85rem; color: #94A3B8; line-height: 1.5; margin: 0 0 12px 0; }
.rail-stat-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px; margin-bottom: 12px; }
.rail-stat-box { background: rgba(8, 14, 30, 0.76); border: 1px solid rgba(148, 163, 184, 0.14); border-radius: 12px; padding: 9px 11px; }
.rail-stat-lbl { font-size: 0.75rem; color: #94A3B8; margin-bottom: 2px; }
.rail-stat-val { font-family: var(--font-num); font-size: 1.06rem; font-weight: 600; color: #F8FAFC; font-variant-numeric: tabular-nums; }
.rail-list-item {
    background: rgba(11, 18, 34, 0.82); border: 1px solid rgba(148, 163, 184, 0.14);
    border-left-width: 3px; border-radius: 12px; padding: 9px 12px; margin-bottom: 8px;
}
.rail-list-top { display: flex; justify-content: space-between; align-items: center; gap: 6px; }
.rail-list-name { font-family: var(--font-display); font-size: 0.88rem; font-weight: 600; color: #F8FAFC; }
.rail-list-val { font-family: var(--font-num); font-size: 0.82rem; font-weight: 600; color: #5EEAD4; }
.rail-list-sub { font-size: 0.78rem; color: #94A3B8; margin-top: 2px; }

/* Responsive KPI Grid */
.kpi-grid-4 { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 13px; margin-bottom: 16px; }
@media (max-width: 1280px) { .kpi-grid-4 { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
.kpi-grid-3 { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 13px; margin-bottom: 16px; }
@media (max-width: 1000px) { .kpi-grid-3 { grid-template-columns: 1fr; } }

.crm-kpi {
    background: linear-gradient(180deg, rgba(18, 27, 48, 0.9) 0%, rgba(12, 20, 38, 0.94) 100%);
    border: 1px solid var(--border-subtle); border-radius: 18px; padding: 18px 20px;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.28), inset 0 1px 0 rgba(255, 255, 255, 0.05);
    transition: transform 0.22s ease, border-color 0.22s ease; height: 100%;
}
.crm-kpi:hover { transform: translateY(-3px); border-color: var(--border-bright); }
.kpi-row { display: flex; justify-content: space-between; align-items: flex-start; gap: 10px; }
.kpi-icon-box { width: 44px; height: 44px; border-radius: 13px; display: flex; align-items: center; justify-content: center; flex-shrink: 0; border: 1px solid rgba(255, 255, 255, 0.08); }
.kpi-label { font-size: 0.86rem; font-weight: 600; color: #94A3B8; margin-bottom: 6px; }
.kpi-val { font-family: var(--font-num); font-size: 1.72rem; font-weight: 600; color: #F8FAFC; letter-spacing: -0.02em; font-variant-numeric: tabular-nums; line-height: 1.15; }
.kpi-meta { margin-top: 10px; font-size: 0.85rem; color: #94A3B8; font-weight: 500; line-height: 1.45; }
.kpi-meta b { color: #E2E8F0; font-weight: 700; }

/* Persona Cards (Tab 2) */
.persona-card {
    background: linear-gradient(180deg, rgba(17, 26, 46, 0.92) 0%, rgba(11, 18, 34, 0.95) 100%);
    border: 1px solid rgba(148, 163, 184, 0.16); border-radius: 16px; padding: 14px 15px;
    margin-bottom: 8px; transition: transform 0.2s ease, border-color 0.2s ease;
}
.persona-card:hover { transform: translateY(-2px); border-color: rgba(125, 211, 252, 0.45); }
.persona-top { display: flex; justify-content: space-between; align-items: center; margin-bottom: 9px; }
.persona-ico { width: 34px; height: 34px; border-radius: 10px; display: flex; align-items: center; justify-content: center; }
.persona-pct { font-family: var(--font-num); font-size: 0.78rem; font-weight: 600; padding: 2px 8px; border-radius: 999px; }
.persona-name { font-family: var(--font-display); font-size: 0.92rem; font-weight: 600; color: #F8FAFC; margin-bottom: 3px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.persona-count { font-family: var(--font-num); font-size: 1.24rem; font-weight: 600; color: #FFFFFF; margin-bottom: 7px; font-variant-numeric: tabular-nums; }
.persona-bar-track { height: 6px; border-radius: 999px; background: rgba(30, 41, 59, 0.9); overflow: hidden; margin-bottom: 7px; }
.persona-bar-fill { height: 100%; border-radius: 999px; }
.persona-foot { font-size: 0.78rem; color: #94A3B8; font-family: var(--font-num); }

/* Card Headers */
.card-title { font-family: var(--font-display); font-size: 1.15rem; font-weight: 600; color: #F8FAFC; margin: 0 0 4px 0; }
.card-sub { font-size: 0.91rem; color: #94A3B8; margin: 0 0 14px 0; line-height: 1.52; }
.card-head-art { display: flex; align-items: center; gap: 15px; margin-bottom: 12px; }

/* Strategy Cards */
.strat-card {
    background: rgba(11, 18, 34, 0.78); border: 1px solid rgba(148, 163, 184, 0.15);
    border-left-width: 4px; border-radius: 15px; padding: 14px 16px; margin-bottom: 11px;
    display: flex; gap: 14px; align-items: flex-start; transition: background 0.2s ease, transform 0.2s ease;
}
.strat-card:hover { background: rgba(22, 34, 58, 0.9); transform: translateX(3px); }
.strat-icon { width: 38px; height: 38px; border-radius: 11px; display: flex; align-items: center; justify-content: center; flex-shrink: 0; margin-top: 2px; }
.strat-body { flex: 1; }
.strat-head { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 7px; margin-bottom: 5px; }
.strat-name { font-family: var(--font-display); font-size: 1.01rem; font-weight: 600; color: #F8FAFC; }
.strat-badge {
    font-family: var(--font-num); font-size: 0.79rem; font-weight: 600; padding: 3px 10px;
    border-radius: 999px; background: rgba(56, 189, 248, 0.14); color: #BAE6FD;
    border: 1px solid rgba(125, 211, 252, 0.3);
}
.strat-desc { font-size: 0.92rem; color: #CBD5E1; line-height: 1.62; }

/* Profile Box & RFM Dot Meters */
.profile-box {
    background: linear-gradient(125deg, rgba(17, 26, 48, 0.96) 0%, rgba(26, 41, 86, 0.86) 100%);
    border: 1px solid rgba(125, 211, 252, 0.28); border-left: 5px solid #38BDF8;
    border-radius: 20px; padding: 20px 24px; margin-bottom: 16px;
}
.profile-top { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; margin-bottom: 9px; }
.profile-id { font-family: var(--font-display); font-size: 1.36rem; font-weight: 600; color: #F8FAFC; }
.seg-badge { font-family: var(--font-num); font-size: 0.82rem; font-weight: 600; padding: 5px 13px; border-radius: 999px; color: #FFFFFF; }
.meter-row { display: flex; gap: 18px; flex-wrap: wrap; margin-top: 12px; padding-top: 12px; border-top: 1px solid rgba(148, 163, 184, 0.15); }
.meter-item { display: flex; align-items: center; gap: 8px; }
.meter-lbl { font-family: var(--font-num); font-size: 0.83rem; font-weight: 600; color: #CBD5E1; }
.meter-dots { display: flex; gap: 5px; }
.m-dot { width: 15px; height: 7px; border-radius: 999px; background: rgba(51, 65, 85, 0.9); }

/* 2 Khung Thông Tin Khách Hàng Các Nhóm (Tab 1) */
.group-frame {
    background: linear-gradient(180deg, rgba(17, 26, 48, 0.93) 0%, rgba(11, 18, 34, 0.96) 100%);
    border: 1px solid rgba(148, 163, 184, 0.17); border-radius: 22px; padding: 22px 24px; height: 100%;
    box-shadow: 0 14px 36px rgba(0, 0, 0, 0.34), inset 0 1px 0 rgba(255, 255, 255, 0.06);
}
.group-frame-growth { border-top: 3px solid #38BDF8; background-image: radial-gradient(circle at 0% 0%, rgba(56, 189, 248, 0.13), transparent 46%); }
.group-frame-risk { border-top: 3px solid #F59E0B; background-image: radial-gradient(circle at 100% 0%, rgba(245, 158, 11, 0.13), transparent 46%); }
.gf-header { display: flex; align-items: center; gap: 16px; margin-bottom: 18px; }
.gf-kicker { font-family: var(--font-display); font-size: 0.78rem; font-weight: 600; letter-spacing: 0.05em; text-transform: uppercase; margin-bottom: 4px; }
.gf-title { font-family: var(--font-display); font-size: 1.24rem; font-weight: 600; color: #F8FAFC; line-height: 1.26; }
.gf-sub { font-size: 0.9rem; color: #94A3B8; margin-top: 4px; line-height: 1.48; }
.gf-stat-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 11px; margin-bottom: 16px; }
.gf-stat-box { background: rgba(8, 14, 30, 0.72); border: 1px solid rgba(148, 163, 184, 0.15); border-radius: 14px; padding: 12px 14px; }
.gf-stat-lbl { font-size: 0.8rem; color: #94A3B8; font-weight: 600; margin-bottom: 4px; }
.gf-stat-val { font-family: var(--font-num); font-size: 1.22rem; font-weight: 600; color: #F8FAFC; font-variant-numeric: tabular-nums; }
.gf-seg-row { background: rgba(16, 25, 45, 0.78); border: 1px solid rgba(148, 163, 184, 0.14); border-left-width: 4px; border-radius: 15px; padding: 13px 16px; margin-bottom: 11px; transition: transform 0.18s ease, background 0.18s ease; }
.gf-seg-row:hover { background: rgba(24, 37, 62, 0.92); transform: translateX(3px); }
.gf-seg-top { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px; margin-bottom: 7px; }
.gf-seg-left { display: flex; align-items: center; gap: 10px; }
.gf-seg-ico { width: 32px; height: 32px; border-radius: 10px; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
.gf-seg-name { font-family: var(--font-display); font-size: 1.02rem; font-weight: 600; color: #F8FAFC; }
.gf-rule-tag { font-family: var(--font-num); font-size: 0.76rem; font-weight: 500; color: #CBD5E1; background: rgba(30, 41, 59, 0.85); border: 1px solid rgba(148, 163, 184, 0.22); border-radius: 8px; padding: 2px 9px; }
.gf-seg-nums { font-family: var(--font-num); font-size: 0.88rem; font-weight: 600; color: #E2E8F0; }
.gf-bar-track { height: 7px; border-radius: 999px; background: rgba(30, 41, 59, 0.95); overflow: hidden; margin: 8px 0; }
.gf-bar-fill { height: 100%; border-radius: 999px; }
.gf-seg-meta { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px; font-size: 0.85rem; color: #94A3B8; }
.gf-seg-meta b { color: #E2E8F0; font-family: var(--font-num); font-weight: 600; }
.gf-foot-note { margin-top: 6px; padding: 12px 15px; border-radius: 14px; background: rgba(30, 41, 59, 0.42); border: 1px dashed rgba(148, 163, 184, 0.26); font-size: 0.86rem; color: #94A3B8; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px; }
.gf-foot-note b { color: #E2E8F0; font-family: var(--font-num); font-weight: 600; }

/* Dual Spotlight Cards (Tab 2) */
.spot-card { background: linear-gradient(180deg, rgba(17, 26, 48, 0.94) 0%, rgba(11, 18, 34, 0.96) 100%); border: 1px solid rgba(148, 163, 184, 0.17); border-radius: 18px; padding: 18px 20px; }
.spot-head { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px; padding-bottom: 11px; margin-bottom: 12px; border-bottom: 1px solid rgba(148, 163, 184, 0.14); }
.spot-metrics { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 9px; margin-bottom: 12px; }
.spot-m { background: rgba(8, 14, 30, 0.72); border: 1px solid rgba(148, 163, 184, 0.14); border-radius: 11px; padding: 10px 12px; }
.spot-m-lbl { font-size: 0.79rem; color: #94A3B8; margin-bottom: 3px; }
.spot-m-val { font-family: var(--font-num); font-size: 1.06rem; font-weight: 600; color: #F8FAFC; font-variant-numeric: tabular-nums; }
.spot-top-list { display: flex; flex-wrap: wrap; gap: 6px; margin: 8px 0 12px 0; }
.spot-cust-pill { font-family: var(--font-num); font-size: 0.8rem; font-weight: 600; color: #E2E8F0; background: rgba(30, 41, 59, 0.82); border: 1px solid rgba(148, 163, 184, 0.24); border-radius: 8px; padding: 4px 10px; }
.spot-action { font-size: 0.9rem; color: #CBD5E1; line-height: 1.56; padding: 11px 13px; border-radius: 12px; background: rgba(11, 18, 34, 0.76); border-left: 3px solid #38BDF8; }

/* Interactive Segment Customer Explorer Drawer */
.seg-click-hint { font-size: 0.85rem; color: #94A3B8; margin: 10px 0 6px 0; }
.seg-drawer-banner {
    background: linear-gradient(125deg, rgba(16, 25, 48, 0.96) 0%, rgba(24, 38, 76, 0.88) 100%);
    border: 1px solid rgba(125, 211, 252, 0.3); border-left-width: 5px; border-radius: 18px;
    padding: 16px 20px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px;
}
.seg-drawer-left { display: flex; align-items: center; gap: 14px; flex: 1; min-width: 220px; }
.seg-drawer-ico { width: 44px; height: 44px; border-radius: 13px; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
.seg-drawer-title { font-family: var(--font-display); font-size: 1.22rem; font-weight: 600; color: #F8FAFC; display: flex; align-items: center; flex-wrap: wrap; gap: 8px; }
.seg-drawer-sub { font-size: 0.9rem; color: #CBD5E1; margin-top: 3px; line-height: 1.5; }
.seg-mini-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 11px; margin-bottom: 14px; }
@media (max-width: 1100px) { .seg-mini-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
.seg-mini-box { background: rgba(8, 14, 30, 0.74); border: 1px solid rgba(148, 163, 184, 0.15); border-radius: 13px; padding: 11px 13px; }
.seg-mini-lbl { font-size: 0.79rem; color: #94A3B8; margin-bottom: 3px; }
.seg-mini-val { font-family: var(--font-num); font-size: 1.18rem; font-weight: 600; color: #F8FAFC; font-variant-numeric: tabular-nums; }
.seg-mini-sub { font-size: 0.78rem; color: #94A3B8; margin-top: 2px; }
.seg-quick-box { background: rgba(9, 15, 30, 0.78); border: 1px solid rgba(148, 163, 184, 0.18); border-radius: 15px; padding: 15px 17px; margin: 10px 0 11px 0; }
.seg-prod-chip { display: inline-block; font-size: 0.82rem; color: #E2E8F0; background: rgba(30, 41, 59, 0.82); border: 1px solid rgba(148, 163, 184, 0.24); border-radius: 9px; padding: 4px 10px; margin: 4px 6px 2px 0; }

/* Export CTA & Empty State */
.export-cta { display: flex; align-items: center; gap: 18px; }
.empty-state-box { display: flex; align-items: center; gap: 22px; flex-wrap: wrap; background: rgba(11, 18, 34, 0.72); border: 1px dashed rgba(125, 211, 252, 0.34); border-radius: 18px; padding: 18px 22px; margin-top: 8px; }
.sample-pill { display: inline-block; font-family: var(--font-num); font-size: 0.85rem; font-weight: 600; color: #BAE6FD; background: rgba(56, 189, 248, 0.12); border: 1px solid rgba(125, 211, 252, 0.34); border-radius: 10px; padding: 4px 11px; margin-right: 7px; margin-top: 6px; }

/* Buttons & Tabs (No wrapping on top nav!) */
.stTabs [data-baseweb="tab-list"] { gap: 8px; background: rgba(17, 26, 46, 0.74); padding: 5px; border-radius: 14px; border: 1px solid rgba(148, 163, 184, 0.16); }
.stTabs [data-baseweb="tab"] { border-radius: 10px !important; font-family: var(--font-display) !important; font-weight: 600 !important; font-size: 0.92rem !important; color: #94A3B8 !important; padding: 8px 16px !important; }
.stTabs [aria-selected="true"] { background: linear-gradient(135deg, #3B82F6 0%, #6366F1 100%) !important; color: #FFFFFF !important; }
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] { display: none !important; }

.stDownloadButton > button, .stFormSubmitButton > button, .stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #3B82F6 0%, #6366F1 100%) !important;
    color: #FFFFFF !important; border: 1px solid rgba(186, 230, 253, 0.32) !important;
    border-radius: 12px !important; font-family: var(--font-display) !important;
    font-weight: 600 !important; font-size: 0.92rem !important; padding: 0.62rem 1.05rem !important;
    white-space: nowrap !important;
    box-shadow: 0 6px 18px rgba(59, 130, 246, 0.3) !important;
    transition: transform 0.16s ease, filter 0.16s ease !important;
}
.stDownloadButton > button:hover, .stFormSubmitButton > button:hover, .stButton > button[kind="primary"]:hover {
    filter: brightness(1.09); transform: translateY(-1px);
}
.stButton > button[kind="secondary"] {
    background: rgba(17, 26, 48, 0.88) !important; color: #E2E8F0 !important;
    border: 1px solid rgba(148, 163, 184, 0.22) !important; border-radius: 12px !important;
    font-family: var(--font-display) !important; font-weight: 500 !important;
    font-size: 0.9rem !important; padding: 0.56rem 0.9rem !important;
    white-space: nowrap !important;
    transition: transform 0.16s ease, border-color 0.16s ease, background 0.16s ease !important;
}
.stButton > button[kind="secondary"]:hover {
    background: rgba(30, 46, 82, 0.95) !important; border-color: rgba(125, 211, 252, 0.55) !important;
    color: #FFFFFF !important; transform: translateY(-1px);
}

div[data-testid="stFileUploaderDropzone"] {
    background: rgba(11, 18, 34, 0.72) !important;
    border: 1.5px dashed rgba(125, 211, 252, 0.42) !important;
    border-radius: 16px !important;
}

/* Unified Sunset Meadow + Minecraft Voxel Footer */
.mc-footer-wrap {
    position: relative;
    margin-top: 1.4rem;
    border-radius: 26px;
    overflow: hidden;
    min-height: 430px;
    border: 1px solid rgba(130, 216, 80, 0.36);
    box-shadow: 0 22px 54px rgba(0, 0, 0, 0.52), inset 0 1px 0 rgba(186, 230, 253, 0.22);
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}
.mc-footer-photo {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    background-size: cover;
    background-position: center 44%;
    background-repeat: no-repeat;
    z-index: 0;
    pointer-events: none;
}
.mc-footer-bg {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    z-index: 1;
    pointer-events: none;
}
.sf-scenic-top {
    position: relative;
    z-index: 2;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 10px;
    padding: 18px 24px 0 24px;
    min-height: 165px;
    align-items: flex-start;
}
.sf-sky-pill {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    background: rgba(8, 14, 30, 0.58);
    border: 1px solid rgba(186, 230, 253, 0.34);
    backdrop-filter: blur(8px);
    color: #E0F2FE;
    font-family: var(--font-display);
    font-size: 0.76rem;
    font-weight: 600;
    letter-spacing: 0.05em;
    padding: 6px 14px;
    border-radius: 999px;
    box-shadow: 0 6px 18px rgba(0, 0, 0, 0.32);
}
.sf-sky-pill-gold {
    border-color: rgba(253, 224, 71, 0.44);
    color: #FEF08A;
}
.sf-card {
    position: relative;
    z-index: 3;
    margin: 0 22px 54px 22px;
    padding: 20px 24px 14px 24px;
    border-radius: 20px;
    background: linear-gradient(135deg, rgba(8, 14, 30, 0.78) 0%, rgba(13, 25, 48, 0.74) 55%, rgba(9, 20, 34, 0.8) 100%);
    border: 1px solid rgba(130, 216, 80, 0.36);
    backdrop-filter: blur(13px);
    box-shadow: 0 14px 36px rgba(0, 0, 0, 0.48), inset 0 1px 0 rgba(255, 255, 255, 0.08);
    color: #E2E8F0;
}
.sf-grid {
    display: grid;
    grid-template-columns: minmax(250px, 1.35fr) minmax(240px, 1.15fr) minmax(220px, 1fr);
    gap: 22px;
    align-items: start;
}
@media (max-width: 980px) {
    .sf-grid { grid-template-columns: 1fr; gap: 16px; }
    .sf-scenic-top { min-height: 120px; }
}
.sf-brand-row {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 10px;
}
.sf-brand-name {
    font-family: var(--font-display);
    font-size: 1.14rem;
    font-weight: 600;
    color: #F8FAFC;
    display: flex;
    align-items: center;
    gap: 8px;
}
.sf-brand-sub {
    font-size: 0.82rem;
    color: #94A3B8;
    margin-top: 1px;
}
.sf-desc {
    font-size: 0.88rem;
    color: #CBD5E1;
    line-height: 1.58;
    margin: 0 0 10px 0;
}
.sf-chip-row {
    display: flex;
    flex-wrap: wrap;
    gap: 7px;
}
.sf-chip {
    font-family: var(--font-num);
    font-size: 0.75rem;
    font-weight: 600;
    color: #BBF7D0;
    background: rgba(90, 168, 50, 0.22);
    border: 1px solid rgba(130, 216, 80, 0.42);
    border-radius: 8px;
    padding: 3px 9px;
}
.sf-col-title {
    font-family: var(--font-display);
    font-size: 0.78rem;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: #7DD3FC;
    margin: 0 0 10px 0;
}
.sf-nav-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 7px;
}
.sf-nav-pill {
    display: flex;
    align-items: center;
    gap: 7px;
    font-size: 0.83rem;
    font-weight: 600;
    color: #CBD5E1;
    background: rgba(15, 23, 42, 0.62);
    border: 1px solid rgba(148, 163, 184, 0.18);
    border-radius: 10px;
    padding: 6px 10px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}
.sf-nav-pill-active {
    background: rgba(56, 189, 248, 0.18);
    border-color: rgba(125, 211, 252, 0.55);
    color: #FFFFFF;
}
.sf-nav-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: #64748B;
    flex-shrink: 0;
}
.sf-nav-pill-active .sf-nav-dot {
    background: #4ADE80;
    box-shadow: 0 0 8px #4ADE80;
}
.sf-meta-list {
    display: flex;
    flex-direction: column;
    gap: 6px;
    font-size: 0.85rem;
    color: #CBD5E1;
}
.sf-meta-row {
    display: flex;
    justify-content: space-between;
    gap: 10px;
    padding-bottom: 5px;
    border-bottom: 1px dashed rgba(148, 163, 184, 0.14);
}
.sf-meta-row:last-child {
    border-bottom: none;
    padding-bottom: 0;
}
.sf-meta-k { color: #94A3B8; font-weight: 500; }
.sf-meta-v { color: #F8FAFC; font-weight: 600; text-align: right; }
.sf-bottom {
    margin-top: 14px;
    padding-top: 10px;
    border-top: 1px solid rgba(148, 163, 184, 0.16);
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 10px;
    font-size: 0.82rem;
    color: #94A3B8;
}
.sf-bottom b { color: #E2E8F0; font-family: var(--font-display); font-weight: 600; }
.mc-badge-tag {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: rgba(90, 168, 50, 0.24);
    border: 1px solid rgba(130, 216, 80, 0.52);
    color: #BBF7D0;
    font-family: var(--font-display);
    font-size: 0.74rem;
    font-weight: 600;
    padding: 2px 10px;
    border-radius: 8px;
    margin-right: 8px;
}
/* Quick Launch Bar on Tab 1 (Explore Deeper Tabs) */
.ql-card {
    background: linear-gradient(135deg, rgba(16, 25, 48, 0.92) 0%, rgba(22, 34, 66, 0.86) 100%);
    border: 1px solid rgba(125, 211, 252, 0.22);
    border-radius: 18px;
    padding: 16px 20px;
    margin-bottom: 10px;
}
.ql-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
    margin-bottom: 10px;
}
.ov-rank-badge {
    font-family: var(--font-num);
    font-size: 0.78rem;
    font-weight: 700;
    width: 30px;
    height: 30px;
    border-radius: 9px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}
.group-frame-product {
    border-top: 3px solid #818CF8;
    background-image: radial-gradient(circle at 100% 0%, rgba(129, 140, 248, 0.14), transparent 46%);
}

.crm-footer b { color: #E2E8F0; font-family: var(--font-display); font-weight: 600; }
</style>
""",
    unsafe_allow_html=True,
)

st.markdown(
    f"""
<style>
.mc-footer-photo {{
    background-image: url("data:image/jpeg;base64,{SUNSET_FOOTER_BG_B64}");
}}
/* Nút icon hình tròn chuyển sang tab tiếp theo */
.next-tab-circle-marker {{
    display: none !important;
    height: 0 !important;
    margin: 0 !important;
    padding: 0 !important;
}}
div[data-testid="stElementContainer"]:has(.next-tab-circle-marker) {{
    display: none !important;
}}
.st-key-next_tab_top_btn button,
.st-key-next_tab_bottom_btn button,
div[data-testid="stElementContainer"]:has(.next-tab-circle-marker) + div[data-testid="stElementContainer"] button,
div.element-container:has(.next-tab-circle-marker) + div.element-container button {{
    width: 48px !important;
    height: 48px !important;
    min-width: 48px !important;
    min-height: 48px !important;
    max-width: 48px !important;
    padding: 0 !important;
    margin: 0 auto !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    border-radius: 50% !important;
    background-color: #F8FAFC !important;
    background-image: url("data:image/png;base64,{NEXT_TAB_ICON_B64}") !important;
    background-size: 86% 86% !important;
    background-position: center center !important;
    background-repeat: no-repeat !important;
    border: 2.5px solid #38BDF8 !important;
    box-shadow: 0 0 0 4px rgba(56, 189, 248, 0.2), 0 8px 20px rgba(0, 0, 0, 0.38) !important;
    color: transparent !important;
    font-size: 0 !important;
    line-height: 0 !important;
    cursor: pointer !important;
    transition: transform 0.22s cubic-bezier(0.34, 1.56, 0.64, 1), border-color 0.2s ease, box-shadow 0.2s ease !important;
}}
.st-key-next_tab_bottom_btn button {{
    width: 58px !important;
    height: 58px !important;
    min-width: 58px !important;
    min-height: 58px !important;
    max-width: 58px !important;
}}
.st-key-next_tab_top_btn button:hover,
.st-key-next_tab_bottom_btn button:hover,
div[data-testid="stElementContainer"]:has(.next-tab-circle-marker) + div[data-testid="stElementContainer"] button:hover,
div.element-container:has(.next-tab-circle-marker) + div.element-container button:hover {{
    background-color: #FFFFFF !important;
    background-image: url("data:image/png;base64,{NEXT_TAB_ICON_B64}") !important;
    border-color: #FDE047 !important;
    box-shadow: 0 0 0 5px rgba(253, 224, 71, 0.26), 0 10px 26px rgba(56, 189, 248, 0.45) !important;
    transform: scale(1.12) rotate(6deg) !important;
    filter: none !important;
    color: transparent !important;
}}
.st-key-next_tab_top_btn button:focus,
.st-key-next_tab_bottom_btn button:focus,
.st-key-next_tab_top_btn button:active,
.st-key-next_tab_bottom_btn button:active {{
    background-color: #F8FAFC !important;
    background-image: url("data:image/png;base64,{NEXT_TAB_ICON_B64}") !important;
    color: transparent !important;
}}
.st-key-next_tab_top_btn button p,
.st-key-next_tab_bottom_btn button p {{
    display: none !important;
}}
.next-tab-bar {{
    background: linear-gradient(125deg, rgba(18, 27, 48, 0.92) 0%, rgba(26, 40, 78, 0.88) 100%);
    border: 1px solid rgba(125, 211, 252, 0.28);
    border-radius: 18px;
    padding: 12px 20px;
    display: flex;
    align-items: center;
    justify-content: flex-end;
    gap: 14px;
    text-align: right;
}}
.next-tab-kicker {{
    font-family: var(--font-display);
    font-size: 0.74rem;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: #7DD3FC;
    margin-bottom: 2px;
}}
.next-tab-name {{
    font-family: var(--font-display);
    font-size: 1.04rem;
    font-weight: 600;
    color: #F8FAFC;
}}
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

NAV_ITEMS = [
    ("Tổng quan", "🏠 Tổng quan"),
    ("Phân khúc RFM", "📊 Phân khúc RFM"),
    ("Kiểm chứng & Chiến lược", "🎯 Kiểm chứng & Chiến lược"),
    ("Tra cứu khách hàng", "🔍 Tra cứu khách hàng"),
    ("Quản lý dữ liệu", "🗄️ Quản lý dữ liệu"),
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

def style_dark_chart(fig, height=320, show_ygrid=True):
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

    with st.container(border=True):
        h_left, h_right = st.columns([5.8, 1.1])
        with h_left:
            st.markdown(
                f'<div class="seg-drawer-banner" style="border-left-color:{fg};">'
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
            f'<div class="gf-seg-row" style="border-left-color:{fg};">'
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
            f'<div class="gf-seg-row" style="border-left-color:{fg};">'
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
            f'<div class="gf-kicker" style="color:#38BDF8;">BỨC TRANH THỊ TRƯỜNG &amp; QUỐC GIA</div>'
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
            f'<span style="color:#7DD3FC;">🌍 Dữ liệu giao dịch thực tế</span>'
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
            f'<div class="gf-kicker" style="color:#A5B4FC;">DANH MỤC SẢN PHẨM &amp; NHỊP ĐỘ BÁN LẺ</div>'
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
            f'<span style="color:#A7F3D0;">📦 Sức mua sỉ &amp; lẻ ổn định</span>'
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
                f'<div class="gf-seg-row" style="border-left-color:{fg};">'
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
            f'<div class="gf-kicker" style="color:#38BDF8;">NHÓM TĂNG TRƯỞNG &amp; CỐT LÕI</div>'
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
            f'<div class="gf-kicker" style="color:#FBBF24;">CẢNH BÁO RỦI RO &amp; TÁI KÍCH HOẠT</div>'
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
            f'<span style="color:#FDE68A;">⚡ Cảnh báo sớm theo chu kỳ mua</span>'
            f'</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    if state_key not in st.session_state:
        st.session_state[state_key] = None

    with col_left:
        st.markdown('<div class="seg-click-hint">👆 Bấm vào phân khúc bên dưới để mở danh sách khách hàng:</div>', unsafe_allow_html=True)
        gb1, gb2, gb3 = st.columns(3)
        for btn_col, seg in zip((gb1, gb2, gb3), growth_segs):
            is_act = st.session_state.get(state_key) == seg
            lbl = f"✓ {SEG_BTN_SHORT[seg]}" if is_act else SEG_BTN_SHORT[seg]
            if btn_col.button(lbl, key=f"{key_prefix}_btn_{seg}", use_container_width=True, type="primary" if is_act else "secondary"):
                _toggle_segment_state(state_key, seg)
                st.rerun()

    with col_right:
        st.markdown('<div class="seg-click-hint">👆 Bấm vào phân khúc bên dưới để mở danh sách khách hàng:</div>', unsafe_allow_html=True)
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

page_keys = [k for k, _ in NAV_ITEMS]
cur_page_idx = page_keys.index(st.session_state["selected_page"]) if st.session_state["selected_page"] in page_keys else 0
next_page_idx = (cur_page_idx + 1) % len(NAV_ITEMS)
next_page_key, next_page_label = NAV_ITEMS[next_page_idx]

nav_cols = st.columns([0.95, 1.15, 1.48, 1.28, 1.12, 0.42], vertical_alignment="center")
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
    with st.container(border=True):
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
    with st.container(border=True):
        st.markdown(
            f'<div class="empty-state-box" style="margin-top:0;margin-bottom:14px;">'
            f'{UPLOAD_WELCOME_SVG}'
            f'<div>'
            f'<div class="hero-chip" style="margin-bottom:6px;">DATA INGESTION READY</div>'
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
    st.markdown(
        f'<div class="side-deco side-deco-left">{SIDE_DECO_LEFT_SVG}</div>'
        f'<div class="side-deco side-deco-right">{SIDE_DECO_RIGHT_SVG}</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        f'<div class="crm-hero-dual">'
        f'<div class="hero-side-art">{ROBLOX_HERO_LEFT_SVG}</div>'
        f'<div class="hero-center-col">'
        f'<div class="hero-chip">✦ Customer Intelligence Platform • Level 3</div>'
        f'<h1 class="hero-h1">Hệ thống Tự động <span class="grad-text">Phân khúc Khách hàng RFM</span></h1>'
        f'<p class="hero-p" style="text-align:center;">Chuyển hóa hơn 1 triệu dòng giao dịch bán lẻ thô từ <b>Online Retail II</b> thành chân dung 5 nhóm khách hàng mục tiêu, kiểm chứng thực nghiệm sang Năm 2 và tối ưu ngân sách giữ chân khách hàng.</p>'
        f'<div class="hero-center-tags">'
        f'<span class="hero-tag-item">✓ Làm sạch tự động</span>'
        f'<span class="hero-tag-item">✓ Phân vị RFM 1–5</span>'
        f'<span class="hero-tag-item">✓ Kiểm chứng Năm 1 → Năm 2</span>'
        f'<span class="hero-tag-item">✓ Báo cáo Excel 4 Sheet</span>'
        f'</div>'
        f'</div>'
        f'<div class="hero-side-art">{ROBLOX_HERO_RIGHT_SVG}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    render_web_intro_section(raw_rows, df_clean)

    avg_order = df_clean.groupby("InvoiceNo")["TotalPrice"].sum().mean() if df_clean["InvoiceNo"].nunique() > 0 else 0.0
    render_kpi_grid([
        kpi_card_html("Dòng dữ liệu sạch", f"{len(df_clean):,}", f"Giữ lại <b>{len(df_clean)/max(raw_rows,1)*100:.1f}%</b> từ {max(raw_rows,1):,} gốc", "data", "#60A5FA", "rgba(59,130,246,0.16)"),
        kpi_card_html("Khách hàng định danh", f"{df_clean['CustomerID'].nunique():,}", f"Trên <b>{df_clean['InvoiceNo'].nunique():,}</b> hóa đơn hợp lệ", "users", "#38BDF8", "rgba(56,189,248,0.16)"),
        kpi_card_html("Tổng doanh thu sạch", f"£{df_clean['TotalPrice'].sum()/1e6:,.2f}M", f"Trung bình <b>£{avg_order:,.0f}</b> / hóa đơn", "revenue", "#34D399", "rgba(16,185,129,0.16)"),
        kpi_card_html("Phạm vi thị trường", f"{df_clean['Country'].nunique()} quốc gia", "Giai đoạn <b>12/2009 – 12/2011</b>", "globe", "#FBBF24", "rgba(245,158,11,0.16)"),
    ])

    ov_data = render_overview_market_product_frames(df_clean)

    st.write("")
    left, right = st.columns([1.25, 1])
    with left:
        with st.container(border=True):
            card_header_with_svg(FUNNEL_ART_SVG, "Phễu làm sạch dữ liệu tự động", "Số dòng giao dịch còn lại sau từng quy tắc lọc nhiễu trong data_cleaning.py")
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
            card_header_with_svg(WEEKDAY_PULSE_SVG, "Nhịp độ giao dịch theo thứ trong tuần", "Doanh thu sạch (£) phân bổ từ Thứ 2 đến Chủ nhật — phản ánh hành vi bán sỉ & lẻ")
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
                    textfont=dict(color="#E2E8F0", size=11, family="Lexend, sans-serif"),
                    customdata=wk_df["SoHD"],
                    hovertemplate="<b>%{x}</b><br>Doanh thu: £%{y:,.0f}<br>Số hóa đơn: %{customdata:,}<extra></extra>",
                )
            )
            max_wk = float(wk_df["DoanhThu"].max()) if not wk_df.empty else 1.0
            fig_wk.update_layout(showlegend=False, xaxis_title="", yaxis_title="", yaxis_range=[0, max(max_wk * 1.18, 1)])
            st.plotly_chart(style_dark_chart(fig_wk, height=345), use_container_width=True)

    st.write("")
    with st.container(border=True):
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
    with st.container(border=True):
        card_header("Khám phá nhanh các phân hệ chuyên sâu", "Chuyển nhanh sang từng phân hệ phân tích RFM, kiểm chứng Năm 2, tra cứu hồ sơ 360° hoặc quản lý tập dữ liệu")
        ql1, ql2, ql3, ql4 = st.columns(4)
        if ql1.button("📊 Mở Phân khúc RFM ›", key="ov_ql_rfm", use_container_width=True, type="secondary"):
            st.session_state["selected_page"] = "Phân khúc RFM"
            st.rerun()
        if ql2.button("🎯 Mở Kiểm chứng & Chiến lược ›", key="ov_ql_val", use_container_width=True, type="secondary"):
            st.session_state["selected_page"] = "Kiểm chứng & Chiến lược"
            st.rerun()
        if ql3.button("🔍 Mở Tra cứu Khách hàng ›", key="ov_ql_crm", use_container_width=True, type="secondary"):
            st.session_state["selected_page"] = "Tra cứu khách hàng"
            st.rerun()
        if ql4.button("🗄️ Mở Quản lý Dữ liệu ›", key="ov_ql_data", use_container_width=True, type="secondary"):
            st.session_state["selected_page"] = "Quản lý dữ liệu"
            st.rerun()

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
# TAB 2: PHÂN KHÚC RFM — CHIA 3 PHẦN (TRÁI: MÔ HÌNH | GIỮA: CHÍNH | PHẢI: PARETO & CSV)
# ==============================================================================
elif selected_page == "Phân khúc RFM":
    summary = _safe_summary_5_segments(rfm_df)
    val_sum_tab2 = _safe_validation_5_segments(val_df)
    if "tab2_active_seg" not in st.session_state:
        st.session_state["tab2_active_seg"] = None

    col_l, col_c, col_r = st.columns([1.1, 3.4, 1.2], gap="medium")

    with col_l:
        with st.container(border=True):
            st.markdown('<div class="rail-kicker">CƠ SỞ MÔ HÌNH</div><div class="rail-title">3 Trụ cột RFM</div>', unsafe_allow_html=True)
            st.markdown(ROBLOX_RFM_BASEPLATE_SVG, unsafe_allow_html=True)
            st.write("")
            st.markdown('<div class="rail-kicker">CHỌN NHANH PHÂN KHÚC</div><div class="rail-sub">Bấm vào nhóm để xem danh sách KH chi tiết ở phần giữa.</div>', unsafe_allow_html=True)
            for seg in SEG_ORDER + ["Others"]:
                is_act = st.session_state.get("tab2_active_seg") == seg
                lbl = f"✓ {SEG_BTN_SHORT[seg]}" if is_act else SEG_BTN_SHORT[seg]
                if st.button(lbl, key=f"t2_left_btn_{seg}", use_container_width=True, type="primary" if is_act else "secondary"):
                    _toggle_segment_state("tab2_active_seg", seg)
                    st.rerun()

        st.write("")
        with st.container(border=True):
            st.markdown('<div class="rail-kicker">QUY TẮC GÁN NHÃN</div><div class="rail-title">Bản đồ Ma trận 5×5</div>', unsafe_allow_html=True)
            st.markdown(MATRIX_MINI_SVG, unsafe_allow_html=True)

    with col_r:
        champ_s = summary[summary["Segment"] == "Champions"].iloc[0]
        lost_s = summary[summary["Segment"] == "Lost Customers"].iloc[0]
        with st.container(border=True):
            st.markdown('<div class="rail-kicker">TÂM ĐIỂM DOANH THU</div><div class="rail-title">Hiệu ứng Pareto</div>', unsafe_allow_html=True)
            st.markdown(PARETO_MINI_SVG, unsafe_allow_html=True)
            st.write("")
            st.markdown(
                f'<div class="rail-stat-grid">'
                f'<div class="rail-stat-box"><div class="rail-stat-lbl">VIP (% KH)</div><div class="rail-stat-val" style="color:#60A5FA;">{champ_s["Ty_Trong_KH"]:.1f}%</div></div>'
                f'<div class="rail-stat-box"><div class="rail-stat-lbl">VIP (% DT)</div><div class="rail-stat-val" style="color:#5EEAD4;">{champ_s["Ty_Trong_DT"]:.1f}%</div></div>'
                f'<div class="rail-stat-box"><div class="rail-stat-lbl">Lost (% KH)</div><div class="rail-stat-val" style="color:#FB7185;">{lost_s["Ty_Trong_KH"]:.1f}%</div></div>'
                f'<div class="rail-stat-box"><div class="rail-stat-lbl">Lost (% DT)</div><div class="rail-stat-val" style="color:#FBBF24;">{lost_s["Ty_Trong_DT"]:.1f}%</div></div>'
                f'</div>',
                unsafe_allow_html=True,
            )

        st.write("")
        with st.container(border=True):
            st.markdown('<div class="rail-kicker">XUẤT DANH SÁCH</div><div class="rail-title">Tải CSV theo nhóm</div>', unsafe_allow_html=True)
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
        with st.container(border=True):
            st.markdown(INSIGHT_SPARK_SVG, unsafe_allow_html=True)

    with col_c:
        st.markdown(
            section_banner_html(
                "RFM SEGMENTATION ENGINE",
                "Phân khúc Khách hàng Năm 1 theo Ma trận R × F",
                "Chấm điểm phân vị 5 mức (1–5) cho Recency, Frequency, Monetary và phân loại tự động vào 5 nhóm chân dung mục tiêu phục vụ chiến dịch Marketing cá nhân hóa.",
                SEGMENT_BANNER_SVG,
                tags=["Ma trận phân vị 5×5", "So sánh đa chỉ số R-F-M", "Bấm xem danh sách KH từng nhóm"],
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
                f'<div class="persona-foot">{row.Ty_Trong_DT:.1f}% DT</div>'
                f'</div>',
                unsafe_allow_html=True,
            )
            btn_lbl = "✓ Đang xem" if is_act else "Xem KH ›"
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
        b_left, b_right = st.columns([1.08, 1])
        with b_left:
            with st.container(border=True):
                card_header("Ma trận mật độ khách hàng (R × F)", "Mật độ theo điểm Recency (dọc) và Frequency (ngang)")
                heat = rfm_df.pivot_table(index="R_Score", columns="F_Score", values="CustomerID", aggfunc="count", fill_value=0).sort_index(ascending=False)
                fig_heat = px.imshow(
                    heat, text_auto=True,
                    color_continuous_scale=["#0B1224", "#1E3A8A", "#2563EB", "#38BDF8"],
                    labels=dict(x="Điểm F", y="Điểm R", color="Số KH"),
                )
                fig_heat.update_traces(hovertemplate="R=%{y} · F=%{x}<br>Số lượng: <b>%{z:,} KH</b><extra></extra>")
                fig_heat.update_layout(coloraxis_showscale=False)
                st.plotly_chart(style_dark_chart(fig_heat, height=325, show_ygrid=False), use_container_width=True)

        with b_right:
            with st.container(border=True):
                card_header("So sánh chỉ số 5 phân khúc", "Chọn tiêu chí bên dưới để đối chiếu trực tiếp")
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
                st.plotly_chart(style_dark_chart(fig_bar, height=285), use_container_width=True)

        st.write("")
        with st.container(border=True):
            t_tbl, t_grp, t_cmp = st.tabs(["📊 Bảng tổng hợp 5 phân khúc", "🗂️ Nhóm Tăng trưởng & Rủi ro", "⚖️ Đối chiếu nhóm A vs B"])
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

    col_l, col_c, col_r = st.columns([1.1, 3.4, 1.2], gap="medium")

    with col_l:
        with st.container(border=True):
            st.markdown('<div class="rail-kicker">ĐỘ TIN CẬY MÔ HÌNH</div><div class="rail-title">Kiểm chứng Năm 2</div>', unsafe_allow_html=True)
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
        with st.container(border=True):
            st.markdown('<div class="rail-kicker">TRIỂN KHAI CHIẾN DỊCH</div><div class="rail-title">Mở danh sách KH</div><div class="rail-sub">Bấm nhóm để lấy danh sách khách chạy chiến dịch Marketing.</div>', unsafe_allow_html=True)
            for seg in SEG_ORDER:
                is_act = st.session_state.get("tab3_active_seg") == seg
                lbl = f"✓ {SEG_BTN_SHORT[seg]}" if is_act else SEG_BTN_SHORT[seg]
                if st.button(lbl, key=f"t3_left_btn_{seg}", use_container_width=True, type="primary" if is_act else "secondary"):
                    _toggle_segment_state("tab3_active_seg", seg)
                    st.rerun()

    with col_r:
        with st.container(border=True):
            st.markdown('<div class="rail-kicker">HÀNH ĐỘNG MỤC TIÊU</div><div class="rail-title">Tối ưu Ngân sách</div>', unsafe_allow_html=True)
            st.markdown(CAMPAIGN_MINI_SVG, unsafe_allow_html=True)
            st.write("")
            st.markdown(PARETO_MINI_SVG, unsafe_allow_html=True)

        st.write("")
        with st.container(border=True):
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
                "PREDICTIVE VALIDATION • YEAR 1 → YEAR 2",
                "Kiểm chứng Thực nghiệm & Hoạch định Chiến lược Marketing",
                "Đối chiếu tập phân khúc Năm 1 sang toàn bộ hành vi mua hàng Năm 2 để đo sức mạnh dự báo (AUC), kiểm chứng quy luật Pareto và mô phỏng phân bổ ngân sách tối ưu.",
                VALIDATION_BANNER_SVG,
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
            with st.container(border=True):
                card_header("Tỷ lệ mua lại thực tế Năm 2 (%)", "Khách Năm 1 quay lại mua trong Năm 2")
                fig_ret = px.bar(val_sum[::-1], x="Ty_Le_Mua_Lai", y="Segment", orientation="h", color="Segment", color_discrete_map=SEG_COLORS, text="Ty_Le_Mua_Lai")
                fig_ret.update_traces(
                    texttemplate="%{text:.1f}%", textposition="outside",
                    textfont=dict(family="Lexend, sans-serif", size=11.5),
                    hovertemplate="<b>%{y}</b><br>Tỷ lệ mua lại: %{x:.1f}%<extra></extra>",
                )
                fig_ret.update_layout(showlegend=False, xaxis_title="", yaxis_title="", xaxis_range=[0, 114])
                st.plotly_chart(style_dark_chart(fig_ret, height=295, show_ygrid=False), use_container_width=True)

        with c2:
            with st.container(border=True):
                card_header("Đóng góp doanh thu Năm 2 (%)", "Tỷ trọng doanh thu Năm 2 theo nhóm Năm 1")
                fig_rev = px.bar(val_sum, x="Segment", y="Pct_DT_Y2", color="Segment", color_discrete_map=SEG_COLORS, text="Pct_DT_Y2")
                fig_rev.update_traces(
                    texttemplate="%{text:.1f}%", textposition="outside",
                    textfont=dict(family="Lexend, sans-serif", size=11.5),
                    hovertemplate="<b>%{x}</b><br>Đóng góp DT Năm 2: %{y:.1f}%<extra></extra>",
                )
                fig_rev.update_layout(showlegend=False, xaxis_title="", yaxis_title="", yaxis_range=[0, 88])
                st.plotly_chart(style_dark_chart(fig_rev, height=295), use_container_width=True)

        st.write("")
        with st.container(border=True):
            tb_bud, tb_str = st.tabs(["💰 Mô phỏng Phân bổ Ngân sách", "🎯 Chiến lược Marketing 5 Phân khúc"])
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
                        f'<div class="strat-card" style="border-left-color:{fg};">'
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

    col_l, col_c, col_r = st.columns([1.1, 3.4, 1.2], gap="medium")

    with col_l:
        with st.container(border=True):
            st.markdown('<div class="rail-kicker">KHAI THÁC CRM</div><div class="rail-title">Hồ sơ 360° &amp; SĐT</div>', unsafe_allow_html=True)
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
        with st.container(border=True):
            st.markdown('<div class="rail-kicker">XEM NHANH THEO NHÓM</div><div class="rail-sub">Bấm nhóm để mở bảng khách hàng ngay ở giữa.</div>', unsafe_allow_html=True)
            for seg in SEG_ORDER:
                is_act = st.session_state.get("tab4_active_seg") == seg
                lbl = f"✓ {SEG_BTN_SHORT[seg]}" if is_act else SEG_BTN_SHORT[seg]
                if st.button(lbl, key=f"t4_left_btn_{seg}", use_container_width=True, type="primary" if is_act else "secondary"):
                    _toggle_segment_state("tab4_active_seg", seg)
                    st.rerun()

    with col_r:
        with st.container(border=True):
            st.markdown('<div class="rail-kicker">BẢNG VINH DANH</div><div class="rail-title">Top 5 Khách VIP</div>', unsafe_allow_html=True)
            st.markdown(ROBLOX_VIP_PODIUM_SVG, unsafe_allow_html=True)
            st.write("")
            top5 = rfm_df.sort_values("Monetary", ascending=False).head(5)
            for rk, r_v in enumerate(top5.itertuples(), 1):
                fg_v = ALL_SEG_COLORS.get(r_v.Segment, "#38BDF8")
                st.markdown(
                    f'<div class="rail-list-item" style="border-left-color:{fg_v};">'
                    f'<div class="rail-list-top"><span class="rail-list-name">#{rk} · KH {r_v.CustomerID}</span><span class="rail-list-val">£{r_v.Monetary:,.0f}</span></div>'
                    f'<div class="rail-list-sub">{r_v.Segment} · {int(r_v.Frequency)} đơn · RFM {r_v.RFM_Score}</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )

    with col_c:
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

        if st.session_state.get("tab4_active_seg"):
            render_segment_customer_explorer(
                st.session_state["tab4_active_seg"],
                rfm_df, val_df, df_clean,
                state_key="tab4_active_seg",
                key_prefix="tab4_exp",
            )
            st.write("")

        sub_tab_phone, sub_tab_rfm = st.tabs(["📱 Kiểm tra SĐT & Thêm khách hàng", "🔍 Tra cứu RFM (Customer 360°)"])

        with sub_tab_phone:
            with st.container(border=True):
                card_header("Kiểm tra Số điện thoại & Đăng ký khách hàng mới", "Nhập SĐT khách hàng: nếu đã có hệ thống sẽ hiển thị thẻ hồ sơ ngay; nếu chưa có sẽ mở form đăng ký mới")
                p_col1, p_col2 = st.columns([2, 1])
                with p_col1:
                    raw_phone_in = st.text_input("Nhập số điện thoại khách hàng:", placeholder="Ví dụ: 0901234567 hoặc 0988 111 222", key="phone_search_input")
                with p_col2:
                    st.write(""); st.write("")
                    st.caption("Tự động bỏ khoảng trắng & dấu gạch ngang")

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
            with st.container(border=True):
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
            with st.container(border=True):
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
                    with st.container(border=True):
                        card_header("Biểu đồ Radar R-F-M", f"KH #{selected_cid} vs. trung bình")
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
                            line=dict(color=scolor, width=2.6),
                            fillcolor=SEG_BG.get(crow["Segment"], "rgba(59,130,246,0.22)"),
                        ))
                        fig_radar.update_layout(
                            template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                            font=dict(family="Nunito, Lexend, sans-serif", color="#CBD5E1", size=12.5),
                            height=315, margin=dict(l=32, r=32, t=18, b=34),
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
    col_l, col_c, col_r = st.columns([1.1, 3.4, 1.2], gap="medium")

    with col_l:
        with st.container(border=True):
            st.markdown('<div class="rail-kicker">CHUẨN DỮ LIỆU ĐẦU VÀO</div><div class="rail-title">Bảo vệ &amp; Kiểm định</div>', unsafe_allow_html=True)
            st.markdown(ROBLOX_VAULT_KNIGHT_SVG, unsafe_allow_html=True)
            st.write("")
            st.markdown(
                '<div class="rail-list-item" style="border-left-color:#38BDF8;"><div class="rail-list-name">5 Cột bắt buộc</div><div class="rail-list-sub">InvoiceNo, InvoiceDate, Quantity, UnitPrice, CustomerID</div></div>'
                '<div class="rail-list-item" style="border-left-color:#34D399;"><div class="rail-list-name">Tự nhận diện bảng mã</div><div class="rail-list-sub">Hỗ trợ UTF-8, UTF-8-SIG, CP1252, Latin1</div></div>'
                '<div class="rail-list-item" style="border-left-color:#818CF8;"><div class="rail-list-name">Chống lỗi an toàn</div><div class="rail-list-sub">Bắt lỗi file rỗng, ZIP hỏng &amp; sai ngày giờ</div></div>',
                unsafe_allow_html=True,
            )

    with col_r:
        with st.container(border=True):
            st.markdown('<div class="rail-kicker">CHẤT LƯỢNG DỮ LIỆU</div><div class="rail-title">Sức khỏe Tập tin</div>', unsafe_allow_html=True)
            st.markdown(HEALTH_GAUGE_SVG, unsafe_allow_html=True)
            st.write("")
            if df_clean is not None and raw_rows:
                rem = max(0, int(raw_rows) - len(df_clean))
                kp = len(df_clean) / max(raw_rows, 1) * 100
                st.markdown(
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
        st.markdown(
            section_banner_html(
                "DATA GOVERNANCE & AUDIT",
                "Quản lý Nguồn Dữ liệu & Kiểm toán Chất lượng",
                "Tải lên linh hoạt tập dữ liệu giao dịch mới (.csv, .xlsx, .zip) với cơ chế tự động kiểm tra định dạng, bảng mã ký tự, cột bắt buộc và ghi nhật ký làm sạch minh bạch.",
                DATA_VAULT_SVG,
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

        with st.container(border=True):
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
            with st.container(border=True):
                t1, t2 = st.tabs(["📋 Nhật ký kiểm toán làm sạch", "👀 Xem trước 20 dòng dữ liệu sạch"])
                with t1:
                    st.dataframe(log_df, use_container_width=True, hide_index=True)
                with t2:
                    st.dataframe(df_clean.head(20), use_container_width=True, hide_index=True)

st.write("")
nt_spacer, nt_info, nt_btn = st.columns([3.8, 2.2, 0.58], vertical_alignment="center")
with nt_info:
    st.markdown(
        f'<div class="next-tab-bar">'
        f'<div>'
        f'<div class="next-tab-kicker">BẤM ICON TRÒN ĐỂ CHUYỂN TAB SAU →</div>'
        f'<div class="next-tab-name">{next_page_label}</div>'
        f'</div>'
        f'</div>',
        unsafe_allow_html=True,
    )
with nt_btn:
    st.markdown('<div class="next-tab-circle-marker"></div>', unsafe_allow_html=True)
    if st.button("​", key="next_tab_bottom_btn", help=f"Chuyển sang tab sau: {next_page_label}", type="secondary"):
        st.session_state["selected_page"] = next_page_key
        st.rerun()

footer_nav_pills = "".join(
    f'<div class="sf-nav-pill{" sf-nav-pill-active" if k == selected_page else ""}">'
    f'<span class="sf-nav-dot"></span><span>{lbl}</span>'
    f'</div>'
    for k, lbl in NAV_ITEMS
)

st.markdown(
    f'<div class="mc-footer-wrap">'
    f'<div class="mc-footer-photo"></div>'
    f'<div class="mc-footer-bg">{MINECRAFT_FOOTER_SVG}</div>'
    f'<div class="sf-scenic-top">'
    f'<span class="sf-sky-pill sf-sky-pill-gold">☀ SUNSET MEADOW · GRASS BIOME</span>'
    f'<span class="sf-sky-pill"><span class="crm-dot"></span>{status_txt}</span>'
    f'</div>'
    f'<div class="sf-card">'
    f'<div class="sf-grid">'
    f'<div>'
    f'<div class="sf-brand-row">'
    f'{BRAND_LOGO_SVG}'
    f'<div>'
    f'<div class="sf-brand-name">RFM Enterprise CRM <span class="crm-ver-tag">PRO</span></div>'
    f'<div class="sf-brand-sub">Phân tích &amp; Phân khúc Khách hàng TMĐT</div>'
    f'</div>'
    f'</div>'
    f'<p class="sf-desc">Chuyển hóa dữ liệu hóa đơn bán lẻ quy mô lớn thành 5 phân khúc mục tiêu R-F-M, kiểm chứng thực nghiệm sang Năm 2 và tối ưu chiến dịch Marketing.</p>'
    f'<div class="sf-chip-row">'
    f'<span class="sf-chip">Online Retail II</span>'
    f'<span class="sf-chip">5 Phân khúc RFM</span>'
    f'<span class="sf-chip">Báo cáo 4 Sheet</span>'
    f'</div>'
    f'</div>'
    f'<div>'
    f'<div class="sf-col-title">5 Phân hệ Hệ thống</div>'
    f'<div class="sf-nav-grid">{footer_nav_pills}</div>'
    f'</div>'
    f'<div>'
    f'<div class="sf-col-title">Thông tin Thực hiện</div>'
    f'<div class="sf-meta-list">'
    f'<div class="sf-meta-row"><span class="sf-meta-k">Nhóm thực hiện</span><span class="sf-meta-v">Nhóm 07 · Khoa Kinh tế</span></div>'
    f'<div class="sf-meta-row"><span class="sf-meta-k">Đơn vị</span><span class="sf-meta-v">HCM-UTE</span></div>'
    f'<div class="sf-meta-row"><span class="sf-meta-k">GV hướng dẫn</span><span class="sf-meta-v">TS. Trần Vũ Hoàng</span></div>'
    f'<div class="sf-meta-row"><span class="sf-meta-k">Công nghệ</span><span class="sf-meta-v">Python · Streamlit · Plotly</span></div>'
    f'</div>'
    f'</div>'
    f'</div>'
    f'<div class="sf-bottom">'
    f'<span><span class="mc-badge-tag">🟩 GRASS BIOME</span><b>RFM Enterprise CRM</b> · Đồ án Lập trình căn bản Python</span>'
    f'<span>© 2026 Nhóm 07 · Khoa Kinh tế · HCM-UTE</span>'
    f'</div>'
    f'</div>'
    f'</div>',
    unsafe_allow_html=True,
)
