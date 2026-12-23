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

MINECRAFT_FOOTER_SVG = (
    '<svg viewBox="0 0 1440 240" preserveAspectRatio="xMidYMax slice" fill="none" xmlns="http://www.w3.org/2000/svg" shape-rendering="crispEdges" style="width:100%;height:100%;display:block;"><defs><linearGradient id="mc9SkyGrad" x1="0" y1="0" x2="0" y2="180" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="#080E1E" stop-opacity="0"/><stop offset="48%" stop-color="#0C1933" stop-opacity="0.72"/><stop offset="100%" stop-color="#13294B" stop-opacity="0.96"/></linearGradient><radialGradient id="mc9TorchGlow" cx="50%" cy="50%" r="50%"><stop offset="0%" stop-color="#FDE047" stop-opacity="0.58"/><stop offset="100%" stop-color="#F59E0B" stop-opacity="0"/></radialGradient><pattern id="mc9GrassPat" width="48" height="12" patternUnits="userSpaceOnUse"><rect x="0" y="0" width="12" height="12" fill="#5AA832"/><rect x="12" y="0" width="12" height="12" fill="#68BA3B"/><rect x="24" y="0" width="12" height="12" fill="#4F982B"/><rect x="36" y="0" width="12" height="12" fill="#73C644"/><rect x="0" y="0" width="48" height="3" fill="#82D850" fill-opacity="0.55"/><rect x="4" y="5" width="4" height="4" fill="#468A24" fill-opacity="0.45"/><rect x="28" y="4" width="4" height="4" fill="#73C644" fill-opacity="0.45"/></pattern><pattern id="mc9DirtPat" width="48" height="24" patternUnits="userSpaceOnUse"><rect x="0" y="0" width="48" height="24" fill="#755237"/><rect x="0" y="0" width="12" height="12" fill="#6D4B32"/><rect x="24" y="0" width="12" height="12" fill="#865F42"/><rect x="12" y="12" width="12" height="12" fill="#63432B"/><rect x="36" y="12" width="12" height="12" fill="#7E593D"/><rect x="3" y="4" width="4" height="4" fill="#523622"/><rect x="27" y="15" width="4" height="4" fill="#9A785A"/><rect x="39" y="3" width="4" height="4" fill="#523622"/><rect x="16" y="6" width="3" height="3" fill="#8B8B8B" fill-opacity="0.5"/></pattern><pattern id="mc9OverhangPat" width="48" height="12" patternUnits="userSpaceOnUse"><rect x="0" y="0" width="12" height="5" fill="#4A8C29"/><rect x="12" y="0" width="12" height="8" fill="#559D30"/><rect x="24" y="0" width="12" height="4" fill="#3F7B22"/><rect x="36" y="0" width="12" height="7" fill="#5AA832"/><rect x="4" y="5" width="4" height="3" fill="#4A8C29"/><rect x="28" y="4" width="4" height="3" fill="#3F7B22"/></pattern><pattern id="mc9StonePat" width="48" height="24" patternUnits="userSpaceOnUse"><rect x="0" y="0" width="48" height="24" fill="#404652"/><rect x="0" y="0" width="12" height="12" fill="#4B5260"/><rect x="24" y="0" width="12" height="12" fill="#363B45"/><rect x="12" y="12" width="12" height="12" fill="#525A69"/><rect x="36" y="12" width="12" height="12" fill="#2D313B"/><rect x="0" y="12" width="12" height="12" fill="#343943"/></pattern></defs><rect x="0" y="0" width="1440" height="240" fill="url(#mc9SkyGrad)"/><rect x="51" y="27" width="6" height="6" fill="#E0F2FE" fill-opacity="0.75"/><rect x="135" y="51" width="6" height="6" fill="#E0F2FE" fill-opacity="0.5"/><rect x="231" y="15" width="6" height="6" fill="#E0F2FE" fill-opacity="0.8"/><rect x="351" y="39" width="6" height="6" fill="#E0F2FE" fill-opacity="0.6"/><rect x="459" y="27" width="6" height="6" fill="#E0F2FE" fill-opacity="0.9"/><rect x="567" y="63" width="6" height="6" fill="#E0F2FE" fill-opacity="0.55"/><rect x="651" y="15" width="6" height="6" fill="#E0F2FE" fill-opacity="0.75"/><rect x="783" y="51" width="6" height="6" fill="#E0F2FE" fill-opacity="0.65"/><rect x="891" y="27" width="6" height="6" fill="#E0F2FE" fill-opacity="0.85"/><rect x="999" y="63" width="6" height="6" fill="#E0F2FE" fill-opacity="0.5"/><rect x="1095" y="27" width="6" height="6" fill="#E0F2FE" fill-opacity="0.75"/><rect x="1251" y="15" width="6" height="6" fill="#E0F2FE" fill-opacity="0.6"/><rect x="1383" y="39" width="6" height="6" fill="#E0F2FE" fill-opacity="0.85"/><rect x="507" y="75" width="6" height="6" fill="#E0F2FE" fill-opacity="0.45"/><rect x="951" y="75" width="6" height="6" fill="#E0F2FE" fill-opacity="0.5"/><rect x="1020" y="0" width="72" height="72" fill="#93C5FD" fill-opacity="0.1"/><rect x="1032" y="12" width="48" height="48" fill="#F8FAFC" fill-opacity="0.92"/><rect x="1044" y="24" width="24" height="12" fill="#E2E8F0" fill-opacity="0.85"/><rect x="1056" y="36" width="12" height="12" fill="#CBD5E1" fill-opacity="0.85"/><rect x="288" y="36" width="108" height="12" fill="#CBD5E1" fill-opacity="0.14"/><rect x="312" y="24" width="60" height="12" fill="#CBD5E1" fill-opacity="0.14"/><rect x="744" y="24" width="132" height="12" fill="#CBD5E1" fill-opacity="0.14"/><rect x="780" y="12" width="60" height="12" fill="#CBD5E1" fill-opacity="0.14"/><rect x="1236" y="48" width="96" height="12" fill="#CBD5E1" fill-opacity="0.14"/><rect x="216" y="72" width="12" height="48" fill="#6B4423"/><rect x="220" y="72" width="4" height="48" fill="#543318"/><rect x="204" y="48" width="36" height="12" fill="#3A822E"/><rect x="192" y="60" width="60" height="24" fill="#2E6B27"/><rect x="204" y="60" width="36" height="12" fill="#489A36"/><rect x="192" y="72" width="24" height="12" fill="#3A822E"/><rect x="228" y="72" width="12" height="12" fill="#489A36"/><rect x="204" y="48" width="12" height="12" fill="#5CB842" fill-opacity="0.75"/><rect x="732" y="96" width="12" height="36" fill="#6B4423"/><rect x="736" y="96" width="4" height="36" fill="#543318"/><rect x="720" y="72" width="36" height="12" fill="#3A822E"/><rect x="708" y="84" width="60" height="24" fill="#2E6B27"/><rect x="720" y="84" width="36" height="12" fill="#489A36"/><rect x="708" y="96" width="24" height="12" fill="#3A822E"/><rect x="744" y="96" width="12" height="12" fill="#489A36"/><rect x="720" y="72" width="12" height="12" fill="#5CB842" fill-opacity="0.75"/><rect x="1236" y="72" width="12" height="48" fill="#6B4423"/><rect x="1240" y="72" width="4" height="48" fill="#543318"/><rect x="1224" y="48" width="36" height="12" fill="#3A822E"/><rect x="1212" y="60" width="60" height="24" fill="#2E6B27"/><rect x="1224" y="60" width="36" height="12" fill="#489A36"/><rect x="1212" y="72" width="24" height="12" fill="#3A822E"/><rect x="1248" y="72" width="12" height="12" fill="#489A36"/><rect x="1224" y="48" width="12" height="12" fill="#5CB842" fill-opacity="0.75"/><rect x="420" y="132" width="12" height="12" fill="#3DA336"/><rect x="432" y="132" width="12" height="12" fill="#2F8429"/><rect x="420" y="108" width="24" height="24" fill="#4AC441"/><rect x="420" y="84" width="24" height="24" fill="#57D44C"/><rect x="424" y="89" width="5" height="5" fill="#0B1222"/><rect x="435" y="89" width="5" height="5" fill="#0B1222"/><rect x="429" y="94" width="6" height="5" fill="#0B1222"/><rect x="426" y="97" width="4" height="7" fill="#0B1222"/><rect x="434" y="97" width="4" height="7" fill="#0B1222"/><rect x="1080" y="120" width="12" height="12" fill="#D6BFA8"/><rect x="1104" y="120" width="12" height="12" fill="#C4A88D"/><rect x="1080" y="96" width="36" height="24" fill="#F1F5F9"/><rect x="1092" y="96" width="12" height="12" fill="#E2E8F0"/><rect x="1068" y="96" width="12" height="12" fill="#E7CBB5"/><rect x="1070" y="99" width="3" height="3" fill="#0F172A"/><rect x="1075" y="99" width="3" height="3" fill="#0F172A"/><circle cx="330" cy="114" r="28" fill="url(#mc9TorchGlow)"/><rect x="328" y="117" width="5" height="15" fill="#7C5638"/><rect x="328" y="112" width="5" height="6" fill="#FDE047"/><rect x="329" y="114" width="3" height="3" fill="#F97316"/><circle cx="978" cy="126" r="28" fill="url(#mc9TorchGlow)"/><rect x="976" y="129" width="5" height="15" fill="#7C5638"/><rect x="976" y="124" width="5" height="6" fill="#FDE047"/><rect x="977" y="126" width="3" height="3" fill="#F97316"/><rect x="77" y="126" width="3" height="6" fill="#3F8F29"/><rect x="75" y="122" width="7" height="5" fill="#EF4444"/><rect x="77" y="121" width="3" height="2" fill="#EF4444"/><rect x="149" y="126" width="3" height="6" fill="#3F8F29"/><rect x="147" y="122" width="7" height="5" fill="#FACC15"/><rect x="149" y="121" width="3" height="2" fill="#FACC15"/><rect x="269" y="114" width="3" height="6" fill="#3F8F29"/><rect x="267" y="110" width="7" height="5" fill="#EF4444"/><rect x="269" y="109" width="3" height="2" fill="#EF4444"/><rect x="545" y="138" width="3" height="6" fill="#3F8F29"/><rect x="543" y="134" width="7" height="5" fill="#FACC15"/><rect x="545" y="133" width="3" height="2" fill="#FACC15"/><rect x="629" y="138" width="3" height="6" fill="#3F8F29"/><rect x="627" y="134" width="7" height="5" fill="#EF4444"/><rect x="629" y="133" width="3" height="2" fill="#EF4444"/><rect x="893" y="138" width="3" height="6" fill="#3F8F29"/><rect x="891" y="134" width="7" height="5" fill="#FACC15"/><rect x="893" y="133" width="3" height="2" fill="#FACC15"/><rect x="1157" y="126" width="3" height="6" fill="#3F8F29"/><rect x="1155" y="122" width="7" height="5" fill="#EF4444"/><rect x="1157" y="121" width="3" height="2" fill="#EF4444"/><rect x="1349" y="126" width="3" height="6" fill="#3F8F29"/><rect x="1347" y="122" width="7" height="5" fill="#FACC15"/><rect x="1349" y="121" width="3" height="2" fill="#FACC15"/><rect x="37" y="125" width="3" height="7" fill="#52A434"/><rect x="41" y="123" width="3" height="9" fill="#68BC44"/><rect x="45" y="126" width="2" height="6" fill="#3D8526"/><rect x="109" y="125" width="3" height="7" fill="#52A434"/><rect x="113" y="123" width="3" height="9" fill="#68BC44"/><rect x="117" y="126" width="2" height="6" fill="#3D8526"/><rect x="181" y="113" width="3" height="7" fill="#52A434"/><rect x="185" y="111" width="3" height="9" fill="#68BC44"/><rect x="189" y="114" width="2" height="6" fill="#3D8526"/><rect x="301" y="125" width="3" height="7" fill="#52A434"/><rect x="305" y="123" width="3" height="9" fill="#68BC44"/><rect x="309" y="126" width="2" height="6" fill="#3D8526"/><rect x="373" y="125" width="3" height="7" fill="#52A434"/><rect x="377" y="123" width="3" height="9" fill="#68BC44"/><rect x="381" y="126" width="2" height="6" fill="#3D8526"/><rect x="493" y="137" width="3" height="7" fill="#52A434"/><rect x="497" y="135" width="3" height="9" fill="#68BC44"/><rect x="501" y="138" width="2" height="6" fill="#3D8526"/><rect x="589" y="137" width="3" height="7" fill="#52A434"/><rect x="593" y="135" width="3" height="9" fill="#68BC44"/><rect x="597" y="138" width="2" height="6" fill="#3D8526"/><rect x="685" y="125" width="3" height="7" fill="#52A434"/><rect x="689" y="123" width="3" height="9" fill="#68BC44"/><rect x="693" y="126" width="2" height="6" fill="#3D8526"/><rect x="805" y="125" width="3" height="7" fill="#52A434"/><rect x="809" y="123" width="3" height="9" fill="#68BC44"/><rect x="813" y="126" width="2" height="6" fill="#3D8526"/><rect x="865" y="137" width="3" height="7" fill="#52A434"/><rect x="869" y="135" width="3" height="9" fill="#68BC44"/><rect x="873" y="138" width="2" height="6" fill="#3D8526"/><rect x="937" y="137" width="3" height="7" fill="#52A434"/><rect x="941" y="135" width="3" height="9" fill="#68BC44"/><rect x="945" y="138" width="2" height="6" fill="#3D8526"/><rect x="1033" y="125" width="3" height="7" fill="#52A434"/><rect x="1037" y="123" width="3" height="9" fill="#68BC44"/><rect x="1041" y="126" width="2" height="6" fill="#3D8526"/><rect x="1129" y="125" width="3" height="7" fill="#52A434"/><rect x="1133" y="123" width="3" height="9" fill="#68BC44"/><rect x="1137" y="126" width="2" height="6" fill="#3D8526"/><rect x="1201" y="113" width="3" height="7" fill="#52A434"/><rect x="1205" y="111" width="3" height="9" fill="#68BC44"/><rect x="1209" y="114" width="2" height="6" fill="#3D8526"/><rect x="1297" y="113" width="3" height="7" fill="#52A434"/><rect x="1301" y="111" width="3" height="9" fill="#68BC44"/><rect x="1305" y="114" width="2" height="6" fill="#3D8526"/><rect x="1393" y="125" width="3" height="7" fill="#52A434"/><rect x="1397" y="123" width="3" height="9" fill="#68BC44"/><rect x="1401" y="126" width="2" height="6" fill="#3D8526"/><rect x="0" y="144" width="180" height="96" fill="url(#mc9DirtPat)"/><rect x="0" y="132" width="180" height="12" fill="url(#mc9GrassPat)"/><rect x="0" y="144" width="180" height="12" fill="url(#mc9OverhangPat)"/><rect x="180" y="132" width="96" height="108" fill="url(#mc9DirtPat)"/><rect x="180" y="120" width="96" height="12" fill="url(#mc9GrassPat)"/><rect x="180" y="132" width="96" height="12" fill="url(#mc9OverhangPat)"/><rect x="276" y="144" width="108" height="96" fill="url(#mc9DirtPat)"/><rect x="276" y="132" width="108" height="12" fill="url(#mc9GrassPat)"/><rect x="276" y="144" width="108" height="12" fill="url(#mc9OverhangPat)"/><rect x="384" y="156" width="288" height="84" fill="url(#mc9DirtPat)"/><rect x="384" y="144" width="288" height="12" fill="url(#mc9GrassPat)"/><rect x="384" y="156" width="288" height="12" fill="url(#mc9OverhangPat)"/><rect x="672" y="144" width="156" height="96" fill="url(#mc9DirtPat)"/><rect x="672" y="132" width="156" height="12" fill="url(#mc9GrassPat)"/><rect x="672" y="144" width="156" height="12" fill="url(#mc9OverhangPat)"/><rect x="828" y="156" width="192" height="84" fill="url(#mc9DirtPat)"/><rect x="828" y="144" width="192" height="12" fill="url(#mc9GrassPat)"/><rect x="828" y="156" width="192" height="12" fill="url(#mc9OverhangPat)"/><rect x="1020" y="144" width="156" height="96" fill="url(#mc9DirtPat)"/><rect x="1020" y="132" width="156" height="12" fill="url(#mc9GrassPat)"/><rect x="1020" y="144" width="156" height="12" fill="url(#mc9OverhangPat)"/><rect x="1176" y="132" width="132" height="108" fill="url(#mc9DirtPat)"/><rect x="1176" y="120" width="132" height="12" fill="url(#mc9GrassPat)"/><rect x="1176" y="132" width="132" height="12" fill="url(#mc9OverhangPat)"/><rect x="1308" y="144" width="132" height="96" fill="url(#mc9DirtPat)"/><rect x="1308" y="132" width="132" height="12" fill="url(#mc9GrassPat)"/><rect x="1308" y="144" width="132" height="12" fill="url(#mc9OverhangPat)"/><rect x="0" y="216" width="1440" height="24" fill="url(#mc9StonePat)"/><rect x="96" y="216" width="36" height="12" fill="#6D4B32"/><rect x="264" y="216" width="36" height="12" fill="#6D4B32"/><rect x="468" y="216" width="36" height="12" fill="#6D4B32"/><rect x="648" y="216" width="36" height="12" fill="#6D4B32"/><rect x="804" y="216" width="36" height="12" fill="#6D4B32"/><rect x="984" y="216" width="36" height="12" fill="#6D4B32"/><rect x="1188" y="216" width="36" height="12" fill="#6D4B32"/><rect x="1356" y="216" width="36" height="12" fill="#6D4B32"/><rect x="170" y="219" width="4" height="4" fill="#38BDF8"/><rect x="175" y="222" width="3" height="3" fill="#67E8F9"/><rect x="578" y="219" width="4" height="4" fill="#38BDF8"/><rect x="583" y="222" width="3" height="3" fill="#67E8F9"/><rect x="1058" y="219" width="4" height="4" fill="#38BDF8"/><rect x="1063" y="222" width="3" height="3" fill="#67E8F9"/><rect x="1334" y="219" width="4" height="4" fill="#38BDF8"/><rect x="1339" y="222" width="3" height="3" fill="#67E8F9"/><rect x="351" y="218" width="4" height="4" fill="#34D399"/><rect x="354" y="223" width="3" height="3" fill="#6EE7B7"/><rect x="855" y="218" width="4" height="4" fill="#34D399"/><rect x="858" y="223" width="3" height="3" fill="#6EE7B7"/></svg>'
)

MINECRAFT_FULL_BG_B64 = (
    'PHN2ZyB2aWV3Qm94PSIwIDAgMTYwMCA5MDAiIHByZXNlcnZlQXNwZWN0UmF0aW89InhNaWRZTWF4IHNsaWNlIiBmaWxsPSJub25lIiB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHNoYXBlLXJlbmRlcmluZz0iY3Jpc3BFZGdlcyI+PGRlZnM+PGxpbmVhckdyYWRpZW50IGlkPSJtY0Z1bGxTa3kiIHgxPSIwIiB5MT0iMCIgeDI9IjAiIHkyPSI2ODAiIGdyYWRpZW50VW5pdHM9InVzZXJTcGFjZU9uVXNlIj48c3RvcCBvZmZzZXQ9IjAlIiBzdG9wLWNvbG9yPSIjMDYwQzFCIi8+PHN0b3Agb2Zmc2V0PSIzMiUiIHN0b3AtY29sb3I9IiMwQjE4MzQiLz48c3RvcCBvZmZzZXQ9IjY4JSIgc3RvcC1jb2xvcj0iIzEzMkI1NyIvPjxzdG9wIG9mZnNldD0iMTAwJSIgc3RvcC1jb2xvcj0iIzFENDM3OCIvPjwvbGluZWFyR3JhZGllbnQ+PHJhZGlhbEdyYWRpZW50IGlkPSJtY01vb25IYWxvIiBjeD0iNTAlIiBjeT0iNTAlIiByPSI1MCUiPjxzdG9wIG9mZnNldD0iMCUiIHN0b3AtY29sb3I9IiNCQUU2RkQiIHN0b3Atb3BhY2l0eT0iMC4yOCIvPjxzdG9wIG9mZnNldD0iNTUlIiBzdG9wLWNvbG9yPSIjNjBBNUZBIiBzdG9wLW9wYWNpdHk9IjAuMDgiLz48c3RvcCBvZmZzZXQ9IjEwMCUiIHN0b3AtY29sb3I9IiMzQjgyRjYiIHN0b3Atb3BhY2l0eT0iMCIvPjwvcmFkaWFsR3JhZGllbnQ+PHJhZGlhbEdyYWRpZW50IGlkPSJtY1RvcmNoSGFsbyIgY3g9IjUwJSIgY3k9IjUwJSIgcj0iNTAlIj48c3RvcCBvZmZzZXQ9IjAlIiBzdG9wLWNvbG9yPSIjRkRFMDQ3IiBzdG9wLW9wYWNpdHk9IjAuNjIiLz48c3RvcCBvZmZzZXQ9IjUwJSIgc3RvcC1jb2xvcj0iI0Y1OUUwQiIgc3RvcC1vcGFjaXR5PSIwLjIyIi8+PHN0b3Agb2Zmc2V0PSIxMDAlIiBzdG9wLWNvbG9yPSIjRjU5RTBCIiBzdG9wLW9wYWNpdHk9IjAiLz48L3JhZGlhbEdyYWRpZW50PjxwYXR0ZXJuIGlkPSJtY0Z1bGxHcmFzcyIgd2lkdGg9IjY0IiBoZWlnaHQ9IjE2IiBwYXR0ZXJuVW5pdHM9InVzZXJTcGFjZU9uVXNlIj48cmVjdCB4PSIwIiB5PSIwIiB3aWR0aD0iMTYiIGhlaWdodD0iMTYiIGZpbGw9IiM1QUE4MzIiLz48cmVjdCB4PSIxNiIgeT0iMCIgd2lkdGg9IjE2IiBoZWlnaHQ9IjE2IiBmaWxsPSIjNjhCQTNCIi8+PHJlY3QgeD0iMzIiIHk9IjAiIHdpZHRoPSIxNiIgaGVpZ2h0PSIxNiIgZmlsbD0iIzRGOTgyQiIvPjxyZWN0IHg9IjQ4IiB5PSIwIiB3aWR0aD0iMTYiIGhlaWdodD0iMTYiIGZpbGw9IiM3M0M2NDQiLz48cmVjdCB4PSIwIiB5PSIwIiB3aWR0aD0iNjQiIGhlaWdodD0iNCIgZmlsbD0iIzkyRTA1RSIgZmlsbC1vcGFjaXR5PSIwLjU4Ii8+PHJlY3QgeD0iNCIgeT0iNiIgd2lkdGg9IjUiIGhlaWdodD0iNSIgZmlsbD0iIzQ2OEEyNCIgZmlsbC1vcGFjaXR5PSIwLjQ1Ii8+PHJlY3QgeD0iMzYiIHk9IjUiIHdpZHRoPSI1IiBoZWlnaHQ9IjUiIGZpbGw9IiM3M0M2NDQiIGZpbGwtb3BhY2l0eT0iMC40NSIvPjwvcGF0dGVybj48cGF0dGVybiBpZD0ibWNGdWxsT3ZlcmhhbmciIHdpZHRoPSI2NCIgaGVpZ2h0PSIxNiIgcGF0dGVyblVuaXRzPSJ1c2VyU3BhY2VPblVzZSI+PHJlY3QgeD0iMCIgeT0iMCIgd2lkdGg9IjE2IiBoZWlnaHQ9IjciIGZpbGw9IiM0QThDMjkiLz48cmVjdCB4PSIxNiIgeT0iMCIgd2lkdGg9IjE2IiBoZWlnaHQ9IjExIiBmaWxsPSIjNTU5RDMwIi8+PHJlY3QgeD0iMzIiIHk9IjAiIHdpZHRoPSIxNiIgaGVpZ2h0PSI1IiBmaWxsPSIjM0Y3QjIyIi8+PHJlY3QgeD0iNDgiIHk9IjAiIHdpZHRoPSIxNiIgaGVpZ2h0PSI5IiBmaWxsPSIjNUFBODMyIi8+PHJlY3QgeD0iNSIgeT0iNyIgd2lkdGg9IjYiIGhlaWdodD0iNCIgZmlsbD0iIzRBOEMyOSIvPjxyZWN0IHg9IjM3IiB5PSI1IiB3aWR0aD0iNSIgaGVpZ2h0PSI0IiBmaWxsPSIjM0Y3QjIyIi8+PC9wYXR0ZXJuPjxwYXR0ZXJuIGlkPSJtY0Z1bGxEaXJ0IiB3aWR0aD0iNjQiIGhlaWdodD0iMzIiIHBhdHRlcm5Vbml0cz0idXNlclNwYWNlT25Vc2UiPjxyZWN0IHg9IjAiIHk9IjAiIHdpZHRoPSI2NCIgaGVpZ2h0PSIzMiIgZmlsbD0iIzc1NTIzNyIvPjxyZWN0IHg9IjAiIHk9IjAiIHdpZHRoPSIxNiIgaGVpZ2h0PSIxNiIgZmlsbD0iIzZENEIzMiIvPjxyZWN0IHg9IjMyIiB5PSIwIiB3aWR0aD0iMTYiIGhlaWdodD0iMTYiIGZpbGw9IiM4NjVGNDIiLz48cmVjdCB4PSIxNiIgeT0iMTYiIHdpZHRoPSIxNiIgaGVpZ2h0PSIxNiIgZmlsbD0iIzYzNDMyQiIvPjxyZWN0IHg9IjQ4IiB5PSIxNiIgd2lkdGg9IjE2IiBoZWlnaHQ9IjE2IiBmaWxsPSIjN0U1OTNEIi8+PHJlY3QgeD0iNCIgeT0iNSIgd2lkdGg9IjUiIGhlaWdodD0iNSIgZmlsbD0iIzUyMzYyMiIvPjxyZWN0IHg9IjM2IiB5PSIyMCIgd2lkdGg9IjUiIGhlaWdodD0iNSIgZmlsbD0iIzlBNzg1QSIvPjxyZWN0IHg9IjUyIiB5PSI0IiB3aWR0aD0iNSIgaGVpZ2h0PSI1IiBmaWxsPSIjNTIzNjIyIi8+PHJlY3QgeD0iMjEiIHk9IjgiIHdpZHRoPSI0IiBoZWlnaHQ9IjQiIGZpbGw9IiM4QjhCOEIiIGZpbGwtb3BhY2l0eT0iMC40NSIvPjwvcGF0dGVybj48cGF0dGVybiBpZD0ibWNGdWxsU3RvbmUiIHdpZHRoPSI2NCIgaGVpZ2h0PSIzMiIgcGF0dGVyblVuaXRzPSJ1c2VyU3BhY2VPblVzZSI+PHJlY3QgeD0iMCIgeT0iMCIgd2lkdGg9IjY0IiBoZWlnaHQ9IjMyIiBmaWxsPSIjM0Y0NTUyIi8+PHJlY3QgeD0iMCIgeT0iMCIgd2lkdGg9IjE2IiBoZWlnaHQ9IjE2IiBmaWxsPSIjNEI1MjYwIi8+PHJlY3QgeD0iMzIiIHk9IjAiIHdpZHRoPSIxNiIgaGVpZ2h0PSIxNiIgZmlsbD0iIzM1M0E0NSIvPjxyZWN0IHg9IjE2IiB5PSIxNiIgd2lkdGg9IjE2IiBoZWlnaHQ9IjE2IiBmaWxsPSIjNTA1ODY4Ii8+PHJlY3QgeD0iNDgiIHk9IjE2IiB3aWR0aD0iMTYiIGhlaWdodD0iMTYiIGZpbGw9IiMyRTMzM0QiLz48cmVjdCB4PSIwIiB5PSIxNiIgd2lkdGg9IjE2IiBoZWlnaHQ9IjE2IiBmaWxsPSIjMzYzQjQ2Ii8+PHJlY3QgeD0iMjAiIHk9IjQiIHdpZHRoPSI2IiBoZWlnaHQ9IjQiIGZpbGw9IiM1RTY2NzYiIGZpbGwtb3BhY2l0eT0iMC40NSIvPjxyZWN0IHg9IjUwIiB5PSIyMiIgd2lkdGg9IjYiIGhlaWdodD0iNCIgZmlsbD0iIzIzMjcyRiIgZmlsbC1vcGFjaXR5PSIwLjYiLz48L3BhdHRlcm4+PHBhdHRlcm4gaWQ9Im1jRnVsbEJlZHJvY2siIHdpZHRoPSI2NCIgaGVpZ2h0PSIxNiIgcGF0dGVyblVuaXRzPSJ1c2VyU3BhY2VPblVzZSI+PHJlY3QgeD0iMCIgeT0iMCIgd2lkdGg9IjY0IiBoZWlnaHQ9IjE2IiBmaWxsPSIjMUMyMDI5Ii8+PHJlY3QgeD0iMCIgeT0iMCIgd2lkdGg9IjE2IiBoZWlnaHQ9IjE2IiBmaWxsPSIjMjcyQzM3Ii8+PHJlY3QgeD0iMzIiIHk9IjAiIHdpZHRoPSIxNiIgaGVpZ2h0PSIxNiIgZmlsbD0iIzE1MTgyMCIvPjxyZWN0IHg9IjQ4IiB5PSIwIiB3aWR0aD0iMTYiIGhlaWdodD0iMTYiIGZpbGw9IiMyQjMwM0MiLz48cmVjdCB4PSIxNiIgeT0iOCIgd2lkdGg9IjE2IiBoZWlnaHQ9IjgiIGZpbGw9IiMxMjE1MUMiLz48L3BhdHRlcm4+PC9kZWZzPjxyZWN0IHg9IjAiIHk9IjAiIHdpZHRoPSIxNjAwIiBoZWlnaHQ9IjkwMCIgZmlsbD0idXJsKCNtY0Z1bGxTa3kpIi8+PHJlY3QgeD0iNTIiIHk9IjM2IiB3aWR0aD0iNiIgaGVpZ2h0PSI2IiBmaWxsPSIjRTBGMkZFIiBmaWxsLW9wYWNpdHk9IjAuOCIvPjxyZWN0IHg9IjEzMiIgeT0iMTAwIiB3aWR0aD0iNCIgaGVpZ2h0PSI0IiBmaWxsPSIjRTBGMkZFIiBmaWxsLW9wYWNpdHk9IjAuNTUiLz48cmVjdCB4PSIyMjgiIHk9IjUyIiB3aWR0aD0iNiIgaGVpZ2h0PSI2IiBmaWxsPSIjRTBGMkZFIiBmaWxsLW9wYWNpdHk9IjAuNzUiLz48cmVjdCB4PSIzNDAiIHk9IjEzMiIgd2lkdGg9IjQiIGhlaWdodD0iNCIgZmlsbD0iI0UwRjJGRSIgZmlsbC1vcGFjaXR5PSIwLjUiLz48cmVjdCB4PSI0MzYiIHk9IjM2IiB3aWR0aD0iNiIgaGVpZ2h0PSI2IiBmaWxsPSIjRTBGMkZFIiBmaWxsLW9wYWNpdHk9IjAuODUiLz48cmVjdCB4PSI1NDgiIHk9Ijg0IiB3aWR0aD0iNCIgaGVpZ2h0PSI0IiBmaWxsPSIjRTBGMkZFIiBmaWxsLW9wYWNpdHk9IjAuNjUiLz48cmVjdCB4PSI2NjAiIHk9IjIwIiB3aWR0aD0iNiIgaGVpZ2h0PSI2IiBmaWxsPSIjRTBGMkZFIiBmaWxsLW9wYWNpdHk9IjAuOSIvPjxyZWN0IHg9Ijc1NiIgeT0iMTE2IiB3aWR0aD0iNCIgaGVpZ2h0PSI0IiBmaWxsPSIjRTBGMkZFIiBmaWxsLW9wYWNpdHk9IjAuNTUiLz48cmVjdCB4PSI4NTIiIHk9IjUyIiB3aWR0aD0iNiIgaGVpZ2h0PSI2IiBmaWxsPSIjRTBGMkZFIiBmaWxsLW9wYWNpdHk9IjAuNyIvPjxyZWN0IHg9Ijk2NCIgeT0iMTAwIiB3aWR0aD0iNCIgaGVpZ2h0PSI0IiBmaWxsPSIjRTBGMkZFIiBmaWxsLW9wYWNpdHk9IjAuNiIvPjxyZWN0IHg9IjEwNzYiIHk9IjM2IiB3aWR0aD0iNiIgaGVpZ2h0PSI2IiBmaWxsPSIjRTBGMkZFIiBmaWxsLW9wYWNpdHk9IjAuOCIvPjxyZWN0IHg9IjExNzIiIHk9IjEzMiIgd2lkdGg9IjQiIGhlaWdodD0iNCIgZmlsbD0iI0UwRjJGRSIgZmlsbC1vcGFjaXR5PSIwLjUiLz48cmVjdCB4PSIxNDI4IiB5PSI1MiIgd2lkdGg9IjYiIGhlaWdodD0iNiIgZmlsbD0iI0UwRjJGRSIgZmlsbC1vcGFjaXR5PSIwLjg1Ii8+PHJlY3QgeD0iMTUyNCIgeT0iMTAwIiB3aWR0aD0iNiIgaGVpZ2h0PSI2IiBmaWxsPSIjRTBGMkZFIiBmaWxsLW9wYWNpdHk9IjAuNyIvPjxyZWN0IHg9Ijg0IiB5PSIxOTYiIHdpZHRoPSI0IiBoZWlnaHQ9IjQiIGZpbGw9IiNFMEYyRkUiIGZpbGwtb3BhY2l0eT0iMC40NSIvPjxyZWN0IHg9IjI5MiIgeT0iMjI4IiB3aWR0aD0iNCIgaGVpZ2h0PSI0IiBmaWxsPSIjRTBGMkZFIiBmaWxsLW9wYWNpdHk9IjAuNSIvPjxyZWN0IHg9IjUwMCIgeT0iMTgwIiB3aWR0aD0iNCIgaGVpZ2h0PSI0IiBmaWxsPSIjRTBGMkZFIiBmaWxsLW9wYWNpdHk9IjAuNDUiLz48cmVjdCB4PSI3ODgiIHk9IjIxMiIgd2lkdGg9IjQiIGhlaWdodD0iNCIgZmlsbD0iI0UwRjJGRSIgZmlsbC1vcGFjaXR5PSIwLjQiLz48cmVjdCB4PSIxMDI4IiB5PSIxOTYiIHdpZHRoPSI0IiBoZWlnaHQ9IjQiIGZpbGw9IiNFMEYyRkUiIGZpbGwtb3BhY2l0eT0iMC41Ii8+PHJlY3QgeD0iMTQ3NiIgeT0iMTk2IiB3aWR0aD0iNCIgaGVpZ2h0PSI0IiBmaWxsPSIjRTBGMkZFIiBmaWxsLW9wYWNpdHk9IjAuNiIvPjxyZWN0IHg9IjE4MCIgeT0iMjkyIiB3aWR0aD0iNCIgaGVpZ2h0PSI0IiBmaWxsPSIjRTBGMkZFIiBmaWxsLW9wYWNpdHk9IjAuMzUiLz48cmVjdCB4PSIxMzgwIiB5PSIyNzYiIHdpZHRoPSI0IiBoZWlnaHQ9IjQiIGZpbGw9IiNFMEYyRkUiIGZpbGwtb3BhY2l0eT0iMC40NSIvPjxyZWN0IHg9IjE1NTYiIHk9IjI0NCIgd2lkdGg9IjQiIGhlaWdodD0iNCIgZmlsbD0iI0UwRjJGRSIgZmlsbC1vcGFjaXR5PSIwLjU1Ii8+PHJlY3QgeD0iMzYiIHk9IjMyNCIgd2lkdGg9IjQiIGhlaWdodD0iNCIgZmlsbD0iI0UwRjJGRSIgZmlsbC1vcGFjaXR5PSIwLjQiLz48Y2lyY2xlIGN4PSIxMzEyIiBjeT0iMTEyIiByPSIxNDUiIGZpbGw9InVybCgjbWNNb29uSGFsbykiLz48cmVjdCB4PSIxMjY0IiB5PSI2NCIgd2lkdGg9Ijk2IiBoZWlnaHQ9Ijk2IiBmaWxsPSIjRjhGQUZDIiBmaWxsLW9wYWNpdHk9IjAuOTQiLz48cmVjdCB4PSIxMjgwIiB5PSI4MCIgd2lkdGg9IjMyIiBoZWlnaHQ9IjE2IiBmaWxsPSIjRTJFOEYwIiBmaWxsLW9wYWNpdHk9IjAuOSIvPjxyZWN0IHg9IjEzMTIiIHk9Ijk2IiB3aWR0aD0iMzIiIGhlaWdodD0iMzIiIGZpbGw9IiNDQkQ1RTEiIGZpbGwtb3BhY2l0eT0iMC44MiIvPjxyZWN0IHg9IjEyODAiIHk9IjEyOCIgd2lkdGg9IjMyIiBoZWlnaHQ9IjE2IiBmaWxsPSIjQ0JENUUxIiBmaWxsLW9wYWNpdHk9IjAuOCIvPjxyZWN0IHg9Ijk2IiB5PSIxNDQiIHdpZHRoPSIxOTIiIGhlaWdodD0iMzIiIGZpbGw9IiNDQkQ1RTEiIGZpbGwtb3BhY2l0eT0iMC4xNCIvPjxyZWN0IHg9IjE0NCIgeT0iMTI4IiB3aWR0aD0iOTYiIGhlaWdodD0iMTYiIGZpbGw9IiNDQkQ1RTEiIGZpbGwtb3BhY2l0eT0iMC4xNCIvPjxyZWN0IHg9IjU3NiIgeT0iMTEyIiB3aWR0aD0iMjI0IiBoZWlnaHQ9IjMyIiBmaWxsPSIjQ0JENUUxIiBmaWxsLW9wYWNpdHk9IjAuMTIiLz48cmVjdCB4PSI2NDAiIHk9Ijk2IiB3aWR0aD0iOTYiIGhlaWdodD0iMTYiIGZpbGw9IiNDQkQ1RTEiIGZpbGwtb3BhY2l0eT0iMC4xMiIvPjxyZWN0IHg9IjEwMjQiIHk9IjE3NiIgd2lkdGg9IjE3NiIgaGVpZ2h0PSIzMiIgZmlsbD0iI0NCRDVFMSIgZmlsbC1vcGFjaXR5PSIwLjExIi8+PHJlY3QgeD0iMTA3MiIgeT0iMTYwIiB3aWR0aD0iODAiIGhlaWdodD0iMTYiIGZpbGw9IiNDQkQ1RTEiIGZpbGwtb3BhY2l0eT0iMC4xMSIvPjxyZWN0IHg9IjI1NiIgeT0iMzA0IiB3aWR0aD0iMTYwIiBoZWlnaHQ9IjE2IiBmaWxsPSIjQ0JENUUxIiBmaWxsLW9wYWNpdHk9IjAuMDkiLz48cmVjdCB4PSI4MzIiIHk9IjI3MiIgd2lkdGg9IjIwOCIgaGVpZ2h0PSIxNiIgZmlsbD0iI0NCRDVFMSIgZmlsbC1vcGFjaXR5PSIwLjA4Ii8+PHJlY3QgeD0iMTM3NiIgeT0iMjU2IiB3aWR0aD0iMTc2IiBoZWlnaHQ9IjMyIiBmaWxsPSIjQ0JENUUxIiBmaWxsLW9wYWNpdHk9IjAuMTIiLz48cmVjdCB4PSIwIiB5PSI0OTYiIHdpZHRoPSIyNTYiIGhlaWdodD0iMTkyIiBmaWxsPSIjMTYzNTVGIiBmaWxsLW9wYWNpdHk9IjAuNjIiLz48cmVjdCB4PSIwIiB5PSI0OTYiIHdpZHRoPSIyNTYiIGhlaWdodD0iMTYiIGZpbGw9IiMyQTVFNTYiIGZpbGwtb3BhY2l0eT0iMC40OCIvPjxyZWN0IHg9IjY0IiB5PSI0NDgiIHdpZHRoPSIxNDQiIGhlaWdodD0iNDgiIGZpbGw9IiMxNjM1NUYiIGZpbGwtb3BhY2l0eT0iMC42MiIvPjxyZWN0IHg9IjY0IiB5PSI0NDgiIHdpZHRoPSIxNDQiIGhlaWdodD0iMTYiIGZpbGw9IiMyQTVFNTYiIGZpbGwtb3BhY2l0eT0iMC40OCIvPjxyZWN0IHg9IjI4OCIgeT0iNTQ0IiB3aWR0aD0iMjg4IiBoZWlnaHQ9IjE0NCIgZmlsbD0iIzE2MzU1RiIgZmlsbC1vcGFjaXR5PSIwLjYyIi8+PHJlY3QgeD0iMjg4IiB5PSI1NDQiIHdpZHRoPSIyODgiIGhlaWdodD0iMTYiIGZpbGw9IiMyQTVFNTYiIGZpbGwtb3BhY2l0eT0iMC40OCIvPjxyZWN0IHg9IjM2OCIgeT0iNDk2IiB3aWR0aD0iMTI4IiBoZWlnaHQ9IjQ4IiBmaWxsPSIjMTYzNTVGIiBmaWxsLW9wYWNpdHk9IjAuNjIiLz48cmVjdCB4PSIzNjgiIHk9IjQ5NiIgd2lkdGg9IjEyOCIgaGVpZ2h0PSIxNiIgZmlsbD0iIzJBNUU1NiIgZmlsbC1vcGFjaXR5PSIwLjQ4Ii8+PHJlY3QgeD0iNjcyIiB5PSI1NjAiIHdpZHRoPSIzMjAiIGhlaWdodD0iMTI4IiBmaWxsPSIjMTYzNTVGIiBmaWxsLW9wYWNpdHk9IjAuNjIiLz48cmVjdCB4PSI2NzIiIHk9IjU2MCIgd2lkdGg9IjMyMCIgaGVpZ2h0PSIxNiIgZmlsbD0iIzJBNUU1NiIgZmlsbC1vcGFjaXR5PSIwLjQ4Ii8+PHJlY3QgeD0iNzY4IiB5PSI1MTIiIHdpZHRoPSIxNDQiIGhlaWdodD0iNDgiIGZpbGw9IiMxNjM1NUYiIGZpbGwtb3BhY2l0eT0iMC42MiIvPjxyZWN0IHg9Ijc2OCIgeT0iNTEyIiB3aWR0aD0iMTQ0IiBoZWlnaHQ9IjE2IiBmaWxsPSIjMkE1RTU2IiBmaWxsLW9wYWNpdHk9IjAuNDgiLz48cmVjdCB4PSIxMDU2IiB5PSI1MjgiIHdpZHRoPSIyNTYiIGhlaWdodD0iMTYwIiBmaWxsPSIjMTYzNTVGIiBmaWxsLW9wYWNpdHk9IjAuNjIiLz48cmVjdCB4PSIxMDU2IiB5PSI1MjgiIHdpZHRoPSIyNTYiIGhlaWdodD0iMTYiIGZpbGw9IiMyQTVFNTYiIGZpbGwtb3BhY2l0eT0iMC40OCIvPjxyZWN0IHg9IjExMzYiIHk9IjQ4MCIgd2lkdGg9IjEyOCIgaGVpZ2h0PSI0OCIgZmlsbD0iIzE2MzU1RiIgZmlsbC1vcGFjaXR5PSIwLjYyIi8+PHJlY3QgeD0iMTEzNiIgeT0iNDgwIiB3aWR0aD0iMTI4IiBoZWlnaHQ9IjE2IiBmaWxsPSIjMkE1RTU2IiBmaWxsLW9wYWNpdHk9IjAuNDgiLz48cmVjdCB4PSIxMzEyIiB5PSI0NjQiIHdpZHRoPSIyODgiIGhlaWdodD0iMjI0IiBmaWxsPSIjMTYzNTVGIiBmaWxsLW9wYWNpdHk9IjAuNjIiLz48cmVjdCB4PSIxMzEyIiB5PSI0NjQiIHdpZHRoPSIyODgiIGhlaWdodD0iMTYiIGZpbGw9IiMyQTVFNTYiIGZpbGwtb3BhY2l0eT0iMC40OCIvPjxyZWN0IHg9IjEzOTIiIHk9IjQxNiIgd2lkdGg9IjE0NCIgaGVpZ2h0PSI0OCIgZmlsbD0iIzE2MzU1RiIgZmlsbC1vcGFjaXR5PSIwLjYyIi8+PHJlY3QgeD0iMTM5MiIgeT0iNDE2IiB3aWR0aD0iMTQ0IiBoZWlnaHQ9IjE2IiBmaWxsPSIjMkE1RTU2IiBmaWxsLW9wYWNpdHk9IjAuNDgiLz48cmVjdCB4PSIwIiB5PSI1NDQiIHdpZHRoPSIxOTIiIGhlaWdodD0iMTQ0IiBmaWxsPSIjMUIzRDRBIiBmaWxsLW9wYWNpdHk9IjAuNzIiLz48cmVjdCB4PSIwIiB5PSI1NDQiIHdpZHRoPSIxOTIiIGhlaWdodD0iMTYiIGZpbGw9IiMzNTZFNDIiIGZpbGwtb3BhY2l0eT0iMC41NSIvPjxyZWN0IHg9IjE5MiIgeT0iNTc2IiB3aWR0aD0iMjI0IiBoZWlnaHQ9IjExMiIgZmlsbD0iIzFCM0Q0QSIgZmlsbC1vcGFjaXR5PSIwLjcyIi8+PHJlY3QgeD0iMTkyIiB5PSI1NzYiIHdpZHRoPSIyMjQiIGhlaWdodD0iMTYiIGZpbGw9IiMzNTZFNDIiIGZpbGwtb3BhY2l0eT0iMC41NSIvPjxyZWN0IHg9IjU0NCIgeT0iNjA4IiB3aWR0aD0iMjU2IiBoZWlnaHQ9IjgwIiBmaWxsPSIjMUIzRDRBIiBmaWxsLW9wYWNpdHk9IjAuNzIiLz48cmVjdCB4PSI1NDQiIHk9IjYwOCIgd2lkdGg9IjI1NiIgaGVpZ2h0PSIxNiIgZmlsbD0iIzM1NkU0MiIgZmlsbC1vcGFjaXR5PSIwLjU1Ii8+PHJlY3QgeD0iOTYwIiB5PSI1OTIiIHdpZHRoPSIyNDAiIGhlaWdodD0iOTYiIGZpbGw9IiMxQjNENEEiIGZpbGwtb3BhY2l0eT0iMC43MiIvPjxyZWN0IHg9Ijk2MCIgeT0iNTkyIiB3aWR0aD0iMjQwIiBoZWlnaHQ9IjE2IiBmaWxsPSIjMzU2RTQyIiBmaWxsLW9wYWNpdHk9IjAuNTUiLz48cmVjdCB4PSIxMjAwIiB5PSI1NDQiIHdpZHRoPSI0MDAiIGhlaWdodD0iMTQ0IiBmaWxsPSIjMUIzRDRBIiBmaWxsLW9wYWNpdHk9IjAuNzIiLz48cmVjdCB4PSIxMjAwIiB5PSI1NDQiIHdpZHRoPSI0MDAiIGhlaWdodD0iMTYiIGZpbGw9IiMzNTZFNDIiIGZpbGwtb3BhY2l0eT0iMC41NSIvPjxyZWN0IHg9IjMyIiB5PSI1MTIiIHdpZHRoPSI5NiIgaGVpZ2h0PSI2NCIgZmlsbD0iIzdDNTIzMCIvPjxyZWN0IHg9IjMyIiB5PSI1MTIiIHdpZHRoPSIxNiIgaGVpZ2h0PSI2NCIgZmlsbD0iIzVBMzgxRCIvPjxyZWN0IHg9IjExMiIgeT0iNTEyIiB3aWR0aD0iMTYiIGhlaWdodD0iNjQiIGZpbGw9IiM1QTM4MUQiLz48cmVjdCB4PSIxNiIgeT0iNDk2IiB3aWR0aD0iMTI4IiBoZWlnaHQ9IjE2IiBmaWxsPSIjNEUzNDJFIi8+PHJlY3QgeD0iMzIiIHk9IjQ4MCIgd2lkdGg9Ijk2IiBoZWlnaHQ9IjE2IiBmaWxsPSIjM0UyNzIzIi8+PHJlY3QgeD0iNDgiIHk9IjQ2NCIgd2lkdGg9IjY0IiBoZWlnaHQ9IjE2IiBmaWxsPSIjM0UyNzIzIi8+PGNpcmNsZSBjeD0iODguMCIgY3k9IjU0NCIgcj0iNDIiIGZpbGw9InVybCgjbWNUb3JjaEhhbG8pIi8+PHJlY3QgeD0iNDgiIHk9IjUyOCIgd2lkdGg9IjMyIiBoZWlnaHQ9IjMyIiBmaWxsPSIjRkRFMDQ3IiBmaWxsLW9wYWNpdHk9IjAuOSIvPjxyZWN0IHg9IjYyIiB5PSI1MjgiIHdpZHRoPSI0IiBoZWlnaHQ9IjMyIiBmaWxsPSIjN0M1MjMwIi8+PHJlY3QgeD0iNDgiIHk9IjU0MiIgd2lkdGg9IjMyIiBoZWlnaHQ9IjQiIGZpbGw9IiM3QzUyMzAiLz48cmVjdCB4PSI4MCIgeT0iNTQ0IiB3aWR0aD0iMTYiIGhlaWdodD0iMzIiIGZpbGw9IiM0QTJFMTciLz48cmVjdCB4PSIxNzYiIHk9IjUxMiIgd2lkdGg9IjE2IiBoZWlnaHQ9IjgwIiBmaWxsPSIjNkI0NDIzIi8+PHJlY3QgeD0iMTgxIiB5PSI1MTIiIHdpZHRoPSI1IiBoZWlnaHQ9IjgwIiBmaWxsPSIjNTIzMTE3Ii8+PHJlY3QgeD0iMTYwIiB5PSI0ODAiIHdpZHRoPSI0OCIgaGVpZ2h0PSIxNiIgZmlsbD0iIzM4ODIyRCIvPjxyZWN0IHg9IjE0NCIgeT0iNDk2IiB3aWR0aD0iODAiIGhlaWdodD0iMzIiIGZpbGw9IiMyQTY2MjQiLz48cmVjdCB4PSIxNjAiIHk9IjQ5NiIgd2lkdGg9IjQ4IiBoZWlnaHQ9IjE2IiBmaWxsPSIjNERBMTNCIi8+PHJlY3QgeD0iMTQ0IiB5PSI1MTIiIHdpZHRoPSIzMiIgaGVpZ2h0PSIxNiIgZmlsbD0iIzM4ODIyRCIvPjxyZWN0IHg9IjE5MiIgeT0iNTEyIiB3aWR0aD0iMTYiIGhlaWdodD0iMTYiIGZpbGw9IiM0REExM0IiLz48cmVjdCB4PSIxNjAiIHk9IjQ4MCIgd2lkdGg9IjE2IiBoZWlnaHQ9IjE2IiBmaWxsPSIjN0FEOTVCIiBmaWxsLW9wYWNpdHk9IjAuNjgiLz48cmVjdCB4PSIyODgiIHk9IjU2MCIgd2lkdGg9IjE2IiBoZWlnaHQ9IjY0IiBmaWxsPSIjRTJFOEYwIi8+PHJlY3QgeD0iMjkwIiB5PSI1NjQiIHdpZHRoPSI2IiBoZWlnaHQ9IjMiIGZpbGw9IiMzMzQxNTUiLz48cmVjdCB4PSIyOTciIHk9IjU3MCIgd2lkdGg9IjUiIGhlaWdodD0iMyIgZmlsbD0iIzQ3NTU2OSIvPjxyZWN0IHg9IjI5MCIgeT0iNTgwIiB3aWR0aD0iNiIgaGVpZ2h0PSIzIiBmaWxsPSIjMzM0MTU1Ii8+PHJlY3QgeD0iMjk3IiB5PSI1ODYiIHdpZHRoPSI1IiBoZWlnaHQ9IjMiIGZpbGw9IiM0NzU1NjkiLz48cmVjdCB4PSIyOTAiIHk9IjU5NiIgd2lkdGg9IjYiIGhlaWdodD0iMyIgZmlsbD0iIzMzNDE1NSIvPjxyZWN0IHg9IjI5NyIgeT0iNjAyIiB3aWR0aD0iNSIgaGVpZ2h0PSIzIiBmaWxsPSIjNDc1NTY5Ii8+PHJlY3QgeD0iMjkwIiB5PSI2MTIiIHdpZHRoPSI2IiBoZWlnaHQ9IjMiIGZpbGw9IiMzMzQxNTUiLz48cmVjdCB4PSIyOTciIHk9IjYxOCIgd2lkdGg9IjUiIGhlaWdodD0iMyIgZmlsbD0iIzQ3NTU2OSIvPjxyZWN0IHg9IjI3MiIgeT0iNTI4IiB3aWR0aD0iNDgiIGhlaWdodD0iMTYiIGZpbGw9IiM0Q0E4NDQiLz48cmVjdCB4PSIyNTYiIHk9IjU0NCIgd2lkdGg9IjgwIiBoZWlnaHQ9IjMyIiBmaWxsPSIjM0E4RjM2Ii8+PHJlY3QgeD0iMjcyIiB5PSI1NDQiIHdpZHRoPSI0OCIgaGVpZ2h0PSIxNiIgZmlsbD0iIzY2QzI1NSIvPjxyZWN0IHg9IjI1NiIgeT0iNTYwIiB3aWR0aD0iMzIiIGhlaWdodD0iMTYiIGZpbGw9IiM0Q0E4NDQiLz48cmVjdCB4PSIzMDQiIHk9IjU2MCIgd2lkdGg9IjE2IiBoZWlnaHQ9IjE2IiBmaWxsPSIjNjZDMjU1Ii8+PHJlY3QgeD0iMjcyIiB5PSI1MjgiIHdpZHRoPSIxNiIgaGVpZ2h0PSIxNiIgZmlsbD0iIzdBRDk1QiIgZmlsbC1vcGFjaXR5PSIwLjY4Ii8+PHJlY3QgeD0iODAwIiB5PSI1OTIiIHdpZHRoPSIxNiIgaGVpZ2h0PSI2NCIgZmlsbD0iIzZCNDQyMyIvPjxyZWN0IHg9IjgwNSIgeT0iNTkyIiB3aWR0aD0iNSIgaGVpZ2h0PSI2NCIgZmlsbD0iIzUyMzExNyIvPjxyZWN0IHg9Ijc4NCIgeT0iNTYwIiB3aWR0aD0iNDgiIGhlaWdodD0iMTYiIGZpbGw9IiMzODgyMkQiLz48cmVjdCB4PSI3NjgiIHk9IjU3NiIgd2lkdGg9IjgwIiBoZWlnaHQ9IjMyIiBmaWxsPSIjMkE2NjI0Ii8+PHJlY3QgeD0iNzg0IiB5PSI1NzYiIHdpZHRoPSI0OCIgaGVpZ2h0PSIxNiIgZmlsbD0iIzREQTEzQiIvPjxyZWN0IHg9Ijc2OCIgeT0iNTkyIiB3aWR0aD0iMzIiIGhlaWdodD0iMTYiIGZpbGw9IiMzODgyMkQiLz48cmVjdCB4PSI4MTYiIHk9IjU5MiIgd2lkdGg9IjE2IiBoZWlnaHQ9IjE2IiBmaWxsPSIjNERBMTNCIi8+PHJlY3QgeD0iNzg0IiB5PSI1NjAiIHdpZHRoPSIxNiIgaGVpZ2h0PSIxNiIgZmlsbD0iIzdBRDk1QiIgZmlsbC1vcGFjaXR5PSIwLjY4Ii8+PHJlY3QgeD0iMTMxMiIgeT0iNTI4IiB3aWR0aD0iMTYiIGhlaWdodD0iODAiIGZpbGw9IiNFMkU4RjAiLz48cmVjdCB4PSIxMzE0IiB5PSI1MzIiIHdpZHRoPSI2IiBoZWlnaHQ9IjMiIGZpbGw9IiMzMzQxNTUiLz48cmVjdCB4PSIxMzIxIiB5PSI1MzgiIHdpZHRoPSI1IiBoZWlnaHQ9IjMiIGZpbGw9IiM0NzU1NjkiLz48cmVjdCB4PSIxMzE0IiB5PSI1NDgiIHdpZHRoPSI2IiBoZWlnaHQ9IjMiIGZpbGw9IiMzMzQxNTUiLz48cmVjdCB4PSIxMzIxIiB5PSI1NTQiIHdpZHRoPSI1IiBoZWlnaHQ9IjMiIGZpbGw9IiM0NzU1NjkiLz48cmVjdCB4PSIxMzE0IiB5PSI1NjQiIHdpZHRoPSI2IiBoZWlnaHQ9IjMiIGZpbGw9IiMzMzQxNTUiLz48cmVjdCB4PSIxMzIxIiB5PSI1NzAiIHdpZHRoPSI1IiBoZWlnaHQ9IjMiIGZpbGw9IiM0NzU1NjkiLz48cmVjdCB4PSIxMzE0IiB5PSI1ODAiIHdpZHRoPSI2IiBoZWlnaHQ9IjMiIGZpbGw9IiMzMzQxNTUiLz48cmVjdCB4PSIxMzIxIiB5PSI1ODYiIHdpZHRoPSI1IiBoZWlnaHQ9IjMiIGZpbGw9IiM0NzU1NjkiLz48cmVjdCB4PSIxMzE0IiB5PSI1OTYiIHdpZHRoPSI2IiBoZWlnaHQ9IjMiIGZpbGw9IiMzMzQxNTUiLz48cmVjdCB4PSIxMzIxIiB5PSI2MDIiIHdpZHRoPSI1IiBoZWlnaHQ9IjMiIGZpbGw9IiM0NzU1NjkiLz48cmVjdCB4PSIxMjk2IiB5PSI0OTYiIHdpZHRoPSI0OCIgaGVpZ2h0PSIxNiIgZmlsbD0iIzRDQTg0NCIvPjxyZWN0IHg9IjEyODAiIHk9IjUxMiIgd2lkdGg9IjgwIiBoZWlnaHQ9IjMyIiBmaWxsPSIjM0E4RjM2Ii8+PHJlY3QgeD0iMTI5NiIgeT0iNTEyIiB3aWR0aD0iNDgiIGhlaWdodD0iMTYiIGZpbGw9IiM2NkMyNTUiLz48cmVjdCB4PSIxMjgwIiB5PSI1MjgiIHdpZHRoPSIzMiIgaGVpZ2h0PSIxNiIgZmlsbD0iIzRDQTg0NCIvPjxyZWN0IHg9IjEzMjgiIHk9IjUyOCIgd2lkdGg9IjE2IiBoZWlnaHQ9IjE2IiBmaWxsPSIjNjZDMjU1Ii8+PHJlY3QgeD0iMTI5NiIgeT0iNDk2IiB3aWR0aD0iMTYiIGhlaWdodD0iMTYiIGZpbGw9IiM3QUQ5NUIiIGZpbGwtb3BhY2l0eT0iMC42OCIvPjxyZWN0IHg9IjE0NDAiIHk9IjQ5NiIgd2lkdGg9IjE2IiBoZWlnaHQ9IjgwIiBmaWxsPSIjNkI0NDIzIi8+PHJlY3QgeD0iMTQ0NSIgeT0iNDk2IiB3aWR0aD0iNSIgaGVpZ2h0PSI4MCIgZmlsbD0iIzUyMzExNyIvPjxyZWN0IHg9IjE0MjQiIHk9IjQ2NCIgd2lkdGg9IjQ4IiBoZWlnaHQ9IjE2IiBmaWxsPSIjMzg4MjJEIi8+PHJlY3QgeD0iMTQwOCIgeT0iNDgwIiB3aWR0aD0iODAiIGhlaWdodD0iMzIiIGZpbGw9IiMyQTY2MjQiLz48cmVjdCB4PSIxNDI0IiB5PSI0ODAiIHdpZHRoPSI0OCIgaGVpZ2h0PSIxNiIgZmlsbD0iIzREQTEzQiIvPjxyZWN0IHg9IjE0MDgiIHk9IjQ5NiIgd2lkdGg9IjMyIiBoZWlnaHQ9IjE2IiBmaWxsPSIjMzg4MjJEIi8+PHJlY3QgeD0iMTQ1NiIgeT0iNDk2IiB3aWR0aD0iMTYiIGhlaWdodD0iMTYiIGZpbGw9IiM0REExM0IiLz48cmVjdCB4PSIxNDI0IiB5PSI0NjQiIHdpZHRoPSIxNiIgaGVpZ2h0PSIxNiIgZmlsbD0iIzdBRDk1QiIgZmlsbC1vcGFjaXR5PSIwLjY4Ii8+PHJlY3QgeD0iMTUzNiIgeT0iNDk2IiB3aWR0aD0iMTYiIGhlaWdodD0iNjQiIGZpbGw9IiM2QjQ0MjMiLz48cmVjdCB4PSIxNTQxIiB5PSI0OTYiIHdpZHRoPSI1IiBoZWlnaHQ9IjY0IiBmaWxsPSIjNTIzMTE3Ii8+PHJlY3QgeD0iMTUyMCIgeT0iNDY0IiB3aWR0aD0iNDgiIGhlaWdodD0iMTYiIGZpbGw9IiMzODgyMkQiLz48cmVjdCB4PSIxNTA0IiB5PSI0ODAiIHdpZHRoPSI4MCIgaGVpZ2h0PSIzMiIgZmlsbD0iIzJBNjYyNCIvPjxyZWN0IHg9IjE1MjAiIHk9IjQ4MCIgd2lkdGg9IjQ4IiBoZWlnaHQ9IjE2IiBmaWxsPSIjNERBMTNCIi8+PHJlY3QgeD0iMTUwNCIgeT0iNDk2IiB3aWR0aD0iMzIiIGhlaWdodD0iMTYiIGZpbGw9IiMzODgyMkQiLz48cmVjdCB4PSIxNTUyIiB5PSI0OTYiIHdpZHRoPSIxNiIgaGVpZ2h0PSIxNiIgZmlsbD0iIzREQTEzQiIvPjxyZWN0IHg9IjE1MjAiIHk9IjQ2NCIgd2lkdGg9IjE2IiBoZWlnaHQ9IjE2IiBmaWxsPSIjN0FEOTVCIiBmaWxsLW9wYWNpdHk9IjAuNjgiLz48Y2lyY2xlIGN4PSIxNTIiIGN5PSI1NjgiIHI9IjQyIiBmaWxsPSJ1cmwoI21jVG9yY2hIYWxvKSIvPjxyZWN0IHg9IjE0OSIgeT0iNTczIiB3aWR0aD0iNiIgaGVpZ2h0PSIxOSIgZmlsbD0iIzdDNTYzOCIvPjxyZWN0IHg9IjE0OSIgeT0iNTY2IiB3aWR0aD0iNiIgaGVpZ2h0PSI4IiBmaWxsPSIjRkRFMDQ3Ii8+PHJlY3QgeD0iMTUwIiB5PSI1NjkiIHdpZHRoPSI0IiBoZWlnaHQ9IjQiIGZpbGw9IiNGOTczMTYiLz48Y2lyY2xlIGN4PSI0MDgiIGN5PSI2MzIiIHI9IjQyIiBmaWxsPSJ1cmwoI21jVG9yY2hIYWxvKSIvPjxyZWN0IHg9IjQwNSIgeT0iNjM3IiB3aWR0aD0iNiIgaGVpZ2h0PSIxOSIgZmlsbD0iIzdDNTYzOCIvPjxyZWN0IHg9IjQwNSIgeT0iNjMwIiB3aWR0aD0iNiIgaGVpZ2h0PSI4IiBmaWxsPSIjRkRFMDQ3Ii8+PHJlY3QgeD0iNDA2IiB5PSI2MzMiIHdpZHRoPSI0IiBoZWlnaHQ9IjQiIGZpbGw9IiNGOTczMTYiLz48Y2lyY2xlIGN4PSI4NzIiIGN5PSI2MzIiIHI9IjQyIiBmaWxsPSJ1cmwoI21jVG9yY2hIYWxvKSIvPjxyZWN0IHg9Ijg2OSIgeT0iNjM3IiB3aWR0aD0iNiIgaGVpZ2h0PSIxOSIgZmlsbD0iIzdDNTYzOCIvPjxyZWN0IHg9Ijg2OSIgeT0iNjMwIiB3aWR0aD0iNiIgaGVpZ2h0PSI4IiBmaWxsPSIjRkRFMDQ3Ii8+PHJlY3QgeD0iODcwIiB5PSI2MzMiIHdpZHRoPSI0IiBoZWlnaHQ9IjQiIGZpbGw9IiNGOTczMTYiLz48Y2lyY2xlIGN4PSIxMjQwIiBjeT0iNjE2IiByPSI0MiIgZmlsbD0idXJsKCNtY1RvcmNoSGFsbykiLz48cmVjdCB4PSIxMjM3IiB5PSI2MjEiIHdpZHRoPSI2IiBoZWlnaHQ9IjE5IiBmaWxsPSIjN0M1NjM4Ii8+PHJlY3QgeD0iMTIzNyIgeT0iNjE0IiB3aWR0aD0iNiIgaGVpZ2h0PSI4IiBmaWxsPSIjRkRFMDQ3Ii8+PHJlY3QgeD0iMTIzOCIgeT0iNjE3IiB3aWR0aD0iNCIgaGVpZ2h0PSI0IiBmaWxsPSIjRjk3MzE2Ii8+PGNpcmNsZSBjeD0iMTQwMCIgY3k9IjU1MiIgcj0iNDIiIGZpbGw9InVybCgjbWNUb3JjaEhhbG8pIi8+PHJlY3QgeD0iMTM5NyIgeT0iNTU3IiB3aWR0aD0iNiIgaGVpZ2h0PSIxOSIgZmlsbD0iIzdDNTYzOCIvPjxyZWN0IHg9IjEzOTciIHk9IjU1MCIgd2lkdGg9IjYiIGhlaWdodD0iOCIgZmlsbD0iI0ZERTA0NyIvPjxyZWN0IHg9IjEzOTgiIHk9IjU1MyIgd2lkdGg9IjQiIGhlaWdodD0iNCIgZmlsbD0iI0Y5NzMxNiIvPjxyZWN0IHg9IjI0MCIgeT0iNjA4IiB3aWR0aD0iMTYiIGhlaWdodD0iMTYiIGZpbGw9IiMzREEzMzYiLz48cmVjdCB4PSIyNTYiIHk9IjYwOCIgd2lkdGg9IjE2IiBoZWlnaHQ9IjE2IiBmaWxsPSIjMkY4NDI5Ii8+PHJlY3QgeD0iMjQwIiB5PSI1NzYiIHdpZHRoPSIzMiIgaGVpZ2h0PSIzMiIgZmlsbD0iIzRBQzQ0MSIvPjxyZWN0IHg9IjI0MCIgeT0iNTQ0IiB3aWR0aD0iMzIiIGhlaWdodD0iMzIiIGZpbGw9IiM1N0Q0NEMiLz48cmVjdCB4PSIyNDUiIHk9IjU1MCIgd2lkdGg9IjciIGhlaWdodD0iNyIgZmlsbD0iIzBCMTIyMiIvPjxyZWN0IHg9IjI2MCIgeT0iNTUwIiB3aWR0aD0iNyIgaGVpZ2h0PSI3IiBmaWxsPSIjMEIxMjIyIi8+PHJlY3QgeD0iMjUyIiB5PSI1NTciIHdpZHRoPSI4IiBoZWlnaHQ9IjYiIGZpbGw9IiMwQjEyMjIiLz48cmVjdCB4PSIyNDgiIHk9IjU2MSIgd2lkdGg9IjUiIGhlaWdodD0iOSIgZmlsbD0iIzBCMTIyMiIvPjxyZWN0IHg9IjI1OSIgeT0iNTYxIiB3aWR0aD0iNSIgaGVpZ2h0PSI5IiBmaWxsPSIjMEIxMjIyIi8+PHJlY3QgeD0iMTM0NCIgeT0iNTkyIiB3aWR0aD0iMTYiIGhlaWdodD0iMTYiIGZpbGw9IiNENkJGQTgiLz48cmVjdCB4PSIxMzc2IiB5PSI1OTIiIHdpZHRoPSIxNiIgaGVpZ2h0PSIxNiIgZmlsbD0iI0M0QTg4RCIvPjxyZWN0IHg9IjEzNDQiIHk9IjU2MCIgd2lkdGg9IjQ4IiBoZWlnaHQ9IjMyIiBmaWxsPSIjRjFGNUY5Ii8+PHJlY3QgeD0iMTM2MCIgeT0iNTYwIiB3aWR0aD0iMTYiIGhlaWdodD0iMTYiIGZpbGw9IiNFMkU4RjAiLz48cmVjdCB4PSIxMzI4IiB5PSI1NjAiIHdpZHRoPSIxNiIgaGVpZ2h0PSIxNiIgZmlsbD0iI0U3Q0JCNSIvPjxyZWN0IHg9IjEzMzEiIHk9IjU2NCIgd2lkdGg9IjQiIGhlaWdodD0iNCIgZmlsbD0iIzBGMTcyQSIvPjxyZWN0IHg9IjEzMzciIHk9IjU2NCIgd2lkdGg9IjQiIGhlaWdodD0iNCIgZmlsbD0iIzBGMTcyQSIvPjxyZWN0IHg9IjExODgiIHk9IjU1NCIgd2lkdGg9IjEwIiBoZWlnaHQ9IjYiIGZpbGw9IiNFMEYyRkUiIGZpbGwtb3BhY2l0eT0iMC43OCIvPjxyZWN0IHg9IjExODQiIHk9IjU2MCIgd2lkdGg9IjIyIiBoZWlnaHQ9IjEyIiBmaWxsPSIjRkFDQzE1Ii8+PHJlY3QgeD0iMTE5MCIgeT0iNTYwIiB3aWR0aD0iNCIgaGVpZ2h0PSIxMiIgZmlsbD0iIzFFMjkzQiIvPjxyZWN0IHg9IjExOTgiIHk9IjU2MCIgd2lkdGg9IjQiIGhlaWdodD0iMTIiIGZpbGw9IiMxRTI5M0IiLz48cmVjdCB4PSIxMTg1IiB5PSI1NjMiIHdpZHRoPSIzIiBoZWlnaHQ9IjQiIGZpbGw9IiMzOEJERjgiLz48cmVjdCB4PSIyMTQiIHk9IjU4NCIgd2lkdGg9IjQiIGhlaWdodD0iOCIgZmlsbD0iIzNGOEYyOSIvPjxyZWN0IHg9IjIxMiIgeT0iNTc5IiB3aWR0aD0iOCIgaGVpZ2h0PSI2IiBmaWxsPSIjRUY0NDQ0Ii8+PHJlY3QgeD0iMjE0IiB5PSI1NzciIHdpZHRoPSI0IiBoZWlnaHQ9IjMiIGZpbGw9IiNFRjQ0NDQiLz48cmVjdCB4PSIzMjYiIHk9IjYxNiIgd2lkdGg9IjQiIGhlaWdodD0iOCIgZmlsbD0iIzNGOEYyOSIvPjxyZWN0IHg9IjMyNCIgeT0iNjExIiB3aWR0aD0iOCIgaGVpZ2h0PSI2IiBmaWxsPSIjRkFDQzE1Ii8+PHJlY3QgeD0iMzI2IiB5PSI2MDkiIHdpZHRoPSI0IiBoZWlnaHQ9IjMiIGZpbGw9IiNGQUNDMTUiLz48cmVjdCB4PSI0MzgiIHk9IjY0OCIgd2lkdGg9IjQiIGhlaWdodD0iOCIgZmlsbD0iIzNGOEYyOSIvPjxyZWN0IHg9IjQzNiIgeT0iNjQzIiB3aWR0aD0iOCIgaGVpZ2h0PSI2IiBmaWxsPSIjMzhCREY4Ii8+PHJlY3QgeD0iNDM4IiB5PSI2NDEiIHdpZHRoPSI0IiBoZWlnaHQ9IjMiIGZpbGw9IiMzOEJERjgiLz48cmVjdCB4PSI1NjYiIHk9IjY2NCIgd2lkdGg9IjQiIGhlaWdodD0iOCIgZmlsbD0iIzNGOEYyOSIvPjxyZWN0IHg9IjU2NCIgeT0iNjU5IiB3aWR0aD0iOCIgaGVpZ2h0PSI2IiBmaWxsPSIjRUY0NDQ0Ii8+PHJlY3QgeD0iNTY2IiB5PSI2NTciIHdpZHRoPSI0IiBoZWlnaHQ9IjMiIGZpbGw9IiNFRjQ0NDQiLz48cmVjdCB4PSI3NDIiIHk9IjY0OCIgd2lkdGg9IjQiIGhlaWdodD0iOCIgZmlsbD0iIzNGOEYyOSIvPjxyZWN0IHg9Ijc0MCIgeT0iNjQzIiB3aWR0aD0iOCIgaGVpZ2h0PSI2IiBmaWxsPSIjRkFDQzE1Ii8+PHJlY3QgeD0iNzQyIiB5PSI2NDEiIHdpZHRoPSI0IiBoZWlnaHQ9IjMiIGZpbGw9IiNGQUNDMTUiLz48cmVjdCB4PSI5MzQiIHk9IjY2NCIgd2lkdGg9IjQiIGhlaWdodD0iOCIgZmlsbD0iIzNGOEYyOSIvPjxyZWN0IHg9IjkzMiIgeT0iNjU5IiB3aWR0aD0iOCIgaGVpZ2h0PSI2IiBmaWxsPSIjMzhCREY4Ii8+PHJlY3QgeD0iOTM0IiB5PSI2NTciIHdpZHRoPSI0IiBoZWlnaHQ9IjMiIGZpbGw9IiMzOEJERjgiLz48cmVjdCB4PSIxMTEwIiB5PSI2NjQiIHdpZHRoPSI0IiBoZWlnaHQ9IjgiIGZpbGw9IiMzRjhGMjkiLz48cmVjdCB4PSIxMTA4IiB5PSI2NTkiIHdpZHRoPSI4IiBoZWlnaHQ9IjYiIGZpbGw9IiNFRjQ0NDQiLz48cmVjdCB4PSIxMTEwIiB5PSI2NTciIHdpZHRoPSI0IiBoZWlnaHQ9IjMiIGZpbGw9IiNFRjQ0NDQiLz48cmVjdCB4PSIxMjA2IiB5PSI2MzIiIHdpZHRoPSI0IiBoZWlnaHQ9IjgiIGZpbGw9IiMzRjhGMjkiLz48cmVjdCB4PSIxMjA0IiB5PSI2MjciIHdpZHRoPSI4IiBoZWlnaHQ9IjYiIGZpbGw9IiNGQUNDMTUiLz48cmVjdCB4PSIxMjA2IiB5PSI2MjUiIHdpZHRoPSI0IiBoZWlnaHQ9IjMiIGZpbGw9IiNGQUNDMTUiLz48cmVjdCB4PSIxMzAyIiB5PSI2MDAiIHdpZHRoPSI0IiBoZWlnaHQ9IjgiIGZpbGw9IiMzRjhGMjkiLz48cmVjdCB4PSIxMzAwIiB5PSI1OTUiIHdpZHRoPSI4IiBoZWlnaHQ9IjYiIGZpbGw9IiNFRjQ0NDQiLz48cmVjdCB4PSIxMzAyIiB5PSI1OTMiIHdpZHRoPSI0IiBoZWlnaHQ9IjMiIGZpbGw9IiNFRjQ0NDQiLz48cmVjdCB4PSIxNDk0IiB5PSI1NjgiIHdpZHRoPSI0IiBoZWlnaHQ9IjgiIGZpbGw9IiMzRjhGMjkiLz48cmVjdCB4PSIxNDkyIiB5PSI1NjMiIHdpZHRoPSI4IiBoZWlnaHQ9IjYiIGZpbGw9IiNGQUNDMTUiLz48cmVjdCB4PSIxNDk0IiB5PSI1NjEiIHdpZHRoPSI0IiBoZWlnaHQ9IjMiIGZpbGw9IiNGQUNDMTUiLz48cmVjdCB4PSIxNyIgeT0iNTY3IiB3aWR0aD0iNCIgaGVpZ2h0PSI5IiBmaWxsPSIjNTJBNDM0Ii8+PHJlY3QgeD0iMjIiIHk9IjU2NCIgd2lkdGg9IjQiIGhlaWdodD0iMTIiIGZpbGw9IiM2OEJDNDQiLz48cmVjdCB4PSIyNyIgeT0iNTY4IiB3aWR0aD0iMyIgaGVpZ2h0PSI4IiBmaWxsPSIjM0Q4NTI2Ii8+PHJlY3QgeD0iMTYxIiB5PSI1ODMiIHdpZHRoPSI0IiBoZWlnaHQ9IjkiIGZpbGw9IiM1MkE0MzQiLz48cmVjdCB4PSIxNjYiIHk9IjU4MCIgd2lkdGg9IjQiIGhlaWdodD0iMTIiIGZpbGw9IiM2OEJDNDQiLz48cmVjdCB4PSIxNzEiIHk9IjU4NCIgd2lkdGg9IjMiIGhlaWdodD0iOCIgZmlsbD0iIzNEODUyNiIvPjxyZWN0IHg9IjIyNSIgeT0iNTgzIiB3aWR0aD0iNCIgaGVpZ2h0PSI5IiBmaWxsPSIjNTJBNDM0Ii8+PHJlY3QgeD0iMjMwIiB5PSI1ODAiIHdpZHRoPSI0IiBoZWlnaHQ9IjEyIiBmaWxsPSIjNjhCQzQ0Ii8+PHJlY3QgeD0iMjM1IiB5PSI1ODQiIHdpZHRoPSIzIiBoZWlnaHQ9IjgiIGZpbGw9IiMzRDg1MjYiLz48cmVjdCB4PSIzNTMiIHk9IjY0NyIgd2lkdGg9IjQiIGhlaWdodD0iOSIgZmlsbD0iIzUyQTQzNCIvPjxyZWN0IHg9IjM1OCIgeT0iNjQ0IiB3aWR0aD0iNCIgaGVpZ2h0PSIxMiIgZmlsbD0iIzY4QkM0NCIvPjxyZWN0IHg9IjM2MyIgeT0iNjQ4IiB3aWR0aD0iMyIgaGVpZ2h0PSI4IiBmaWxsPSIjM0Q4NTI2Ii8+PHJlY3QgeD0iNDY1IiB5PSI2NjMiIHdpZHRoPSI0IiBoZWlnaHQ9IjkiIGZpbGw9IiM1MkE0MzQiLz48cmVjdCB4PSI0NzAiIHk9IjY2MCIgd2lkdGg9IjQiIGhlaWdodD0iMTIiIGZpbGw9IiM2OEJDNDQiLz48cmVjdCB4PSI0NzUiIHk9IjY2NCIgd2lkdGg9IjMiIGhlaWdodD0iOCIgZmlsbD0iIzNEODUyNiIvPjxyZWN0IHg9IjUyOSIgeT0iNjYzIiB3aWR0aD0iNCIgaGVpZ2h0PSI5IiBmaWxsPSIjNTJBNDM0Ii8+PHJlY3QgeD0iNTM0IiB5PSI2NjAiIHdpZHRoPSI0IiBoZWlnaHQ9IjEyIiBmaWxsPSIjNjhCQzQ0Ii8+PHJlY3QgeD0iNTM5IiB5PSI2NjQiIHdpZHRoPSIzIiBoZWlnaHQ9IjgiIGZpbGw9IiMzRDg1MjYiLz48cmVjdCB4PSI2MjUiIHk9IjY2MyIgd2lkdGg9IjQiIGhlaWdodD0iOSIgZmlsbD0iIzUyQTQzNCIvPjxyZWN0IHg9IjYzMCIgeT0iNjYwIiB3aWR0aD0iNCIgaGVpZ2h0PSIxMiIgZmlsbD0iIzY4QkM0NCIvPjxyZWN0IHg9IjYzNSIgeT0iNjY0IiB3aWR0aD0iMyIgaGVpZ2h0PSI4IiBmaWxsPSIjM0Q4NTI2Ii8+PHJlY3QgeD0iNzA1IiB5PSI2NjMiIHdpZHRoPSI0IiBoZWlnaHQ9IjkiIGZpbGw9IiM1MkE0MzQiLz48cmVjdCB4PSI3MTAiIHk9IjY2MCIgd2lkdGg9IjQiIGhlaWdodD0iMTIiIGZpbGw9IiM2OEJDNDQiLz48cmVjdCB4PSI3MTUiIHk9IjY2NCIgd2lkdGg9IjMiIGhlaWdodD0iOCIgZmlsbD0iIzNEODUyNiIvPjxyZWN0IHg9Ijc2OSIgeT0iNjQ3IiB3aWR0aD0iNCIgaGVpZ2h0PSI5IiBmaWxsPSIjNTJBNDM0Ii8+PHJlY3QgeD0iNzc0IiB5PSI2NDQiIHdpZHRoPSI0IiBoZWlnaHQ9IjEyIiBmaWxsPSIjNjhCQzQ0Ii8+PHJlY3QgeD0iNzc5IiB5PSI2NDgiIHdpZHRoPSIzIiBoZWlnaHQ9IjgiIGZpbGw9IiMzRDg1MjYiLz48cmVjdCB4PSI4OTciIHk9IjY2MyIgd2lkdGg9IjQiIGhlaWdodD0iOSIgZmlsbD0iIzUyQTQzNCIvPjxyZWN0IHg9IjkwMiIgeT0iNjYwIiB3aWR0aD0iNCIgaGVpZ2h0PSIxMiIgZmlsbD0iIzY4QkM0NCIvPjxyZWN0IHg9IjkwNyIgeT0iNjY0IiB3aWR0aD0iMyIgaGVpZ2h0PSI4IiBmaWxsPSIjM0Q4NTI2Ii8+PHJlY3QgeD0iMTAwOSIgeT0iNjYzIiB3aWR0aD0iNCIgaGVpZ2h0PSI5IiBmaWxsPSIjNTJBNDM0Ii8+PHJlY3QgeD0iMTAxNCIgeT0iNjYwIiB3aWR0aD0iNCIgaGVpZ2h0PSIxMiIgZmlsbD0iIzY4QkM0NCIvPjxyZWN0IHg9IjEwMTkiIHk9IjY2NCIgd2lkdGg9IjMiIGhlaWdodD0iOCIgZmlsbD0iIzNEODUyNiIvPjxyZWN0IHg9IjEwNzMiIHk9IjY2MyIgd2lkdGg9IjQiIGhlaWdodD0iOSIgZmlsbD0iIzUyQTQzNCIvPjxyZWN0IHg9IjEwNzgiIHk9IjY2MCIgd2lkdGg9IjQiIGhlaWdodD0iMTIiIGZpbGw9IiM2OEJDNDQiLz48cmVjdCB4PSIxMDgzIiB5PSI2NjQiIHdpZHRoPSIzIiBoZWlnaHQ9IjgiIGZpbGw9IiMzRDg1MjYiLz48cmVjdCB4PSIxMTY5IiB5PSI2MzEiIHdpZHRoPSI0IiBoZWlnaHQ9IjkiIGZpbGw9IiM1MkE0MzQiLz48cmVjdCB4PSIxMTc0IiB5PSI2MjgiIHdpZHRoPSI0IiBoZWlnaHQ9IjEyIiBmaWxsPSIjNjhCQzQ0Ii8+PHJlY3QgeD0iMTE3OSIgeT0iNjMyIiB3aWR0aD0iMyIgaGVpZ2h0PSI4IiBmaWxsPSIjM0Q4NTI2Ii8+PHJlY3QgeD0iMTI2NSIgeT0iNTk5IiB3aWR0aD0iNCIgaGVpZ2h0PSI5IiBmaWxsPSIjNTJBNDM0Ii8+PHJlY3QgeD0iMTI3MCIgeT0iNTk2IiB3aWR0aD0iNCIgaGVpZ2h0PSIxMiIgZmlsbD0iIzY4QkM0NCIvPjxyZWN0IHg9IjEyNzUiIHk9IjYwMCIgd2lkdGg9IjMiIGhlaWdodD0iOCIgZmlsbD0iIzNEODUyNiIvPjxyZWN0IHg9IjE0MDkiIHk9IjU2NyIgd2lkdGg9IjQiIGhlaWdodD0iOSIgZmlsbD0iIzUyQTQzNCIvPjxyZWN0IHg9IjE0MTQiIHk9IjU2NCIgd2lkdGg9IjQiIGhlaWdodD0iMTIiIGZpbGw9IiM2OEJDNDQiLz48cmVjdCB4PSIxNDE5IiB5PSI1NjgiIHdpZHRoPSIzIiBoZWlnaHQ9IjgiIGZpbGw9IiMzRDg1MjYiLz48cmVjdCB4PSIxNTA1IiB5PSI1NTEiIHdpZHRoPSI0IiBoZWlnaHQ9IjkiIGZpbGw9IiM1MkE0MzQiLz48cmVjdCB4PSIxNTEwIiB5PSI1NDgiIHdpZHRoPSI0IiBoZWlnaHQ9IjEyIiBmaWxsPSIjNjhCQzQ0Ii8+PHJlY3QgeD0iMTUxNSIgeT0iNTUyIiB3aWR0aD0iMyIgaGVpZ2h0PSI4IiBmaWxsPSIjM0Q4NTI2Ii8+PHJlY3QgeD0iMTU2OSIgeT0iNTUxIiB3aWR0aD0iNCIgaGVpZ2h0PSI5IiBmaWxsPSIjNTJBNDM0Ii8+PHJlY3QgeD0iMTU3NCIgeT0iNTQ4IiB3aWR0aD0iNCIgaGVpZ2h0PSIxMiIgZmlsbD0iIzY4QkM0NCIvPjxyZWN0IHg9IjE1NzkiIHk9IjU1MiIgd2lkdGg9IjMiIGhlaWdodD0iOCIgZmlsbD0iIzNEODUyNiIvPjxyZWN0IHg9IjAiIHk9IjU5MiIgd2lkdGg9IjEyOCIgaGVpZ2h0PSIzMDgiIGZpbGw9InVybCgjbWNGdWxsRGlydCkiLz48cmVjdCB4PSIwIiB5PSI1NzYiIHdpZHRoPSIxMjgiIGhlaWdodD0iMTYiIGZpbGw9InVybCgjbWNGdWxsR3Jhc3MpIi8+PHJlY3QgeD0iMCIgeT0iNTkyIiB3aWR0aD0iMTI4IiBoZWlnaHQ9IjE2IiBmaWxsPSJ1cmwoI21jRnVsbE92ZXJoYW5nKSIvPjxyZWN0IHg9IjEyOCIgeT0iNjA4IiB3aWR0aD0iMTEyIiBoZWlnaHQ9IjI5MiIgZmlsbD0idXJsKCNtY0Z1bGxEaXJ0KSIvPjxyZWN0IHg9IjEyOCIgeT0iNTkyIiB3aWR0aD0iMTEyIiBoZWlnaHQ9IjE2IiBmaWxsPSJ1cmwoI21jRnVsbEdyYXNzKSIvPjxyZWN0IHg9IjEyOCIgeT0iNjA4IiB3aWR0aD0iMTEyIiBoZWlnaHQ9IjE2IiBmaWxsPSJ1cmwoI21jRnVsbE92ZXJoYW5nKSIvPjxyZWN0IHg9IjI0MCIgeT0iNjQwIiB3aWR0aD0iMTEyIiBoZWlnaHQ9IjI2MCIgZmlsbD0idXJsKCNtY0Z1bGxEaXJ0KSIvPjxyZWN0IHg9IjI0MCIgeT0iNjI0IiB3aWR0aD0iMTEyIiBoZWlnaHQ9IjE2IiBmaWxsPSJ1cmwoI21jRnVsbEdyYXNzKSIvPjxyZWN0IHg9IjI0MCIgeT0iNjQwIiB3aWR0aD0iMTEyIiBoZWlnaHQ9IjE2IiBmaWxsPSJ1cmwoI21jRnVsbE92ZXJoYW5nKSIvPjxyZWN0IHg9IjM1MiIgeT0iNjcyIiB3aWR0aD0iMTEyIiBoZWlnaHQ9IjIyOCIgZmlsbD0idXJsKCNtY0Z1bGxEaXJ0KSIvPjxyZWN0IHg9IjM1MiIgeT0iNjU2IiB3aWR0aD0iMTEyIiBoZWlnaHQ9IjE2IiBmaWxsPSJ1cmwoI21jRnVsbEdyYXNzKSIvPjxyZWN0IHg9IjM1MiIgeT0iNjcyIiB3aWR0aD0iMTEyIiBoZWlnaHQ9IjE2IiBmaWxsPSJ1cmwoI21jRnVsbE92ZXJoYW5nKSIvPjxyZWN0IHg9IjQ2NCIgeT0iNjg4IiB3aWR0aD0iMjU2IiBoZWlnaHQ9IjIxMiIgZmlsbD0idXJsKCNtY0Z1bGxEaXJ0KSIvPjxyZWN0IHg9IjQ2NCIgeT0iNjcyIiB3aWR0aD0iMjU2IiBoZWlnaHQ9IjE2IiBmaWxsPSJ1cmwoI21jRnVsbEdyYXNzKSIvPjxyZWN0IHg9IjQ2NCIgeT0iNjg4IiB3aWR0aD0iMjU2IiBoZWlnaHQ9IjE2IiBmaWxsPSJ1cmwoI21jRnVsbE92ZXJoYW5nKSIvPjxyZWN0IHg9IjcyMCIgeT0iNjcyIiB3aWR0aD0iMTc2IiBoZWlnaHQ9IjIyOCIgZmlsbD0idXJsKCNtY0Z1bGxEaXJ0KSIvPjxyZWN0IHg9IjcyMCIgeT0iNjU2IiB3aWR0aD0iMTc2IiBoZWlnaHQ9IjE2IiBmaWxsPSJ1cmwoI21jRnVsbEdyYXNzKSIvPjxyZWN0IHg9IjcyMCIgeT0iNjcyIiB3aWR0aD0iMTc2IiBoZWlnaHQ9IjE2IiBmaWxsPSJ1cmwoI21jRnVsbE92ZXJoYW5nKSIvPjxyZWN0IHg9Ijg5NiIgeT0iNjg4IiB3aWR0aD0iMjU2IiBoZWlnaHQ9IjIxMiIgZmlsbD0idXJsKCNtY0Z1bGxEaXJ0KSIvPjxyZWN0IHg9Ijg5NiIgeT0iNjcyIiB3aWR0aD0iMjU2IiBoZWlnaHQ9IjE2IiBmaWxsPSJ1cmwoI21jRnVsbEdyYXNzKSIvPjxyZWN0IHg9Ijg5NiIgeT0iNjg4IiB3aWR0aD0iMjU2IiBoZWlnaHQ9IjE2IiBmaWxsPSJ1cmwoI21jRnVsbE92ZXJoYW5nKSIvPjxyZWN0IHg9IjExNTIiIHk9IjY1NiIgd2lkdGg9IjExMiIgaGVpZ2h0PSIyNDQiIGZpbGw9InVybCgjbWNGdWxsRGlydCkiLz48cmVjdCB4PSIxMTUyIiB5PSI2NDAiIHdpZHRoPSIxMTIiIGhlaWdodD0iMTYiIGZpbGw9InVybCgjbWNGdWxsR3Jhc3MpIi8+PHJlY3QgeD0iMTE1MiIgeT0iNjU2IiB3aWR0aD0iMTEyIiBoZWlnaHQ9IjE2IiBmaWxsPSJ1cmwoI21jRnVsbE92ZXJoYW5nKSIvPjxyZWN0IHg9IjEyNjQiIHk9IjYyNCIgd2lkdGg9IjEyOCIgaGVpZ2h0PSIyNzYiIGZpbGw9InVybCgjbWNGdWxsRGlydCkiLz48cmVjdCB4PSIxMjY0IiB5PSI2MDgiIHdpZHRoPSIxMjgiIGhlaWdodD0iMTYiIGZpbGw9InVybCgjbWNGdWxsR3Jhc3MpIi8+PHJlY3QgeD0iMTI2NCIgeT0iNjI0IiB3aWR0aD0iMTI4IiBoZWlnaHQ9IjE2IiBmaWxsPSJ1cmwoI21jRnVsbE92ZXJoYW5nKSIvPjxyZWN0IHg9IjEzOTIiIHk9IjU5MiIgd2lkdGg9IjExMiIgaGVpZ2h0PSIzMDgiIGZpbGw9InVybCgjbWNGdWxsRGlydCkiLz48cmVjdCB4PSIxMzkyIiB5PSI1NzYiIHdpZHRoPSIxMTIiIGhlaWdodD0iMTYiIGZpbGw9InVybCgjbWNGdWxsR3Jhc3MpIi8+PHJlY3QgeD0iMTM5MiIgeT0iNTkyIiB3aWR0aD0iMTEyIiBoZWlnaHQ9IjE2IiBmaWxsPSJ1cmwoI21jRnVsbE92ZXJoYW5nKSIvPjxyZWN0IHg9IjE1MDQiIHk9IjU3NiIgd2lkdGg9Ijk2IiBoZWlnaHQ9IjMyNCIgZmlsbD0idXJsKCNtY0Z1bGxEaXJ0KSIvPjxyZWN0IHg9IjE1MDQiIHk9IjU2MCIgd2lkdGg9Ijk2IiBoZWlnaHQ9IjE2IiBmaWxsPSJ1cmwoI21jRnVsbEdyYXNzKSIvPjxyZWN0IHg9IjE1MDQiIHk9IjU3NiIgd2lkdGg9Ijk2IiBoZWlnaHQ9IjE2IiBmaWxsPSJ1cmwoI21jRnVsbE92ZXJoYW5nKSIvPjxyZWN0IHg9IjAiIHk9Ijc2OCIgd2lkdGg9IjE2MDAiIGhlaWdodD0iMTMyIiBmaWxsPSJ1cmwoI21jRnVsbFN0b25lKSIvPjxyZWN0IHg9IjY0IiB5PSI3NjgiIHdpZHRoPSI4MCIgaGVpZ2h0PSIxNiIgZmlsbD0iIzZENEIzMiIvPjxyZWN0IHg9IjI0MCIgeT0iNzY4IiB3aWR0aD0iNjQiIGhlaWdodD0iMTYiIGZpbGw9IiM2RDRCMzIiLz48cmVjdCB4PSI0MzIiIHk9Ijc2OCIgd2lkdGg9Ijk2IiBoZWlnaHQ9IjE2IiBmaWxsPSIjNkQ0QjMyIi8+PHJlY3QgeD0iNjU2IiB5PSI3NjgiIHdpZHRoPSI2NCIgaGVpZ2h0PSIxNiIgZmlsbD0iIzZENEIzMiIvPjxyZWN0IHg9Ijg4MCIgeT0iNzY4IiB3aWR0aD0iODAiIGhlaWdodD0iMTYiIGZpbGw9IiM2RDRCMzIiLz48cmVjdCB4PSIxMDg4IiB5PSI3NjgiIHdpZHRoPSI2NCIgaGVpZ2h0PSIxNiIgZmlsbD0iIzZENEIzMiIvPjxyZWN0IHg9IjEyODAiIHk9Ijc2OCIgd2lkdGg9Ijk2IiBoZWlnaHQ9IjE2IiBmaWxsPSIjNkQ0QjMyIi8+PHJlY3QgeD0iMTQ3MiIgeT0iNzY4IiB3aWR0aD0iODAiIGhlaWdodD0iMTYiIGZpbGw9IiM2RDRCMzIiLz48cmVjdCB4PSIxMTQiIHk9IjgwMyIgd2lkdGg9IjYiIGhlaWdodD0iNSIgZmlsbD0iIzM4QkRGOCIvPjxyZWN0IHg9IjEyMSIgeT0iODA4IiB3aWR0aD0iNSIgaGVpZ2h0PSI1IiBmaWxsPSIjNjdFOEY5Ii8+PHJlY3QgeD0iMzU0IiB5PSI4MTkiIHdpZHRoPSI2IiBoZWlnaHQ9IjUiIGZpbGw9IiMzOEJERjgiLz48cmVjdCB4PSIzNjEiIHk9IjgyNCIgd2lkdGg9IjUiIGhlaWdodD0iNSIgZmlsbD0iIzY3RThGOSIvPjxyZWN0IHg9IjczOCIgeT0iODAzIiB3aWR0aD0iNiIgaGVpZ2h0PSI1IiBmaWxsPSIjMzhCREY4Ii8+PHJlY3QgeD0iNzQ1IiB5PSI4MDgiIHdpZHRoPSI1IiBoZWlnaHQ9IjUiIGZpbGw9IiM2N0U4RjkiLz48cmVjdCB4PSIxMTg2IiB5PSI4MTkiIHdpZHRoPSI2IiBoZWlnaHQ9IjUiIGZpbGw9IiMzOEJERjgiLz48cmVjdCB4PSIxMTkzIiB5PSI4MjQiIHdpZHRoPSI1IiBoZWlnaHQ9IjUiIGZpbGw9IiM2N0U4RjkiLz48cmVjdCB4PSIxNDU4IiB5PSI4MDMiIHdpZHRoPSI2IiBoZWlnaHQ9IjUiIGZpbGw9IiMzOEJERjgiLz48cmVjdCB4PSIxNDY1IiB5PSI4MDgiIHdpZHRoPSI1IiBoZWlnaHQ9IjUiIGZpbGw9IiM2N0U4RjkiLz48cmVjdCB4PSIyMTEiIHk9IjgzNCIgd2lkdGg9IjYiIGhlaWdodD0iNiIgZmlsbD0iIzM0RDM5OSIvPjxyZWN0IHg9IjIxNyIgeT0iODQxIiB3aWR0aD0iNCIgaGVpZ2h0PSI0IiBmaWxsPSIjNkVFN0I3Ii8+PHJlY3QgeD0iNjExIiB5PSI4MTgiIHdpZHRoPSI2IiBoZWlnaHQ9IjYiIGZpbGw9IiMzNEQzOTkiLz48cmVjdCB4PSI2MTciIHk9IjgyNSIgd2lkdGg9IjQiIGhlaWdodD0iNCIgZmlsbD0iIzZFRTdCNyIvPjxyZWN0IHg9IjEwMTEiIHk9IjgwMiIgd2lkdGg9IjYiIGhlaWdodD0iNiIgZmlsbD0iIzM0RDM5OSIvPjxyZWN0IHg9IjEwMTciIHk9IjgwOSIgd2lkdGg9IjQiIGhlaWdodD0iNCIgZmlsbD0iIzZFRTdCNyIvPjxyZWN0IHg9IjEzNDciIHk9IjgzNCIgd2lkdGg9IjYiIGhlaWdodD0iNiIgZmlsbD0iIzM0RDM5OSIvPjxyZWN0IHg9IjEzNTMiIHk9Ijg0MSIgd2lkdGg9IjQiIGhlaWdodD0iNCIgZmlsbD0iIzZFRTdCNyIvPjxyZWN0IHg9IjQ4MyIgeT0iODA0IiB3aWR0aD0iNiIgaGVpZ2h0PSI1IiBmaWxsPSIjRkFDQzE1Ii8+PHJlY3QgeD0iNDg5IiB5PSI4MDkiIHdpZHRoPSI1IiBoZWlnaHQ9IjQiIGZpbGw9IiNGRUYwOEEiLz48cmVjdCB4PSI5MzEiIHk9IjgzNiIgd2lkdGg9IjYiIGhlaWdodD0iNSIgZmlsbD0iI0ZBQ0MxNSIvPjxyZWN0IHg9IjkzNyIgeT0iODQxIiB3aWR0aD0iNSIgaGVpZ2h0PSI0IiBmaWxsPSIjRkVGMDhBIi8+PHJlY3QgeD0iMTUzOSIgeT0iODIwIiB3aWR0aD0iNiIgaGVpZ2h0PSI1IiBmaWxsPSIjRkFDQzE1Ii8+PHJlY3QgeD0iMTU0NSIgeT0iODI1IiB3aWR0aD0iNSIgaGVpZ2h0PSI0IiBmaWxsPSIjRkVGMDhBIi8+PHJlY3QgeD0iMjkxIiB5PSI4MDQiIHdpZHRoPSI1IiBoZWlnaHQ9IjUiIGZpbGw9IiNGNDNGNUUiLz48cmVjdCB4PSIyOTciIHk9IjgwOCIgd2lkdGg9IjQiIGhlaWdodD0iNCIgZmlsbD0iI0ZEQTRBRiIvPjxyZWN0IHg9IjExMDciIHk9IjgzNiIgd2lkdGg9IjUiIGhlaWdodD0iNSIgZmlsbD0iI0Y0M0Y1RSIvPjxyZWN0IHg9IjExMTMiIHk9Ijg0MCIgd2lkdGg9IjQiIGhlaWdodD0iNCIgZmlsbD0iI0ZEQTRBRiIvPjxyZWN0IHg9IjAiIHk9Ijg2NCIgd2lkdGg9IjE2MDAiIGhlaWdodD0iMzYiIGZpbGw9InVybCgjbWNGdWxsQmVkcm9jaykiLz48cmVjdCB4PSIzMiIgeT0iODY0IiB3aWR0aD0iNDgiIGhlaWdodD0iMTYiIGZpbGw9IiMzNTNBNDUiLz48cmVjdCB4PSIxNzYiIHk9Ijg2NCIgd2lkdGg9IjQ4IiBoZWlnaHQ9IjE2IiBmaWxsPSIjMzUzQTQ1Ii8+PHJlY3QgeD0iMzg0IiB5PSI4NjQiIHdpZHRoPSI0OCIgaGVpZ2h0PSIxNiIgZmlsbD0iIzM1M0E0NSIvPjxyZWN0IHg9IjU3NiIgeT0iODY0IiB3aWR0aD0iNDgiIGhlaWdodD0iMTYiIGZpbGw9IiMzNTNBNDUiLz48cmVjdCB4PSI3ODQiIHk9Ijg2NCIgd2lkdGg9IjQ4IiBoZWlnaHQ9IjE2IiBmaWxsPSIjMzUzQTQ1Ii8+PHJlY3QgeD0iOTc2IiB5PSI4NjQiIHdpZHRoPSI0OCIgaGVpZ2h0PSIxNiIgZmlsbD0iIzM1M0E0NSIvPjxyZWN0IHg9IjEyMDAiIHk9Ijg2NCIgd2lkdGg9IjQ4IiBoZWlnaHQ9IjE2IiBmaWxsPSIjMzUzQTQ1Ii8+PHJlY3QgeD0iMTM3NiIgeT0iODY0IiB3aWR0aD0iNDgiIGhlaWdodD0iMTYiIGZpbGw9IiMzNTNBNDUiLz48cmVjdCB4PSIxNTIwIiB5PSI4NjQiIHdpZHRoPSI0OCIgaGVpZ2h0PSIxNiIgZmlsbD0iIzM1M0E0NSIvPjwvc3ZnPg=='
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
    background-color: #060C1B !important;
    background-attachment: fixed !important;
    background-position: center bottom !important;
    background-repeat: no-repeat !important;
    background-size: cover !important;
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
    background: linear-gradient(180deg, rgba(13, 21, 40, 0.80) 0%, rgba(9, 16, 32, 0.85) 100%) !important;
    border: 1px solid var(--border-subtle) !important;
    border-radius: 20px !important;
    padding: 20px 24px !important;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3), inset 0 1px 0 rgba(255, 255, 255, 0.06) !important;
    backdrop-filter: blur(12px);
}

/* Top Navigation Bar */
.crm-topbar {
    background: linear-gradient(90deg, rgba(12, 20, 38, 0.84) 0%, rgba(16, 26, 48, 0.82) 100%);
    backdrop-filter: blur(12px);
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
    background: linear-gradient(125deg, rgba(12, 21, 42, 0.84) 0%, rgba(22, 36, 76, 0.80) 50%, rgba(10, 22, 44, 0.85) 100%);
    backdrop-filter: blur(12px);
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
    background: linear-gradient(135deg, rgba(13, 21, 40, 0.82) 0%, rgba(18, 30, 58, 0.78) 55%, rgba(10, 20, 38, 0.84) 100%);
    backdrop-filter: blur(12px);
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
    background: linear-gradient(180deg, rgba(13, 21, 40, 0.82) 0%, rgba(9, 16, 32, 0.86) 100%);
    backdrop-filter: blur(10px);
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
    background: linear-gradient(180deg, rgba(13, 21, 40, 0.82) 0%, rgba(9, 16, 32, 0.86) 100%);
    backdrop-filter: blur(11px);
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

/* Minecraft Grass Biome Footer Background (Original + High-Contrast Text) */
.mc-footer-wrap {
    position: relative;
    margin-top: 1.6rem;
    border-radius: 22px;
    overflow: hidden;
    min-height: 230px;
    border: 1.5px solid rgba(130, 216, 80, 0.48);
    box-shadow: 0 18px 44px rgba(0, 0, 0, 0.56), inset 0 1px 0 rgba(130, 216, 80, 0.25);
    display: flex;
    flex-direction: column;
    justify-content: flex-end;
}
.mc-footer-bg {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    z-index: 0;
    pointer-events: none;
}
.crm-footer {
    position: relative;
    z-index: 2;
    margin: 0 18px 14px 18px;
    padding: 13px 22px;
    border-radius: 14px;
    background: rgba(6, 11, 24, 0.92);
    border: 1.5px solid rgba(134, 239, 172, 0.55);
    backdrop-filter: blur(12px);
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 10px;
    color: #F8FAFC;
    font-size: 0.92rem;
    font-weight: 600;
    text-shadow: 0 1px 3px rgba(0, 0, 0, 0.9);
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.58);
}
.mc-badge-tag {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: rgba(34, 197, 94, 0.28);
    border: 1px solid rgba(134, 239, 172, 0.7);
    color: #DCFCE7;
    font-family: var(--font-display);
    font-size: 0.77rem;
    font-weight: 700;
    padding: 3px 10px;
    border-radius: 8px;
    margin-right: 9px;
    text-shadow: 0 1px 2px rgba(0, 0, 0, 0.75);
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


/* === HIGH-CONTRAST READABILITY OVER MINECRAFT FULL BACKGROUND === */
:root {
    --border-subtle: rgba(148, 163, 184, 0.26);
    --border-bright: rgba(125, 211, 252, 0.56);
    --text-primary: #FFFFFF;
    --text-secondary: #CBD5E1;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    background: linear-gradient(180deg, rgba(8, 14, 28, 0.90) 0%, rgba(6, 11, 24, 0.94) 100%) !important;
    border: 1px solid rgba(148, 163, 184, 0.26) !important;
    box-shadow: 0 14px 36px rgba(0, 0, 0, 0.52), inset 0 1px 0 rgba(255, 255, 255, 0.08) !important;
    backdrop-filter: blur(14px);
}
.crm-topbar {
    background: linear-gradient(90deg, rgba(7, 13, 26, 0.92) 0%, rgba(11, 20, 40, 0.90) 100%);
    border-color: rgba(148, 163, 184, 0.28);
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.46), inset 0 1px 0 rgba(255, 255, 255, 0.08);
}
.crm-hero-dual {
    background: linear-gradient(125deg, rgba(8, 15, 32, 0.92) 0%, rgba(16, 28, 62, 0.90) 50%, rgba(7, 16, 34, 0.93) 100%);
    border-color: rgba(125, 211, 252, 0.36);
}
.crm-section-banner {
    background: linear-gradient(120deg, rgba(8, 15, 32, 0.93) 0%, rgba(17, 29, 62, 0.91) 60%, rgba(7, 14, 30, 0.94) 100%);
    border-color: rgba(148, 163, 184, 0.28);
}
.web-intro-box {
    background: linear-gradient(135deg, rgba(8, 14, 28, 0.91) 0%, rgba(13, 24, 48, 0.89) 55%, rgba(7, 15, 30, 0.93) 100%);
    border-color: rgba(125, 211, 252, 0.30);
}
.crm-kpi {
    background: linear-gradient(180deg, rgba(8, 14, 28, 0.91) 0%, rgba(6, 11, 24, 0.94) 100%);
    border-color: rgba(148, 163, 184, 0.25);
    box-shadow: 0 10px 28px rgba(0, 0, 0, 0.45), inset 0 1px 0 rgba(255, 255, 255, 0.07);
}
.group-frame {
    background: linear-gradient(180deg, rgba(8, 14, 28, 0.91) 0%, rgba(6, 11, 24, 0.95) 100%);
    border-color: rgba(148, 163, 184, 0.25);
    box-shadow: 0 14px 38px rgba(0, 0, 0, 0.48), inset 0 1px 0 rgba(255, 255, 255, 0.07);
}
.persona-card, .spot-card, .profile-box, .seg-drawer-banner, .ql-card {
    background: linear-gradient(180deg, rgba(9, 16, 32, 0.93) 0%, rgba(6, 11, 24, 0.96) 100%);
    border-color: rgba(148, 163, 184, 0.26);
}
.intro-feat-card, .gf-seg-row, .gf-stat-box, .rail-stat-box, .rail-list-item,
.strat-card, .spot-m, .seg-mini-box, .seg-quick-box, .empty-state-box {
    background: rgba(6, 11, 24, 0.88);
    border-color: rgba(148, 163, 184, 0.22);
}

/* Brighten & elevate all headings and numeric highlights */
.crm-brand-title, .hero-h1, .banner-h2, .intro-title, .card-title, .kpi-val,
.gf-title, .rail-title, .persona-name, .persona-count, .strat-name,
.profile-id, .seg-drawer-title, .gf-seg-name, .gf-stat-val, .rail-stat-val,
.rail-list-name, .spot-m-val, .seg-mini-val, .intro-feat-title,
.stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown h4 {
    color: #FFFFFF !important;
    text-shadow: 0 2px 6px rgba(0, 0, 0, 0.72);
}

/* Brighten all body, subtitle, metadata, and widget label text */
.crm-brand-sub, .hero-p, .intro-text, .intro-feat-desc, .card-sub,
.kpi-label, .kpi-meta, .gf-sub, .gf-stat-lbl, .gf-seg-meta, .gf-foot-note,
.rail-sub, .rail-stat-lbl, .rail-list-sub, .persona-foot, .strat-desc,
.spot-m-lbl, .spot-action, .seg-drawer-sub, .seg-mini-lbl, .seg-mini-sub {
    color: #E2E8F0 !important;
    text-shadow: 0 1px 3px rgba(0, 0, 0, 0.65);
}
.kpi-label, .gf-stat-lbl, .rail-stat-lbl, .spot-m-lbl, .seg-mini-lbl {
    color: #CBD5E1 !important;
    font-weight: 600 !important;
}
.kpi-meta b, .gf-seg-meta b, .gf-foot-note b, .intro-text b, .hero-p b, .crm-footer b {
    color: #FFFFFF !important;
    font-weight: 700 !important;
}

/* Global Streamlit text, captions, labels & expanders (including text directly over Minecraft BG) */
label, .stMarkdown p, .stMarkdown li, .stSelectbox label, .stTextInput label,
.stNumberInput label, .stRadio label, .stRadio div[role="radiogroup"] label p,
div[data-testid="stCaptionContainer"], .stCaption,
div[data-testid="stExpander"] summary p {
    color: #F1F5F9 !important;
    text-shadow: 0 1px 4px rgba(0, 0, 0, 0.88);
}

/* Click hint pill directly above segment buttons */
.seg-click-hint {
    display: inline-block;
    background: rgba(6, 11, 24, 0.86);
    border: 1px solid rgba(125, 211, 252, 0.34);
    border-radius: 10px;
    padding: 5px 12px;
    color: #F1F5F9 !important;
    font-weight: 600;
    text-shadow: 0 1px 3px rgba(0, 0, 0, 0.85);
    backdrop-filter: blur(8px);
}

/* Crisp contrast on Secondary Nav & Action Buttons and Tabs */
.stButton > button[kind="secondary"] {
    background: rgba(8, 14, 28, 0.92) !important;
    color: #F8FAFC !important;
    border: 1px solid rgba(148, 163, 184, 0.34) !important;
    text-shadow: 0 1px 2px rgba(0, 0, 0, 0.7);
    box-shadow: 0 4px 14px rgba(0, 0, 0, 0.36) !important;
}
.stButton > button[kind="secondary"]:hover {
    background: rgba(23, 37, 74, 0.96) !important;
    border-color: rgba(125, 211, 252, 0.65) !important;
    color: #FFFFFF !important;
}
.stTabs [data-baseweb="tab-list"] {
    background: rgba(6, 11, 24, 0.88) !important;
    border-color: rgba(148, 163, 184, 0.28) !important;
}
.stTabs [data-baseweb="tab"] {
    color: #CBD5E1 !important;
}
.stTabs [aria-selected="true"] {
    color: #FFFFFF !important;
    text-shadow: 0 1px 3px rgba(0, 0, 0, 0.55);
}

/* === UNIVERSAL GLASS CARDS (STREAMLIT 1.30–1.50+) + ULTRA-SHARP TEXT === */
.glass-card-mark {
    display: none !important;
    height: 0 !important;
    margin: 0 !important;
    padding: 0 !important;
}
div[data-testid="stElementContainer"]:has(.glass-card-mark),
div.element-container:has(.glass-card-mark) {
    display: none !important;
}
div[data-testid="stVerticalBlockBorderWrapper"],
div[data-testid="stVerticalBlock"]:has(> div[data-testid="stElementContainer"] .glass-card-mark),
div[data-testid="stVerticalBlock"]:has(> div.element-container .glass-card-mark) {
    background: linear-gradient(180deg, rgba(7, 13, 28, 0.93) 0%, rgba(5, 10, 22, 0.96) 100%) !important;
    border: 1.2px solid rgba(148, 163, 184, 0.32) !important;
    border-radius: 20px !important;
    padding: 20px 24px !important;
    box-shadow: 0 16px 40px rgba(0, 0, 0, 0.58), inset 0 1px 0 rgba(255, 255, 255, 0.09) !important;
    backdrop-filter: blur(16px) !important;
}
div[data-testid="stPlotlyChart"] {
    border-radius: 14px !important;
    overflow: hidden !important;
    border: 1px solid rgba(148, 163, 184, 0.18) !important;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.05) !important;
}
/* Hide Streamlit auto-anchor link icons on custom headings */
.crm-hero-dual h1 a,
.crm-section-banner h2 a,
.web-intro-box h2 a,
[data-testid="stHeaderActionElements"] {
    display: none !important;
}
.banner-h2 {
    font-size: 1.44rem !important;
    line-height: 1.3 !important;
}
/* Maximum text legibility across every label, subtitle & metric */
.crm-brand-sub, .hero-p, .intro-text, .intro-feat-desc, .card-sub,
.kpi-meta, .gf-sub, .gf-seg-meta, .gf-foot-note, .rail-sub,
.rail-list-sub, .persona-foot, .strat-desc, .spot-action,
.seg-drawer-sub, .seg-mini-sub {
    color: #F1F5F9 !important;
    text-shadow: 0 1px 4px rgba(0, 0, 0, 0.82) !important;
}
.kpi-label, .gf-stat-lbl, .rail-stat-lbl, .spot-m-lbl, .seg-mini-lbl {
    color: #E2E8F0 !important;
    font-weight: 600 !important;
    text-shadow: 0 1px 3px rgba(0, 0, 0, 0.78) !important;
}

/* === FROSTED GLASSMORPHISM TEXT FRAMES ("KIỂU MỜ") + 1-ROW R & F ALIGNMENT === */
div[data-testid="stVerticalBlockBorderWrapper"],
div[data-testid="stVerticalBlock"]:has(> div[data-testid="stElementContainer"] .glass-card-mark),
div[data-testid="stVerticalBlock"]:has(> div.element-container .glass-card-mark) {
    background: linear-gradient(155deg, rgba(10, 18, 38, 0.56) 0%, rgba(7, 13, 28, 0.66) 100%) !important;
    border: 1px solid rgba(186, 230, 253, 0.28) !important;
    border-radius: 22px !important;
    padding: 20px 24px !important;
    box-shadow: 0 16px 42px rgba(0, 0, 0, 0.42), inset 0 1px 0 rgba(255, 255, 255, 0.16) !important;
    backdrop-filter: blur(20px) saturate(140%) !important;
    -webkit-backdrop-filter: blur(20px) saturate(140%) !important;
}
.crm-topbar {
    background: linear-gradient(90deg, rgba(10, 18, 38, 0.58) 0%, rgba(14, 24, 48, 0.62) 100%) !important;
    border: 1px solid rgba(186, 230, 253, 0.28) !important;
    backdrop-filter: blur(20px) saturate(140%) !important;
    -webkit-backdrop-filter: blur(20px) saturate(140%) !important;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.36), inset 0 1px 0 rgba(255, 255, 255, 0.14) !important;
}
.crm-hero-dual {
    background: linear-gradient(125deg, rgba(10, 18, 38, 0.56) 0%, rgba(20, 34, 72, 0.58) 50%, rgba(8, 18, 38, 0.62) 100%) !important;
    border: 1px solid rgba(186, 230, 253, 0.32) !important;
    backdrop-filter: blur(20px) saturate(145%) !important;
    -webkit-backdrop-filter: blur(20px) saturate(145%) !important;
}
.crm-section-banner {
    background: linear-gradient(120deg, rgba(10, 18, 38, 0.58) 0%, rgba(20, 35, 72, 0.56) 60%, rgba(8, 16, 34, 0.64) 100%) !important;
    border: 1px solid rgba(186, 230, 253, 0.28) !important;
    backdrop-filter: blur(20px) saturate(140%) !important;
    -webkit-backdrop-filter: blur(20px) saturate(140%) !important;
}
.web-intro-box {
    background: linear-gradient(135deg, rgba(10, 18, 38, 0.56) 0%, rgba(16, 28, 58, 0.54) 55%, rgba(8, 16, 34, 0.64) 100%) !important;
    border: 1px solid rgba(186, 230, 253, 0.28) !important;
    backdrop-filter: blur(20px) saturate(140%) !important;
    -webkit-backdrop-filter: blur(20px) saturate(140%) !important;
}
.crm-kpi, .group-frame {
    background: linear-gradient(160deg, rgba(10, 18, 38, 0.54) 0%, rgba(7, 13, 28, 0.64) 100%) !important;
    border-color: rgba(186, 230, 253, 0.26) !important;
    backdrop-filter: blur(18px) saturate(140%) !important;
    -webkit-backdrop-filter: blur(18px) saturate(140%) !important;
    box-shadow: 0 12px 32px rgba(0, 0, 0, 0.36), inset 0 1px 0 rgba(255, 255, 255, 0.14) !important;
}
.persona-card, .spot-card, .profile-box, .seg-drawer-banner, .ql-card {
    background: linear-gradient(160deg, rgba(11, 20, 42, 0.56) 0%, rgba(7, 13, 28, 0.66) 100%) !important;
    border-color: rgba(186, 230, 253, 0.26) !important;
    backdrop-filter: blur(16px) saturate(135%) !important;
    -webkit-backdrop-filter: blur(16px) saturate(135%) !important;
}
.intro-feat-card, .gf-seg-row, .gf-stat-box, .rail-stat-box, .rail-list-item,
.strat-card, .spot-m, .seg-mini-box, .seg-quick-box, .empty-state-box, .hero-tag-item {
    background: rgba(8, 15, 32, 0.44) !important;
    border-color: rgba(186, 230, 253, 0.22) !important;
    backdrop-filter: blur(12px) saturate(130%) !important;
    -webkit-backdrop-filter: blur(12px) saturate(130%) !important;
}
.crm-footer {
    background: rgba(8, 15, 32, 0.62) !important;
    border: 1.5px solid rgba(134, 239, 172, 0.56) !important;
    backdrop-filter: blur(16px) saturate(140%) !important;
    -webkit-backdrop-filter: blur(16px) saturate(140%) !important;
}
.stButton > button[kind="secondary"] {
    background: rgba(10, 18, 38, 0.60) !important;
    border: 1px solid rgba(186, 230, 253, 0.30) !important;
    backdrop-filter: blur(12px) !important;
    -webkit-backdrop-filter: blur(12px) !important;
}
.stButton > button[kind="secondary"]:hover {
    background: rgba(24, 42, 86, 0.76) !important;
    border-color: rgba(125, 211, 252, 0.68) !important;
}
.stTabs [data-baseweb="tab-list"] {
    background: rgba(8, 15, 32, 0.54) !important;
    border-color: rgba(186, 230, 253, 0.26) !important;
    backdrop-filter: blur(12px) !important;
}
div[data-testid="stPlotlyChart"] {
    background: rgba(8, 15, 32, 0.28) !important;
    border: 1px solid rgba(186, 230, 253, 0.22) !important;
    backdrop-filter: blur(10px) !important;
}
.seg-click-hint {
    background: rgba(8, 15, 32, 0.58) !important;
    border-color: rgba(186, 230, 253, 0.34) !important;
    backdrop-filter: blur(12px) !important;
}

/* Keep R, F, M indicators cleanly aligned on 1 horizontal row in center panel */
.persona-rf-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 4px;
    font-family: var(--font-num);
    font-size: 0.74rem;
    color: #E2E8F0;
    white-space: nowrap;
    margin-top: 2px;
    padding-top: 4px;
    border-top: 1px solid rgba(186, 230, 253, 0.14);
}
.persona-rf-row b {
    color: #FFFFFF;
    font-weight: 700;
}
.rf-radio-one-row {
    display: none !important;
    height: 0 !important;
    margin: 0 !important;
    padding: 0 !important;
}
div[data-testid="stElementContainer"]:has(.rf-radio-one-row),
div.element-container:has(.rf-radio-one-row) {
    display: none !important;
}
div[data-testid="stElementContainer"]:has(.rf-radio-one-row) + div[data-testid="stElementContainer"] div[role="radiogroup"],
div.element-container:has(.rf-radio-one-row) + div.element-container div[role="radiogroup"] {
    display: flex !important;
    flex-wrap: nowrap !important;
    align-items: center !important;
    justify-content: space-between !important;
    gap: 6px !important;
    background: rgba(8, 15, 32, 0.48) !important;
    border: 1px solid rgba(186, 230, 253, 0.24) !important;
    border-radius: 12px !important;
    padding: 6px 10px !important;
    backdrop-filter: blur(12px) !important;
}
div[data-testid="stElementContainer"]:has(.rf-radio-one-row) + div[data-testid="stElementContainer"] div[role="radiogroup"] label,
div.element-container:has(.rf-radio-one-row) + div.element-container div[role="radiogroup"] label {
    white-space: nowrap !important;
    margin-right: 0 !important;
}
div[data-testid="stElementContainer"]:has(.rf-radio-one-row) + div[data-testid="stElementContainer"] div[role="radiogroup"] label p,
div.element-container:has(.rf-radio-one-row) + div.element-container div[role="radiogroup"] label p {
    font-size: 0.86rem !important;
    font-weight: 600 !important;
    white-space: nowrap !important;
}
.meter-row {
    display: flex !important;
    flex-wrap: nowrap !important;
    justify-content: space-between !important;
    align-items: center !important;
    gap: 12px !important;
    overflow-x: auto;
}
.meter-item {
    white-space: nowrap !important;
    flex-shrink: 0;
}
.gf-seg-meta > span:first-child,
.spot-m-val,
.seg-mini-val {
    white-space: nowrap;
}
.crm-section-banner .hero-left {
    flex: 1.65 !important;
}
.crm-section-banner .hero-right {
    flex: 0.78 !important;
    min-width: 190px !important;
}
.crm-footer b { color: #FFFFFF !important; font-family: var(--font-display); font-weight: 700; }
</style>
""",
    unsafe_allow_html=True,
)

st.markdown(
    f"""
<style>
.stApp {{
    background-image:
        linear-gradient(180deg, rgba(4, 9, 20, 0.38) 0%, rgba(4, 9, 20, 0.28) 48%, rgba(4, 9, 20, 0.42) 100%),
        url("data:image/svg+xml;base64,{MINECRAFT_FULL_BG_B64}") !important;
    background-attachment: fixed, fixed !important;
    background-position: center center, center bottom !important;
    background-repeat: no-repeat, no-repeat !important;
    background-size: cover, cover !important;
}}
div[data-testid="stAppViewContainer"] {{
    background: transparent !important;
}}
.side-deco {{
    display: none !important;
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

def glass_card():
    box = st.container(border=True)
    box.markdown('<div class="glass-card-mark"></div>', unsafe_allow_html=True)
    return box


def style_dark_chart(fig, height=320, show_ygrid=True):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(8, 15, 32, 0.40)",
        plot_bgcolor="rgba(6, 12, 26, 0.34)",
        font=dict(family="Lexend, Nunito, sans-serif", color="#FFFFFF", size=13.5),
        height=height,
        margin=dict(l=12, r=22, t=18, b=14),
        xaxis=dict(
            showgrid=False,
            zeroline=False,
            automargin=True,
            linecolor="rgba(148, 163, 184, 0.32)",
            tickfont=dict(color="#FFFFFF", size=12.5, family="Lexend, sans-serif"),
            title_font=dict(color="#F8FAFC", size=13, family="Lexend, sans-serif"),
        ),
        yaxis=dict(
            showgrid=show_ygrid,
            gridcolor="rgba(148, 163, 184, 0.18)",
            griddash="dot",
            zeroline=False,
            automargin=True,
            linecolor="rgba(148, 163, 184, 0.32)",
            tickfont=dict(color="#FFFFFF", size=12.5, family="Lexend, sans-serif"),
            title_font=dict(color="#F8FAFC", size=13, family="Lexend, sans-serif"),
        ),
        hoverlabel=dict(
            bgcolor="#060B18",
            bordercolor="#38BDF8",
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

    with glass_card():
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
        with glass_card():
            card_header_with_svg(FUNNEL_ART_SVG, "Phễu làm sạch dữ liệu tự động", "Số dòng giao dịch còn lại sau từng quy tắc lọc nhiễu trong data_cleaning.py")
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
                    textfont=dict(color="#FFFFFF", size=13, family="Lexend, sans-serif"),
                    connector=dict(
                        line=dict(color="rgba(125, 211, 252, 0.35)", width=1.4),
                        fillcolor="rgba(15, 23, 42, 0.65)",
                    ),
                    marker=dict(color=[funnel_palette[i % len(funnel_palette)] for i in range(len(log_df))]),
                    hovertemplate="<b>%{y}</b><br>Còn lại: %{x:,.0f} dòng<extra></extra>",
                )
            )
            fig_funnel = style_dark_chart(fig_funnel, height=365, show_ygrid=False)
            fig_funnel.update_layout(margin=dict(l=16, r=18, t=14, b=14))
            fig_funnel.update_yaxes(automargin=True, tickfont=dict(color="#FFFFFF", size=12.5, family="Lexend, sans-serif"))
            st.plotly_chart(fig_funnel, use_container_width=True)

    with right:
        with glass_card():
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
                    textfont=dict(color="#FFFFFF", size=12.5, family="Lexend, sans-serif"),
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

    col_l, col_c, col_r = st.columns([1.0, 3.85, 1.05], gap="medium")

    with col_l:
        with glass_card():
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
        with glass_card():
            st.markdown('<div class="rail-kicker">QUY TẮC GÁN NHÃN</div><div class="rail-title">Bản đồ Ma trận 5×5</div>', unsafe_allow_html=True)
            st.markdown(MATRIX_MINI_SVG, unsafe_allow_html=True)

    with col_r:
        champ_s = summary[summary["Segment"] == "Champions"].iloc[0]
        lost_s = summary[summary["Segment"] == "Lost Customers"].iloc[0]
        with glass_card():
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
        with glass_card():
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
        with glass_card():
            st.markdown(INSIGHT_SPARK_SVG, unsafe_allow_html=True)

    with col_c:
        st.markdown(
            section_banner_html(
                "RFM SEGMENTATION ENGINE",
                "Phân khúc Khách hàng Năm 1 theo Ma trận <span style=\"white-space:nowrap;\">R&nbsp;×&nbsp;F</span>",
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
                f'<div class="persona-rf-row"><span>R <b>{row.Recency_TB:.0f}d</b></span><span>F <b>{row.Frequency_TB:.1f}đ</b></span><span><b>{row.Ty_Trong_DT:.1f}%</b> DT</span></div>'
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
        b_left, b_right = st.columns([1.04, 1], vertical_alignment="top")
        with b_left:
            with glass_card():
                card_header("Ma trận mật độ khách hàng (<span style=\"white-space:nowrap;\">R&nbsp;×&nbsp;F</span>)", "Mật độ theo điểm Recency (dọc) và Frequency (ngang)")
                heat = rfm_df.pivot_table(index="R_Score", columns="F_Score", values="CustomerID", aggfunc="count", fill_value=0).sort_index(ascending=False)
                fig_heat = px.imshow(
                    heat, text_auto=True,
                    color_continuous_scale=["#0B1224", "#1E3A8A", "#2563EB", "#38BDF8"],
                    labels=dict(x="Điểm F", y="Điểm R", color="Số KH"),
                )
                fig_heat.update_traces(
                    textfont=dict(color="#FFFFFF", size=12.5, family="Lexend, sans-serif"),
                    hovertemplate="R=%{y} · F=%{x}<br>Số lượng: <b>%{z:,} KH</b><extra></extra>",
                )
                fig_heat.update_layout(coloraxis_showscale=False)
                fig_heat = style_dark_chart(fig_heat, height=330, show_ygrid=False)
                fig_heat.update_xaxes(dtick=1, tickmode="linear", side="bottom")
                fig_heat.update_yaxes(dtick=1, tickmode="linear")
                st.plotly_chart(fig_heat, use_container_width=True)

        with b_right:
            with glass_card():
                card_header("So sánh chỉ số 5 phân khúc", "Chọn tiêu chí trên 1 hàng để đối chiếu R, F, M trực tiếp")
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
                    textfont=dict(color="#FFFFFF", family="Lexend, sans-serif", size=12.5),
                    hovertemplate=f"<b>%{{x}}</b><br>{hov_fmt}<extra></extra>",
                )
                fig_bar.update_layout(showlegend=False, xaxis_title="", yaxis_title="")
                st.plotly_chart(style_dark_chart(fig_bar, height=286), use_container_width=True)

        st.write("")
        with glass_card():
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

    col_l, col_c, col_r = st.columns([1.0, 3.85, 1.05], gap="medium")

    with col_l:
        with glass_card():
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
        with glass_card():
            st.markdown('<div class="rail-kicker">TRIỂN KHAI CHIẾN DỊCH</div><div class="rail-title">Mở danh sách KH</div><div class="rail-sub">Bấm nhóm để lấy danh sách khách chạy chiến dịch Marketing.</div>', unsafe_allow_html=True)
            for seg in SEG_ORDER:
                is_act = st.session_state.get("tab3_active_seg") == seg
                lbl = f"✓ {SEG_BTN_SHORT[seg]}" if is_act else SEG_BTN_SHORT[seg]
                if st.button(lbl, key=f"t3_left_btn_{seg}", use_container_width=True, type="primary" if is_act else "secondary"):
                    _toggle_segment_state("tab3_active_seg", seg)
                    st.rerun()

    with col_r:
        with glass_card():
            st.markdown('<div class="rail-kicker">HÀNH ĐỘNG MỤC TIÊU</div><div class="rail-title">Tối ưu Ngân sách</div>', unsafe_allow_html=True)
            st.markdown(CAMPAIGN_MINI_SVG, unsafe_allow_html=True)
            st.write("")
            st.markdown(PARETO_MINI_SVG, unsafe_allow_html=True)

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
            with glass_card():
                card_header("Tỷ lệ mua lại thực tế Năm 2 (%)", "Khách Năm 1 quay lại mua trong Năm 2")
                fig_ret = px.bar(val_sum[::-1], x="Ty_Le_Mua_Lai", y="Segment", orientation="h", color="Segment", color_discrete_map=SEG_COLORS, text="Ty_Le_Mua_Lai")
                fig_ret.update_traces(
                    texttemplate="%{text:.1f}%", textposition="outside",
                    textfont=dict(color="#FFFFFF", family="Lexend, sans-serif", size=12.5),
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
                    textfont=dict(color="#FFFFFF", family="Lexend, sans-serif", size=12.5),
                    hovertemplate="<b>%{x}</b><br>Đóng góp DT Năm 2: %{y:.1f}%<extra></extra>",
                )
                fig_rev.update_layout(showlegend=False, xaxis_title="", yaxis_title="", yaxis_range=[0, 88])
                st.plotly_chart(style_dark_chart(fig_rev, height=295), use_container_width=True)

        st.write("")
        with glass_card():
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

    col_l, col_c, col_r = st.columns([1.0, 3.85, 1.05], gap="medium")

    with col_l:
        with glass_card():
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
        with glass_card():
            st.markdown('<div class="rail-kicker">XEM NHANH THEO NHÓM</div><div class="rail-sub">Bấm nhóm để mở bảng khách hàng ngay ở giữa.</div>', unsafe_allow_html=True)
            for seg in SEG_ORDER:
                is_act = st.session_state.get("tab4_active_seg") == seg
                lbl = f"✓ {SEG_BTN_SHORT[seg]}" if is_act else SEG_BTN_SHORT[seg]
                if st.button(lbl, key=f"t4_left_btn_{seg}", use_container_width=True, type="primary" if is_act else "secondary"):
                    _toggle_segment_state("tab4_active_seg", seg)
                    st.rerun()

    with col_r:
        with glass_card():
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
            with glass_card():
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
                    with glass_card():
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
                            template="plotly_dark", paper_bgcolor="rgba(8, 15, 32, 0.40)", plot_bgcolor="rgba(8, 15, 32, 0.40)",
                            font=dict(family="Lexend, Nunito, sans-serif", color="#FFFFFF", size=13),
                            height=315, margin=dict(l=34, r=34, t=20, b=38),
                            polar=dict(
                                bgcolor="rgba(8, 15, 32, 0.48)",
                                radialaxis=dict(visible=True, range=[0, 5], tickvals=[1, 2, 3, 4, 5], gridcolor="rgba(148,163,184,0.28)", tickfont=dict(color="#FFFFFF", size=11.5)),
                                angularaxis=dict(gridcolor="rgba(148,163,184,0.28)", tickfont=dict(color="#FFFFFF", size=12.5)),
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
    col_l, col_c, col_r = st.columns([1.0, 3.85, 1.05], gap="medium")

    with col_l:
        with glass_card():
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
        with glass_card():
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
                t1, t2 = st.tabs(["📋 Nhật ký kiểm toán làm sạch", "👀 Xem trước 20 dòng dữ liệu sạch"])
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
    f'<div class="mc-footer-wrap">'
    f'<div class="mc-footer-bg">{MINECRAFT_FOOTER_SVG}</div>'
    f'<div class="crm-footer">'
    f'<span><span class="mc-badge-tag">🟩 GRASS BIOME</span><b>RFM Enterprise CRM</b> · Đồ án Lập trình căn bản Python</span>'
    f'<span>Nhóm 07 · Khoa Kinh tế · HCM-UTE</span>'
    f'</div>'
    f'</div>',
    unsafe_allow_html=True,
)
