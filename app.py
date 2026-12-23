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
    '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iwBBDDDpw8y5w8DADCT4fEcUGLCCCCCCJeigxPTIIU1oLunHMWACVM2StLqfeaIQzPelJCCCCCCCCCCDPMJDDDDrBACUCDnWfOUU+B8aJoCCCCCCEKHa6cUzmAlJ+QDp5f0v8s8hHhGzoC+rMovxLDCCCCCCCCCCTIBDDDDp5IiVXPxCK+P+RN3mEvDCCCCShj2EEDxyg7nVKTiHQ1zwO3I/9IQTXBjuVDHvECCCCCCCCCCC3kBBBDDpakeuDFaxBiFaNJj4AqCCCCCE8wNkU8Tvk6UOvt89ygxoWwvsyF+N/i6+fJDYoCCCCCCCCCCCLkBBDDBrgDGxTrsmg4mk4ppOAqCCCCCEszINWAAIjDAyCVMLOc3XyJj/AI+wN1qIhQgAApAggggggggggj6AQQww6XaUhCg6T6F5aOEQQ2qgggggDuOL0233ESIFnPN9GlS/Pufl+hlyncxUik1hCsgAgggggggggv6AwwwQ6fikmowE2xPChFspZpLgggggEIoUM5swXYEIEliTb/yybSRqg480I+FT52aMYYgwgggggggggt6QwwQQ6zRSgiwPTf26X3GZR8egggggCCw7pDVXwt3DOHbUwVUfDc1zd+Ys+ldnup6cCixgggggggggguwAwwQQa31CAawHaBsI13u26QqwgggglqVBqpQSYw8BHKyxlZiVHKUq4Nn1+/bdL4ABQgwggggggggggg6QQQQQ6ZVUQwQ+DDzzVHAFa7iggggglDco7Ri13xW37K2teR7Rh9kqqVGmJ59w/gQV2xgAggggggggghogQQQw6+HwoDAase6431MOs8ygwgggqsx1+NhbJH40ITPndvGEKI96bSNgTzujdgQVpQAAggggggggggggQQQw6U2i4ghUCUDmObzxbiAgwgggjIbXgURd1JJUmBKLaKvwgEmqddtjWeq5ywQQXOgQggggggggggwgQQww6VeVKwmKy4l/UfK7CiwQggggohzgVCdzbzCUnDFo6cigAAEPHfTkd4GHJgQQ9sggggggggggggxgQQQQ6cYl6wxGzIdhS2pMdrwAggggsn7kdcW5DB1JjN7wEp6AAAAswsaNUItb7gQVFnwwggggggggggxgQQQQ6SuygQ1nwnlDFkx9OtIggggg17llZjeTTfwL8kYMxLxgAAEEWzZKUuPrKXp/u3wwggggggggggvwQQQQ6QPHgQTAOOy0PuuItggwgggg0qFy74+q1pjOis+lMSX5AToqg6DwZ9h7sWko0PQAggggggggggvwAQQQ6wpoxilktyhDnPNeYSQgggggjc1ruHmlXAA/uCw2YTzFA6ePuWeQWgg0luMijeAggggggggggglgAQQQ6XjnuFeL5PgRqtJiFaQABSQQRnK/qpdHo3VPgQRXSIUxmeEajnazoK2ft7446uwwggggggggggtgAQQQ6VlEh6Es1RGGW5683+eofSFb70o7f+JrxutshQ+f8kogpjPpjPeDXYU1o+5gsxQAgggggggggglAAQQQ6YEeVGd7haJ/hUOF18C13FP2oqofbZJmyjKsSeCF9mQdGcagkuRpkd2PeA85rAHtzQQwgQxQgglAgQQQ6Wqz+p7yfx7wqtkfLniO1JZRAGP+F56wK8JrdV5AwZH/AMWy1kLEEwpRaCWOYbA0Bd3n5hfic4IJoIAAEPk0RARdh2XI3rexKvrlTFezbL2zfPYKK9NgRUA4e1dfSxw+EBlXWpWcuYvSzjLEIsL99wqjF6V5AT7Byrn1uDXFwCGL3vdQ5QJo8/8ATb7hzJQyWD1rLkXaavgR0y8ciQZwecYFV8KyT/7GMu8SCFi5BzitNgpgEti2atKy9MubSfM94BSpNddofsvs45KjWkCZMc8/nDYP6lj+5fbRIQzwEuUkHp4qv3zOErYCIINumSaaTHNC/lC3mDWhwpk27rXrf2w1sQlEl/iW+T4T1PElZpWxsTn80BTGS/T5be9ZIxP5bJwairF40hBx8Kmt/hrdDURoyG2VLN+DZVB2Xh56g0NajWjvu2+c0NJJvK34Q7PvXLqrzGv+rRSEI8iHXy/Romx6wwBGPsMnC4g/dArlxRH/ALbE5mxvwZAHRIuGmxbMR+nGrFKMNeM282EW29u7K8YBj9ZjlKq6RMoyj0jsiVRyeYqTRUfDFjqwkxR0cFY0weXLx5HLIPFgvhxL83vSS6RwlhMcWIQK07stnGg8WdSJed7f5sHvcQ/RgkxOSr8LccU8Jgw/cmQyM824lwjlPbFhj89b3T4zjFqiZuDAkbJTZVFRk0jvrsctn0aJbEVagYyx0VPWfcFqGLoYrgwABJUAIf8AlOy1exByZhfDxa/OBFDccDclimDTBK8gLzl24DiO1tkdfkevq1YlCAXmJbKYmMmoy3Qw+JPgMIg3iWfx1S7RrWYFNQCAq5WM8crlYhOlkcVaoxRFcBbf+tHv/Fj27A9yPm3dttHWiBWyViayfJQyQW/g7oPFjHI0fqTCjnYEXxRJvnf7Wj+cwyVliniWjARibpzFpsY7qymk0CM+b9fMpvbFDyzjquSGeyjIr0E64QBx2LSbxnxQIBGSwhgyiZYJVUpDeXnhxs0LEPxkuS1OUqOF61kv5MDjtwlsjfFcYC0zJ7GEiyD42xxNTMemGkmcvwcYiiU6I5gxoiBhoZ28u8k6bu/BSF71sfS5JhSNW0pOxQho1usf8nj65AVmDTl+D/atmwRfdRP3+G4lYOXivMohQwxhhB4QAWiJTzwSC3CEmx6gIM6CKQr9pX67icgYuJgUtFwSr6xcPAVUoy3CMiCQe22ION/91yCFwF6MN9+Pz970L/4B58D2INyP0DwCP0H6COP8B6Hz4GAFwH6NyB+CAGF8J38AJ72IML6AAD3/xAAhEQADAAIDAQEBAQEBAAAAAAAAAREQISAxQTBRYUBxgf/aAAgBAwEBPxBpkeKXDo0zQ3fYr+lZHpV4PQpaZbEERo0RERFRKtIWqYxpm/0jYnY2So9He6bXZ+MoUTP0a/pP6f8ASrzFI2T+n/p/7iF2fobE14Vn9F/B2CWERERERoW4qKioqGUuImdD0IPMy2K2tD22aEiEw1hLPy4XCKNlFlGJNsoNguBRs/mLmlzrFEy4pS4pcd4JTEk0L6vF5PLGM7F+CkHMN8GOQaq+aCEg2LZuxIQeV2VFxSlKUpSlKUpS4mSYuff2fwvwopMRPFKdxInPdmtLhghbYlYhhs3xhClKUuLwRCEIJcaXF3gPv6vm2UuGxspcpsoJClKdCEnM1ZqZQIdDcoW7Y2E+EyTCIiIyTMxSlLhS4Q32P4UqGxt4XBPBBkGi5Ojn2xUmYxFKUpSlEy8aUpSlKXhMIg9CG/y3whCcdsT0yEJaISKufY2RVGFQhOdKUpS5eITCxSlKUpSX1X4Pi8QhBofQtz0TQ6fgfRu4pB4pRMpS4fClKJlHllLheEZCYH8/MPm0QnCZg0PoarHZZETZEnX8GobcbFoOTITFRVyBSl4CiFIR4SIREWNDQ8VE1/kfCExMsYlZ7DBPYtUTT4ptxs7JixKP4DJeZkwylLnfh0KF+YutoWx/49MS4Ti8q4DU2JQ6zoufU7Tsyuj0TGBrLQpsbfbkRSlF5IhpDYw0LP0axCSfkL/Iy7EsSvQ01mCVGNQQbiIzB2iVRLXPqNsbsQaOo3sawtC/hQ4xSaKBFzTRrFRVmjZsjHIQlL9El6VvRH6b/wArUY0PgxCU2CQVDCoaabRLCylMuPRQuXuHaKGhj6FTIIbEUp2eptGzeIQjzCExoqw+oun+lppkhSR2Kys2YpNjrtFtDpCEOiCCl8LbIWMY0kjdDYJEdcOhahEmaKXCKNlxCDCTyJodJsUJhsvr4Pm+2PFWlxtGGrk+5ruaNjaQhaQ6Y+0LohCEGsC7IQhCEITCwmZAj9Gm+hqCQrDQW7EtCm/p58GtkEtsWGKI7Dt4CEIJu/DVCVRk6Bj6G2+yJD7HgmYSoZIvb+Sro9Ah0h/ocEhaUG2KiRB4kNkf08+D7xuFh4wbY2fFzBIT4dcOgJyhoQk4J0hCHTNkHlEIQmdYiPQiIU/ogp0Pgdl/lH2MQ9Ee5tsdhCYmV0/h0xcqQyT4diR5CvQlKWsKe2QaExuPhY2NpFjWhTQWkFGHgpUSyuzoOgf0fNhiDY+8enXGrnZkxCEIan8OhDYsNYQIOh+pdQbohGh1kJgexcJGg9YUNCDNrmm8mjFwbQ3T6vm8JoePToIfclIQhBoaE0Lvn0w4oaPTZkJg9F6IQhCr2JlfBCEG8eiD6ixNi7CbOnBdoY+fR983sLYUO8JCaw8HZoaxMND0bH4mOGI1KjRiXZMJDZ4IQhbFJrik2CUYloipEDYU1dN2Frh20PfrffOC2EKwjoMYdnkWYyunN4PsSh5k6FdkITBUUTRMJYFg+VNkGkQkrxModQbonwXQcefR9846I4JKLHYTR6N0Epm4gl8VDFuZJWwhBZRRUyIaMkd75SDQu00QxNjVuYSw6KTaEY8+jHyYTaxrC7OpBqxohM0EEnKssQrgJtwCB9HUW3APDXiYkPRoWO+jZi6hR3BKT4SRDdjQ8+jHypDGlF9D3TK/RZ6Ml6V12KT0LDZWWyfHQlSljnogg3bpWJvce4yS2iiYu8G408bDPcaIUZdkxBoTjNH1Y+VaGJ0S1EJPpYX7H9D+g0IRDgyEEYV5wmUhNLs/Aa7eE2sKOyC0VnfYksJCRod8FGHeDINEMYg0PkYQff0Y+TWRGCCCDTg9CmMNRcBJJA0IIQ1GJo7QmvkiCEQxyLMKXkaHoUCnFnuLLggaFj36MfJtlCbFWf0RZEhwqQ2JobSGWbzNjZWS9kRCleITFynhCJj/AAOBmiXYmCS6EN0SDw0Q0N4ixXhcMV2F+h/Q1iM2R8mPlBwqIRJJ/wBH/QlGjGfhcD9BMTRA4xIjEJD+yTbEELFFpHCxcCptsauhIOVoTp9Dp0N/Bs/BoaGyjIysXKZUMeuhCmJA0QR6MCaJ3TKawxkJwoTMjGNMYPIK9EIJehDxbFoWsGROCJkQkzCzGR3QXQzsWYElSRF4JCJmi0MbZA7w0pSjYrwg2UoqxNo1xtJiCv6V/ovYJHp+okEDwDUkYpkJioQ3KyXHQZfuQEFYorNiPhixOaISyhQapJIkJbCxG8DZCsoVwY8EMZMGjGWGGPNRE0NTCZomHRSjFYmFXZUOGiEhBUa8wQKxC6EEhAoNBx4IhiBJYlI0UsIwsoTxTw04fYN7Gh5lFyGww2hz0xsYYzEimOjfO5TwpCcbxhCEJsZ/2GpJI1jZSM6EJ2NQzFTFtkVskIRCwh0EEJhu3gDGwt4SxBJjEJsQNOVixbGwbGqP8EIPFKUpS5TwTRrgIINThcUqE0Nj7K/S/wBFAvYQusIjEUsG+iGBsWKhDoD9I6ysNCCqlRUVCnF32IXYhEEhAohMomhng2PMMRsxaDhjSHBjYmUuaIIUdKysNFIicEhp3AhEREwhoSicGKLLKHsnClKbEszBa7O8JYWFo0EYFhbDZH6CRmyGxvFjEyNyhpmylKUohcLJpjSHiG0J4mEauLm4peCL8WiJxRwLOg+2RbJC8CG0NbNIdMSRoY+hrI8HZDQx5ppjD4Oig8UxsTYXCwxPDw+8aKiog/sRP7D/AHH5CBL6yuCtwVYW9wWRApdofejUMWEIQhJ0NaICGilG0NBbgqmW4eHmsomhtEYMvE3xTEy4UXCTGLofhlYVcbj2OShJCT4JJdZWV2JsQcFC7GqSZT2aIS7GwWELCYlEdCcsobYhGVRKDHh5ZSleYIQnBYuSYnxlsSxULosIEoN6CPtiwuDFRMbg42EmRkYmE4vZdExUMWFhCEOhlMJ/cYJRpDg2N4Y+D5PRRb+EKJlYmxN4TYg3cNiYv0aRH2FOgnlLglRIQdjwSSQRChRvBP8AS3ghMTKJlhRRTs0NIiHlsfB8mqQf8FhvghtIan9BK/RKxlM7FFjcskwlr5NCCBF8PrGlZXlYWELKKLDxseXl8HyuEsaCEShuyxmxpkY/RgMRcglERpDaGrgst85xSITEFwmKLCwnlFxRPRRsY2by2bPCjxS5h0NiY2KYk+hIdRRtjcTMTiLBKGG+FxeD+ifOzC0pRZTFi8aNidGhohMXgSI3EMY74sYh9l1gYaQo9ELskQReGylZ7hD4I8z7xQ8IfY8LkusLC7FwQuuL6FhDEiIaGeD7OmKbE3g8LL6FlFO2FEz4eiP/xAAiEQEBAQADAQEBAQEBAQEBAAABABEQITFBIFEwYXFAkaH/2gAIAQIBAT8QdtY2PwbYCBAcH/diy+wr7zUIzdkLa2ttvDwh0tLucFl9sPtryYyggEfjz/4P/wCssOBesUdwrd2tra22tttrba2vOsNrC32y1CzkI602jCvcHkm2WE3Q7uwCT99NSEnPZJEDYw+GJs6gos3kkOd46urr8Zd2WWWWTlhyDRt/32OMh75bxkwSZa+k8a9QwJRpbwG/6kWOoEI/p5PhAE5I7Kt+RPPUbB3OSEH4239bwQWLLOOudtt5n/wHITA4ODhYnPvEhzKIeXin/gSZ5p1OJxwsh3FPX4G3V1JZZZZxttvJstttvO8n/wCEcllnBBOTNhtt66trRsW8I928dXPW/fSIsilwxnPrhyb9teTjbbX4GnDbbbeNt538HB6s+/6vJyN1dXUuTe087bduoF8Iid7thuxPf3KPrMTI9LP3v4238b/qcDrMf6P6E7d3djZZJ+VNPJRbDoS6u63t++oLIQhvUCFhOcssss/OcZPOWWc7zvO23fU/6vv6Hs/vLLJOGUzi3i3q7ktf7wyHpBzSYMY8nd2W222222/rfxtttvO22y2y8O3H5/o+8nP2bJttLfySzjUDd8lnken7XktE8m47ILsYJw22Murq222223jbbbS223httttttpYf22bHf9X39M/D2y2WGHlZZSgJNVvfE9v7XZPpeHAkf84R9Stttth/e22222228LybJO1uugUXELv+r7+Rwvq0Tq7tzhvGWQy4XvaqIs62M6O7tE9v7XWWi8uPtmxq3b2M5kE6up3uI6rUe51Lybb/AIgCy3WS1d843fFq6soi2r/q8nBxtCd6JEcbt3wTLV3GxCGSlkzYSDuxBzZYv2sut2F52X21nLwQdb3KqtukZM8MUTAxDbaw8Gbbxtsrbbbw24oB6nu9tlghZ/0feTgbbQDFzahx1Ju+7O69nBpfOy8NkM8Q2EJlG2L9klgupeY8g7t9w6/yUi35blsNoaS9NbvZy87EfwG289P/AC/Cbwj/AFeTn7HhHXs++Tq2XvcvGVaW4mK7tJ5iNyHPLb+JZT8rl7eCeEdF4tnCbRaV2F/Gy9yiloH8tbfx5e292wlpP/8AC0pKLbPkqHIzD/V587h3j7b0W3dvWbOuKs1IgAxu2G3h4vPHn5S+WTLPSG9y7xJFEQMLZpDtxllkLZDw8Nt4bbLbbbPTqx6Y/rBfLdumhKHHPhu5qDa6v+r7MXyOCHotssF/2Z8uiS9y2uv/AJW2w2229XfqAw/K3/LcmyKsOXZ9oAwTAPHW7FlkkkxiIM642222222cGxaF7bqDYQ1dxBT/AMiyOrNYF8DM/wBHgCfIgsh6ifXHyfJ9JeB//NbbbbwMP0+8FCb1dxTAv2/ienIIasvee73be9jmPI3hsispVOUyG+yW9R+Brhn+s+8E+RHBBbwfOG7At7jtdCW22w2w/wCAz/8A0s62R5OdNl3vCAAIBjd4TdpR1Esu0gHJsTwuLF3hYHBh1mXaeHywryRz9vWHa+/6PDHJGQ27HnGS3PA0JdLc4bDaQz1jz9Nth/Zqt3WLN+yuxMkQpZqe2sQ0y3q3OuDwAnzRIDfdal0ZamRqWZbL1LK7iPx6kcW33/R/OQQ+RFCbe7wcaCeEtsNvIth+WfJURt2hA/eMVydeR7PN0Z8T2mLtkmdnCSuwcI7VkV4lh6sI8mOW7DHH/q8HJyPUthM+s9c3efyOlvAbbYZ7D8s+WyjosSbMpDIgKIcOA/J7ie+pdzNlOR87+EkMSnrJA5dXluFOiW3xdQMcsuoYv9XgmHY42XqfBn7Lvx2JdW28CDDOH5bxwsUXUuxaPVkJbbw6r7OenBinPr8M+IQZpKEb+WIZFMRmxy/7x4J8iOBnxltePRbsMHsfcNttsWsvUth+vW7N/wB4epnAwYAP4y6jdl3btpOp7lZ51+Fdu3iHIsE9qx7aCKk/yMe3Vh/YD+2HkT7I/wBRiJ8i2G+LoZR46O7uD2+0PXLnk6JbD9aD/kKUWJ1d3Ss2bMCR7PHj/wB2ZNhLB6sntiTLXZhFHSWx6vtZJiqSOf67XKuRLN6/0Y4fI4LKRl1ln+T72ldSR65hH0t2+a0+2j+Tj/8AgbsEBhIlwkp7jOo4/wDpZssi0J/DmCgfb/ra7fx1y5W0zW67MLc4t5+32f8AseSONmxJwQEbtBfHI2BZZZzke+uNtthJcvV/yXTAPX28BBzu0Ml6twpZGmWX+ynyWYftq2yzpJN19kBHd+rB0lWxkmyzgOdtlv8AseSOTwH75AkWhCNlnrLsTJ7JsybMCRum81euyOGrBYTrhuzywSonyb5f8BJmjtA7h0smHGE0lP0hz2OJIqeLeNJYZB/ozyRxtrA2XdjZOwMwlpwYnMsu3y73b9lT7Clt/SxututhfZ15JDgB3CW5bMGcP+UH8m8kz1lg8XwIx1WOuTQcwmzyLb5kL7dTtgl8kp1Av2AzdN1/LD+WH8gP5fwlWJd/ofl5I5eDH2xZsWLP9vEkxqjPtvXbGfW/9yn2xntr9lJQID23vCx4YCP4gZiU/ItEvD2/yEPUqcDosu6EJwxXd6mP4wfQhesMHtEJpE3Bmv2YdyvGA+wvVl94xsrz8vcGTYnjeDUIss/GWRbD3abW7kZLV1ILF9vqsI19sPsf1tvLbLyVvExBexaXtq9s3Ua7GLu/qegyt/zuii+mO+2eoV8gmwny9aa+XgTg/hj6UP7wXFx3psUH1Zvt6EUBfyv+3Ab7e+Xn62csLECTMYwdrkLmwb+Elu/mx+Wn2HgQvl/Mge3jOIaO7su4V2JbS1/YxwqU5IyuAI7mN/wv4yfuX2O3tmyviQOrT5D9IfhBYCJYfyRmNJf2T9j6w4L1D8Ld7IoGFl8z/FpvtnDuNcbbx3PLbzlnO8o7hnSCxYEz2RYgeNg41jETP2S+wX7a7dod33hYXuzxCh5C+Q+kGKe84xDWDBart1vO8Q32US/ELbK102PKB67Qu8gHyz/LR5BdQiyHIZT7GIu7Ezh95z/BYd4f6z8G/q2X238b5bbZ2YF4bC85beEamANWMBbL7god3/scaSGX8v8Anf8ACG+W+K9MnAiyz3JrYw7icn+t9MRO2OhsjobJ68tbHgp6b2ssjCxCwXjYne3ccEuXsK+2Hvk2223nybOXPrfVn4SLuE+3z8hvAAlCXb/xdPka4A/z13wdwTu38IOO98MWJHiXz7AMI/7Pk2XVnWzT7f2w9W2S7LR2DuEYdcytHZ3GJ1l28Jb5a+TZPjQvsHgID1Cd2WeRDLrhu4ttOcsbUjF9vEjqcjrgLzi6/BTzln5222Dg49I2y/kGGnC/Jul3ny+BN8QnUFrKTqKGbf2WLpKUG9N7GfcQ3RZfI+aA+T8EZ5eNPwALGMGWxNthsHBeNSFjj71+Mtttu7Hjf8Hn0m8xkPJlB5D8lOgvhT2pd16n2feR8uneemQ+hwpGdOuIEbJbREHJQh4DEms2eQ2dT7pPzhEJ0ZbWOEdu36ARY7Z/ZA+23X2/oyP2R+yP2B4zKb0l5+iNTp1fTkPd/wBI+rH3h+XnyVyZz1WtvFspbxIsXVWAuqFk42HbF8YH+QXyV8jOD+Wg748W3c4GIneA2h+cau2ckMQhN/X+C+K+K1tfbSPdIO2D0GamfWx5e/jbYawZwzOrf7ZvIyEbNndAL12J9vse5MJ7nvriRC/nhTYxIP5fAj+NhZEheRDu3LLoRbDDY2McbzlvG9RbDDDFNW7HDd/ws/kF5EnAhOE/k71Iny6+fpLWybPqdbLLLLTLZFN0wgI+ymTqe5fFmdz229u8UA8tp0SvC0nfNv6pp3ZJh7Dsew7unB7fI9m2OpOB2OuGOTq3jW2cS39LDGjD/bDhz7fR4w53AdsPme+Ms52GwYS2GGwLCwgLC6tLA6v4IMmRnq6EL2WvUY42XtGmrWhYqG7e/YZ7PryF8I663b2Jb3De8tizY9ljc2DYlvkOu+CxtSMJ9ZH7Jvt/2l/b4WC/YU7l7t2xJ3J/Mt7n3uAkzz8b+GymZsc+Z5emxtzy1M2W6d3Tbepx3OzJLiCZs2ZBjmxehHR+jyxDer+dpnXFBaWy8XsEocHqTu0zLc8jdjjTJ7GP5Lyb5ejZr7K/b/rA/eOM9wLOAJLqB4gHO/4ZxlnOFpaXU9cu2Mltgk5mQNm9CesZ62jgsfZHQjpgdzFC5HkOsI37D4v4bAj+CA+3R0SfljCnC7Ah4yx2MC123uHQT9EH5aOxG4N8ZT5fCkX0yfbqk7DY2RybH/wsEll1M+R1Lbbt1up3K6Lbsg5YPkIayC6xW0Ng7QtrTuOtkDkb6JfWEOp+6N6xdF64mPcTdHUFszlyEZ27lnlhNEdNL4V3BJXwr+aAIDl0+338n4Pwfh5Yjh4Y4ePk+8hwHV6TH1fJ9XTpN1kEvuPd6X9LbfbV7a/t7iHFs2e8GL7Pl75328QvvB4fye3/xAAqEAEAAgICAgICAgIDAQEBAAABABEhMUFRYXEQgTCRIKFAscHR8OHxUP/aAAgBAQABPxBe2IKMsxEv4WG1lCworCFtuIX1Cx0S3RG+5V8wo5mZjLKpkID0yygQ2xAKihx8VWZleUReJ7x+kEWhEbWTUkvao0wNiMRrcpEzFgY8eMyg5ZaaUu25ltZU5SvMbc/CvMcGJgVmY8xDtG1BNviE7ywEpSoh2wPKJXKfdxu+ZfaXbkuABliKAPqHSGJpxUu0tOJRQhcomjJeiGxDHXlnoEtHqiU0lf8A6QroHqHUnkCJX4d5I86BGW/cLaoqehL+J4CL8E69wBoRXDOV83KH8AvikGcoS+EB6nGS5XTPBp4lVKjKdSnqA+JVQIY4l+My/wDZP/ZgVxPU3xPGokK6nGoN4PqZlxmaZlk8Q4MEre2Udso7ZR2xLdsfJE8pR2yjtleWZmXxKYKeHwV5SuFyjtleU9ko7ZR2yjtlNFfcL6jumB7uAbyxAW2erAdXABuIPLKO2U3vErzHHLCjdviWWYVUNsrHwJXuaJk1B8s23x8AX518qhi6R8gzkgHCwRXUXUoPm7lZuJcL5aZjVWS3TcwxLZRzEVmrxEbviPdDf5ggi3tNMC8BN4m8y8X8Kqr9xm63HrSPRh8EtZI7TFO5vRn5mAAVcw9M5u0GWSz4f5cP438X8V86fxNzEf47aIYamXEtCFu4GJd/NwzzPaXZaUwnEivFmp59JCqxo/x6zEuGMsS25aTBQ5/EcM69TUvUCcS3iaTyg0VxBcLjvv8Ajk+IQL3iOwN6LqWSsb8TsKeol6H3AtzmCbQlDqVzEK3LSC5g16mFpvuaJnfcaWW02REBTAFHiCsxD8nUNJgHBCg0LglHUG7vLD/UQsTAqDHt2YdpMy2qkioS86JjDpzAGiVINb/pLOHidHMVNh0gpaWYlOP51KlfCkpKSkr3Klfr4S/kqVExLXEyysr8AWVO/wCF0/C7eJ/aHqW6lvBKKsj4wpxMvECZeIplGNwRELpT/ItWdzANzNNwowiK1KtMS/w8MNHwtRRylWYlVDfwywYnY5+KqcRfqa7gGD3O9S3kvDALWE5Y61m42NVcAPcAI8pSvUqOPgRKcFvfUGiBO+It7D9IuGyqAMsV+ZJah3hDAcwBJm4ahumviBJRi4V0CpcLL6iBZiYjf9QVXlpwekyYU5cEA28xu3UoYA6JXJlfIFf5DpglSpVfBkjdMPmzr4AWKBrMIpIKBssqCVLOo5RtgjrNSwyAo4P8c6hANXqFSuZecQLZVfidMNEv47cyqFzfyxlWRDd/cHw6IVqE1X6hGFtrcy+I7GHq8L5gVZy8RKN46jZRDESU8ajjqNdEbcRHiNmrl9qQat5TIeTKO3ZJmRVdTS4Nn5Ar7lOPuWPZFfUAcXCoUGGMBbMwsRaFeoiiG4oUYw2jGxl4jdXQyqI7ZJIiPhCm7mYGAu/cqJ6iepU7Et2lJyszMzMzMzMzMzMpmZTMzMzMzM/cPgDxEHEoDxP3PthTt+FI+IC95l+2e7PLMvj4tuuJVlFy3mCkR1KNEFdV8lQw8xbXcClu2VF2SZD/ABnPwDDclUEyOIa+PRM/zdMNH8BqMR7/AILkJUjgVEWoZmZS+5RHcM1bi8s5MwKasavmFk4iEhL2QMhHOYagSrGJ4nriI1qWF2HmBszNsQUYu98jxKIjcKB+RUpaibjYXKaiMMHiNs07hWUjEDzBsqZ0x1ahgqH1YcnEpoAC3ilq9SH/AFGxqWW2XFsjtePHwpyxr7lPU01PSWMxKJRKlExMTExMTExKJRKlSpU18CHMp2QRNzol7uopZaPiVHcAl1xEwEiZ+ArMoalksYCpQglazFepnqAdxGB4hAJhUKm9L/JSaljZAJAmaxDXxbkl2/zdMNH8EvEo/wAaotI1JdVUEHMwE1CaDfw3NRAku4ua0blUbdDL4gPMTjlczGK+EmRieRHwPhgxFqbK2tzd9PzJj4JU5DA8SZ161DwJ9yoiqxCUdQEuANzjJHPEPAiwvMOrJlykLt273KjQM3LTC5lR6kacRfuW5i24BWYgJngmeo3AXZ/P9uTA7n1C5ln47twA4RRQL5gJe0x4ltBFC6HwkpfHwrMqVAv5bTugSJTHwfGSWwJ9QmHM0/6iBXvD/J5MGD+uDghuaQ/m6YaJUqVAgvMbfwsIZjDccmIPTEustzSuO45b5hmN1iVaCVTHO8QswbuVa0zBCZqYAqe5qXKqYYE4lyhBsY3LZM01KlfkdTp1KYU1BQdIddhmI4upYKX1Bg2ruW5A8se0gYTEfkoq8iIbgtHBL3ovo6hZqt7i2iqHXMqmpVYcsR7CUOp4I9hl+UD0z7pSUniZRKlSpUxMShwfCzcrQlHxgNQu1GK2xSCS2BjAkp5MBrb8CkqWhtByZS0Wm5R9Qp4gDFaqXFxiWKzcCWloA3KOphyTjicQOQFif1Mg7f6lUS+Of8h1B3CZlcKgZuLZD+bphonPxiUuDj5zLZcQ1RAphHfHdiKhL1n4uX8LUyqDeyaj1QUO5kQNRH7gWxJr4vM0YJG4BTeFRx+UyCfaBBGhxcHQalowueIivMuZhrrrKEE9wZSsLxSsluSZErbbAYy29yu05pTg+K3j4rSvEz1HyS/EAlHEVf8AAWlpaVPSek9Pg3zzKnuElJjxFrAEtjPULeGF8xn0h8Y0UFy/H8DXxXwOV7lLELET+GXEWCDGNy/BmDCbkVZ/khmJuu5T6wOYP4XTDRLz8As0w8PgF4hleYVrgZ4qJcGnGo5hgqYiSo+JnuCy4GibJoltlgW+4V5y9R33DGUUqAQyK6gtcQXc5YibwUqJgKfyXSSsmqGBYNupQeoopt4imEcl7lKU97QuBV1FKKjph7niVO7fMolDKZm5cuX8V80dRCyhyyqxMSiZfx9QTPUBdyncoczbvEo9wPbKnLAl7lJdGiX4JcWZ8TP3BbzUttlXuVKZSBKlSoYOYq4dShLt1DKbQkeCJYcQALrMNpTIQIGtot37m7f5IxaK2alSvwumGiIHJAvmEHJOpjX4IjbUshrM8P4VcCJKiYiV8ByzyVFw6IwEQYrcrVDExcrpNywxAsVHg6IP7/5uvcFdNI5BqL4gF4vKa19yvhSWErVS6y8oiflKJhLOpZ1LOpTqKJqe0YqVK8Svi5z/ABJUqVKtlSpUp/G5uX4IlVUtczIwVMKMrEI0EuvK4i6uc/8A8U6YaI9BlDQSzxLJfwuFdSysE/Uv+N/P18C5U4Z/xnI5YwG+YyvpAotzskyzRM2JiSkzUwH4THb2v8xvosghiikT0RtlpOJQzcInOUS4ozFTAVcRxUZniam5RMcTD8Er4xKiTKUxJ7MqVKlSpUqVPtKlfAKlSvjLTMTcCGPhdzEa3LlI9IM3olPUJBfA2YxA6gHiekHvUt3DFETqVUxLzMDOCOP8e0MTLzA3mVfH43TDRLi63/IA1GLlkEZZ3N8/NSvipUqPMxc6qGUTQzi45iYlZJK08Ro41PSUblBqDaZviFz9vH5v6CEL4SjDUoNLV6lCFNBqbIs7hoWIqXK9RyxCq1AeoncolnZMMqKOJ7JUCVKJRMuI04/hSy0tLfFS0plMA5jRz8JKl1xBXhlRwMNQPktBMMwv6hKgwWy/vC3NQvqPpjvTBrmGZXn4LjUIRVyjLbqVqwwTj/ItxNcwrj8jphojv8o/C4t8w18r88prOuyMKRA7qUUTJEUB1HD4+SeGkwvMfzf1UDiaablZp3UF6cwhebQ4lJphgdvCh8/GCthbEN46lRnJI+MC3iDUbMEpuK1qLL8S3Xxa8SmpaW6/jzz8OpmcTjmF4ioMzUC/glELmfqGszmZbhJb4DWZQzNK+BAV8GvnRhhMHwqZSnqNkTZLoOoNkc/5BuH5XTDRHf5xj4QqagXj4KSotcXHnjiHF40CZwwSOUiPxQGZSczE1GsYjDNVWKr8pfmUZoB6iBDRklxpTUtGazF3DlK30hQ6/wC5jJNB1DeWNQUXl8yu+CJdLKizAnZUS9zlcp1EdfGkqvwVeGpaqsl13GpueQnkPhybCZNkt3Fdk8hPISgqyXE0Qw4+DnuMU6gTiUHJijUq6hTmICNiFkyz2lVzCvEQ+JcPjPUSi4Nz9nU9IOdS79yzPKFXUsD1MriHLf8AkBb8VKz+N0w0R3/h3CLnEzal4pljFzAQx8YLZRguRxjEO0XtH5jfoz9UiZg6eoKw1nMqeZYzULRZh3ELKfqA6B6mZfDxKUEwjmO/4FJRnrKxhyT1hSNp6T0+PrPWes9Z6z1nrGcYYfwFPEpKTolY+Ez8udbluoK9T0npK/UrEqURIVltw+MBxD1BjUDBCDfMxppUcNf5Q1+R0w0S0tLQbLkRcyhlSpUqV+CipVS2oKLMTJLY3ApBplGxlDqrcXKLqVU9JQvFEwqObt/K+pSp5MZQ4GIAu5dDwRGmVTRRLR4Mwb5gIHMWUYU26ja5iKh/cSOVYjfUPhpxHwly5ccuZRKPMoO5SOEv8grxLV1EI4MS3qW9RHoliWy45IY7n7l+4KGJZJnuFEBKypmWIvxPBM0g8ypGQPETUFDDVyhxLuYBB1iOSe8ch5I3AyEvb/IGoJlsQ/G6YaJ38LZp8YIUlZWVnVLf4X/JixmAX6h85cnuGmoRYYxVyi5zEtJqZm8NKJMAqvy5t6mCbrD9NAbVxLvRDXsyvnT4iZpTcC1xUkQ0vPEo40xrKLgK8ylSvES+ZUr4VKlfDnmXhRzUrzKO5UqbVLwpzPae3zM0lJUCVKO5RUK6lD4NSUyzENk0galEA6jhqeXMpPSANwsuXwlnUT4UTb2l1D9zN+D/ACHiGoGJaQbL/E6YaJ3/AAc/NSvgcfFzGBvMC8ERxD+CzIHEtyGamW0dLHMvZIlVioFPKGZgR1EXrMq5UbYB8Q5nNfmAFWZS1D4jRlxEqDZMfehEOokwkKXoQDfighfBqN1oAEyn/aUHBG+osxuW4l73LyrcVxD6p6SjxEHE+0oNz3Z4EXMGYGpfqLeJ7lPEBl9JfSXDIyZnrLS7L1qE+hGhxGxAxEUq4KLHJLBLESBZqV4xKSvgwtYgV9w+803L8pZ4lNsLC+VSsajv/HrJCGvyOmGidy/4hcqMpqGo6ly4APctNQ0uCVKdyncv4DglhY4hUaiJTRikwE3KwEyJZGNkSKQ8MRq467t1AV81K/JVTNvMyPqN7DkiHqAjFBsVDcRiOJTWpTblIjfJkYPEAfcB1JPvNuZbqXRqK3qYaUwszKTBK0SgwyhKblOZRluEudM4OpSu4dkxTwQSJeZQxKnEsiw4lhBDqV2meC/Mz1LepfSD0gKalq1DDU9IBW4pWWSC5Ja8SvEqVLS0tO6V5Jc4xGi1qNGs4wgeWbJiCIHG7il/45FiGvyOmGiDLjECtGPi/hcH4ZS/iHUAmtRzLENy24OGBCiDcM4OZ/WhpJVA0IbdUPmP5RgJxuVlEqiMcTmCcxr8glMfcUbY3DQmaiBVyTDwKH3Khglwb5+dDDWulgVTRKlSo+VEQwq+CpTTAHipe09iLBV2LLwxsGYBD5IOjGPM4qrzGXP43dRbBkr+Hs6ns+auQkMpVKSupUr4YTJxLZbBPwJS9wBq4Pn+EHLlxaqsy2uTqOnhLG8AaIJlJn1CSBtmC5HF8Tn/AB3iGoaPyOmGiIG2luIq02SqpaYunxS8xQblMJcz3Ncy3uWC7mTPEUKrmBbF3hiJKrNxoGJnAOYyW7lR9RsOItQoRfUvAYtxGw4Vs2DAYqUxG4iC3AtzlmicauLb+RmbmiYNdR1Xqoo/FoLe+UaEG4fFXD+oXsEGCYCUnER5wdxAwtcyktFBLkpfVL4c8LuKkR4Y76YdLt2uYIDHaiLSjscW4ZAy6gM3s4lnUvoijiZeIErxPp+ITxXwWpmLiblJA1Gzic+fhaWl4UclynUT4LvfwV4g13UKczB1K8TEsNkReC424Q2wNX/aBNG/EvdlfcHuZbgYEtuoKvQg4AlZ/wAergUdzBqpf43TDRBQBmalWwCFdQ4b+zJKXLHDG68R1v8AizzwRcdIqdbmfOtQml7hn4c4lDmXb1P01Kog4VakjY46nbGlZiVCuUiWVcz/ALi6ElY/L3BE/VStj1DuNWlvvTh+GppMj1HUQllQglWXAQIagCaQyIOnFxvQtX3FdCuYpmU9IKSVzcCEU5JbYHcElT7Sjz5EtXmONP8AH8vgfwP94ZfHglk3g618T552gW/gZVQA3A6Q5oGOpUwgcqbl4nLqUCjLmeGABmIBePjn4RdQrapi1F/5F1mEGEw/G6YaIADV28w11yLWGM5vKCA8K4ncoUrLxFWBlbfgGYhGrg5F1ELqKFnCW1C9QABG6VKb1KsDLBHrZeKIOxMpXEQUMRirDDjYdQAAgeYtWIdMC2jmbafUrthEvjcH5Rs9xKQvlA04SOIOITmlS4dsrECo/ChbCoSAgwy/sajsVp3DvSm8wyhjDC4oc6ZVILTABKDPwmj8QOGHcAXXMroW5HUuQGuOYrnT+4JeX+pSUlblZWV7lDmUdwv8KwB8AsAalN4n9Pkp6IXevhJXwXQI7YiMEOyX6lP1CW1cBK44Qad/UGpVsr5qGnxG1LDdzI/yEsqYwWX+N0w0S/c2rkUirwYLg0utQjkYlBiNNai7IHjuWqcBpj5kS2kw9zFIx3BYLlUU2XvBQt5SncTOZlrMBTDCTiHZiFatygY4h0BjMEuZYZiV8udyhvmW9i39TIdFflAv1CvdkxCvKGFVxBSHBDc4/gNZg5L1AaTfctxMzEQviJQXhriWQ2zcW31j+VxlK4iUHXhIu8mRKIRMmpQg4npK8SvE9JXiV4geI+p9So+vg9QCaleJlK9z6n18KlQLmcMNwox6ECvcBUcMwrPSGF7gonw/y4ZUqmR/lTR+R0w0TcrlzPDU3XUrK1T3EqTUIzP9jmZqa5Zb5/crz8Zt6gt6TvM2UiAq2C0cDDCtgE0+Zdrr63PRBHABvmNYbQNUKcxwpAAKxNcMvLRLeMQFL1GlZlYiZuocFdotcV/lqk2wL9sqX44lQMu4GmbPFTSAyyXcwAauDInpAIgySgH7h8IY9gUqzqbSq4npMvhf4V4leJUrCVNBDXhJfMTVlFQdQbx8b+fifN2jOE9IU8S3fw9fk9I5ah4zDRLQLQHgloqWJV7IdCNi4o5thrGpSKv83SiYSow3pxAoTzHf+OzSGvyOmGiDOYHwvGXzFJxwQOPJ/IQvpUVVrSojj32OILm0w9QIwc1BHPAsmIs4iHSZQQOGUqtwfS5QprU5zLEAwSkEafhErBCiklnFZmhIU8xyHr8vFoL6iRL9yonjicqUaiqni4PIhZLbjrcurMOtqV6h5o0H3Cw9DGrkZtV2mNkB5+LTiW9S3qZZUpiMpgJuAkh68oli2U1EHMCnyvz8VfwpELI3VVKeSU6lJSHT4UlI48ShhGkrEAlQG9RK3C0vXwA86geakwLzFHCahFCFcSvp8UBXeYAeRR59yrf8d4mkNH5HTDRKzKZUrMznzLhcbgQObyxh8O5izuHRNyrpPwTTKL1CpFJeo8J1tIFESKMAkRzERljEFd/zS/1A/ZB2lw36jgnP4nJHHkiBmq3NaskArsY7nn/iXAsvqEGDfiPRGvEqPbEycajC0K6wonePh38XBL+OGZZFZDU4m7ngssfXhHDUKEvHCYOpTBqCjCVKlZmfEqtkw8TLxKZTLcQG4phCJuHE3+DeUcwAzK3dSlMDGJ+hzcLValBepXtEVoijgalDmW4nmINS6qGmaVErwL/kPE0ho/I6YaImdT6qUVdxoxOqnJB/aLhLy78SoHw8xaMMksKu/wCpgTl3UBCBcMpboLY1jOOIB5rzBb0VEdRAMETUE+JfuFDLKXcz1LCLlLVApazAvQ2fMyF0flyoXnkhtLNQrksY/wCoS5L5lAzBpiWlSsDV8ylWB3LNVuQ3DFwas5h3f1HXiDigshMBCkM+Y5ajnr4WvUMtYnpLaxLdTBPSZFcwaF4lg+buPe7GKCWhmXvxF9y/cWbmYCJ3Etblu5fuDNs95lzK9yoVVwBxA9SvUAOoh8SghXgQZw+4HJlN5KruZqwx3KXW4m1U6iPIM4xqyyADXsuJgDu4Nq+4hSz3HMF9RVLUsjti4mrZdQNyBiW5tVieXw/yQxDR+R0w0QK6+QBLuVVPmJqk5ShGb3/B38EQIh5YUYAQIEDGLmeOpZ4hDnDGUwivghKROowTnGeIrUsfDxNn60gzhkj+RZnFSwvDMrcUSuTjuGpUrvqaGNYg7CQs3LElr8RDzsji4S7JsNsEuWLtmG9zpC4Y3NR4aiy7/i5m5dfIQcbkxH1KKquRFSrJXmVACNRDIlHMqVMk3x8GLdQnH5GkquIeVzkVFYvsRgle5hF8XuEmF0XAFojGHFQHbh7l9t+nc0EHKImVwdsxe7sqCxHmNxV4YnpUtMoMTWWYwqHhi3SPuC1a4tlcLDUWamYmxAL/AJJDR+R0w0S6VBdMcMTCW5iIFcwEXSicly/1/B5jgir5VFDpFwuWb1BwYg6RYRcMSnuV2leYiFDFJKnEQlCBY/ES+4WQtiYYktVJl/S3LcF0uX8hliu7fEA8xcIbVOgP9Ra7D5I+QT8BxHlDXmLC0clTR1ppggoBwYhDYDe4adLlAFP7gLupW+xqh7JTrqYgSzUxU8HweCAeJggXKQd1xG2hqNSbBrEUxeko3iFSqnpMHEAeI3dQxcRvxMOJbGJVcTLiX7mbEPha6SukrpFvVxus+DtCtR5jBOmEg6ZQfEAqW95dwFbUfcTFIeIWozc5pSQ9GXbKzlUt8wN4qiC92HbAFVNmC8sQ8SiqSUN1L6qGGyfqc+YFG9x2xn73+QtEcJ5hg/I6YaJS4iOEy6TFHzPUclCjb8Gvh+CLNXCKMBhFZrmGkNnzcFYMwOplxK8fH3jWlgLK+D03HRCu5n9R308ItDglfURi5UnPr4PxaOo2gO2VFy0nORAZqHRTE+4aUS8NRigOrxAAElq5BEr4GOY5TealbIxxL0VqxxMKi+og1OkplMpqGMywhV6mRrcHI6xiCAqs4Dc2lFKZIzUeb+LNZXqU6iIfCYz3ntKnMHyhZ1EHw9pSIQXCijS6lUcgxnjzHHVFwxuVFqwsWzoTkxuZESYso6QYgUg2WmInmi7RmUD0TW/jb5WofJLRILZP77OIw/xUuptPyumGj41j4cBHCpxARwMbt4DH8nKciMyZYbRL+Bm6Ka8VMghAjHv8WtpL9QVxjLc2uszhty19QCKaof3LVrjf5Nw2PbLmjBVYhpiXehE5C4RwXlfw39x7MLV4gu8RvMJ5tQUgG/DAkbqj1KbaXWnuazGFz4ntNmYTZu5scY4gXAwgYOUvfMQZAppDBULe/Cesv1L9S/UZvOSNJs1mZkzH1ADqeqRfuZZqekco2K4gNS7kI7UU3GUurVlsJfQrUEEu/wBRrLTqEN7h4TCYg1zUSqE+pgGrxBKNbCGtfXxt8LH8eIbmcaauX4f8fKGvyOmGiWZllwA7nQzEbaobmTrwYEu6hH+Hg0JSRgD4YilyhkaAriC6lPUErOZRL6lsy5hFjiHXMxckTF4Ix+xP1Bw2Z+41s6fkJnqaWEdNmEtTUa+uMqxgcQB31ElDbLeK8sbabfSXysTimKpiGcYv7iUpRNMK6tYMrE/6HScTqy7LmkLziFCioQY1HdGzcpcLQRdan1EDVSw5YEAbDNyotSsalSoEAxAlI8CfUhqZYymGY8RLoiO56Ss6gpSVwvLKHJp9wHMCoQsEDm4/agyrquYeeEG6ByuSO0LWdFeoa5B8TH10lOPjBixuvjf8DcLgi13N54/yZo/I6YaJzjhPSAZ+o1EYd/qOJEFr3Fk2H44/hWKvCClZKPhTApiXtLusp7haVlJSOWq+FYNTLiFEF1iedIeLG/6+CL935EsmJW5QDKClGIBGqzF6RH3GfCBCrWRaw4IMWdxMEXpmYftw+eWTcquvDUDOtm4tLslUZimr1GoAHMC7YwIARbQZQjJEsUlQVEWxDmY7bEHA2PExg2rRuBbRlZshIAzyXCwLE75npKSnU9fnD1BMH1GGoOjDC3KK8xWsxY8yjQxx1GrqV4ltxcoQQaEbqWAAAPBD9Af6lLCn4Uyt6lhu5fK4GCgWBcvZ53MvgZjv+RDbOZ/ejkOv8ka/I6YaJRfwCZL+pkdfe8S0KFV1mA/b8cH8LmM4soY5GpRzLsZ3DeHc2fPCUbEKMVFeJ5Il5l03eJUxHBYMHxjq4guoNt8VAfyH9IYxQ9Osyqv3+Q3AEdS2bmm83CgOFNyx6tB3LQed3DWVkJC1beUbpkI4ujMgslWQqnxGwNpF1HCsbBHQEdiKEx6s8HMUFkEJnwRzcX0dZzLjVK4EN3EqNiFGYMc8wBmKJq4NItUQqaML+4XIhWvEp6ljiWwL1M9QTvHwy7l7qM4xFbGiCD/hLjZFurz6iiH9I1bbGCKuJS7xPLMOY1QTcr7WjgYrKAaalql0qfUoLEOvhlEMEZiFzXEdyl9TOE2j/IgbmxLBTFwbfD/IEGorPyOmGj4xFl3lZMINrceXWFv7jquvh4/hYkAcXNRpgIWDDa4y7dxxRrFSpffEXVQWpZLqaQZc5haUcw6DJ/phw32/7jj0fjqbQEKh7hWiO3xMEN7m21DcEKoq5VVfUydzyfEUkxm9RIc1YxK1SrZiT2+P9Zmkql7IAu1WMpi9QZBbBG/uC3rDV+o+EDKfFmvULGoWZphtISmCXEKIgscwQ5QwuNipsBMFWIwjUVOCLtK7jIrzHKALm5foClFOUN+iOxy1mU5/h17lG8x1OPug+No7/kamkxZL/ZHn/k6/kdMNE9Y3NRuahSxhuDlAqYF+2O6evipUcTTdxWWTY9TAZdSqZmZgKgMprUJO0tlLKJUoyvxUVI4St1cZUuWjS9S08UB+otq73/cBfk/JaZmBrFMnc3umds4YJYw8Sg6VTcu3TkJcM98sQ6lCLWoitQvqbZlimgMzlC1LQxGnHxByQMA0ckSUcOI4iqlbhJmGD7lCoqPqN+Iu5fuek9JUBdTlGySVFk4BSnZeuYdpvzAoDEC4TxYsExUl6IwJwjtX9SiYPmVqJK9MShqsRJ/UhxGaOmJrTD1BXV3XMv4qbJVhySrKFR4jrHZEwzNLj/O6I36ENKuZaz/k6/kdMNHwfhAhajHOUdt7mj/DaOZrCh3DAbFm5rDH2lrTI8sojKZbLlyyepMhntCxNo4nKyzIEr/UvD4IuTX5NwGHeJkmiiDNkVWt2YeZVNyisGCOuhoO5uUsiRA7iu+pkYYADMrTBSxxBdKSB4mMle5SGZVagsHNIaR4fCowWXNP9yr/AMWP41CbePgtcQKyQhq00pbeoBaMwDR/GpSncKkENWcMKExJVNeMRoodY9x5GwyuIEs2z6ldRsJlGRTMyRzctTsYVc2mJH+dWRJReFV/ktfyOmGiAkWs1MOLmZfNyv4EqDg8wU/wdsvEsRy8MFtmRsg3P6QzSI23meSU9E9JXiJesS/Uv1LvEViba+Nie8aNZHcxh2h2wMHPEXAd/kLpWpQlPcNB0WFQ8woPMvxL5Vn9wAMDbzM6By1giDgp5uWTk1Dyl5xzt6gmjvSyqAo2pUSqFIVKmXE9I+E9IIPVkx9H44zFvH/cu/8AJiXfhbh+NhEZUvwUWCUkb8RXgs8QV/NhKVmI0/pFySvEQ0+I3xxKKeIWnVWNxULx/qXXNwycxfPw8OcRBzG9euWPB1zOE/tDiJT/AC5jMzXRxNncNf5Gv5HTDRPSUXTAkFgzY1EJTTmatuofwO2OmJKGOI0+Zk4gpepuxG6k4EqVGghklTEsjF5YN6jMMG2IZubxK/s4UyscR2E1+RBOxBDmtN9sFeifWDYPU+6SxVuAJO2ED9Y9TDw3hk/cyNEOC6gNDmJK3lDqFwBcF8AWwNhiqDUz1MkuXBhVe7JdLx+OEdl4/wC5Qv8A/BHaYYhKOpSAEJcRbiWZGWNXWoQA/CmJbgQgDPEekbQiWuBtvVQ1xkH9Qh1FiRa3LuWSleoDA3Ugi8MXCr9TUrNQ1/NmEeD3Ko+/8nT8jphomk08zAiorOGdtMI6gfwO47dwuuAJXXwVs2URiQSDM3EwjNiAsylY04xKyDhFMzMmoGhxiLrcITDcN/kfiQuuRgo0y3+pb66n+pqirYLFzmCDSrFw1b9jgl66rmUFRNVA9CtykpAf6iIuI4nv8fSZ8YgHAQgM5qEFOUDGGZVuOD/uEj/xUrMJmfHkmFjUc2y8SuYChxCqeIPwsP0S8+5zEPKsy3DLAZLjOpaXbtSWYHkKVtFEyWhYlkkHFd7l0PmXHBLnzAq17ibkEHhA+OH83U5XPSx43/lN/wAbphontO9zxYafgwyjVY0dQ/gcNx57C4ArvdS9JNRWsFCJkw7g33nKDa61M2zMQdzB5l3xKzqpT18asAxJhqYjOJpG63DNzGLiAG/ycXDKvs/cOaskq5IFKsvEXq2A+sxwwsyWwYA005jpAsHUKo8gQAjIuz6lTxa/tASm6OITwEvxNupUqVs0dwrOc3PGmIwujCJOv+5jg/8AwmeoX1iFjqfqijGSX0cyxqAIzMl4h+K4hmaZr6gMFF7hcKC5lWYuqahRbbxwgL3LxGqrE5WkSgBf+0MtWHuCIsdXNtNM1LxFqO3+XMNMMoSGoN6f/wAUdMNHw/7+GrDyGCQ4GOs7uH8DmcnsqXt3BtTJNmKmeYLCVeiGd8ysp8CzMIhmMwiHUvLxVag0umK0xrBntf5QsqLsgv7mg+orRFLCSuQlVksYcwOCA/CJOAsmd7Kf1BQ+U/czBdpH51ImIlEbP/XMpxuYHEoauP8AuW0H/wCE9ZZLqZ7+IPDBnMGSH+0SUsvDxD8LqU0RuqZLcobhJKmokfE5SqopJSBHtAIxokUKYZ9zcFFg/DxNvgz/AA5mjM06gVAU/wCUFn43TDRCzGuJbqFTWdTlYwzcP4HbEs+p1S594hDqOmpjXUthccsRoWzaqhFxyypTMkuLNS6XBk81KurFYeEG1/Ib3CJcZf3HRmgV9EWYzluOhVNczMG6iUphjY9MuLhSwwLgqArl/wAY430qp6uCAJb4Ip4pfmKsOIMPCS5T2xZlqRkrs/5IuB//AAnkmTDv4o6YXAxmZIjDm5UV4lzxdS4J+FgmumPfZkXFgS24oNYZ2k6Sde6EUra8y2KzjLLW1VBI3f1EIdkXNTmamGGn4qV/C6xW418DKa/yBqk0/G6YaIGB3Kdy7nXL80meYfLmPMFh21KG3UEAm3iO/aIundSk6j0+NXcr4j8ZWesDGKdwF3KLxiYgyBDXtR3Nn8d5r4eY/wDLMEP/AEEyZhmDkth8MCS7xiVbSagw45hD2JUs8RmFgXxiOy91+4Cj9ykPKe09pTuIvEFfYn9lDcWRioq2f9x03/wRPBHLMefkITwjqycxjH9yphAGxcH8Aq3mJ5oiRS3uFTieCFCD5iZ0uzHIQuCWnNTHiBGVc/co0wTRHaTtjtRZSpYr8q6m4RxLK3OdRaZ4Zm5gLcEoin+Twmn43TDRGrhwJTqO3gJlmiCW+5sGD/BWXqJQOUR3cYSwDvuKsXODmNQM3Dh5BPqVUbSnU8CWlpXiU9S3wXkS6SjcQY2twDyTU5lfkNwNPd/7JRnf/EQ5TIZzWJa2n9SqHHMuyE3FlVqIU87QrwYmS+CVj7f9wKNSvEr1Kvr4e3w/YEH70NzaM3/8XP8A0XidrhcMRm8s8SiA0ZgTF6gWEyhgZRBv+Qha1MdbDatPct+o7MfCbQDA+0VvgrKrpHdx1iaQrUT9ZA4dR5EHPMap+0b8PlBtnlxvgpzCv/sgxqfcy5ohwfs+KrrUejOJomTgqHhhW+Y1B9p3D/H4TT8bphomTmGbmfabvexYcqL9xzD+AziEFM0/3AO6C/1GJTARmBDGoRZ2ZVBYD/Us5QfUeiX6f1D/AOBPE/qeZDsfqJ/9E/8AyJ5X6lnf6J/7EUqwPUNIHH5ogPGVv7gcIP8AqAeYQuBX9R81w+IGqEN1uJNDR43HNGKl6gwJUvNSzNcItrqHXPDO+KotCjl+pft+osZbOIKFHaG5k0jpuf8AdBMLr/XDbWImuUz4Yo4YIyjUXYv1BHDAhdMQGhz4j0DZ5mICilJkGmGjZcuJOZmmMZSq4lPeIOX6jXsdS2cP6itBjTqYVCtyzEKqFg7ZcbFuoFl4mdnEDe71K4hjfLBSJFlA/wCkiKvSXmNGv2S3iHhhVoH3Lcf7Ri37kEMvdxIg26lVlswV/vD5oxmaSoj/ACeE0/G6YaI8THqY6/ql/wD0QGelgiY8rhHnqGX+GR9S30/9ygeH+pocfGwz3D2LLIPPULgEOy71On9EX/6481cqP+Kf/nQ3kML/AMZeFv6zx/rK8WfqeeVSBvia0MTee/yrRNN/4YeTof1CkBNjTdxYlqhCygeIilWMkAMRdy4NQR23ItVajEg0Dtl252/GIcqYUKD9zjwd1KDKV4go9k2iogFwltTSU9TC4U/8ML40JWRBkcf6IlulFdcOXVvBCwYintF+ssAygQNtxwtigVYK1BluxAa6Q9+Zq9I4uLjVFQ1QiwuGGoB2S6pnaGjuCiNheobFhZKY5hcKz3jXbiWcvBKG2m4LTR8CDUqVKlfwbzLjgbg4eD/JcTX+N0w0Rz/8pZ/9TB/3hGWU7jZNHbLO/h7I05SkLVKcbcOg14+5TVTYX+oi3c8kYNXMY1U1Nlz5Ym6V7mHSFOsFh4BEeM8aCOp4pVoZJhukFmYw5/qFDJuAzr8q1BACjL/yS3sD/qHSNVGP0YgZWsnzE2CkGhrGD3Lo0ApUYUKNSiGFwDSQzUxI+WV4dZZCPLiba+Ii4hmtJ6n2/FTN01qExRhuVfUHpX0TI5rqLCE0TA2xfSXjtGuV6Bh50QWCxCg/2jiP9kUKLe4W2Nxu2r6hGglIGmOLAqVKcMcVwLmKqIKHMW2Q6jyXMVRUtyl1lwPKxEQDzKCJlzUcE4pgcYj1tEMCX8CMq8rxUFctUtvhGi1zLlD8CGKmJBuOPcVgCBfM1iZR+n/J8Ti/G6YaIgy3pSAgoEXFVNwTIiC6c8qHYgHJZehLCyL9QxdlLXMBwonUXMbtBOqhAybniwQYyzUiaDHrzwrjzwpedwBizOSFoFUndVKTfmocM2hAXCNOKP6gglOBsX6lHZKq9yoVfDLNuPAxQUKwZSio53qX5bmC4q3dhzwSQmBcFN3QP+tBK1ijhXqB2N+Itu2ahbJQwylGEArmFjFfCFtJe4SohradREFRSMtH9Ja6TBjaeINzHZMXE+YKUPaJsS09TKwkv4NQRwuMsRGQC8JbYJ+yXLE7YRDEYWVi45Ryl4mlLq4F5lwZ3iIrjgIeDi5vZwlIjWIbhL8Qj8awBqpUYVI6qWPV/wCSQLlV+J0w0RXGIkK2pRjcopbEtYTLZPJiWyaG8UE01FY0YhW6hlgJVA1TBVijXlRoLhAPKA4SYJG2r7l/B+5VoJ2VKIaAMR1cy5R4lPLFlUBYxWOfn6l+JUzL8MvwznT8/TKzAtpuLlwYdtQobO4jSQ3bA1WzP1ANZdB5i26P/EVRTA6iW6ZlICBab4IWd0AN2pGrV+5wVgjiRWT+0oMpYZzBDFXOrMrYBEBK5ZZaqW2AHU0BjuOCk7uEcNvcsI+lMti9JUi8sQFkXDZqLhdbviHFHERo60jwQ80zF/VuUXgnddSqGtCS9YnnmMLT7lWysIyj1CdceZZQui5gbaPhnCB6g3/oJRbVooUV7uWi3HFykSli3wU3zHTcNXGhK+iX5hVil0tyyxNoTVJuDTeIPn4FJmCkt+HMDxBmVKwlnaKy6HX+SYYsfjdMNEPKTlF1MmZDqDpRO2V1LWevUx/9IuxR9Q6/6mXgQc3l/OLrHXqB5R0GuoZwvi8us5wDVIg6mWGszbFvKvwwu2y/MWBSwW8CJqbeWAwU/cDqm13LUI9j4/1BxzCiVjE92MvguUmxxCldw6DPIZVcMo8xMNDcIDQ5SghstgLEIMPOWKm6FixaVa2AeK8TKJYWH7wwW+tygjqjbClkSDROruU6x9UVyL5YV7PuAmR+48K/ZArFoS1FvxBEDpxw4q77SkfscGM/ZwsvKHLS4jiTGr+xgFAOlL+R2ri9aHzlZXRxThAw8Aw0FOKd6KmUcHZE3Azc2UfcYsocBmfRutn3O862g4YKUeQUKI9eQgqv6zcoTiSsXFPkLD6nmpDGv6Ewtd6Yw1PtCgHuWi7GyCrtbuKyDPaW4YrT3LpiFtwglZ8zBK6CZmoPiX/Cyssq5bqMo5gAObf8rT8bphojXWIuARHcTw1HRTPGPEWUidRzTwkWcUrl00gxXBWeoA5TWRgpgcaqcw7gQlfDOSCK28IsWudS6bgPBhIYAwcsCmx5ihrgn9CB3L80RqrvFQtfMt5zPCE2QM11ZM9EkyF+iCdXzKXBfqDjevU7z7InAI84eCAUIvqLUq+pQkPIhKhTnqJWA+2IUGe4vwncbqeN7UBj0PU/6unKf6g6H7IIY8FirUtgZQihXzD7EU6lpcHcTXlEAJTwzYmnUSwRGcHxcaZvPWAZPXACk9XDgUvzBL7xUMhfNM6GDmEWBrvH3FAELh+pZEBu0AvCWzFDNcxubP2qhq1DlS5qLnQTXhluGJrptHBA208mocAsXF8A4BXE1pN2Eqqj0M1EuUbZWg/ayb5tdJUHLwENfSo3FrVNXAbyPcQ1K3AWES/Gz1FhUz1GnCe4JyQTbiCaIaL1F/8Amhnke5vZNO8A5R9wcMwBi47JkyX4V20RbUF2ZKua4CFmka0lsf5Wn43TDRL+WJ16BCzC/UyCD1qeRHlt9xNkP3C7mC8PqKqjOCDIuWAZLVECi7ub4feeSHXJBc3/AFC0l5NR81TJasAtMFaaiLm4ustzOF/xws4WIrsgDCH7gp4/cSW9+IV3bE6/pAen9RNWW9Sx+yJsZPFxsQIgshviXNvqppfpQMp/RKo19pBDNfZCnV4ZmryBKdUvqUAHyECzVHOIgsX6xaOH1KoP0THqfUNYHqNhCPiLNsPUz7/SW0YIUn7RVQPmNE8DWhhe2VsYcMUQa7qRKseNxnF3AlU9ymruFwm0qe4EezLYCV7bYOP2sVp+pLqh4jOCXgf6juH9MxSFOUJfaU8bgIQOSyypvF/5JWYbhmIoy8ICBIPIhAjI9akFJ4+EJ2EaolSELS4dQKNJXTMUUPgjiF5DBDAY5QblwpbtUz+p5jpp1FrKwrdHsmvUuWHWNeGUrT6hCmvU2b9a0VCkfUtotRLCDCANr9RG2ksufROSKLin3AdUg60+IityBveeCWBTn9QIpB9R1APkixitm/MI2cjiVUs7ly/D+ptVM+v8TT8bphomEBU8SxaB8QDinJDqFc4+Ypdu/MvxbEn/ANnlr7nYSoyQskHEgXJjIBxUs8RZgBMWk5WxABAMxbcCw0FB5ldtBBWKoWhQeJaCL7QMMI19wlA02kyKDwxEKl01HFHnUNUOWsS7RfYQP/IQd0K9Rtl0eSDbtIHo/qc8+KhmXdVHxK4wq5Y3t29TE5PJH8H0jrFPUsPoUFMVErYL9zJjOYolf3BTA6uJCrF1Nhs9wW0K8xdgr4QMAReGawK3MJBg3ySrXxzbG+LFDSSm2CB2bIPEJmFHuArEdNvsYwu4MsSaXkksDLQGorwDQqPCn/KCC1eLIkRhptcAG+TSBCte9k+kyef6g5V7JhNgkzInsmqPqYQvvIpAccoMHu6mDByJgk941jQb8kmI3Qh2mnkgF0PUviY8EprJC6L8KUk/g01HLM/corceacs/MLw5S24W+oJQPMwOQ9RKbI3M1NUWMRQEYmGPaKvvMIbNo8sVTS/MacgviKqqwquUbtpcyRdqIBu6Yt4Ss7/J6/AfjdMNEsWUZigA+42dJeZSeTEDU6zmNJVP/sutJVGCKgUxLabZa3M1jL9u5rFCPEAhg7h+4Hj6hsJ8s5P74Hs/uDOEvzNkD7hve4wncnTLcD3guG9ylMCCf0JoIxx1HIxjqGhsOXEvMjkZa+xBURPJFtAvcULo7IpIzCN6JUK7JQZbIIhhIBeR1MBayKHH9R67+5NhNdS9SAhZvE6jCNACK05h9CLzUazCRS/1Cjgl4AU1AmQepaHB9zAFfKnWPpTqL2LEPoIdxkbq2svm+YZYZ3B3pEpXELq9eI6tn2SjTHogg1/BMC0c1H9pRCFVwJFODWhTX9z071Gdj/ygXyeEbAVdwaK8kU3ReELhjpD/AKhOvZv/AKE4UKKtNmYglePYAIloleoRS+wQA1x1uGMk0Mx54dSopg9iV/8AR3LAIx5l1lemWFkcwOs/uPrh5l0TvTEB7NHluPcAn7aZ1DsYvGR6iApOMRohjRMCaqnZNdwbbkYwFQStgTUVJR7lRETSnwGmoo3ZcRvB8R4wMcMp6iSwWDogxbiZdQDODLVqprcyUrMJi3zMXBct1FS3iVU1N/xN/iL+HTDROdRFcJQZRbR8wo1uZgtrzEfMC1zmC1kMrpxBSUwsvSC4puHKRih+Y3UvJHv/AKl/Aeoo7fqOmrZkOCpi/wCaW7q9wRhRWSvmWQ/WxuWO+5kci/crcscGDSyscqhpT6kow1XwypYNMaZtA+pgG7SkV/pKNjmT9sp31FyYCIOr7mUL9sFpU80luVD5SA5C7smE0/ZMGwviVEq8kuS6LqoySp4iQx+iCrAfuXDzDE1UAZqdTYNdyqKsyJfcUXd6ZnzbCizp9IKYK1iSlRHFfBv4FVlzFi7Y7So4hIbeZUiXziCWI8IvHDbqmXEr04mCeO+Y048No2BK6qiEzLUbhONPXcsoKrEim5Vt9R0hezBBqx5IlYV5mH/ujbW9LiCG3sJm0rmaI6EyEsToKcxhWE6qAqkOSKaV3RE9h4Y4ikiWSwhPa3ggL/kT9gcoBxzu0av9pCWqnyhdAd2hlCHlIFwdjWScEJdbohzowHJUaYGY7xLUyvaNv/sWcXBTiPYj5Ie8ryllYizqYVtKaI1FniI5qprAi3TGaCIFOaRnWMdE+4s5ZQc0+Zf3FD5cHwMYE3f4M8fDphoipuIzn3QZWIJlIBLE3SIut+YDxAY5Hc+jCEFj7RGBndyniPcHo0e4nNHwwVP70RpdO2d5G6ZaU3CW5wx1WjxNuSAdgTlubxXzFxLdKjWDJ3C4x5mLX7Ijix6jR/dIKWX1KwvCEz5vJParBAmv1REkXiI0tlIBdxAoEJXxMZYeJQ3ZAotLuYOh1cVtnu4L/tIU4nuYFtpiGq1ZuNnCqpYmTl8wAagDqXa8VCjQyzSQXBdw5gqJLK+UHK19w5mHuJW/UwTS5yELNWiwmWTlVuCu9yrz8V2mncWrYe45pr0SsD/U5RAlb23FyU8VCs59QwWGnaCwdnklLMG0I6KHkNSvB4YlAqt3IFlWXLgWoiVysSDqXglaWvMdO5pqW6VtZ+4mwL6WbUebcTJGdLll/YdVEl7xhvKQZvOeJQux5Iq8/qLTFZ3NIfgRi6hUkZCbinnwiB7L8BM5kcYjqmrhqYVJ5l7it+0XJHyzUyZt1HVUEWpFTLiZajxqFmHDGVYJM3A4xEdRnZF+p2Sl6g+oh2E8KBND1HzYiyRN3nkZ5087BIis8x5aptjcY4AjjhiaKwfK4OzBFXFwdMyhcZhhpmmBuHRLhl4ldJVosmoabLipLYtKWszfIS5/SnaIPlv1ByqgunmNloB2ZkUHRNpCN+I8RUDD1cfAJ9wrI+5prri41/szYg+5+wWY5ALPMtWkqKdmDm2CRiWrBlTgqBmkzTuLmCKQHqDz2L9z6Qpm0SWSrgbVMSldS/MdS4bTluK7qV8EOM/qcEr6hrP6w/6NR2rIBdMeIGWCZ1Bs2UcVuJlWXEodsEpNxwlg4zllsEdsr6Swm15qDD9s6aDzASh9ERhqi8mNYhyZXAxG/UF5j5QMQP2dwFZ+K3aziHMweWWqbc8wMMQ3FbH1RBY9+I1g1bwTm0eIsKj/AKgxBwLzK9pygYqDNGre44ZsUlSccluK4NQocuZaCrYSv+GY/VVq1Fj5ZRojpjFouE152UjWWepYFIcOY7kfqXch9R4eEFAetBm0r3DdxHiZmdMobWHE4scvCw2ilaMfEKwoRMxV7hWhp7lkuhCDPqSlbH7gTAPc7F9xIoyxKY5ZFEXehgXRiTBUC4rSp5X6lvAMp1KRFbuLTL8MtdDCmyL4Q8K9S0dy4JPaKBLIvCzLnMrTDL3TBhyWC5Y0ZzVDWgeJas1A76lFYxDwTwzwR/8AxRwAQ1rEQaQD/wCJnHnzzBFc2fcvy/uVNNnGZWte5VrNAsKEog2tzBxB9WU5BcBxxlpuQLtyibV2KC/1RKRYg81BcGTxLf8ArmlL6nYQ8QzAPJByhvmoxiDoYuh35SWAELVk+D4xdSusQplSI5jFR+otmM8TGg+4cCgnbIcdy/hjxAMP0nHQ1xLpZuhcoJbzpSoTMsPMpYHCESUAI7HLVkwC2wbL+MW8VMMJcQXhUAyjd9oyZ3uBM4oFA8rhKykjMsvpgMwKqJWUUoRKhXAwAUTioKAa+MlmN4lvDAZlHmXtZLeLuEMVzWIcCPqXm63ROyPiBME8DDhF9xsECuolsKN5irouMoNy7lZmzUQCjlmw49ROzXlCXoNbl8XMwNbHKEC4d+IPB4KxBIJBzFlxNQdnO6JZ0eKJkQR0TLqkGyEY4HiA6cUE7BfMRlhI7Cof6lHtHR1EJcPGBTqpTtY6IESLTXccGt0hK496zLq2nllMQqXzp1cutB5lP6q7lsKPUyGDEVtxBwRxLlwaMfANxK27wdyiBnPuWnUUiBgPMDzCkOWolaGK9Mt1mZWmF1fIga/UsbyRYcmpVgqDMV8NvIjZdoDu4YxDC0/5R6uP3AlM9x1v7ZUXBh9zDzL0CLyv4AaFPc06SrWmpTvWAC45pPqLYT7mOhfMBAX0RFYBykTXbPEEP9KaH/UzzjwSkVPcGFd0wlNRopBKA6xBaYMaWj4NfHEJt3GYBjNXTi4WDC/cKLIdyvT9kCvH3A7Ug+cEyynxUPcJ4hWJMBkqKQxZVxyzl1c4Ggwy4NULfcphVSQtwzgDMZZH7imBtaQZdh9y8zT7n/owxE/cNxV7guF6gvWcw8QkpFgfMJgQOTuDf/yGYFTLTiBVuMAi3lBy3XUR0K8kRoL9SqQ36lGYCICQ4igUDiEhRXVzEScqh+NFC+lxLVY6VBJudwYOPME7FOYj/rHBQ+2K1lDQYm2N+IrAVfMpEQQGa1WswkqvBLhLu+cxHJLhA9RXR3yR6M4YSyPLM2piwAHwy/RHVMYh9kp6DGqVFZSbRUovIuDtVLNXYmqh7l8uOYWAHQgFPKSqg+JZAQzZNe4jseoxahjMzLt6gC2KwlNKF0CMks6ZS6sizi55xhZdCNNAYW7ItzEKm5R3cB2x7Up3hLo77ivEeF/Uqzn9Rd2jWVPwAeJQ4qZt4gudTLEXie8byiBXROxPgphBr7hOWofUWbf3xS3yWyzKlmO9QS7Y4DA4C/EyLhDiTxg7zE238XqM1ftL2K/UB1ivUT049R6IWGICxYihcxZwvqoxBNrLcSzdkFTOf4abhl1mNHGMxDq1l+mAJKLRZhSP9w2FuPYlG7jN3Qh2cxz+1GgDGUDzGgw4jkaanqlW1llrLX1H2v3APNwHIzKdjKBlp8wo/wCKIvQ+pY4fqP7vEcTeXDiKCJSt4m3QwSlZxZL3BzM6vUFuiG+LhaFFcShFY0KXDwS9sKog7i1b6kHkCfMetm2ot2M5uE0DRyy7C+agWwHxEUiDQwOagVOgR6I9CKYP1CIXUApHm9SuV9nE1TzGIgoP7RQlpX/aNmeclMvhr1aJAw0wsC42htGbdztEk3ObSxRDc6N5iD+whVa9F6g5bvMQlazIkOgZjzeouxURGsLXljjRI6EMpwmklmotc9kM2I9BUWqwd5mWW8Y0pW4AQMy13Uz3eJDM5esE8YjYsixgfjMtiSV4jb4t/DLiXgQ7gIyNwPlr4dSpXw/wv42e5aO8eYJ0RDzTBQq7iXKGC3zG0C4haJQxUFzKOhFN4czbaByVUILimCxBu33DphwMXxVELZj1OzMNlUeRAFWPuVeVK8Su0b8VBLuKGEYziVow5ii5LQC7LIXGXC6qG9r5gGlQ9xAcJUsZFC/LLamDP9Qw5YsJSy+U1LNk58zyjpowwMD4lwvVlVltZh9RermWoe4tj+0u/wDbKBl8s5A15h0Aa5uL7OHFx6ncA5h+B8qiSCM0mEW2ECika3DTqCs1GxQwkVlRa33DHMt3BSC/EFrQMRNjuKZTlXywMMHNsoU+AygxbKpVLNwMzhnnMOcrlZRFr5dzak08IMBAbOYelCwkGgN3Kri42guLQymonZJ3tjBGUqoFBsYEUCcRYW3EHRGDCH+pYOuRkhakaepTeXNRBqo7YIkQwpGYF5Im/wBglCxDqKKOoGxflgrr4VBQN13OQSYZ3ohcu/1GzhXUPOkCbWsxrdHRNm1w8vtFMUx5m9sjYWnqcsA6iAqqAqro30Iw2VuZArmA6tl61cyLf6iF7lRbYiYMvEcStQySvMEDMPNRpiCdykStojsgDEqZir4lh1HJXxeahmW3KmOmYWsxEg05gL+5tgK4lImJ3iOkv6iVkzBXRANEp2xTlDqOO0BW1iDyhYjjcp3N2A+Ex8DGZj9wBlLIVYKw5R9BFcH2T0bxM6kqLFoRYQLxKQcGK2rjdqEChqFxEtL4YJkBznEFObeZTRTFoKEtWXyqZvhmJNswTFKuo5Oom9sYFNajTrUHJQazFAEO7jWbvcuv0GIsV+2M5ftmQf2wyn7YiWD3DNa6GXsgrcZ3GdBhqoBEalAW3cw3Da/6mJex3FruO5VSlzAJNKWtQLZHYL4Vx8MxNXzLGbNsSh7NU1F8BM4LElG2VqXHMqnqYYLPhZC3g6MRbYvFnMv8k9xUqHuWoEtoow1ox0Syi5W3xHV0/cGBlGDdSxsBi2n2WF5QDNXLVihtqJL1YVcRMI+I9Ag1NpaA2BHvBAp/olgAYxmT3CzCHmFloqWMDK9FYIhw0TKVGFtepZwh2m9Qg62XCaxEWUDUp2IMDAIyQUdI1w2cRRH4mNJYMS/gZbj7hkZjSXc4xGinULRs5mLBv4cZlkuXIWoCWty9YmHZKc2XKPgUTHMBekfUSnMeIxj9EHWAeQiR9UXxZc4gfMsUGeY0q0RmmJfoI3mX2OupRZbEpopTzLvzKiZ1Bo8wByJngil5qNbW9x7VwDVWNq2+pbE48Q5s6qE0SAcDyJz0vJFUhfE09vUvMweZZZQeBiQinvRAKZUtGoNFU3LCt+5emLvMTxiciGSW4oldpT9xcY3CSuJu4CWnQ28x7DFYqKlXOeQHLVlOEQ0W+5dzduhhxE8sf+xRvJrip7hLgFn7mgrIrct1JhRziAWbBG42ps8RaFgmBUo4lmba8TBZN0SsBHRDFui4FX6ri5qd8y1IdVyephse4MAZDgJEL3ouGFJ5YhREF5YZllaR8MnwZ1hGGapUwGfT0Ey1Qh4CusUjqt6KUaAOlQvBL4gUas2QlaQgoUZvTqKFS8nULOwPCUVnB2gATaec2BIX0GiIzEHSuyCT/uIt+0hJZXC4dURzUzZoQJCnmVoH3DABUGEQxAwOqimDt7IQyJ1G8K9xFCekEHcYOfqAtiZKAVXtCmyv1LNKM5RqJQ2lzKOdHMLWJnlWG+Vjpq+Iui+xFqEArB8O5lehOixOa4JMwoIFvExpY9wgC1b3KKYxLj0lmoWsajk5SxirO5ZycxEMxL1FJSkDyiirsg+VGADuVxhfaW4yEtWLVQ/UNLq+pQoWfUQ05HRDWlTUHk75qFAPoilDHExQ2zMFQksPMzdz3DlsgODRKtsA0wplBFRwRew8Ey8UOGVCyhgiW7oLKNLVDwa9R9jMjx8sqMAe4BcqPEOSriJBBrxmEQvEbMSrtBS0ClrUYAhWziYeUw31bczO2vhK7ss/8IirhFWV7lFVuNA0O4eAdzGpr/mXr0yrLYBcWtiKaohNDrxEaF9xPJ9xdm0oeXiaRF6YlfGXdzBgHPmMKowpzbA9sAjrq50GNVzFVLnRMqlIWHBqcjRYgtR0QMw+kP1LCXil8C5hmsC9DDDpWL3BVC8Rbj2NRMf7Kllt5lZl67ipJQfTkF3EGc1sQgr0xbUZFbrLEtQ1dBlm2YG0zyhrVFDVOQxUQq6ZqCLllsP6gNfOWKcQFLMRurv3RFob85S+iDjhNuvSsEUD8MsXWg2ZQL/owrfkajpWh11FtM3uKwqL2wnoeUsNMDqU8KOJRCHiJaTghsmvEof2YiKxwbxXmaSbtZxiilpL8sKRj3FSdBLiFH8BmCv0kKbYxhgCUF8w6vKWLhjVqoRsXcpMtV0wsMqMmiOGilamRS5h62FiWWvWB4CiNeCBWpXqIc3U0sTO7nYGWvBimgSjbAE1l3NucRZg4gAqsze4CQBhQiRxLHKpj1GzcrkMQe03g3MOJgPtMVouO4irvuDgDmBUXaoBURybiCD/AMJdCV3Bypeop1cs4AksShc40VC/W5dxlKwCDQmSluOq46swXjWA+5dZGFhhiDkwEz/eI7+kqhe54rZTgSQl0vTF7CaTcpheasiiy7ZiAIZN1NmI7gc5T1KRUE7g1qmYCZBIPhIxDhqBXSU6RlDoeYissjNA3IfZHcoFl28xBlsMRvBIiSFN1/UaaZvEP/kzqEp5IDgMa8VeIUtshwGiLbBHgPqJ2xVcw0Ft6mQX+hi0Op9kZTkIjEhFTYA75iMVRSnQEBQ+xp9Qse14mFw2w7RKoS71y7xEg2wYj3BXCIwUtwlyihHDgEXXR2F+yEF2FlYcWczMh6o8dSh/mUUuFmFSq/3QZer7PqIoHYuQlxQpq8xNJGjPKshuOh6ixr8qrE8z5UIVdlPMsFG+44FFyGYUDYwNYIhquhVQW0a4i1WQdwoFLy5hwIoLUMBSZcEXLDloiBO7y+EwPRzWDG7gHG+agqrHZVTOCG8IHhPsga+uTEHhK8RI2LmG6v8AUt1hcUS7H3wgMeIki1OLgjkwwcYSm+j5SwjR6gLAlTeuTB2pF3hLC6QZRqZcjCsCahhnTCk3BorEz3BvbFlvuGhKXHJMq1CN3UIcrLVhAUVqswVL3F09To5gWQaczG01ncsCCXSA4SI2CHCRFcr7cwotZjkfcsKa8xUpAIDiSxp/rBzghcLKRUwGM5EwVvuAWq4LmswVXVwEgNGYo2UlxV6m5ZJtRGxG6HY417zhB7iOUkGi8u5mvJTdEM5hvw9Qptvm4tVFQ0OYJqohmy+IVyMMKmZ4SEww2sAcDl1urlWaVLuDfiNmUrBPEAYR9QAbA3K6GI8v0hXVy1krl60g0uh7n/wJlkQ8wvMQw2EdENYvZFcdxEq6XqooYS+pQ2U8wXmt+IEZMccpYCa3btiRHy1ywGeU8QFqRk2YSDa8CCzztvcE4atzEojkMule6B6vacvuEQ1ZasWN0C0OusiUux075Qh4LgSzr0yJbQ4y6hoZN6JZoyJyBEr350HqIVQ02RtmOTMeC57YuGBToqzUQATNMIhPeCY9mGiM3hCMxLeEYNsOKYW5sZLmBLwkWxLDcGBiaiN6JBIxLwNwaD6C6JXPe7bhiBAdCwEUiTRUtILxeYtfsGIma/N7lsTexUMaf4tmKqFe1l01vLDiWh2mTV0LKRR6hqy3Et7B8wY8WIYsE2kHggDRLYoe4KpfG5m4LB0j0IqiE2UjBMPMGrq/UWyUx8GUxHEscrlDTcVxK6EE81AHUIMoNsWqr+4g3UblIwvyjwIRd9y16gzWuoUbEgByQ1AvDApywCoCgA9xsUfuKt3/AH8ArzQqA8TxFvgkEdajTouZqyh1DPNpPJpSS2CiNMqL0IrwR52Ae2DKftCmoPH/AFDqELKofUawlR5LgD/0nDp7Jm0qcUVMDMM1kp6jV3L8YDwMo7JGziCrFg5uJnq5ZXSoI5GWYalJwYPIY3sn1MMtiITHMrDZ9w6M7Zihw/1A25Q6Z6kb7JqckRyQtLuVgaxjkA/UAc8nCUW18R0kB+o3rZzMNQg1OXMsqFdER5HeHKu7GAG+CaZL1Uxg8lYGiAbCUus1haIuBeEnOyrY9QTIsjg5nK0j6qNKJKBudWkw8vonjLWsbEj4MTWI9UwW1oaQgRLGIoVrDmCM2O4KXf1jkItVl+XzQRAoPuFQg8wCRqL0wcJK7iN9QHRTZGT5pFRBGmbjIsBi/sObqFEx6ypO15VcqDkwgqwcZS9CBxULHNu5m6OYq0G6ilVfcQhxzK4bCEMBA6wU1LUB7SrCXhlg0K9xL2KHlYmcapxEMcIrrZFbFncyeKq4D4T3MYR4siBZH9xOLBi6hFXR3CzZZfGqBuFR4lQC7qJKJ6jTLE7hOEPaF2+o6nIhN4gnBiIZ1CyEsUvwyjG74GilTKErPNRRAptuUPiWhBDAgEUN5eIali6phpghR5IDQv2RA2qDc4hsSvBCY5VL9KXTa9oYPmeQIUd5bWVkylrA3sicqK6lBxHO1fiFMiuYcx2riYNoMpuLpgsH1C7av7l28XiFksThKRDDQQTtX3C7tMdS35+ZyBSm6iVYvaHC4oGh6ZTg1UaKdwdBG7m+IlJtO4XQpmCu0aDY5CegS6c1HQMygPpY0ClrhlCgXmXba3hHCrHQSrA31DZf1AD6qQAUOMJZK/cUDwRBEpS2hRiyMEB5hch8oWM1qBRVedwBw6IcAAOh+PKVFdOXcyI02I2NlcGpSD1JbAI6JuAkGUCHRhMQGZm97gyF8U3HQEftAEpDww9QKmIbNxIq6CyPI3QzCntzlcEooZDEe5uMmITUNh6IZHho0xWMGrMI7XUzIxbg5TSzVWSjYsoWzm0gcDyEtia4zqUg3qJRUJk0gemxSfdrG4mwPHrFEYccRaVstNojY70Rkcl1OiRqKgXh1G3qtysLar3HV557jVF05gQd+YK2QfqKdT3LrC7lRHcVFSGorZUlVHuFighGF/Mzx1WwlqAuYxZaIu0GhYxgXcPLiK6pdMSi7qV5erlUAniKBGrlRmjvqAVodw074RVTTsy5bL7iUug8IiKNTYG4xQSpaFNxVWH1KTTMGFbbiBdsCRqM5gWlEauA6Rb4on+pUK2tiHUrOoMUNmpbN4hBNo4LBFQoQ5VikwLmGQuBuBIliI0zWSHQPLA4/wBspRiITrGMoMulxmI74gneooPEAmofQ35lDV7JVaMRyq6uYQgZWZeLbAuDEsLGeyqNp0gJpK8xVzrxEublealHBlTAtjyBEpPYlTKfU0SyHsL6i1lPUGEr5QxBtsC1ZDGJXUx5otYkdwQKR9xYjDe5IVKI9QLCvoIYXTXiFmD8TssvUPcUckVFQTNwAqaJSmO0i0vlgVQLwigzGMIFk7QdgpPShaqISeYsvYRiXUXYihhN3MIw1vghAEOhR+yjsmUNSGIv4EUWwbMKZkvEpe6blJBNiKGSqqtm4NrRcE37WBBKcCRILOsHKDyygxhtnuYsd9cK0hCDWCoR/wAEOixr2ir9x0WrFtw13LcTqFOYck28peFgwVp1M0+BUuQHDkhtS5nNo4vcPA3sg9ACtw0sTzAd92u5eABwLM3wZ3BixEEUTqHhRukrEXwcRDTh3L04QjLEM4Yr4W4lGvO5jwrHq+vMqYH7la6PEdaRPl6hxg9RubfTMOBfLKYZ5jGB7YYb7EUB5Q8sy55hhWlmEFyigjDyLGlA1h1sEs9SzsD3FDWIAuJbtKGncr6fCuop8H1+A2RcgqUNMQbTUIRAymktAlv+sND9UWb/AKIjk3kJQsCAragAlM7BZYxQzmBFrgK5C/qUrsPUEn+0Q4QX7GAP6E1AETklVWjwSsK2gzr+oa9juFJmiIpzbMnPBeDp1FNZ3HYr2gS1PFwqxR1Cjaz0TF9oVfOJtV4R5Ge5fEPuVt7bitAfUQJAgFaeWeOIKr2qwIoeJUqdyhUUcQWieomqnaJRF5NU/qI2IOsYlpgfEGEAqke1q4xn9iAiOtcWYuKod4LhLLIHPCEqGSFBL6lP49Tz16kCqQ0qiEVCzTZyBhHdgyvNTdS3X1XmIoF+tMCtTHKJRE07li6qKxDEuhhC1iemJCsVMt1QfcwhrTjHkPCiXTRHLJlpVFNcQg5ym6jRepagjk9c7jIa6TqoU7zNSLPHrjnNtsVGLJ4nDrwagxQHUGgQYh2MU4uY9p1A30GKNwVPoXuXR8lTFSLqo2f29RrTuNx0sJWJkA7BCumdGIx9FXNABXBFyHAmAexKGpZQgCrR4Ipt++E0NE3UjAWQrzEuv1L3aV1K1q/qDXrzGoMVAtVYGtATAqyJWQ9xYIXqC978ygAryzQcUfo+2WMJNK2AdRK1LCGc8CQTpFz/AH+4VXVxM01ZzLKWYJpiB0LhjhGq3EEqXg3MkBOZb3L/AJm5e4jS7+0eFJgCCrd3AOrOtVHeDxLc1e4L9KZlI+oglnqL1depayL8QhMaabxUwxHhBuZAifsuAqqemb2IcpUftUhIt6ZYrMfXQ1AX4LuAOTxAdtF0zk9RKq2YIcQs2G5g2HbEs3hlxy0WoHzFmx3LllfTBDZQ9QRz+s5GYtAaiBariKJCPlKi5uihguY1gHuURd9zpXZZcwfaC5GpQC9K9zQA9kW0h4gPKvRAqz3ZKCik6QnLW1UQRUdkpbM0wsgPMfyho4mA60i/pBsrgYRHCAnF7mDgckZrcGcRwlngdxUIOgeYLIXnKZSReI8xOLg2lC22IiJUdumYeMQ5x4qx+oC8rBdV3M0AOENTBKZYljTxcxWPvhBGxLvBGw+zS24xVei6pZKSTBccm7l5R5WLlrmlc5aQGEYUqujFnHhlE5X0KaXuiAkLhMqB4mRfunEQIDLDK5Qab1FAmGKYWMrpUCO4JcqtC6k6flAwau0TEcZsiM5pom2NLpSkAhzK4cjkhqrDtmGGxKggTgmOIO6mWVvEH4faIZUdMfuazG5uXMK8EhVlPDKML4GB8CLrH2mzaQ2qS6YJgkQvDxCyifBzGWLGZgHueFRmY3EGwf6gBJpV1Yf0x3OfqYxucwAWG+YaZESLouYNqgwrmBnMgN3MeCP6Ya1gp/Ab+5jIHggppxQn1yA3xKZlegtuY1x4uAb+wmykK+XtBlC+yIFM7giw3ukqMBFxQT2EetA+pgFFbLTqCITb0DcarauMxChzSlmDMHcs3RjWhpvcWbXYjW4UtYKVyxbQPUHW0NkV5WNyfQy1oo0rLd0vPMy5L1HNHuS3gCICWfUwi0NNz0DIrBkm+JKizlmQufcIijjqHmXPLF5A6izi7zEN4eMy6FpwZmQTHFZYtbK3fEEPqXLNkdEVvJOyUgE4Kmo5WxeEFrS9srMDWZqetauNQ1zzC8UHUAqoNXqYXr0DcUHAm6nGjomctOWJz5BzCvqatbhCkDm2FA1Ag2NFiWFropGK41eN3NFoidW/Owwwh1jOP4oJarOC5z81lERN7lZ8RDviai3yIde8NDAu3Oq64lF1gNQUEshhuVE36IMExsxUVHvwmB7Fup1ulglkB3e4+9Bq2ILWtwso4nggNqMEahxL0Ai9xp0KBZT0iG/EDLUXwWR9bsbElKSK6ubE2C5t9zHGs4qJAm9LLt9SKoKY2AFu4KpSwBkvWI/ZfDMWM01GBWP1KgjqANmCrhVM5Fy6lfVxOwncwCpUCpUUwV5I1Kl+Yla08QcP6I2wPVk4aNRdG+ZxuoILVsS7V7IDC2UwLxEw9VwkFEyhuDCzGyeY2Iu0jdMgG0hsj9xyrM4kEywRTThEOxFDFC1FT+QEP0mTHOri6D40QAWN81HqxBKLtPtiRdbyzLj+55x7mG/WxQw1FWWk2xg61PVTDe0JQUTtFcRAJ9BDC/3pjYHcCqieBhq1a4dygcNrcxMlHzMZg6ZjUDyjRy9QLiRXoeJZVLgpD5lOKQiCirxA6bV5lUNKUVPqlzgDQw6mQ2qhQzd3xHW2KjG5S5zM2nMGU+pSmipT5vmaA/MpGsaqCxVOYY9acERKd9la+Amo8FOKRAZvgiCkHfDAmK+2Uh8+UbW67YRQNU1EajTA8wr4SsIQYlv0mQ5d27nRW2ymYjDaNKzSNNqvUMuBDUNdsMVYNZeD8Q1e49aY/qMhoosxEPLI0u6sNDNzkg3UR9gckE1ZZyrzAOw03OIeEFso8wjqlSxQUDqBdOzh4gUCs63EA+5YpRjtA6krYB5Z1bvsiUKvUEWX2S0DpzFCkQdUqbqDVrwS4FDdmIqVDyKi2AvNmCAZnZKgekI3HI2JFyiwr80NYJiaPCBq4wCRJuZnMRXmIUR67lUvscSxYeplUkBRQ9xRv3dQkaFlUEog2m6gYZ8yTJl2WZxCM9gTBI+YsUeYmxr2j3IagGH8iEAuncbk6t8xbQPqVY9yUrSOUs6mUBXcChNjth4lGGJe8QgPmF9r91GsG/UrDn3FtSzVZZFpAQ1ZwsxQeoGBgxnCriHs55iEwoSghCMo9Ii2fUspWfMw3dReuY4LZV0LBt0wP9x9ViYwr6nR3cGsdKcM9kOpD7idegZuGhDpR9xAzZ3cagPt5i2zhTIeYmBIu3qYbgKJdP3JZlHPUrmFoR7+zgKkXcVA/wDRB26RW6hm0OOIIFx2pB/2oOAGBQJhJ6IYCiHOGHBOQ/SKti3Ue7vAws0ruJjZNyBYbwsLtGM3OY5yRSD9I98nMvUWdQzGrqLOz9Ry0Dgl5imVm/rFdZT4lby9T/qSA3eFhSOiFLQc1GT3dmo/0chLXMUoYZc9hQUBPcc5NuYGJXtLEVZYvIIzEVTq6hdPjxGb7S4vg0zcwhGGhCilgUjXdWxdkuGI1ajyR+Su1gFDRrWLCGgVD2I6mcAtzVienEMQ1xRxhki9toM5o3SoNtZvUTZReQmz8dYqpnzjfbHLqZG406Rgx4NiMUAZwhkSPIDKW0c9oAK/d4LAmLmUwRoGoDUbZG4CMHLgiWmbpUuYVzSzxBgqHtGDcMwJRA8+JY329R2iE6CIsBd1GKU8SAVEXq4ZlnDACgvzGzxlZZtvIcRnbv4hBa+BCZNW+YqYim7jnNXqDAsESBmE7jH2EMkB1ctBYZRVfuEUw9pdz/cXM6eYFMoeYsqx9o1SGBgVAVhHiKF3vMwAXw1cKFThM1AsTmqwabqWiEuNYSdkwayApJmGSYiYkOKIh1yoCqOUUWFR6lrQ9wcIVchuANNSyoNrIEA7qof8xuzPtldeYxg5npxKK+3eIeygczDdxnFspaZ5ZsHwO2V5IdkaFBrySot8Ank5W2TuU6KXdBFlisgcQHxv7haxvNMqpzuZkXqJXJzcYrsvBFyAO2F+/oiaHXbMsAe+4dcPFzbJXmD6CxbLLD7RrypvAp74g2pUiea8CJyI7RXYPEWNAcrDrB9Q5q3iJuFl5lNmNgvH7UTBvbuIMnpBGA6WBKFUdf2rDq+0y1t+Jc/qorcBHFKDlRCj+k2q/REtr+qEUkNF4JaO1sDizNly7D4wOh3q4vBWhi0XuQybyN0Y0mIY4cWywbrGOUTF9avJAi8FNZmAAuZh/bAsSgsGLYC563Jg3sNZhgCoXr7vL/N2u6lzGcdJbkrRXMoVaW4IgZETbf4GEFI5kE4w2IRi4BVKbiJUV0KJxTyikI6byI3CrC1OQl6P0UiEVeV3KMdWMAUabgZbd1pcPoiMzJSY34Ligaue5nAOQHcvNXlzDNrwZZSo43PEHJohpQihOVXUZofwgNLoS4X2ImrirYBcQsL1LTFemBW4u4PDellFYHkijiHVy4TbdzKKdRFQlSzwzE6n1i0UZWzyJQWqOJY2A9y0ZvcGrfWPUMYutj0xbhTwlxX95VDAWtWhio05czCLniURZfKIMZ+mNViOKjgA+EcYIpgXzMxiXeIjAXZxGo/YRBbHqWsB7YhZzhxjyOXJBDmJm6r3BEQYG1qlqv6xwyiUDAtyj9j0Q/7HiaBRF8QIoBZecQVNSGrIGavUal18SjQnZgja4CJAi+IlZXGuybmBjO28McI4uAV8YsY6bs2gWm8ww6RwRcCkKmOB2H3Q1xZ5Jgm0xwpRI4QIrjDmZBobuJsoHJKFSdQTiQ4EPcBNVdQ6lM4mFAIqrBjVepuMKbxKFJkm4hQajMoSuuoG2mXcS2EuhUxr1KpmfAB2zBdSXgwI2bJkBAhW5Lim5TllIFVvRDcgEAS+ckpUB09zwE2ZeFsYYltDVwmalVvBaWVwQ5keWIiKHtOIWS/cNiGlEtDq0yuBecEKLAdhCVV8ZlpFttwSCbEapzMBZ2xUEwBQO4vNPeIFVAEjlBjLxCKzK6l6sYEq3Fy2MOUOKqWJhSkDp5gXGgeRDqM5ZaqEPXtRIoPKwdmtd8RjM6IaVl4WJU95qpTQhS8T7mtHGkzSVxgGGDeD4ZfzLm0rFcjG9Xg2QvExWEnLAJZqNiQO4sY+sVKB64juUDliEi6uNobDcDAT7mYwYQ1x8TGELFyBBuEqQvUJ0QZGMHwz6gAie6xGxlZBwzUwgsQW9PuO2kAWgJCAPMO28oug1CNiMUfYpu68pfqJ5jtUWUo5uSAK47lQbov2GIJmXqDhIxrg3mxsF/EYYg7mralRghUw8ocLPlEZq8EXD1A0xiGyYZci31Ewlo56PixSmVuW2ZMHk7mlrXqOcH2wUaHghjGXqNnc9xs7HMVeZ8zQI5CbCfMvTtRmGg6WXr1cMIeWWAy7Zc2+0uZh84haJc8s3URWwV4qf6SJZot0ZQqv2i/d5YgaV4qB2H2MTD6WJUDflmNwT6gcn2IvWD0iG1lwIhpp6g1VGRg/J6mFAvjEI01G5ZlEhlitKyg3DK5k2k73McKnYylscQbOfMHo/qOOWUFItSgqppVFQYwf1C60P6lmCfUafsiBiUMQp7KMoLjwK4bDg2TFrNQYjyq/cWsHBnGKvbMlZYs1BF3GNTyhttBwL47i4AsVVq7q4+KXtD3n0jULI87KcKuqskzMmRVQKCeYlZJQrcwu982maO5HUJK7VmZc45wy9x5LTUg6DdClFNkRrwpX9hu4pWglDZaM6qI2vHyYPDbjMJmrQiIqQOQ3CvbhFXK5SVeabVRlDyOJi9DlI91bG434LVqKxD2Kqi8izhg2Fdzdcd4itsehKpfCzMYLS5h6J9cS4i/slkw10QKNMZxCrit7gXL9XGv7ETU68weTPpl219Y7R+oWaKwiI06lHoMaLARaGNTSF1cEN7uJnOkz92b03currxDgFMzOI8y1U9obAzA8xfmK2cAsb5pmJdOLTUqgIwEM/UzjBlFqsauWY1HmFUeeLhsl9XcyxkP0XqEWUPiUWi8Qk0GFCp9w3Kr3DcuO5dLnYYloWDbUO8h2S8DJBUOINBxoGEVTHNwXtYRS1Ih/cRoIacEpa75YIpGbyRgKArLJp5VN/Z7hg9Q6lH6hKAaEAc7phERTnuIZX+yINrxFuaHiXZyeoGv7xP3rgmz6irSHliLm+ED/AEXEcylw9QHBjsEy3aqbuOKsdsEug9CF7aDNQxt3+0UZ6MVUyhR/SNvCUt4I8Ux2TNWUaItZi9sA+5XE8ayt4UMsT9R4Ke5zKfA1ZgDliBlDMqvoZsAxFmUc1ErnHqY8v1GCBEM7NiNcB4G4PtSn91TOEKeYsiBb5pGO4y5uphTh6i+TeY0DrxMIngYEjz5mTjktMPBtVKdcpJYI3rYVRyblaRaW9RvR1Wa/K5uycIgOewCRLI5FuIXBmtwAQWRCTyxzM0SeOYN5apA7ZS6SAuNjEaCvFxgZbm+oqa64LGAR7FyhSmEjFsZgQ6JzmVB27GIKpJvuUXl0O4/sA4iu5cjEQytbRvC+I6sKzc03vncCINXc+0CyrE+NQaCY6EZ0YjxBTmOEwcxU3n3MxeeLhVg3LmEDdwcmeBMxw8QVQv1D1h6gm0TqKqZjZVHmH8tcXGkI6XNC1yIeLjHTIGCoSq1AVseSBjNOZfNCWS5JXMZShdSxRYgazT0SwIPqLjbB0N+IEKbjl7tjFLoWC1RKdZXiblHzU10/SObQTEErK3ZIhYL4JlojsqMrBbRGPoovFsOImWb5jZPkSngeY9i6CchxMgl8yhdQFNSmZNShDDKd4O5eWnzMQemBPtYolfjMyVTJLyZuQeblvc+GZu7tgzAEYumKTNrmJc9c3EaJRWt5JFZpOiPKKPdSjoHcbizcExwGvM1VNEz9SkqPLGwM3iaePZLIL5oldQEew91MeiZbRUa7vHMR2rtDOuQM1eoIhgPEBAGjTUv49RLNGepQ3h8QqMWP+mEZoYdS3ZGiZcYZmuyJ6FTAKciaEs1qPELtFbSCciBcS2ewixHozIrt7iWV7TQhfFwhsEAybyRGZDHuHJMYWEIJ2xBWWdxmMAqke3eRMhx1cCQud3zGGKMvMQjt5DiUJIqMSr8sEYQH1JsYEUPK1HDt1S7GzDtDaxujcv8AQNuTKTAO42lVjEGS7Y8Irp2EYYjN4qNh79oGBPglxxdZqbFWxZWeUYRACmjKkA0rSJSaHAlReZA5mIkHJLRIuYYqV/SV8NW6AYTg+4kC90oBvuoPweJsZmFAxepbzLGnnKGVPUTbA7hps9QMba8y9VkrY4joA1MtD0SikZnrW9xNzJuBL27gsEQ5i3FXGtFULNkyJi+6vEWsw4V1GEs7ZmThbsu46MAjZxMze9ThVrxDUZeWGLYS3bUs5bQgDFLrxFGWF5D9x42YLnlBzcwNWmklqCtZ5mv44gYJLg/RLa1MtcjUuXrFtt48uHUYC3iotbYSDmIKFSuoDWHibdYcRGD9kCyAgNoWIHE6icl9Q/gnLL0xfBKJVo5hDI6xc175mCoJYK/YiBkQ5eYpgb7YhsBNsVeCVyAgy2PZBLsMMIrHcxvDogWLHzFm6HfcLC14czFsTtnIA6hmowUWsOmJZWM4mhoj7VfU3D9hEaR5Ipgi+IAXl6ZhBD3C4iH9zGFzqE0eqKmQOSLq6wiRiW2Q5Q11B8h9ShkB4JXz+3MXooMvyQ1fcMsstzMgnEdjhzE1iGGo85LqHUvdD6q3crS3W5eBRzHlykCdvCEyzEFDzmeYAsrFC8Mww34g4jgQxZB7h88xDmakWLqKK6t1ubJK6InecqRJMxTqVxHqEs5XLxKEsb8zEBesKYPZCKCXVRaAQ0l9LxqHSTGCJHUy3B4cuoappTF6DeGpeQPHCHUHwEEL4zC4eRJWqpL6FF1733COzeS5SsPhHaK8al0E1YX9xvUscKSnUzBZ4gNGY3GK6LhThWYWLEJ3OJF0ykjAmisNkJbJfE2C3xDqCZMvpC2zeo2HuSvIPONGFShvSBKj4l6q/qbGp4mAKe5dtieZclSYhrvHEM21TplYh7lRBeqjWur4h2g7YEXfPcGsoZvCdAl4ig1Z6gjmKePcF1mVjQSy0MRBlZOgY6dSvKRGW0+mWdDXmBUBmZaeBcPpNumKkwyt7iGmWuYhi5bDesvMRQPpGsrRGbqkAqkCqj5qMcgCIU15gGjeoiQMgljA4+pbUC+CWM5ECgUDuLDU4IONDzNAD3EG1FbZU8QpIA01zKxmJQWBOis+Ygq1fEFG4kujxgy30qMZByo3+zqOTVdpFGkDthbCGlzBAHuBObKDLCGKsIoirskv6qeoouAcQxNI5gS5/cBRFOpQCfuYAo6ymGt3ERcXthJsQDYsBBlsVti44lr2Ruy9QZSvqGMn1Ma2nBGN1twRPIRe4g4YQAiyIDtjO7HmJYR9PDgOakEgi3KzT3lKr2urlNXeoCrL+2EH0XmNMHpYximWXB6lIKjdTSh3LTCaxm4noFYbhGlOUXM8O0ol56G7IORPAgakC4X1UwFgIBCssfeDQOHHPctAuMtSyDXcIuhyzmRYzEKXyWMGhadsuqeHc3Na5jI1emDGyQWp8GMrJ7Llp4vlihiIPMzoiC2tsBtogPljZlIQBWXAkHUuULuMlLjlmHBzww66sxVu8TNIA9Nx4iuJmarrUoHJnMcAAQW5fZAbX2nkHiK3ZXDFda7mHUGWsiSmBFNLZEkeDiOLKkyILqrljJDuAkrO4qpcLBlP9wldZncrQb6uI1MVOwMoMAh+wlhnCJYoY3IrBrUEJVq1RLJDaqO5ltbqbDRzLgovpjYBvmLMnzHxgOSLgWbQiapZhKTZ4jFGvcoQTCw3roIZavNwc37CJa8GHcolnaMFt5ThyzHEPMVar3mKWSnPiWQvqUYQ8zNL+kUwW4RgEoCivKsuKRFnKvNMu3+8cgDxMqauSCmgHmXGAviK3Q6gnLKEG0y3FzmKadj3OFbgmDJDyhZ2B6ihV17iv7lIiJcniA6GoHQknUqunMzEAp2YgG63jMIVojInZkJdUteyAqGnMb0upnEt1KAietTCMOGAxuO2MzFmNMF2zDFfM0YdQpBblloJ1C1E1XLl3e0oirjcQVU4uIhU3D1rqo4gR4+agILXdTCweLmzWbzGhrYwal0YuQ5jEE0qzMlxmhqWXFc3CxW8wMcRmorZGA4mtgvLA5nd27j+nXFamMhdxgWdWaQM5ZgrwGluH7Js0lSXeiiZHQx2bZauG2cIA0RY0vxLqF6oOrlFIIdB17IWirq4i6WNSy9dqiMgHpEgA1mUeEM+YUWxHpTXHEDNs9EcKj3B05nRFYXvHCNaN0Q0N3qJYaLExEL1KQWvcADRzqPDYlqCbm+oBig8Sx1PiVK5MX2OwiNgnMC02+pa9FmrhqBp1Bto7uAFMu2Wx4cSnTKRZvSXl7KlqaFxwWutVCw3gQurcBDuMUFsdSuonmAA01KY1GLj1sXaDjZKgUXpcCzK6ZkCOpZ3RdskeWwxXCjFKOHpjHSZzT4hrsIamSlkqybOZZAfeoRUwIYFKlnGAdzqA1TFwEYHcfEzjJ3BNirjmv1CcV9rBskOiLKUnxAmgOWA0PqYAPaACKTdsrURlAWr1EPsqZeyoQwanli5gYC0HcHWag7Qm0xpVNRZpplTnCZTnYmg0NsAMxaqVTFy0jHhMEL9S8ICMzYOQlGwjNQCMqMI58ROZWaJSnO8TC4eJe4IYT7qNNlh3DrH1KQgB5mUO4rBjiCC3RmWoXmWsqT92kUJV4JZDruoCEQeoBYgKmDtiEC1Fy37kPGvtWVaTXmP/a3G62WqUO2ZzCqKhwP95WMTQwaMeanEVlVQdQUh4Q3lzTEVgOyLH3s9SiDG0MupQBZwZLlkiry3Ggj28ypdFjBHxIN0woFJOTfxE5hcR/CwYZ5GmLhYNnCGp1QYXAD2btYvIHWGXW6DEsbTdfUx0HcskjRXcIbpxDpO+GInsxMSkF1UtlLaKg4KtowMYeqgkHiEAMjDq+McrvmA81Qkjr1D/S6WYq9RW8/iZZjkjnKOIwtHqBuhrJBG33NKHEF+tI5PsS0wS5gQslCERAhFU1ENqGOIRMLXEu4OYDwEdpgnSwxsy1LwQYN+mILgVHSy38pk1algBXEWwJTDZipbFJZal9kQU5zTMd+xh7tz3LsYMMi4joj9RSyEvWTnGNLQdQQCWQ77SEVXBI9CXqlMwKOIyGD9TJu2AreIrLeZZjSU9q9yjhcdwDKldYiOz7ZZiD0maCPFyso1zHwDjUHvMzhckzi37jVFYAq7PMwl0eJVLL+4FRb/AHHpOJRVbjQ0GIBQKVTLvC67h5FzFlXuHUiIKAx4nmSAbG6ilGoM2zUd6GJnF/uPBxMwAPqP0sTQ3AVMqUoGiol7biEQqcxU0weJjC3zHWYOoW+xBqm0alnTnuBIUBgojds87nDUAF0b7I0KB4I/iWUtXiVZh7gKBxKE/ulpduomuW9wslb8y+BsI2GS+4Wo4MTIkPEdBGkMjhuPBhpMpLcWZFXcTN0NYmcnbWKDFcEpB0xUPDA8RlFx1iJwl9xO4HcoKE0yiSGZx0eYbNlmoR0bqhqVxBu1lF4mqixYruK616ZagjSmDgSzcctEMQsA9RkhHxLECNYaiqh3WVFg9cuM4VvluUYpqiFsUOxcx5X4mAEqKmKATFPRBM3lRdmswh2fMpiCI5xGKlaiVcskKPuCbbV7hNLZ1Mked1DKBwqWgKHMCnMlADBALR4S1yfqK+1QdeKhLENqKW8SkbiyINaxDaoJfyv3LZi+2LtW4gAPuYMAY4jElTGt1mECcytqpYCxGqXPuGXRZ1BtqqYbUuoSS7fM92LcOPELpj1uv1AZ0LNBj1L9XCGo0Lx6jIeWVwQMGJAMNPiHpaif/9k='
)

MINECRAFT_FOOTER_SVG = (
    '<svg viewBox="0 0 1440 440" preserveAspectRatio="xMidYMax slice" fill="none" xmlns="http://www.w3.org/2000/svg" shape-rendering="crispEdges" style="width:100%;height:100%;display:block;"><defs><linearGradient id="mc10TopVeil" x1="0" y1="0" x2="0" y2="96" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="#080E1E" stop-opacity="0.92"/><stop offset="100%" stop-color="#080E1E" stop-opacity="0"/></linearGradient><radialGradient id="mc10TorchGlow" cx="50%" cy="50%" r="50%"><stop offset="0%" stop-color="#FDE047" stop-opacity="0.62"/><stop offset="55%" stop-color="#F59E0B" stop-opacity="0.22"/><stop offset="100%" stop-color="#F59E0B" stop-opacity="0"/></radialGradient><radialGradient id="mc10SunHaze" cx="50%" cy="50%" r="50%"><stop offset="0%" stop-color="#FEF9C3" stop-opacity="0.28"/><stop offset="100%" stop-color="#FDE047" stop-opacity="0"/></radialGradient><pattern id="mc10GrassPat" width="48" height="12" patternUnits="userSpaceOnUse"><rect x="0" y="0" width="12" height="12" fill="#5AA832"/><rect x="12" y="0" width="12" height="12" fill="#68BA3B"/><rect x="24" y="0" width="12" height="12" fill="#4F982B"/><rect x="36" y="0" width="12" height="12" fill="#73C644"/><rect x="0" y="0" width="48" height="3" fill="#A3E635" fill-opacity="0.6"/><rect x="4" y="5" width="4" height="4" fill="#468A24" fill-opacity="0.45"/><rect x="28" y="4" width="4" height="4" fill="#84CC16" fill-opacity="0.4"/></pattern><pattern id="mc10OverhangPat" width="48" height="12" patternUnits="userSpaceOnUse"><rect x="0" y="0" width="12" height="5" fill="#4A8C29"/><rect x="12" y="0" width="12" height="8" fill="#559D30"/><rect x="24" y="0" width="12" height="4" fill="#3F7B22"/><rect x="36" y="0" width="12" height="7" fill="#5AA832"/><rect x="4" y="5" width="4" height="3" fill="#4A8C29"/><rect x="28" y="4" width="4" height="3" fill="#3F7B22"/></pattern><pattern id="mc10DirtPat" width="48" height="24" patternUnits="userSpaceOnUse"><rect x="0" y="0" width="48" height="24" fill="#755237"/><rect x="0" y="0" width="12" height="12" fill="#6D4B32"/><rect x="24" y="0" width="12" height="12" fill="#865F42"/><rect x="12" y="12" width="12" height="12" fill="#63432B"/><rect x="36" y="12" width="12" height="12" fill="#7E593D"/><rect x="3" y="4" width="4" height="4" fill="#523622"/><rect x="27" y="15" width="4" height="4" fill="#9A785A"/><rect x="39" y="3" width="4" height="4" fill="#523622"/><rect x="16" y="6" width="3" height="3" fill="#8B8B8B" fill-opacity="0.45"/></pattern><pattern id="mc10StonePat" width="48" height="12" patternUnits="userSpaceOnUse"><rect x="0" y="0" width="48" height="12" fill="#3B414D"/><rect x="0" y="0" width="12" height="12" fill="#4B5260"/><rect x="24" y="0" width="12" height="12" fill="#2F343E"/><rect x="36" y="0" width="12" height="12" fill="#434A57"/></pattern></defs><rect x="0" y="0" width="1440" height="96" fill="url(#mc10TopVeil)"/><ellipse cx="745" cy="215" rx="185" ry="95" fill="url(#mc10SunHaze)"/><rect x="42" y="24" width="5" height="5" fill="#E0F2FE" fill-opacity="0.72"/><rect x="118" y="46" width="5" height="5" fill="#E0F2FE" fill-opacity="0.58"/><rect x="210" y="18" width="5" height="5" fill="#E0F2FE" fill-opacity="0.8"/><rect x="312" y="38" width="5" height="5" fill="#E0F2FE" fill-opacity="0.52"/><rect x="560" y="22" width="5" height="5" fill="#E0F2FE" fill-opacity="0.45"/><rect x="860" y="26" width="5" height="5" fill="#E0F2FE" fill-opacity="0.48"/><rect x="1090" y="34" width="5" height="5" fill="#E0F2FE" fill-opacity="0.62"/><rect x="1188" y="18" width="5" height="5" fill="#E0F2FE" fill-opacity="0.78"/><rect x="1276" y="48" width="5" height="5" fill="#E0F2FE" fill-opacity="0.65"/><rect x="1368" y="28" width="5" height="5" fill="#E0F2FE" fill-opacity="0.82"/><rect x="165" y="68" width="5" height="5" fill="#E0F2FE" fill-opacity="0.44"/><rect x="1230" y="74" width="5" height="5" fill="#E0F2FE" fill-opacity="0.46"/><rect x="84" y="52" width="96" height="12" fill="#E2E8F0" fill-opacity="0.13"/><rect x="108" y="40" width="48" height="12" fill="#E2E8F0" fill-opacity="0.13"/><rect x="1164" y="48" width="108" height="12" fill="#E2E8F0" fill-opacity="0.13"/><rect x="1196" y="36" width="52" height="12" fill="#E2E8F0" fill-opacity="0.13"/><rect x="72" y="200" width="12" height="60" fill="#5C3A1E"/><rect x="76" y="200" width="4" height="60" fill="#452A14"/><rect x="60" y="176" width="36" height="12" fill="#357A2B"/><rect x="48" y="188" width="60" height="24" fill="#285F22"/><rect x="60" y="188" width="36" height="12" fill="#469635"/><rect x="60" y="176" width="12" height="12" fill="#65C449" fill-opacity="0.72"/><rect x="1332" y="200" width="12" height="60" fill="#5C3A1E"/><rect x="1336" y="200" width="4" height="60" fill="#452A14"/><rect x="1320" y="176" width="36" height="12" fill="#357A2B"/><rect x="1308" y="188" width="60" height="24" fill="#285F22"/><rect x="1320" y="188" width="36" height="12" fill="#469635"/><rect x="1320" y="176" width="12" height="12" fill="#65C449" fill-opacity="0.72"/><circle cx="158" cy="240" r="34" fill="url(#mc10TorchGlow)"/><rect x="156" y="244" width="5" height="16" fill="#7C5638"/><rect x="156" y="238" width="5" height="7" fill="#FDE047"/><rect x="157" y="240" width="3" height="3" fill="#F97316"/><circle cx="1262" cy="240" r="34" fill="url(#mc10TorchGlow)"/><rect x="1260" y="244" width="5" height="16" fill="#7C5638"/><rect x="1260" y="238" width="5" height="7" fill="#FDE047"/><rect x="1261" y="240" width="3" height="3" fill="#F97316"/><rect x="216" y="248" width="12" height="12" fill="#3DA336"/><rect x="228" y="248" width="12" height="12" fill="#2F8429"/><rect x="216" y="224" width="24" height="24" fill="#4AC441"/><rect x="216" y="200" width="24" height="24" fill="#57D44C"/><rect x="220" y="205" width="5" height="5" fill="#0B1222"/><rect x="231" y="205" width="5" height="5" fill="#0B1222"/><rect x="225" y="210" width="6" height="5" fill="#0B1222"/><rect x="222" y="213" width="4" height="7" fill="#0B1222"/><rect x="230" y="213" width="4" height="7" fill="#0B1222"/><rect x="1180" y="248" width="10" height="12" fill="#D6BFA8"/><rect x="1204" y="248" width="10" height="12" fill="#C4A88D"/><rect x="1180" y="224" width="34" height="24" fill="#F1F5F9"/><rect x="1190" y="224" width="12" height="12" fill="#E2E8F0"/><rect x="1168" y="226" width="12" height="12" fill="#E7CBB5"/><rect x="1170" y="229" width="3" height="3" fill="#0F172A"/><rect x="1175" y="229" width="3" height="3" fill="#0F172A"/><rect x="29" y="386" width="3" height="6" fill="#3F8F29"/><rect x="27" y="382" width="7" height="5" fill="#EF4444"/><rect x="29" y="381" width="3" height="2" fill="#EF4444"/><rect x="107" y="386" width="3" height="6" fill="#3F8F29"/><rect x="105" y="382" width="7" height="5" fill="#FACC15"/><rect x="107" y="381" width="3" height="2" fill="#FACC15"/><rect x="1343" y="386" width="3" height="6" fill="#3F8F29"/><rect x="1341" y="382" width="7" height="5" fill="#EF4444"/><rect x="1343" y="381" width="3" height="2" fill="#EF4444"/><rect x="1409" y="386" width="3" height="6" fill="#3F8F29"/><rect x="1407" y="382" width="7" height="5" fill="#FACC15"/><rect x="1409" y="381" width="3" height="2" fill="#FACC15"/><rect x="12" y="385" width="3" height="7" fill="#52A434"/><rect x="16" y="383" width="3" height="9" fill="#68BC44"/><rect x="20" y="386" width="2" height="6" fill="#3D8526"/><rect x="48" y="385" width="3" height="7" fill="#52A434"/><rect x="52" y="383" width="3" height="9" fill="#68BC44"/><rect x="56" y="386" width="2" height="6" fill="#3D8526"/><rect x="80" y="385" width="3" height="7" fill="#52A434"/><rect x="84" y="383" width="3" height="9" fill="#68BC44"/><rect x="88" y="386" width="2" height="6" fill="#3D8526"/><rect x="128" y="385" width="3" height="7" fill="#52A434"/><rect x="132" y="383" width="3" height="9" fill="#68BC44"/><rect x="136" y="386" width="2" height="6" fill="#3D8526"/><rect x="1296" y="385" width="3" height="7" fill="#52A434"/><rect x="1300" y="383" width="3" height="9" fill="#68BC44"/><rect x="1304" y="386" width="2" height="6" fill="#3D8526"/><rect x="1364" y="385" width="3" height="7" fill="#52A434"/><rect x="1368" y="383" width="3" height="9" fill="#68BC44"/><rect x="1372" y="386" width="2" height="6" fill="#3D8526"/><rect x="1418" y="385" width="3" height="7" fill="#52A434"/><rect x="1422" y="383" width="3" height="9" fill="#68BC44"/><rect x="1426" y="386" width="2" height="6" fill="#3D8526"/><rect x="0" y="404" width="1440" height="24" fill="url(#mc10DirtPat)"/><rect x="0" y="392" width="1440" height="12" fill="url(#mc10GrassPat)"/><rect x="0" y="404" width="1440" height="12" fill="url(#mc10OverhangPat)"/><rect x="0" y="428" width="1440" height="12" fill="url(#mc10StonePat)"/><rect x="72" y="428" width="24" height="6" fill="#6D4B32"/><rect x="288" y="428" width="24" height="6" fill="#6D4B32"/><rect x="552" y="428" width="24" height="6" fill="#6D4B32"/><rect x="840" y="428" width="24" height="6" fill="#6D4B32"/><rect x="1104" y="428" width="24" height="6" fill="#6D4B32"/><rect x="1344" y="428" width="24" height="6" fill="#6D4B32"/><rect x="146" y="430" width="4" height="4" fill="#38BDF8"/><rect x="151" y="433" width="3" height="3" fill="#67E8F9"/><rect x="470" y="430" width="4" height="4" fill="#38BDF8"/><rect x="475" y="433" width="3" height="3" fill="#67E8F9"/><rect x="770" y="430" width="4" height="4" fill="#38BDF8"/><rect x="775" y="433" width="3" height="3" fill="#67E8F9"/><rect x="1022" y="430" width="4" height="4" fill="#38BDF8"/><rect x="1027" y="433" width="3" height="3" fill="#67E8F9"/><rect x="1286" y="430" width="4" height="4" fill="#38BDF8"/><rect x="1291" y="433" width="3" height="3" fill="#67E8F9"/><rect x="339" y="430" width="4" height="4" fill="#34D399"/><rect x="343" y="434" width="3" height="3" fill="#6EE7B7"/><rect x="663" y="430" width="4" height="4" fill="#34D399"/><rect x="667" y="434" width="3" height="3" fill="#6EE7B7"/><rect x="939" y="430" width="4" height="4" fill="#34D399"/><rect x="943" y="434" width="3" height="3" fill="#6EE7B7"/><rect x="1191" y="430" width="4" height="4" fill="#34D399"/><rect x="1195" y="434" width="3" height="3" fill="#6EE7B7"/></svg>'
)

MINECRAFT_FULL_BG_B64 = (
    'PHN2ZyB2aWV3Qm94PSIwIDAgMTYwMCA5MDAiIHByZXNlcnZlQXNwZWN0UmF0aW89InhNaWRZTWF4IHNsaWNlIiBmaWxsPSJub25lIiB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHNoYXBlLXJlbmRlcmluZz0iY3Jpc3BFZGdlcyI+PGRlZnM+PGxpbmVhckdyYWRpZW50IGlkPSJtY0Z1bGxTa3kiIHgxPSIwIiB5MT0iMCIgeDI9IjAiIHkyPSI2ODAiIGdyYWRpZW50VW5pdHM9InVzZXJTcGFjZU9uVXNlIj48c3RvcCBvZmZzZXQ9IjAlIiBzdG9wLWNvbG9yPSIjMDYwQzFCIi8+PHN0b3Agb2Zmc2V0PSIzMiUiIHN0b3AtY29sb3I9IiMwQjE4MzQiLz48c3RvcCBvZmZzZXQ9IjY4JSIgc3RvcC1jb2xvcj0iIzEzMkI1NyIvPjxzdG9wIG9mZnNldD0iMTAwJSIgc3RvcC1jb2xvcj0iIzFENDM3OCIvPjwvbGluZWFyR3JhZGllbnQ+PHJhZGlhbEdyYWRpZW50IGlkPSJtY01vb25IYWxvIiBjeD0iNTAlIiBjeT0iNTAlIiByPSI1MCUiPjxzdG9wIG9mZnNldD0iMCUiIHN0b3AtY29sb3I9IiNCQUU2RkQiIHN0b3Atb3BhY2l0eT0iMC4yOCIvPjxzdG9wIG9mZnNldD0iNTUlIiBzdG9wLWNvbG9yPSIjNjBBNUZBIiBzdG9wLW9wYWNpdHk9IjAuMDgiLz48c3RvcCBvZmZzZXQ9IjEwMCUiIHN0b3AtY29sb3I9IiMzQjgyRjYiIHN0b3Atb3BhY2l0eT0iMCIvPjwvcmFkaWFsR3JhZGllbnQ+PHJhZGlhbEdyYWRpZW50IGlkPSJtY1RvcmNoSGFsbyIgY3g9IjUwJSIgY3k9IjUwJSIgcj0iNTAlIj48c3RvcCBvZmZzZXQ9IjAlIiBzdG9wLWNvbG9yPSIjRkRFMDQ3IiBzdG9wLW9wYWNpdHk9IjAuNjIiLz48c3RvcCBvZmZzZXQ9IjUwJSIgc3RvcC1jb2xvcj0iI0Y1OUUwQiIgc3RvcC1vcGFjaXR5PSIwLjIyIi8+PHN0b3Agb2Zmc2V0PSIxMDAlIiBzdG9wLWNvbG9yPSIjRjU5RTBCIiBzdG9wLW9wYWNpdHk9IjAiLz48L3JhZGlhbEdyYWRpZW50PjxwYXR0ZXJuIGlkPSJtY0Z1bGxHcmFzcyIgd2lkdGg9IjY0IiBoZWlnaHQ9IjE2IiBwYXR0ZXJuVW5pdHM9InVzZXJTcGFjZU9uVXNlIj48cmVjdCB4PSIwIiB5PSIwIiB3aWR0aD0iMTYiIGhlaWdodD0iMTYiIGZpbGw9IiM1QUE4MzIiLz48cmVjdCB4PSIxNiIgeT0iMCIgd2lkdGg9IjE2IiBoZWlnaHQ9IjE2IiBmaWxsPSIjNjhCQTNCIi8+PHJlY3QgeD0iMzIiIHk9IjAiIHdpZHRoPSIxNiIgaGVpZ2h0PSIxNiIgZmlsbD0iIzRGOTgyQiIvPjxyZWN0IHg9IjQ4IiB5PSIwIiB3aWR0aD0iMTYiIGhlaWdodD0iMTYiIGZpbGw9IiM3M0M2NDQiLz48cmVjdCB4PSIwIiB5PSIwIiB3aWR0aD0iNjQiIGhlaWdodD0iNCIgZmlsbD0iIzkyRTA1RSIgZmlsbC1vcGFjaXR5PSIwLjU4Ii8+PHJlY3QgeD0iNCIgeT0iNiIgd2lkdGg9IjUiIGhlaWdodD0iNSIgZmlsbD0iIzQ2OEEyNCIgZmlsbC1vcGFjaXR5PSIwLjQ1Ii8+PHJlY3QgeD0iMzYiIHk9IjUiIHdpZHRoPSI1IiBoZWlnaHQ9IjUiIGZpbGw9IiM3M0M2NDQiIGZpbGwtb3BhY2l0eT0iMC40NSIvPjwvcGF0dGVybj48cGF0dGVybiBpZD0ibWNGdWxsT3ZlcmhhbmciIHdpZHRoPSI2NCIgaGVpZ2h0PSIxNiIgcGF0dGVyblVuaXRzPSJ1c2VyU3BhY2VPblVzZSI+PHJlY3QgeD0iMCIgeT0iMCIgd2lkdGg9IjE2IiBoZWlnaHQ9IjciIGZpbGw9IiM0QThDMjkiLz48cmVjdCB4PSIxNiIgeT0iMCIgd2lkdGg9IjE2IiBoZWlnaHQ9IjExIiBmaWxsPSIjNTU5RDMwIi8+PHJlY3QgeD0iMzIiIHk9IjAiIHdpZHRoPSIxNiIgaGVpZ2h0PSI1IiBmaWxsPSIjM0Y3QjIyIi8+PHJlY3QgeD0iNDgiIHk9IjAiIHdpZHRoPSIxNiIgaGVpZ2h0PSI5IiBmaWxsPSIjNUFBODMyIi8+PHJlY3QgeD0iNSIgeT0iNyIgd2lkdGg9IjYiIGhlaWdodD0iNCIgZmlsbD0iIzRBOEMyOSIvPjxyZWN0IHg9IjM3IiB5PSI1IiB3aWR0aD0iNSIgaGVpZ2h0PSI0IiBmaWxsPSIjM0Y3QjIyIi8+PC9wYXR0ZXJuPjxwYXR0ZXJuIGlkPSJtY0Z1bGxEaXJ0IiB3aWR0aD0iNjQiIGhlaWdodD0iMzIiIHBhdHRlcm5Vbml0cz0idXNlclNwYWNlT25Vc2UiPjxyZWN0IHg9IjAiIHk9IjAiIHdpZHRoPSI2NCIgaGVpZ2h0PSIzMiIgZmlsbD0iIzc1NTIzNyIvPjxyZWN0IHg9IjAiIHk9IjAiIHdpZHRoPSIxNiIgaGVpZ2h0PSIxNiIgZmlsbD0iIzZENEIzMiIvPjxyZWN0IHg9IjMyIiB5PSIwIiB3aWR0aD0iMTYiIGhlaWdodD0iMTYiIGZpbGw9IiM4NjVGNDIiLz48cmVjdCB4PSIxNiIgeT0iMTYiIHdpZHRoPSIxNiIgaGVpZ2h0PSIxNiIgZmlsbD0iIzYzNDMyQiIvPjxyZWN0IHg9IjQ4IiB5PSIxNiIgd2lkdGg9IjE2IiBoZWlnaHQ9IjE2IiBmaWxsPSIjN0U1OTNEIi8+PHJlY3QgeD0iNCIgeT0iNSIgd2lkdGg9IjUiIGhlaWdodD0iNSIgZmlsbD0iIzUyMzYyMiIvPjxyZWN0IHg9IjM2IiB5PSIyMCIgd2lkdGg9IjUiIGhlaWdodD0iNSIgZmlsbD0iIzlBNzg1QSIvPjxyZWN0IHg9IjUyIiB5PSI0IiB3aWR0aD0iNSIgaGVpZ2h0PSI1IiBmaWxsPSIjNTIzNjIyIi8+PHJlY3QgeD0iMjEiIHk9IjgiIHdpZHRoPSI0IiBoZWlnaHQ9IjQiIGZpbGw9IiM4QjhCOEIiIGZpbGwtb3BhY2l0eT0iMC40NSIvPjwvcGF0dGVybj48cGF0dGVybiBpZD0ibWNGdWxsU3RvbmUiIHdpZHRoPSI2NCIgaGVpZ2h0PSIzMiIgcGF0dGVyblVuaXRzPSJ1c2VyU3BhY2VPblVzZSI+PHJlY3QgeD0iMCIgeT0iMCIgd2lkdGg9IjY0IiBoZWlnaHQ9IjMyIiBmaWxsPSIjM0Y0NTUyIi8+PHJlY3QgeD0iMCIgeT0iMCIgd2lkdGg9IjE2IiBoZWlnaHQ9IjE2IiBmaWxsPSIjNEI1MjYwIi8+PHJlY3QgeD0iMzIiIHk9IjAiIHdpZHRoPSIxNiIgaGVpZ2h0PSIxNiIgZmlsbD0iIzM1M0E0NSIvPjxyZWN0IHg9IjE2IiB5PSIxNiIgd2lkdGg9IjE2IiBoZWlnaHQ9IjE2IiBmaWxsPSIjNTA1ODY4Ii8+PHJlY3QgeD0iNDgiIHk9IjE2IiB3aWR0aD0iMTYiIGhlaWdodD0iMTYiIGZpbGw9IiMyRTMzM0QiLz48cmVjdCB4PSIwIiB5PSIxNiIgd2lkdGg9IjE2IiBoZWlnaHQ9IjE2IiBmaWxsPSIjMzYzQjQ2Ii8+PHJlY3QgeD0iMjAiIHk9IjQiIHdpZHRoPSI2IiBoZWlnaHQ9IjQiIGZpbGw9IiM1RTY2NzYiIGZpbGwtb3BhY2l0eT0iMC40NSIvPjxyZWN0IHg9IjUwIiB5PSIyMiIgd2lkdGg9IjYiIGhlaWdodD0iNCIgZmlsbD0iIzIzMjcyRiIgZmlsbC1vcGFjaXR5PSIwLjYiLz48L3BhdHRlcm4+PHBhdHRlcm4gaWQ9Im1jRnVsbEJlZHJvY2siIHdpZHRoPSI2NCIgaGVpZ2h0PSIxNiIgcGF0dGVyblVuaXRzPSJ1c2VyU3BhY2VPblVzZSI+PHJlY3QgeD0iMCIgeT0iMCIgd2lkdGg9IjY0IiBoZWlnaHQ9IjE2IiBmaWxsPSIjMUMyMDI5Ii8+PHJlY3QgeD0iMCIgeT0iMCIgd2lkdGg9IjE2IiBoZWlnaHQ9IjE2IiBmaWxsPSIjMjcyQzM3Ii8+PHJlY3QgeD0iMzIiIHk9IjAiIHdpZHRoPSIxNiIgaGVpZ2h0PSIxNiIgZmlsbD0iIzE1MTgyMCIvPjxyZWN0IHg9IjQ4IiB5PSIwIiB3aWR0aD0iMTYiIGhlaWdodD0iMTYiIGZpbGw9IiMyQjMwM0MiLz48cmVjdCB4PSIxNiIgeT0iOCIgd2lkdGg9IjE2IiBoZWlnaHQ9IjgiIGZpbGw9IiMxMjE1MUMiLz48L3BhdHRlcm4+PC9kZWZzPjxyZWN0IHg9IjAiIHk9IjAiIHdpZHRoPSIxNjAwIiBoZWlnaHQ9IjkwMCIgZmlsbD0idXJsKCNtY0Z1bGxTa3kpIi8+PHJlY3QgeD0iNTIiIHk9IjM2IiB3aWR0aD0iNiIgaGVpZ2h0PSI2IiBmaWxsPSIjRTBGMkZFIiBmaWxsLW9wYWNpdHk9IjAuOCIvPjxyZWN0IHg9IjEzMiIgeT0iMTAwIiB3aWR0aD0iNCIgaGVpZ2h0PSI0IiBmaWxsPSIjRTBGMkZFIiBmaWxsLW9wYWNpdHk9IjAuNTUiLz48cmVjdCB4PSIyMjgiIHk9IjUyIiB3aWR0aD0iNiIgaGVpZ2h0PSI2IiBmaWxsPSIjRTBGMkZFIiBmaWxsLW9wYWNpdHk9IjAuNzUiLz48cmVjdCB4PSIzNDAiIHk9IjEzMiIgd2lkdGg9IjQiIGhlaWdodD0iNCIgZmlsbD0iI0UwRjJGRSIgZmlsbC1vcGFjaXR5PSIwLjUiLz48cmVjdCB4PSI0MzYiIHk9IjM2IiB3aWR0aD0iNiIgaGVpZ2h0PSI2IiBmaWxsPSIjRTBGMkZFIiBmaWxsLW9wYWNpdHk9IjAuODUiLz48cmVjdCB4PSI1NDgiIHk9Ijg0IiB3aWR0aD0iNCIgaGVpZ2h0PSI0IiBmaWxsPSIjRTBGMkZFIiBmaWxsLW9wYWNpdHk9IjAuNjUiLz48cmVjdCB4PSI2NjAiIHk9IjIwIiB3aWR0aD0iNiIgaGVpZ2h0PSI2IiBmaWxsPSIjRTBGMkZFIiBmaWxsLW9wYWNpdHk9IjAuOSIvPjxyZWN0IHg9Ijc1NiIgeT0iMTE2IiB3aWR0aD0iNCIgaGVpZ2h0PSI0IiBmaWxsPSIjRTBGMkZFIiBmaWxsLW9wYWNpdHk9IjAuNTUiLz48cmVjdCB4PSI4NTIiIHk9IjUyIiB3aWR0aD0iNiIgaGVpZ2h0PSI2IiBmaWxsPSIjRTBGMkZFIiBmaWxsLW9wYWNpdHk9IjAuNyIvPjxyZWN0IHg9Ijk2NCIgeT0iMTAwIiB3aWR0aD0iNCIgaGVpZ2h0PSI0IiBmaWxsPSIjRTBGMkZFIiBmaWxsLW9wYWNpdHk9IjAuNiIvPjxyZWN0IHg9IjEwNzYiIHk9IjM2IiB3aWR0aD0iNiIgaGVpZ2h0PSI2IiBmaWxsPSIjRTBGMkZFIiBmaWxsLW9wYWNpdHk9IjAuOCIvPjxyZWN0IHg9IjExNzIiIHk9IjEzMiIgd2lkdGg9IjQiIGhlaWdodD0iNCIgZmlsbD0iI0UwRjJGRSIgZmlsbC1vcGFjaXR5PSIwLjUiLz48cmVjdCB4PSIxNDI4IiB5PSI1MiIgd2lkdGg9IjYiIGhlaWdodD0iNiIgZmlsbD0iI0UwRjJGRSIgZmlsbC1vcGFjaXR5PSIwLjg1Ii8+PHJlY3QgeD0iMTUyNCIgeT0iMTAwIiB3aWR0aD0iNiIgaGVpZ2h0PSI2IiBmaWxsPSIjRTBGMkZFIiBmaWxsLW9wYWNpdHk9IjAuNyIvPjxyZWN0IHg9Ijg0IiB5PSIxOTYiIHdpZHRoPSI0IiBoZWlnaHQ9IjQiIGZpbGw9IiNFMEYyRkUiIGZpbGwtb3BhY2l0eT0iMC40NSIvPjxyZWN0IHg9IjI5MiIgeT0iMjI4IiB3aWR0aD0iNCIgaGVpZ2h0PSI0IiBmaWxsPSIjRTBGMkZFIiBmaWxsLW9wYWNpdHk9IjAuNSIvPjxyZWN0IHg9IjUwMCIgeT0iMTgwIiB3aWR0aD0iNCIgaGVpZ2h0PSI0IiBmaWxsPSIjRTBGMkZFIiBmaWxsLW9wYWNpdHk9IjAuNDUiLz48cmVjdCB4PSI3ODgiIHk9IjIxMiIgd2lkdGg9IjQiIGhlaWdodD0iNCIgZmlsbD0iI0UwRjJGRSIgZmlsbC1vcGFjaXR5PSIwLjQiLz48cmVjdCB4PSIxMDI4IiB5PSIxOTYiIHdpZHRoPSI0IiBoZWlnaHQ9IjQiIGZpbGw9IiNFMEYyRkUiIGZpbGwtb3BhY2l0eT0iMC41Ii8+PHJlY3QgeD0iMTQ3NiIgeT0iMTk2IiB3aWR0aD0iNCIgaGVpZ2h0PSI0IiBmaWxsPSIjRTBGMkZFIiBmaWxsLW9wYWNpdHk9IjAuNiIvPjxyZWN0IHg9IjE4MCIgeT0iMjkyIiB3aWR0aD0iNCIgaGVpZ2h0PSI0IiBmaWxsPSIjRTBGMkZFIiBmaWxsLW9wYWNpdHk9IjAuMzUiLz48cmVjdCB4PSIxMzgwIiB5PSIyNzYiIHdpZHRoPSI0IiBoZWlnaHQ9IjQiIGZpbGw9IiNFMEYyRkUiIGZpbGwtb3BhY2l0eT0iMC40NSIvPjxyZWN0IHg9IjE1NTYiIHk9IjI0NCIgd2lkdGg9IjQiIGhlaWdodD0iNCIgZmlsbD0iI0UwRjJGRSIgZmlsbC1vcGFjaXR5PSIwLjU1Ii8+PHJlY3QgeD0iMzYiIHk9IjMyNCIgd2lkdGg9IjQiIGhlaWdodD0iNCIgZmlsbD0iI0UwRjJGRSIgZmlsbC1vcGFjaXR5PSIwLjQiLz48Y2lyY2xlIGN4PSIxMzEyIiBjeT0iMTEyIiByPSIxNDUiIGZpbGw9InVybCgjbWNNb29uSGFsbykiLz48cmVjdCB4PSIxMjY0IiB5PSI2NCIgd2lkdGg9Ijk2IiBoZWlnaHQ9Ijk2IiBmaWxsPSIjRjhGQUZDIiBmaWxsLW9wYWNpdHk9IjAuOTQiLz48cmVjdCB4PSIxMjgwIiB5PSI4MCIgd2lkdGg9IjMyIiBoZWlnaHQ9IjE2IiBmaWxsPSIjRTJFOEYwIiBmaWxsLW9wYWNpdHk9IjAuOSIvPjxyZWN0IHg9IjEzMTIiIHk9Ijk2IiB3aWR0aD0iMzIiIGhlaWdodD0iMzIiIGZpbGw9IiNDQkQ1RTEiIGZpbGwtb3BhY2l0eT0iMC44MiIvPjxyZWN0IHg9IjEyODAiIHk9IjEyOCIgd2lkdGg9IjMyIiBoZWlnaHQ9IjE2IiBmaWxsPSIjQ0JENUUxIiBmaWxsLW9wYWNpdHk9IjAuOCIvPjxyZWN0IHg9Ijk2IiB5PSIxNDQiIHdpZHRoPSIxOTIiIGhlaWdodD0iMzIiIGZpbGw9IiNDQkQ1RTEiIGZpbGwtb3BhY2l0eT0iMC4xNCIvPjxyZWN0IHg9IjE0NCIgeT0iMTI4IiB3aWR0aD0iOTYiIGhlaWdodD0iMTYiIGZpbGw9IiNDQkQ1RTEiIGZpbGwtb3BhY2l0eT0iMC4xNCIvPjxyZWN0IHg9IjU3NiIgeT0iMTEyIiB3aWR0aD0iMjI0IiBoZWlnaHQ9IjMyIiBmaWxsPSIjQ0JENUUxIiBmaWxsLW9wYWNpdHk9IjAuMTIiLz48cmVjdCB4PSI2NDAiIHk9Ijk2IiB3aWR0aD0iOTYiIGhlaWdodD0iMTYiIGZpbGw9IiNDQkQ1RTEiIGZpbGwtb3BhY2l0eT0iMC4xMiIvPjxyZWN0IHg9IjEwMjQiIHk9IjE3NiIgd2lkdGg9IjE3NiIgaGVpZ2h0PSIzMiIgZmlsbD0iI0NCRDVFMSIgZmlsbC1vcGFjaXR5PSIwLjExIi8+PHJlY3QgeD0iMTA3MiIgeT0iMTYwIiB3aWR0aD0iODAiIGhlaWdodD0iMTYiIGZpbGw9IiNDQkQ1RTEiIGZpbGwtb3BhY2l0eT0iMC4xMSIvPjxyZWN0IHg9IjI1NiIgeT0iMzA0IiB3aWR0aD0iMTYwIiBoZWlnaHQ9IjE2IiBmaWxsPSIjQ0JENUUxIiBmaWxsLW9wYWNpdHk9IjAuMDkiLz48cmVjdCB4PSI4MzIiIHk9IjI3MiIgd2lkdGg9IjIwOCIgaGVpZ2h0PSIxNiIgZmlsbD0iI0NCRDVFMSIgZmlsbC1vcGFjaXR5PSIwLjA4Ii8+PHJlY3QgeD0iMTM3NiIgeT0iMjU2IiB3aWR0aD0iMTc2IiBoZWlnaHQ9IjMyIiBmaWxsPSIjQ0JENUUxIiBmaWxsLW9wYWNpdHk9IjAuMTIiLz48cmVjdCB4PSIwIiB5PSI0OTYiIHdpZHRoPSIyNTYiIGhlaWdodD0iMTkyIiBmaWxsPSIjMTYzNTVGIiBmaWxsLW9wYWNpdHk9IjAuNjIiLz48cmVjdCB4PSIwIiB5PSI0OTYiIHdpZHRoPSIyNTYiIGhlaWdodD0iMTYiIGZpbGw9IiMyQTVFNTYiIGZpbGwtb3BhY2l0eT0iMC40OCIvPjxyZWN0IHg9IjY0IiB5PSI0NDgiIHdpZHRoPSIxNDQiIGhlaWdodD0iNDgiIGZpbGw9IiMxNjM1NUYiIGZpbGwtb3BhY2l0eT0iMC42MiIvPjxyZWN0IHg9IjY0IiB5PSI0NDgiIHdpZHRoPSIxNDQiIGhlaWdodD0iMTYiIGZpbGw9IiMyQTVFNTYiIGZpbGwtb3BhY2l0eT0iMC40OCIvPjxyZWN0IHg9IjI4OCIgeT0iNTQ0IiB3aWR0aD0iMjg4IiBoZWlnaHQ9IjE0NCIgZmlsbD0iIzE2MzU1RiIgZmlsbC1vcGFjaXR5PSIwLjYyIi8+PHJlY3QgeD0iMjg4IiB5PSI1NDQiIHdpZHRoPSIyODgiIGhlaWdodD0iMTYiIGZpbGw9IiMyQTVFNTYiIGZpbGwtb3BhY2l0eT0iMC40OCIvPjxyZWN0IHg9IjM2OCIgeT0iNDk2IiB3aWR0aD0iMTI4IiBoZWlnaHQ9IjQ4IiBmaWxsPSIjMTYzNTVGIiBmaWxsLW9wYWNpdHk9IjAuNjIiLz48cmVjdCB4PSIzNjgiIHk9IjQ5NiIgd2lkdGg9IjEyOCIgaGVpZ2h0PSIxNiIgZmlsbD0iIzJBNUU1NiIgZmlsbC1vcGFjaXR5PSIwLjQ4Ii8+PHJlY3QgeD0iNjcyIiB5PSI1NjAiIHdpZHRoPSIzMjAiIGhlaWdodD0iMTI4IiBmaWxsPSIjMTYzNTVGIiBmaWxsLW9wYWNpdHk9IjAuNjIiLz48cmVjdCB4PSI2NzIiIHk9IjU2MCIgd2lkdGg9IjMyMCIgaGVpZ2h0PSIxNiIgZmlsbD0iIzJBNUU1NiIgZmlsbC1vcGFjaXR5PSIwLjQ4Ii8+PHJlY3QgeD0iNzY4IiB5PSI1MTIiIHdpZHRoPSIxNDQiIGhlaWdodD0iNDgiIGZpbGw9IiMxNjM1NUYiIGZpbGwtb3BhY2l0eT0iMC42MiIvPjxyZWN0IHg9Ijc2OCIgeT0iNTEyIiB3aWR0aD0iMTQ0IiBoZWlnaHQ9IjE2IiBmaWxsPSIjMkE1RTU2IiBmaWxsLW9wYWNpdHk9IjAuNDgiLz48cmVjdCB4PSIxMDU2IiB5PSI1MjgiIHdpZHRoPSIyNTYiIGhlaWdodD0iMTYwIiBmaWxsPSIjMTYzNTVGIiBmaWxsLW9wYWNpdHk9IjAuNjIiLz48cmVjdCB4PSIxMDU2IiB5PSI1MjgiIHdpZHRoPSIyNTYiIGhlaWdodD0iMTYiIGZpbGw9IiMyQTVFNTYiIGZpbGwtb3BhY2l0eT0iMC40OCIvPjxyZWN0IHg9IjExMzYiIHk9IjQ4MCIgd2lkdGg9IjEyOCIgaGVpZ2h0PSI0OCIgZmlsbD0iIzE2MzU1RiIgZmlsbC1vcGFjaXR5PSIwLjYyIi8+PHJlY3QgeD0iMTEzNiIgeT0iNDgwIiB3aWR0aD0iMTI4IiBoZWlnaHQ9IjE2IiBmaWxsPSIjMkE1RTU2IiBmaWxsLW9wYWNpdHk9IjAuNDgiLz48cmVjdCB4PSIxMzEyIiB5PSI0NjQiIHdpZHRoPSIyODgiIGhlaWdodD0iMjI0IiBmaWxsPSIjMTYzNTVGIiBmaWxsLW9wYWNpdHk9IjAuNjIiLz48cmVjdCB4PSIxMzEyIiB5PSI0NjQiIHdpZHRoPSIyODgiIGhlaWdodD0iMTYiIGZpbGw9IiMyQTVFNTYiIGZpbGwtb3BhY2l0eT0iMC40OCIvPjxyZWN0IHg9IjEzOTIiIHk9IjQxNiIgd2lkdGg9IjE0NCIgaGVpZ2h0PSI0OCIgZmlsbD0iIzE2MzU1RiIgZmlsbC1vcGFjaXR5PSIwLjYyIi8+PHJlY3QgeD0iMTM5MiIgeT0iNDE2IiB3aWR0aD0iMTQ0IiBoZWlnaHQ9IjE2IiBmaWxsPSIjMkE1RTU2IiBmaWxsLW9wYWNpdHk9IjAuNDgiLz48cmVjdCB4PSIwIiB5PSI1NDQiIHdpZHRoPSIxOTIiIGhlaWdodD0iMTQ0IiBmaWxsPSIjMUIzRDRBIiBmaWxsLW9wYWNpdHk9IjAuNzIiLz48cmVjdCB4PSIwIiB5PSI1NDQiIHdpZHRoPSIxOTIiIGhlaWdodD0iMTYiIGZpbGw9IiMzNTZFNDIiIGZpbGwtb3BhY2l0eT0iMC41NSIvPjxyZWN0IHg9IjE5MiIgeT0iNTc2IiB3aWR0aD0iMjI0IiBoZWlnaHQ9IjExMiIgZmlsbD0iIzFCM0Q0QSIgZmlsbC1vcGFjaXR5PSIwLjcyIi8+PHJlY3QgeD0iMTkyIiB5PSI1NzYiIHdpZHRoPSIyMjQiIGhlaWdodD0iMTYiIGZpbGw9IiMzNTZFNDIiIGZpbGwtb3BhY2l0eT0iMC41NSIvPjxyZWN0IHg9IjU0NCIgeT0iNjA4IiB3aWR0aD0iMjU2IiBoZWlnaHQ9IjgwIiBmaWxsPSIjMUIzRDRBIiBmaWxsLW9wYWNpdHk9IjAuNzIiLz48cmVjdCB4PSI1NDQiIHk9IjYwOCIgd2lkdGg9IjI1NiIgaGVpZ2h0PSIxNiIgZmlsbD0iIzM1NkU0MiIgZmlsbC1vcGFjaXR5PSIwLjU1Ii8+PHJlY3QgeD0iOTYwIiB5PSI1OTIiIHdpZHRoPSIyNDAiIGhlaWdodD0iOTYiIGZpbGw9IiMxQjNENEEiIGZpbGwtb3BhY2l0eT0iMC43MiIvPjxyZWN0IHg9Ijk2MCIgeT0iNTkyIiB3aWR0aD0iMjQwIiBoZWlnaHQ9IjE2IiBmaWxsPSIjMzU2RTQyIiBmaWxsLW9wYWNpdHk9IjAuNTUiLz48cmVjdCB4PSIxMjAwIiB5PSI1NDQiIHdpZHRoPSI0MDAiIGhlaWdodD0iMTQ0IiBmaWxsPSIjMUIzRDRBIiBmaWxsLW9wYWNpdHk9IjAuNzIiLz48cmVjdCB4PSIxMjAwIiB5PSI1NDQiIHdpZHRoPSI0MDAiIGhlaWdodD0iMTYiIGZpbGw9IiMzNTZFNDIiIGZpbGwtb3BhY2l0eT0iMC41NSIvPjxyZWN0IHg9IjMyIiB5PSI1MTIiIHdpZHRoPSI5NiIgaGVpZ2h0PSI2NCIgZmlsbD0iIzdDNTIzMCIvPjxyZWN0IHg9IjMyIiB5PSI1MTIiIHdpZHRoPSIxNiIgaGVpZ2h0PSI2NCIgZmlsbD0iIzVBMzgxRCIvPjxyZWN0IHg9IjExMiIgeT0iNTEyIiB3aWR0aD0iMTYiIGhlaWdodD0iNjQiIGZpbGw9IiM1QTM4MUQiLz48cmVjdCB4PSIxNiIgeT0iNDk2IiB3aWR0aD0iMTI4IiBoZWlnaHQ9IjE2IiBmaWxsPSIjNEUzNDJFIi8+PHJlY3QgeD0iMzIiIHk9IjQ4MCIgd2lkdGg9Ijk2IiBoZWlnaHQ9IjE2IiBmaWxsPSIjM0UyNzIzIi8+PHJlY3QgeD0iNDgiIHk9IjQ2NCIgd2lkdGg9IjY0IiBoZWlnaHQ9IjE2IiBmaWxsPSIjM0UyNzIzIi8+PGNpcmNsZSBjeD0iODguMCIgY3k9IjU0NCIgcj0iNDIiIGZpbGw9InVybCgjbWNUb3JjaEhhbG8pIi8+PHJlY3QgeD0iNDgiIHk9IjUyOCIgd2lkdGg9IjMyIiBoZWlnaHQ9IjMyIiBmaWxsPSIjRkRFMDQ3IiBmaWxsLW9wYWNpdHk9IjAuOSIvPjxyZWN0IHg9IjYyIiB5PSI1MjgiIHdpZHRoPSI0IiBoZWlnaHQ9IjMyIiBmaWxsPSIjN0M1MjMwIi8+PHJlY3QgeD0iNDgiIHk9IjU0MiIgd2lkdGg9IjMyIiBoZWlnaHQ9IjQiIGZpbGw9IiM3QzUyMzAiLz48cmVjdCB4PSI4MCIgeT0iNTQ0IiB3aWR0aD0iMTYiIGhlaWdodD0iMzIiIGZpbGw9IiM0QTJFMTciLz48cmVjdCB4PSIxNzYiIHk9IjUxMiIgd2lkdGg9IjE2IiBoZWlnaHQ9IjgwIiBmaWxsPSIjNkI0NDIzIi8+PHJlY3QgeD0iMTgxIiB5PSI1MTIiIHdpZHRoPSI1IiBoZWlnaHQ9IjgwIiBmaWxsPSIjNTIzMTE3Ii8+PHJlY3QgeD0iMTYwIiB5PSI0ODAiIHdpZHRoPSI0OCIgaGVpZ2h0PSIxNiIgZmlsbD0iIzM4ODIyRCIvPjxyZWN0IHg9IjE0NCIgeT0iNDk2IiB3aWR0aD0iODAiIGhlaWdodD0iMzIiIGZpbGw9IiMyQTY2MjQiLz48cmVjdCB4PSIxNjAiIHk9IjQ5NiIgd2lkdGg9IjQ4IiBoZWlnaHQ9IjE2IiBmaWxsPSIjNERBMTNCIi8+PHJlY3QgeD0iMTQ0IiB5PSI1MTIiIHdpZHRoPSIzMiIgaGVpZ2h0PSIxNiIgZmlsbD0iIzM4ODIyRCIvPjxyZWN0IHg9IjE5MiIgeT0iNTEyIiB3aWR0aD0iMTYiIGhlaWdodD0iMTYiIGZpbGw9IiM0REExM0IiLz48cmVjdCB4PSIxNjAiIHk9IjQ4MCIgd2lkdGg9IjE2IiBoZWlnaHQ9IjE2IiBmaWxsPSIjN0FEOTVCIiBmaWxsLW9wYWNpdHk9IjAuNjgiLz48cmVjdCB4PSIyODgiIHk9IjU2MCIgd2lkdGg9IjE2IiBoZWlnaHQ9IjY0IiBmaWxsPSIjRTJFOEYwIi8+PHJlY3QgeD0iMjkwIiB5PSI1NjQiIHdpZHRoPSI2IiBoZWlnaHQ9IjMiIGZpbGw9IiMzMzQxNTUiLz48cmVjdCB4PSIyOTciIHk9IjU3MCIgd2lkdGg9IjUiIGhlaWdodD0iMyIgZmlsbD0iIzQ3NTU2OSIvPjxyZWN0IHg9IjI5MCIgeT0iNTgwIiB3aWR0aD0iNiIgaGVpZ2h0PSIzIiBmaWxsPSIjMzM0MTU1Ii8+PHJlY3QgeD0iMjk3IiB5PSI1ODYiIHdpZHRoPSI1IiBoZWlnaHQ9IjMiIGZpbGw9IiM0NzU1NjkiLz48cmVjdCB4PSIyOTAiIHk9IjU5NiIgd2lkdGg9IjYiIGhlaWdodD0iMyIgZmlsbD0iIzMzNDE1NSIvPjxyZWN0IHg9IjI5NyIgeT0iNjAyIiB3aWR0aD0iNSIgaGVpZ2h0PSIzIiBmaWxsPSIjNDc1NTY5Ii8+PHJlY3QgeD0iMjkwIiB5PSI2MTIiIHdpZHRoPSI2IiBoZWlnaHQ9IjMiIGZpbGw9IiMzMzQxNTUiLz48cmVjdCB4PSIyOTciIHk9IjYxOCIgd2lkdGg9IjUiIGhlaWdodD0iMyIgZmlsbD0iIzQ3NTU2OSIvPjxyZWN0IHg9IjI3MiIgeT0iNTI4IiB3aWR0aD0iNDgiIGhlaWdodD0iMTYiIGZpbGw9IiM0Q0E4NDQiLz48cmVjdCB4PSIyNTYiIHk9IjU0NCIgd2lkdGg9IjgwIiBoZWlnaHQ9IjMyIiBmaWxsPSIjM0E4RjM2Ii8+PHJlY3QgeD0iMjcyIiB5PSI1NDQiIHdpZHRoPSI0OCIgaGVpZ2h0PSIxNiIgZmlsbD0iIzY2QzI1NSIvPjxyZWN0IHg9IjI1NiIgeT0iNTYwIiB3aWR0aD0iMzIiIGhlaWdodD0iMTYiIGZpbGw9IiM0Q0E4NDQiLz48cmVjdCB4PSIzMDQiIHk9IjU2MCIgd2lkdGg9IjE2IiBoZWlnaHQ9IjE2IiBmaWxsPSIjNjZDMjU1Ii8+PHJlY3QgeD0iMjcyIiB5PSI1MjgiIHdpZHRoPSIxNiIgaGVpZ2h0PSIxNiIgZmlsbD0iIzdBRDk1QiIgZmlsbC1vcGFjaXR5PSIwLjY4Ii8+PHJlY3QgeD0iODAwIiB5PSI1OTIiIHdpZHRoPSIxNiIgaGVpZ2h0PSI2NCIgZmlsbD0iIzZCNDQyMyIvPjxyZWN0IHg9IjgwNSIgeT0iNTkyIiB3aWR0aD0iNSIgaGVpZ2h0PSI2NCIgZmlsbD0iIzUyMzExNyIvPjxyZWN0IHg9Ijc4NCIgeT0iNTYwIiB3aWR0aD0iNDgiIGhlaWdodD0iMTYiIGZpbGw9IiMzODgyMkQiLz48cmVjdCB4PSI3NjgiIHk9IjU3NiIgd2lkdGg9IjgwIiBoZWlnaHQ9IjMyIiBmaWxsPSIjMkE2NjI0Ii8+PHJlY3QgeD0iNzg0IiB5PSI1NzYiIHdpZHRoPSI0OCIgaGVpZ2h0PSIxNiIgZmlsbD0iIzREQTEzQiIvPjxyZWN0IHg9Ijc2OCIgeT0iNTkyIiB3aWR0aD0iMzIiIGhlaWdodD0iMTYiIGZpbGw9IiMzODgyMkQiLz48cmVjdCB4PSI4MTYiIHk9IjU5MiIgd2lkdGg9IjE2IiBoZWlnaHQ9IjE2IiBmaWxsPSIjNERBMTNCIi8+PHJlY3QgeD0iNzg0IiB5PSI1NjAiIHdpZHRoPSIxNiIgaGVpZ2h0PSIxNiIgZmlsbD0iIzdBRDk1QiIgZmlsbC1vcGFjaXR5PSIwLjY4Ii8+PHJlY3QgeD0iMTMxMiIgeT0iNTI4IiB3aWR0aD0iMTYiIGhlaWdodD0iODAiIGZpbGw9IiNFMkU4RjAiLz48cmVjdCB4PSIxMzE0IiB5PSI1MzIiIHdpZHRoPSI2IiBoZWlnaHQ9IjMiIGZpbGw9IiMzMzQxNTUiLz48cmVjdCB4PSIxMzIxIiB5PSI1MzgiIHdpZHRoPSI1IiBoZWlnaHQ9IjMiIGZpbGw9IiM0NzU1NjkiLz48cmVjdCB4PSIxMzE0IiB5PSI1NDgiIHdpZHRoPSI2IiBoZWlnaHQ9IjMiIGZpbGw9IiMzMzQxNTUiLz48cmVjdCB4PSIxMzIxIiB5PSI1NTQiIHdpZHRoPSI1IiBoZWlnaHQ9IjMiIGZpbGw9IiM0NzU1NjkiLz48cmVjdCB4PSIxMzE0IiB5PSI1NjQiIHdpZHRoPSI2IiBoZWlnaHQ9IjMiIGZpbGw9IiMzMzQxNTUiLz48cmVjdCB4PSIxMzIxIiB5PSI1NzAiIHdpZHRoPSI1IiBoZWlnaHQ9IjMiIGZpbGw9IiM0NzU1NjkiLz48cmVjdCB4PSIxMzE0IiB5PSI1ODAiIHdpZHRoPSI2IiBoZWlnaHQ9IjMiIGZpbGw9IiMzMzQxNTUiLz48cmVjdCB4PSIxMzIxIiB5PSI1ODYiIHdpZHRoPSI1IiBoZWlnaHQ9IjMiIGZpbGw9IiM0NzU1NjkiLz48cmVjdCB4PSIxMzE0IiB5PSI1OTYiIHdpZHRoPSI2IiBoZWlnaHQ9IjMiIGZpbGw9IiMzMzQxNTUiLz48cmVjdCB4PSIxMzIxIiB5PSI2MDIiIHdpZHRoPSI1IiBoZWlnaHQ9IjMiIGZpbGw9IiM0NzU1NjkiLz48cmVjdCB4PSIxMjk2IiB5PSI0OTYiIHdpZHRoPSI0OCIgaGVpZ2h0PSIxNiIgZmlsbD0iIzRDQTg0NCIvPjxyZWN0IHg9IjEyODAiIHk9IjUxMiIgd2lkdGg9IjgwIiBoZWlnaHQ9IjMyIiBmaWxsPSIjM0E4RjM2Ii8+PHJlY3QgeD0iMTI5NiIgeT0iNTEyIiB3aWR0aD0iNDgiIGhlaWdodD0iMTYiIGZpbGw9IiM2NkMyNTUiLz48cmVjdCB4PSIxMjgwIiB5PSI1MjgiIHdpZHRoPSIzMiIgaGVpZ2h0PSIxNiIgZmlsbD0iIzRDQTg0NCIvPjxyZWN0IHg9IjEzMjgiIHk9IjUyOCIgd2lkdGg9IjE2IiBoZWlnaHQ9IjE2IiBmaWxsPSIjNjZDMjU1Ii8+PHJlY3QgeD0iMTI5NiIgeT0iNDk2IiB3aWR0aD0iMTYiIGhlaWdodD0iMTYiIGZpbGw9IiM3QUQ5NUIiIGZpbGwtb3BhY2l0eT0iMC42OCIvPjxyZWN0IHg9IjE0NDAiIHk9IjQ5NiIgd2lkdGg9IjE2IiBoZWlnaHQ9IjgwIiBmaWxsPSIjNkI0NDIzIi8+PHJlY3QgeD0iMTQ0NSIgeT0iNDk2IiB3aWR0aD0iNSIgaGVpZ2h0PSI4MCIgZmlsbD0iIzUyMzExNyIvPjxyZWN0IHg9IjE0MjQiIHk9IjQ2NCIgd2lkdGg9IjQ4IiBoZWlnaHQ9IjE2IiBmaWxsPSIjMzg4MjJEIi8+PHJlY3QgeD0iMTQwOCIgeT0iNDgwIiB3aWR0aD0iODAiIGhlaWdodD0iMzIiIGZpbGw9IiMyQTY2MjQiLz48cmVjdCB4PSIxNDI0IiB5PSI0ODAiIHdpZHRoPSI0OCIgaGVpZ2h0PSIxNiIgZmlsbD0iIzREQTEzQiIvPjxyZWN0IHg9IjE0MDgiIHk9IjQ5NiIgd2lkdGg9IjMyIiBoZWlnaHQ9IjE2IiBmaWxsPSIjMzg4MjJEIi8+PHJlY3QgeD0iMTQ1NiIgeT0iNDk2IiB3aWR0aD0iMTYiIGhlaWdodD0iMTYiIGZpbGw9IiM0REExM0IiLz48cmVjdCB4PSIxNDI0IiB5PSI0NjQiIHdpZHRoPSIxNiIgaGVpZ2h0PSIxNiIgZmlsbD0iIzdBRDk1QiIgZmlsbC1vcGFjaXR5PSIwLjY4Ii8+PHJlY3QgeD0iMTUzNiIgeT0iNDk2IiB3aWR0aD0iMTYiIGhlaWdodD0iNjQiIGZpbGw9IiM2QjQ0MjMiLz48cmVjdCB4PSIxNTQxIiB5PSI0OTYiIHdpZHRoPSI1IiBoZWlnaHQ9IjY0IiBmaWxsPSIjNTIzMTE3Ii8+PHJlY3QgeD0iMTUyMCIgeT0iNDY0IiB3aWR0aD0iNDgiIGhlaWdodD0iMTYiIGZpbGw9IiMzODgyMkQiLz48cmVjdCB4PSIxNTA0IiB5PSI0ODAiIHdpZHRoPSI4MCIgaGVpZ2h0PSIzMiIgZmlsbD0iIzJBNjYyNCIvPjxyZWN0IHg9IjE1MjAiIHk9IjQ4MCIgd2lkdGg9IjQ4IiBoZWlnaHQ9IjE2IiBmaWxsPSIjNERBMTNCIi8+PHJlY3QgeD0iMTUwNCIgeT0iNDk2IiB3aWR0aD0iMzIiIGhlaWdodD0iMTYiIGZpbGw9IiMzODgyMkQiLz48cmVjdCB4PSIxNTUyIiB5PSI0OTYiIHdpZHRoPSIxNiIgaGVpZ2h0PSIxNiIgZmlsbD0iIzREQTEzQiIvPjxyZWN0IHg9IjE1MjAiIHk9IjQ2NCIgd2lkdGg9IjE2IiBoZWlnaHQ9IjE2IiBmaWxsPSIjN0FEOTVCIiBmaWxsLW9wYWNpdHk9IjAuNjgiLz48Y2lyY2xlIGN4PSIxNTIiIGN5PSI1NjgiIHI9IjQyIiBmaWxsPSJ1cmwoI21jVG9yY2hIYWxvKSIvPjxyZWN0IHg9IjE0OSIgeT0iNTczIiB3aWR0aD0iNiIgaGVpZ2h0PSIxOSIgZmlsbD0iIzdDNTYzOCIvPjxyZWN0IHg9IjE0OSIgeT0iNTY2IiB3aWR0aD0iNiIgaGVpZ2h0PSI4IiBmaWxsPSIjRkRFMDQ3Ii8+PHJlY3QgeD0iMTUwIiB5PSI1NjkiIHdpZHRoPSI0IiBoZWlnaHQ9IjQiIGZpbGw9IiNGOTczMTYiLz48Y2lyY2xlIGN4PSI0MDgiIGN5PSI2MzIiIHI9IjQyIiBmaWxsPSJ1cmwoI21jVG9yY2hIYWxvKSIvPjxyZWN0IHg9IjQwNSIgeT0iNjM3IiB3aWR0aD0iNiIgaGVpZ2h0PSIxOSIgZmlsbD0iIzdDNTYzOCIvPjxyZWN0IHg9IjQwNSIgeT0iNjMwIiB3aWR0aD0iNiIgaGVpZ2h0PSI4IiBmaWxsPSIjRkRFMDQ3Ii8+PHJlY3QgeD0iNDA2IiB5PSI2MzMiIHdpZHRoPSI0IiBoZWlnaHQ9IjQiIGZpbGw9IiNGOTczMTYiLz48Y2lyY2xlIGN4PSI4NzIiIGN5PSI2MzIiIHI9IjQyIiBmaWxsPSJ1cmwoI21jVG9yY2hIYWxvKSIvPjxyZWN0IHg9Ijg2OSIgeT0iNjM3IiB3aWR0aD0iNiIgaGVpZ2h0PSIxOSIgZmlsbD0iIzdDNTYzOCIvPjxyZWN0IHg9Ijg2OSIgeT0iNjMwIiB3aWR0aD0iNiIgaGVpZ2h0PSI4IiBmaWxsPSIjRkRFMDQ3Ii8+PHJlY3QgeD0iODcwIiB5PSI2MzMiIHdpZHRoPSI0IiBoZWlnaHQ9IjQiIGZpbGw9IiNGOTczMTYiLz48Y2lyY2xlIGN4PSIxMjQwIiBjeT0iNjE2IiByPSI0MiIgZmlsbD0idXJsKCNtY1RvcmNoSGFsbykiLz48cmVjdCB4PSIxMjM3IiB5PSI2MjEiIHdpZHRoPSI2IiBoZWlnaHQ9IjE5IiBmaWxsPSIjN0M1NjM4Ii8+PHJlY3QgeD0iMTIzNyIgeT0iNjE0IiB3aWR0aD0iNiIgaGVpZ2h0PSI4IiBmaWxsPSIjRkRFMDQ3Ii8+PHJlY3QgeD0iMTIzOCIgeT0iNjE3IiB3aWR0aD0iNCIgaGVpZ2h0PSI0IiBmaWxsPSIjRjk3MzE2Ii8+PGNpcmNsZSBjeD0iMTQwMCIgY3k9IjU1MiIgcj0iNDIiIGZpbGw9InVybCgjbWNUb3JjaEhhbG8pIi8+PHJlY3QgeD0iMTM5NyIgeT0iNTU3IiB3aWR0aD0iNiIgaGVpZ2h0PSIxOSIgZmlsbD0iIzdDNTYzOCIvPjxyZWN0IHg9IjEzOTciIHk9IjU1MCIgd2lkdGg9IjYiIGhlaWdodD0iOCIgZmlsbD0iI0ZERTA0NyIvPjxyZWN0IHg9IjEzOTgiIHk9IjU1MyIgd2lkdGg9IjQiIGhlaWdodD0iNCIgZmlsbD0iI0Y5NzMxNiIvPjxyZWN0IHg9IjI0MCIgeT0iNjA4IiB3aWR0aD0iMTYiIGhlaWdodD0iMTYiIGZpbGw9IiMzREEzMzYiLz48cmVjdCB4PSIyNTYiIHk9IjYwOCIgd2lkdGg9IjE2IiBoZWlnaHQ9IjE2IiBmaWxsPSIjMkY4NDI5Ii8+PHJlY3QgeD0iMjQwIiB5PSI1NzYiIHdpZHRoPSIzMiIgaGVpZ2h0PSIzMiIgZmlsbD0iIzRBQzQ0MSIvPjxyZWN0IHg9IjI0MCIgeT0iNTQ0IiB3aWR0aD0iMzIiIGhlaWdodD0iMzIiIGZpbGw9IiM1N0Q0NEMiLz48cmVjdCB4PSIyNDUiIHk9IjU1MCIgd2lkdGg9IjciIGhlaWdodD0iNyIgZmlsbD0iIzBCMTIyMiIvPjxyZWN0IHg9IjI2MCIgeT0iNTUwIiB3aWR0aD0iNyIgaGVpZ2h0PSI3IiBmaWxsPSIjMEIxMjIyIi8+PHJlY3QgeD0iMjUyIiB5PSI1NTciIHdpZHRoPSI4IiBoZWlnaHQ9IjYiIGZpbGw9IiMwQjEyMjIiLz48cmVjdCB4PSIyNDgiIHk9IjU2MSIgd2lkdGg9IjUiIGhlaWdodD0iOSIgZmlsbD0iIzBCMTIyMiIvPjxyZWN0IHg9IjI1OSIgeT0iNTYxIiB3aWR0aD0iNSIgaGVpZ2h0PSI5IiBmaWxsPSIjMEIxMjIyIi8+PHJlY3QgeD0iMTM0NCIgeT0iNTkyIiB3aWR0aD0iMTYiIGhlaWdodD0iMTYiIGZpbGw9IiNENkJGQTgiLz48cmVjdCB4PSIxMzc2IiB5PSI1OTIiIHdpZHRoPSIxNiIgaGVpZ2h0PSIxNiIgZmlsbD0iI0M0QTg4RCIvPjxyZWN0IHg9IjEzNDQiIHk9IjU2MCIgd2lkdGg9IjQ4IiBoZWlnaHQ9IjMyIiBmaWxsPSIjRjFGNUY5Ii8+PHJlY3QgeD0iMTM2MCIgeT0iNTYwIiB3aWR0aD0iMTYiIGhlaWdodD0iMTYiIGZpbGw9IiNFMkU4RjAiLz48cmVjdCB4PSIxMzI4IiB5PSI1NjAiIHdpZHRoPSIxNiIgaGVpZ2h0PSIxNiIgZmlsbD0iI0U3Q0JCNSIvPjxyZWN0IHg9IjEzMzEiIHk9IjU2NCIgd2lkdGg9IjQiIGhlaWdodD0iNCIgZmlsbD0iIzBGMTcyQSIvPjxyZWN0IHg9IjEzMzciIHk9IjU2NCIgd2lkdGg9IjQiIGhlaWdodD0iNCIgZmlsbD0iIzBGMTcyQSIvPjxyZWN0IHg9IjExODgiIHk9IjU1NCIgd2lkdGg9IjEwIiBoZWlnaHQ9IjYiIGZpbGw9IiNFMEYyRkUiIGZpbGwtb3BhY2l0eT0iMC43OCIvPjxyZWN0IHg9IjExODQiIHk9IjU2MCIgd2lkdGg9IjIyIiBoZWlnaHQ9IjEyIiBmaWxsPSIjRkFDQzE1Ii8+PHJlY3QgeD0iMTE5MCIgeT0iNTYwIiB3aWR0aD0iNCIgaGVpZ2h0PSIxMiIgZmlsbD0iIzFFMjkzQiIvPjxyZWN0IHg9IjExOTgiIHk9IjU2MCIgd2lkdGg9IjQiIGhlaWdodD0iMTIiIGZpbGw9IiMxRTI5M0IiLz48cmVjdCB4PSIxMTg1IiB5PSI1NjMiIHdpZHRoPSIzIiBoZWlnaHQ9IjQiIGZpbGw9IiMzOEJERjgiLz48cmVjdCB4PSIyMTQiIHk9IjU4NCIgd2lkdGg9IjQiIGhlaWdodD0iOCIgZmlsbD0iIzNGOEYyOSIvPjxyZWN0IHg9IjIxMiIgeT0iNTc5IiB3aWR0aD0iOCIgaGVpZ2h0PSI2IiBmaWxsPSIjRUY0NDQ0Ii8+PHJlY3QgeD0iMjE0IiB5PSI1NzciIHdpZHRoPSI0IiBoZWlnaHQ9IjMiIGZpbGw9IiNFRjQ0NDQiLz48cmVjdCB4PSIzMjYiIHk9IjYxNiIgd2lkdGg9IjQiIGhlaWdodD0iOCIgZmlsbD0iIzNGOEYyOSIvPjxyZWN0IHg9IjMyNCIgeT0iNjExIiB3aWR0aD0iOCIgaGVpZ2h0PSI2IiBmaWxsPSIjRkFDQzE1Ii8+PHJlY3QgeD0iMzI2IiB5PSI2MDkiIHdpZHRoPSI0IiBoZWlnaHQ9IjMiIGZpbGw9IiNGQUNDMTUiLz48cmVjdCB4PSI0MzgiIHk9IjY0OCIgd2lkdGg9IjQiIGhlaWdodD0iOCIgZmlsbD0iIzNGOEYyOSIvPjxyZWN0IHg9IjQzNiIgeT0iNjQzIiB3aWR0aD0iOCIgaGVpZ2h0PSI2IiBmaWxsPSIjMzhCREY4Ii8+PHJlY3QgeD0iNDM4IiB5PSI2NDEiIHdpZHRoPSI0IiBoZWlnaHQ9IjMiIGZpbGw9IiMzOEJERjgiLz48cmVjdCB4PSI1NjYiIHk9IjY2NCIgd2lkdGg9IjQiIGhlaWdodD0iOCIgZmlsbD0iIzNGOEYyOSIvPjxyZWN0IHg9IjU2NCIgeT0iNjU5IiB3aWR0aD0iOCIgaGVpZ2h0PSI2IiBmaWxsPSIjRUY0NDQ0Ii8+PHJlY3QgeD0iNTY2IiB5PSI2NTciIHdpZHRoPSI0IiBoZWlnaHQ9IjMiIGZpbGw9IiNFRjQ0NDQiLz48cmVjdCB4PSI3NDIiIHk9IjY0OCIgd2lkdGg9IjQiIGhlaWdodD0iOCIgZmlsbD0iIzNGOEYyOSIvPjxyZWN0IHg9Ijc0MCIgeT0iNjQzIiB3aWR0aD0iOCIgaGVpZ2h0PSI2IiBmaWxsPSIjRkFDQzE1Ii8+PHJlY3QgeD0iNzQyIiB5PSI2NDEiIHdpZHRoPSI0IiBoZWlnaHQ9IjMiIGZpbGw9IiNGQUNDMTUiLz48cmVjdCB4PSI5MzQiIHk9IjY2NCIgd2lkdGg9IjQiIGhlaWdodD0iOCIgZmlsbD0iIzNGOEYyOSIvPjxyZWN0IHg9IjkzMiIgeT0iNjU5IiB3aWR0aD0iOCIgaGVpZ2h0PSI2IiBmaWxsPSIjMzhCREY4Ii8+PHJlY3QgeD0iOTM0IiB5PSI2NTciIHdpZHRoPSI0IiBoZWlnaHQ9IjMiIGZpbGw9IiMzOEJERjgiLz48cmVjdCB4PSIxMTEwIiB5PSI2NjQiIHdpZHRoPSI0IiBoZWlnaHQ9IjgiIGZpbGw9IiMzRjhGMjkiLz48cmVjdCB4PSIxMTA4IiB5PSI2NTkiIHdpZHRoPSI4IiBoZWlnaHQ9IjYiIGZpbGw9IiNFRjQ0NDQiLz48cmVjdCB4PSIxMTEwIiB5PSI2NTciIHdpZHRoPSI0IiBoZWlnaHQ9IjMiIGZpbGw9IiNFRjQ0NDQiLz48cmVjdCB4PSIxMjA2IiB5PSI2MzIiIHdpZHRoPSI0IiBoZWlnaHQ9IjgiIGZpbGw9IiMzRjhGMjkiLz48cmVjdCB4PSIxMjA0IiB5PSI2MjciIHdpZHRoPSI4IiBoZWlnaHQ9IjYiIGZpbGw9IiNGQUNDMTUiLz48cmVjdCB4PSIxMjA2IiB5PSI2MjUiIHdpZHRoPSI0IiBoZWlnaHQ9IjMiIGZpbGw9IiNGQUNDMTUiLz48cmVjdCB4PSIxMzAyIiB5PSI2MDAiIHdpZHRoPSI0IiBoZWlnaHQ9IjgiIGZpbGw9IiMzRjhGMjkiLz48cmVjdCB4PSIxMzAwIiB5PSI1OTUiIHdpZHRoPSI4IiBoZWlnaHQ9IjYiIGZpbGw9IiNFRjQ0NDQiLz48cmVjdCB4PSIxMzAyIiB5PSI1OTMiIHdpZHRoPSI0IiBoZWlnaHQ9IjMiIGZpbGw9IiNFRjQ0NDQiLz48cmVjdCB4PSIxNDk0IiB5PSI1NjgiIHdpZHRoPSI0IiBoZWlnaHQ9IjgiIGZpbGw9IiMzRjhGMjkiLz48cmVjdCB4PSIxNDkyIiB5PSI1NjMiIHdpZHRoPSI4IiBoZWlnaHQ9IjYiIGZpbGw9IiNGQUNDMTUiLz48cmVjdCB4PSIxNDk0IiB5PSI1NjEiIHdpZHRoPSI0IiBoZWlnaHQ9IjMiIGZpbGw9IiNGQUNDMTUiLz48cmVjdCB4PSIxNyIgeT0iNTY3IiB3aWR0aD0iNCIgaGVpZ2h0PSI5IiBmaWxsPSIjNTJBNDM0Ii8+PHJlY3QgeD0iMjIiIHk9IjU2NCIgd2lkdGg9IjQiIGhlaWdodD0iMTIiIGZpbGw9IiM2OEJDNDQiLz48cmVjdCB4PSIyNyIgeT0iNTY4IiB3aWR0aD0iMyIgaGVpZ2h0PSI4IiBmaWxsPSIjM0Q4NTI2Ii8+PHJlY3QgeD0iMTYxIiB5PSI1ODMiIHdpZHRoPSI0IiBoZWlnaHQ9IjkiIGZpbGw9IiM1MkE0MzQiLz48cmVjdCB4PSIxNjYiIHk9IjU4MCIgd2lkdGg9IjQiIGhlaWdodD0iMTIiIGZpbGw9IiM2OEJDNDQiLz48cmVjdCB4PSIxNzEiIHk9IjU4NCIgd2lkdGg9IjMiIGhlaWdodD0iOCIgZmlsbD0iIzNEODUyNiIvPjxyZWN0IHg9IjIyNSIgeT0iNTgzIiB3aWR0aD0iNCIgaGVpZ2h0PSI5IiBmaWxsPSIjNTJBNDM0Ii8+PHJlY3QgeD0iMjMwIiB5PSI1ODAiIHdpZHRoPSI0IiBoZWlnaHQ9IjEyIiBmaWxsPSIjNjhCQzQ0Ii8+PHJlY3QgeD0iMjM1IiB5PSI1ODQiIHdpZHRoPSIzIiBoZWlnaHQ9IjgiIGZpbGw9IiMzRDg1MjYiLz48cmVjdCB4PSIzNTMiIHk9IjY0NyIgd2lkdGg9IjQiIGhlaWdodD0iOSIgZmlsbD0iIzUyQTQzNCIvPjxyZWN0IHg9IjM1OCIgeT0iNjQ0IiB3aWR0aD0iNCIgaGVpZ2h0PSIxMiIgZmlsbD0iIzY4QkM0NCIvPjxyZWN0IHg9IjM2MyIgeT0iNjQ4IiB3aWR0aD0iMyIgaGVpZ2h0PSI4IiBmaWxsPSIjM0Q4NTI2Ii8+PHJlY3QgeD0iNDY1IiB5PSI2NjMiIHdpZHRoPSI0IiBoZWlnaHQ9IjkiIGZpbGw9IiM1MkE0MzQiLz48cmVjdCB4PSI0NzAiIHk9IjY2MCIgd2lkdGg9IjQiIGhlaWdodD0iMTIiIGZpbGw9IiM2OEJDNDQiLz48cmVjdCB4PSI0NzUiIHk9IjY2NCIgd2lkdGg9IjMiIGhlaWdodD0iOCIgZmlsbD0iIzNEODUyNiIvPjxyZWN0IHg9IjUyOSIgeT0iNjYzIiB3aWR0aD0iNCIgaGVpZ2h0PSI5IiBmaWxsPSIjNTJBNDM0Ii8+PHJlY3QgeD0iNTM0IiB5PSI2NjAiIHdpZHRoPSI0IiBoZWlnaHQ9IjEyIiBmaWxsPSIjNjhCQzQ0Ii8+PHJlY3QgeD0iNTM5IiB5PSI2NjQiIHdpZHRoPSIzIiBoZWlnaHQ9IjgiIGZpbGw9IiMzRDg1MjYiLz48cmVjdCB4PSI2MjUiIHk9IjY2MyIgd2lkdGg9IjQiIGhlaWdodD0iOSIgZmlsbD0iIzUyQTQzNCIvPjxyZWN0IHg9IjYzMCIgeT0iNjYwIiB3aWR0aD0iNCIgaGVpZ2h0PSIxMiIgZmlsbD0iIzY4QkM0NCIvPjxyZWN0IHg9IjYzNSIgeT0iNjY0IiB3aWR0aD0iMyIgaGVpZ2h0PSI4IiBmaWxsPSIjM0Q4NTI2Ii8+PHJlY3QgeD0iNzA1IiB5PSI2NjMiIHdpZHRoPSI0IiBoZWlnaHQ9IjkiIGZpbGw9IiM1MkE0MzQiLz48cmVjdCB4PSI3MTAiIHk9IjY2MCIgd2lkdGg9IjQiIGhlaWdodD0iMTIiIGZpbGw9IiM2OEJDNDQiLz48cmVjdCB4PSI3MTUiIHk9IjY2NCIgd2lkdGg9IjMiIGhlaWdodD0iOCIgZmlsbD0iIzNEODUyNiIvPjxyZWN0IHg9Ijc2OSIgeT0iNjQ3IiB3aWR0aD0iNCIgaGVpZ2h0PSI5IiBmaWxsPSIjNTJBNDM0Ii8+PHJlY3QgeD0iNzc0IiB5PSI2NDQiIHdpZHRoPSI0IiBoZWlnaHQ9IjEyIiBmaWxsPSIjNjhCQzQ0Ii8+PHJlY3QgeD0iNzc5IiB5PSI2NDgiIHdpZHRoPSIzIiBoZWlnaHQ9IjgiIGZpbGw9IiMzRDg1MjYiLz48cmVjdCB4PSI4OTciIHk9IjY2MyIgd2lkdGg9IjQiIGhlaWdodD0iOSIgZmlsbD0iIzUyQTQzNCIvPjxyZWN0IHg9IjkwMiIgeT0iNjYwIiB3aWR0aD0iNCIgaGVpZ2h0PSIxMiIgZmlsbD0iIzY4QkM0NCIvPjxyZWN0IHg9IjkwNyIgeT0iNjY0IiB3aWR0aD0iMyIgaGVpZ2h0PSI4IiBmaWxsPSIjM0Q4NTI2Ii8+PHJlY3QgeD0iMTAwOSIgeT0iNjYzIiB3aWR0aD0iNCIgaGVpZ2h0PSI5IiBmaWxsPSIjNTJBNDM0Ii8+PHJlY3QgeD0iMTAxNCIgeT0iNjYwIiB3aWR0aD0iNCIgaGVpZ2h0PSIxMiIgZmlsbD0iIzY4QkM0NCIvPjxyZWN0IHg9IjEwMTkiIHk9IjY2NCIgd2lkdGg9IjMiIGhlaWdodD0iOCIgZmlsbD0iIzNEODUyNiIvPjxyZWN0IHg9IjEwNzMiIHk9IjY2MyIgd2lkdGg9IjQiIGhlaWdodD0iOSIgZmlsbD0iIzUyQTQzNCIvPjxyZWN0IHg9IjEwNzgiIHk9IjY2MCIgd2lkdGg9IjQiIGhlaWdodD0iMTIiIGZpbGw9IiM2OEJDNDQiLz48cmVjdCB4PSIxMDgzIiB5PSI2NjQiIHdpZHRoPSIzIiBoZWlnaHQ9IjgiIGZpbGw9IiMzRDg1MjYiLz48cmVjdCB4PSIxMTY5IiB5PSI2MzEiIHdpZHRoPSI0IiBoZWlnaHQ9IjkiIGZpbGw9IiM1MkE0MzQiLz48cmVjdCB4PSIxMTc0IiB5PSI2MjgiIHdpZHRoPSI0IiBoZWlnaHQ9IjEyIiBmaWxsPSIjNjhCQzQ0Ii8+PHJlY3QgeD0iMTE3OSIgeT0iNjMyIiB3aWR0aD0iMyIgaGVpZ2h0PSI4IiBmaWxsPSIjM0Q4NTI2Ii8+PHJlY3QgeD0iMTI2NSIgeT0iNTk5IiB3aWR0aD0iNCIgaGVpZ2h0PSI5IiBmaWxsPSIjNTJBNDM0Ii8+PHJlY3QgeD0iMTI3MCIgeT0iNTk2IiB3aWR0aD0iNCIgaGVpZ2h0PSIxMiIgZmlsbD0iIzY4QkM0NCIvPjxyZWN0IHg9IjEyNzUiIHk9IjYwMCIgd2lkdGg9IjMiIGhlaWdodD0iOCIgZmlsbD0iIzNEODUyNiIvPjxyZWN0IHg9IjE0MDkiIHk9IjU2NyIgd2lkdGg9IjQiIGhlaWdodD0iOSIgZmlsbD0iIzUyQTQzNCIvPjxyZWN0IHg9IjE0MTQiIHk9IjU2NCIgd2lkdGg9IjQiIGhlaWdodD0iMTIiIGZpbGw9IiM2OEJDNDQiLz48cmVjdCB4PSIxNDE5IiB5PSI1NjgiIHdpZHRoPSIzIiBoZWlnaHQ9IjgiIGZpbGw9IiMzRDg1MjYiLz48cmVjdCB4PSIxNTA1IiB5PSI1NTEiIHdpZHRoPSI0IiBoZWlnaHQ9IjkiIGZpbGw9IiM1MkE0MzQiLz48cmVjdCB4PSIxNTEwIiB5PSI1NDgiIHdpZHRoPSI0IiBoZWlnaHQ9IjEyIiBmaWxsPSIjNjhCQzQ0Ii8+PHJlY3QgeD0iMTUxNSIgeT0iNTUyIiB3aWR0aD0iMyIgaGVpZ2h0PSI4IiBmaWxsPSIjM0Q4NTI2Ii8+PHJlY3QgeD0iMTU2OSIgeT0iNTUxIiB3aWR0aD0iNCIgaGVpZ2h0PSI5IiBmaWxsPSIjNTJBNDM0Ii8+PHJlY3QgeD0iMTU3NCIgeT0iNTQ4IiB3aWR0aD0iNCIgaGVpZ2h0PSIxMiIgZmlsbD0iIzY4QkM0NCIvPjxyZWN0IHg9IjE1NzkiIHk9IjU1MiIgd2lkdGg9IjMiIGhlaWdodD0iOCIgZmlsbD0iIzNEODUyNiIvPjxyZWN0IHg9IjAiIHk9IjU5MiIgd2lkdGg9IjEyOCIgaGVpZ2h0PSIzMDgiIGZpbGw9InVybCgjbWNGdWxsRGlydCkiLz48cmVjdCB4PSIwIiB5PSI1NzYiIHdpZHRoPSIxMjgiIGhlaWdodD0iMTYiIGZpbGw9InVybCgjbWNGdWxsR3Jhc3MpIi8+PHJlY3QgeD0iMCIgeT0iNTkyIiB3aWR0aD0iMTI4IiBoZWlnaHQ9IjE2IiBmaWxsPSJ1cmwoI21jRnVsbE92ZXJoYW5nKSIvPjxyZWN0IHg9IjEyOCIgeT0iNjA4IiB3aWR0aD0iMTEyIiBoZWlnaHQ9IjI5MiIgZmlsbD0idXJsKCNtY0Z1bGxEaXJ0KSIvPjxyZWN0IHg9IjEyOCIgeT0iNTkyIiB3aWR0aD0iMTEyIiBoZWlnaHQ9IjE2IiBmaWxsPSJ1cmwoI21jRnVsbEdyYXNzKSIvPjxyZWN0IHg9IjEyOCIgeT0iNjA4IiB3aWR0aD0iMTEyIiBoZWlnaHQ9IjE2IiBmaWxsPSJ1cmwoI21jRnVsbE92ZXJoYW5nKSIvPjxyZWN0IHg9IjI0MCIgeT0iNjQwIiB3aWR0aD0iMTEyIiBoZWlnaHQ9IjI2MCIgZmlsbD0idXJsKCNtY0Z1bGxEaXJ0KSIvPjxyZWN0IHg9IjI0MCIgeT0iNjI0IiB3aWR0aD0iMTEyIiBoZWlnaHQ9IjE2IiBmaWxsPSJ1cmwoI21jRnVsbEdyYXNzKSIvPjxyZWN0IHg9IjI0MCIgeT0iNjQwIiB3aWR0aD0iMTEyIiBoZWlnaHQ9IjE2IiBmaWxsPSJ1cmwoI21jRnVsbE92ZXJoYW5nKSIvPjxyZWN0IHg9IjM1MiIgeT0iNjcyIiB3aWR0aD0iMTEyIiBoZWlnaHQ9IjIyOCIgZmlsbD0idXJsKCNtY0Z1bGxEaXJ0KSIvPjxyZWN0IHg9IjM1MiIgeT0iNjU2IiB3aWR0aD0iMTEyIiBoZWlnaHQ9IjE2IiBmaWxsPSJ1cmwoI21jRnVsbEdyYXNzKSIvPjxyZWN0IHg9IjM1MiIgeT0iNjcyIiB3aWR0aD0iMTEyIiBoZWlnaHQ9IjE2IiBmaWxsPSJ1cmwoI21jRnVsbE92ZXJoYW5nKSIvPjxyZWN0IHg9IjQ2NCIgeT0iNjg4IiB3aWR0aD0iMjU2IiBoZWlnaHQ9IjIxMiIgZmlsbD0idXJsKCNtY0Z1bGxEaXJ0KSIvPjxyZWN0IHg9IjQ2NCIgeT0iNjcyIiB3aWR0aD0iMjU2IiBoZWlnaHQ9IjE2IiBmaWxsPSJ1cmwoI21jRnVsbEdyYXNzKSIvPjxyZWN0IHg9IjQ2NCIgeT0iNjg4IiB3aWR0aD0iMjU2IiBoZWlnaHQ9IjE2IiBmaWxsPSJ1cmwoI21jRnVsbE92ZXJoYW5nKSIvPjxyZWN0IHg9IjcyMCIgeT0iNjcyIiB3aWR0aD0iMTc2IiBoZWlnaHQ9IjIyOCIgZmlsbD0idXJsKCNtY0Z1bGxEaXJ0KSIvPjxyZWN0IHg9IjcyMCIgeT0iNjU2IiB3aWR0aD0iMTc2IiBoZWlnaHQ9IjE2IiBmaWxsPSJ1cmwoI21jRnVsbEdyYXNzKSIvPjxyZWN0IHg9IjcyMCIgeT0iNjcyIiB3aWR0aD0iMTc2IiBoZWlnaHQ9IjE2IiBmaWxsPSJ1cmwoI21jRnVsbE92ZXJoYW5nKSIvPjxyZWN0IHg9Ijg5NiIgeT0iNjg4IiB3aWR0aD0iMjU2IiBoZWlnaHQ9IjIxMiIgZmlsbD0idXJsKCNtY0Z1bGxEaXJ0KSIvPjxyZWN0IHg9Ijg5NiIgeT0iNjcyIiB3aWR0aD0iMjU2IiBoZWlnaHQ9IjE2IiBmaWxsPSJ1cmwoI21jRnVsbEdyYXNzKSIvPjxyZWN0IHg9Ijg5NiIgeT0iNjg4IiB3aWR0aD0iMjU2IiBoZWlnaHQ9IjE2IiBmaWxsPSJ1cmwoI21jRnVsbE92ZXJoYW5nKSIvPjxyZWN0IHg9IjExNTIiIHk9IjY1NiIgd2lkdGg9IjExMiIgaGVpZ2h0PSIyNDQiIGZpbGw9InVybCgjbWNGdWxsRGlydCkiLz48cmVjdCB4PSIxMTUyIiB5PSI2NDAiIHdpZHRoPSIxMTIiIGhlaWdodD0iMTYiIGZpbGw9InVybCgjbWNGdWxsR3Jhc3MpIi8+PHJlY3QgeD0iMTE1MiIgeT0iNjU2IiB3aWR0aD0iMTEyIiBoZWlnaHQ9IjE2IiBmaWxsPSJ1cmwoI21jRnVsbE92ZXJoYW5nKSIvPjxyZWN0IHg9IjEyNjQiIHk9IjYyNCIgd2lkdGg9IjEyOCIgaGVpZ2h0PSIyNzYiIGZpbGw9InVybCgjbWNGdWxsRGlydCkiLz48cmVjdCB4PSIxMjY0IiB5PSI2MDgiIHdpZHRoPSIxMjgiIGhlaWdodD0iMTYiIGZpbGw9InVybCgjbWNGdWxsR3Jhc3MpIi8+PHJlY3QgeD0iMTI2NCIgeT0iNjI0IiB3aWR0aD0iMTI4IiBoZWlnaHQ9IjE2IiBmaWxsPSJ1cmwoI21jRnVsbE92ZXJoYW5nKSIvPjxyZWN0IHg9IjEzOTIiIHk9IjU5MiIgd2lkdGg9IjExMiIgaGVpZ2h0PSIzMDgiIGZpbGw9InVybCgjbWNGdWxsRGlydCkiLz48cmVjdCB4PSIxMzkyIiB5PSI1NzYiIHdpZHRoPSIxMTIiIGhlaWdodD0iMTYiIGZpbGw9InVybCgjbWNGdWxsR3Jhc3MpIi8+PHJlY3QgeD0iMTM5MiIgeT0iNTkyIiB3aWR0aD0iMTEyIiBoZWlnaHQ9IjE2IiBmaWxsPSJ1cmwoI21jRnVsbE92ZXJoYW5nKSIvPjxyZWN0IHg9IjE1MDQiIHk9IjU3NiIgd2lkdGg9Ijk2IiBoZWlnaHQ9IjMyNCIgZmlsbD0idXJsKCNtY0Z1bGxEaXJ0KSIvPjxyZWN0IHg9IjE1MDQiIHk9IjU2MCIgd2lkdGg9Ijk2IiBoZWlnaHQ9IjE2IiBmaWxsPSJ1cmwoI21jRnVsbEdyYXNzKSIvPjxyZWN0IHg9IjE1MDQiIHk9IjU3NiIgd2lkdGg9Ijk2IiBoZWlnaHQ9IjE2IiBmaWxsPSJ1cmwoI21jRnVsbE92ZXJoYW5nKSIvPjxyZWN0IHg9IjAiIHk9Ijc2OCIgd2lkdGg9IjE2MDAiIGhlaWdodD0iMTMyIiBmaWxsPSJ1cmwoI21jRnVsbFN0b25lKSIvPjxyZWN0IHg9IjY0IiB5PSI3NjgiIHdpZHRoPSI4MCIgaGVpZ2h0PSIxNiIgZmlsbD0iIzZENEIzMiIvPjxyZWN0IHg9IjI0MCIgeT0iNzY4IiB3aWR0aD0iNjQiIGhlaWdodD0iMTYiIGZpbGw9IiM2RDRCMzIiLz48cmVjdCB4PSI0MzIiIHk9Ijc2OCIgd2lkdGg9Ijk2IiBoZWlnaHQ9IjE2IiBmaWxsPSIjNkQ0QjMyIi8+PHJlY3QgeD0iNjU2IiB5PSI3NjgiIHdpZHRoPSI2NCIgaGVpZ2h0PSIxNiIgZmlsbD0iIzZENEIzMiIvPjxyZWN0IHg9Ijg4MCIgeT0iNzY4IiB3aWR0aD0iODAiIGhlaWdodD0iMTYiIGZpbGw9IiM2RDRCMzIiLz48cmVjdCB4PSIxMDg4IiB5PSI3NjgiIHdpZHRoPSI2NCIgaGVpZ2h0PSIxNiIgZmlsbD0iIzZENEIzMiIvPjxyZWN0IHg9IjEyODAiIHk9Ijc2OCIgd2lkdGg9Ijk2IiBoZWlnaHQ9IjE2IiBmaWxsPSIjNkQ0QjMyIi8+PHJlY3QgeD0iMTQ3MiIgeT0iNzY4IiB3aWR0aD0iODAiIGhlaWdodD0iMTYiIGZpbGw9IiM2RDRCMzIiLz48cmVjdCB4PSIxMTQiIHk9IjgwMyIgd2lkdGg9IjYiIGhlaWdodD0iNSIgZmlsbD0iIzM4QkRGOCIvPjxyZWN0IHg9IjEyMSIgeT0iODA4IiB3aWR0aD0iNSIgaGVpZ2h0PSI1IiBmaWxsPSIjNjdFOEY5Ii8+PHJlY3QgeD0iMzU0IiB5PSI4MTkiIHdpZHRoPSI2IiBoZWlnaHQ9IjUiIGZpbGw9IiMzOEJERjgiLz48cmVjdCB4PSIzNjEiIHk9IjgyNCIgd2lkdGg9IjUiIGhlaWdodD0iNSIgZmlsbD0iIzY3RThGOSIvPjxyZWN0IHg9IjczOCIgeT0iODAzIiB3aWR0aD0iNiIgaGVpZ2h0PSI1IiBmaWxsPSIjMzhCREY4Ii8+PHJlY3QgeD0iNzQ1IiB5PSI4MDgiIHdpZHRoPSI1IiBoZWlnaHQ9IjUiIGZpbGw9IiM2N0U4RjkiLz48cmVjdCB4PSIxMTg2IiB5PSI4MTkiIHdpZHRoPSI2IiBoZWlnaHQ9IjUiIGZpbGw9IiMzOEJERjgiLz48cmVjdCB4PSIxMTkzIiB5PSI4MjQiIHdpZHRoPSI1IiBoZWlnaHQ9IjUiIGZpbGw9IiM2N0U4RjkiLz48cmVjdCB4PSIxNDU4IiB5PSI4MDMiIHdpZHRoPSI2IiBoZWlnaHQ9IjUiIGZpbGw9IiMzOEJERjgiLz48cmVjdCB4PSIxNDY1IiB5PSI4MDgiIHdpZHRoPSI1IiBoZWlnaHQ9IjUiIGZpbGw9IiM2N0U4RjkiLz48cmVjdCB4PSIyMTEiIHk9IjgzNCIgd2lkdGg9IjYiIGhlaWdodD0iNiIgZmlsbD0iIzM0RDM5OSIvPjxyZWN0IHg9IjIxNyIgeT0iODQxIiB3aWR0aD0iNCIgaGVpZ2h0PSI0IiBmaWxsPSIjNkVFN0I3Ii8+PHJlY3QgeD0iNjExIiB5PSI4MTgiIHdpZHRoPSI2IiBoZWlnaHQ9IjYiIGZpbGw9IiMzNEQzOTkiLz48cmVjdCB4PSI2MTciIHk9IjgyNSIgd2lkdGg9IjQiIGhlaWdodD0iNCIgZmlsbD0iIzZFRTdCNyIvPjxyZWN0IHg9IjEwMTEiIHk9IjgwMiIgd2lkdGg9IjYiIGhlaWdodD0iNiIgZmlsbD0iIzM0RDM5OSIvPjxyZWN0IHg9IjEwMTciIHk9IjgwOSIgd2lkdGg9IjQiIGhlaWdodD0iNCIgZmlsbD0iIzZFRTdCNyIvPjxyZWN0IHg9IjEzNDciIHk9IjgzNCIgd2lkdGg9IjYiIGhlaWdodD0iNiIgZmlsbD0iIzM0RDM5OSIvPjxyZWN0IHg9IjEzNTMiIHk9Ijg0MSIgd2lkdGg9IjQiIGhlaWdodD0iNCIgZmlsbD0iIzZFRTdCNyIvPjxyZWN0IHg9IjQ4MyIgeT0iODA0IiB3aWR0aD0iNiIgaGVpZ2h0PSI1IiBmaWxsPSIjRkFDQzE1Ii8+PHJlY3QgeD0iNDg5IiB5PSI4MDkiIHdpZHRoPSI1IiBoZWlnaHQ9IjQiIGZpbGw9IiNGRUYwOEEiLz48cmVjdCB4PSI5MzEiIHk9IjgzNiIgd2lkdGg9IjYiIGhlaWdodD0iNSIgZmlsbD0iI0ZBQ0MxNSIvPjxyZWN0IHg9IjkzNyIgeT0iODQxIiB3aWR0aD0iNSIgaGVpZ2h0PSI0IiBmaWxsPSIjRkVGMDhBIi8+PHJlY3QgeD0iMTUzOSIgeT0iODIwIiB3aWR0aD0iNiIgaGVpZ2h0PSI1IiBmaWxsPSIjRkFDQzE1Ii8+PHJlY3QgeD0iMTU0NSIgeT0iODI1IiB3aWR0aD0iNSIgaGVpZ2h0PSI0IiBmaWxsPSIjRkVGMDhBIi8+PHJlY3QgeD0iMjkxIiB5PSI4MDQiIHdpZHRoPSI1IiBoZWlnaHQ9IjUiIGZpbGw9IiNGNDNGNUUiLz48cmVjdCB4PSIyOTciIHk9IjgwOCIgd2lkdGg9IjQiIGhlaWdodD0iNCIgZmlsbD0iI0ZEQTRBRiIvPjxyZWN0IHg9IjExMDciIHk9IjgzNiIgd2lkdGg9IjUiIGhlaWdodD0iNSIgZmlsbD0iI0Y0M0Y1RSIvPjxyZWN0IHg9IjExMTMiIHk9Ijg0MCIgd2lkdGg9IjQiIGhlaWdodD0iNCIgZmlsbD0iI0ZEQTRBRiIvPjxyZWN0IHg9IjAiIHk9Ijg2NCIgd2lkdGg9IjE2MDAiIGhlaWdodD0iMzYiIGZpbGw9InVybCgjbWNGdWxsQmVkcm9jaykiLz48cmVjdCB4PSIzMiIgeT0iODY0IiB3aWR0aD0iNDgiIGhlaWdodD0iMTYiIGZpbGw9IiMzNTNBNDUiLz48cmVjdCB4PSIxNzYiIHk9Ijg2NCIgd2lkdGg9IjQ4IiBoZWlnaHQ9IjE2IiBmaWxsPSIjMzUzQTQ1Ii8+PHJlY3QgeD0iMzg0IiB5PSI4NjQiIHdpZHRoPSI0OCIgaGVpZ2h0PSIxNiIgZmlsbD0iIzM1M0E0NSIvPjxyZWN0IHg9IjU3NiIgeT0iODY0IiB3aWR0aD0iNDgiIGhlaWdodD0iMTYiIGZpbGw9IiMzNTNBNDUiLz48cmVjdCB4PSI3ODQiIHk9Ijg2NCIgd2lkdGg9IjQ4IiBoZWlnaHQ9IjE2IiBmaWxsPSIjMzUzQTQ1Ii8+PHJlY3QgeD0iOTc2IiB5PSI4NjQiIHdpZHRoPSI0OCIgaGVpZ2h0PSIxNiIgZmlsbD0iIzM1M0E0NSIvPjxyZWN0IHg9IjEyMDAiIHk9Ijg2NCIgd2lkdGg9IjQ4IiBoZWlnaHQ9IjE2IiBmaWxsPSIjMzUzQTQ1Ii8+PHJlY3QgeD0iMTM3NiIgeT0iODY0IiB3aWR0aD0iNDgiIGhlaWdodD0iMTYiIGZpbGw9IiMzNTNBNDUiLz48cmVjdCB4PSIxNTIwIiB5PSI4NjQiIHdpZHRoPSI0OCIgaGVpZ2h0PSIxNiIgZmlsbD0iIzM1M0E0NSIvPjwvc3ZnPg=='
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

/* Unified Sunset Meadow + Minecraft Voxel Footer */
.mc-footer-wrap {
    position: relative;
    margin-top: 1.2rem;
    border-radius: 26px;
    overflow: hidden;
    min-height: 500px;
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
    background-position: center 46%;
    background-repeat: no-repeat;
    z-index: 0;
    pointer-events: none;
}
.mc-footer-veil {
    position: absolute;
    inset: 0;
    background: linear-gradient(180deg, rgba(8, 14, 30, 0.28) 0%, rgba(8, 14, 30, 0) 24%, rgba(8, 14, 30, 0.12) 65%, rgba(8, 14, 30, 0.52) 100%);
    z-index: 1;
    pointer-events: none;
}
.sf-scenic-top {
    position: relative;
    z-index: 2;
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    flex-wrap: wrap;
    gap: 10px;
    padding: 18px 24px 0 24px;
    min-height: 235px;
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
    margin: 0 22px 22px 22px;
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
.stApp {{
    background-image:
        linear-gradient(180deg, rgba(6, 12, 27, 0.28) 0%, rgba(6, 12, 27, 0.10) 48%, rgba(6, 12, 27, 0.22) 100%),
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
nt_spacer, nt_btn = st.columns([6.0, 0.58], vertical_alignment="center")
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
    f'<div class="mc-footer-veil"></div>'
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
