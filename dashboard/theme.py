# -*- coding: utf-8 -*-
"""Paleta e identidad visual StreamView Analytics (Dark UI, WCAG AAA)."""

BG_CANVAS = "#0B0F19"
BG_CARD = "#151C2C"
BORDER_CARD = "#263147"
BG_SIDEBAR = "#070A12"

PRIMARY = "#8B5CF6"       # Violeta Eléctrico - Películas
SECONDARY = "#3B82F6"     # Azul Cian Brillante - Series TV
TEAL = "#06B6D4"          # Turquesa - tendencias
GREEN = "#10B981"         # Verde Esmeralda - ROI / éxito
RED = "#F43F5E"           # Rojo Coral - pérdidas / alertas
AMBER = "#F59E0B"         # Ámbar - calificaciones

TEXT_TITLE = "#F8FAFC"
TEXT_SUBTLE = "#94A3B8"
GRID = "#1E293B"
CYAN_TEXT = "#38BDF8"

GENRE_GRADIENT = [AMBER, "#C084FC", PRIMARY]  # ámbar -> violeta, igual al fix EP3 del Treemap

PLOTLY_LAYOUT = dict(
    paper_bgcolor=BG_CARD,
    plot_bgcolor=BG_CARD,
    font=dict(color=TEXT_SUBTLE, family="Segoe UI, sans-serif", size=12),
    title_font=dict(color=TEXT_TITLE, size=15),
    legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color=TEXT_SUBTLE)),
    margin=dict(l=10, r=10, t=40, b=10),
    xaxis=dict(gridcolor=GRID, zerolinecolor=GRID, color=TEXT_SUBTLE),
    yaxis=dict(gridcolor=GRID, zerolinecolor=GRID, color=TEXT_SUBTLE),
)

LOGO_SVG = """
<svg width="190" height="46" viewBox="0 0 190 46" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="svGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#8B5CF6"/>
      <stop offset="100%" stop-color="#3B82F6"/>
    </linearGradient>
  </defs>
  <polygon points="2,6 2,40 20,23" fill="url(#svGrad)"/>
  <rect x="24" y="26" width="5" height="14" rx="1.5" fill="url(#svGrad)"/>
  <rect x="31" y="18" width="5" height="22" rx="1.5" fill="url(#svGrad)"/>
  <rect x="38" y="9"  width="5" height="31" rx="1.5" fill="url(#svGrad)"/>
  <text x="50" y="21" font-family="Segoe UI, sans-serif" font-size="15" font-weight="700" fill="#F8FAFC" letter-spacing="1">STREAMVIEW</text>
  <text x="50" y="36" font-family="Segoe UI, sans-serif" font-size="11" font-weight="600" fill="#38BDF8" letter-spacing="3">ANALYTICS</text>
</svg>
"""

CSS = f"""
<style>
.stApp {{ background-color: {BG_CANVAS}; }}
section[data-testid="stSidebar"] {{
    background-color: {BG_SIDEBAR};
    border-right: 1px solid {BORDER_CARD};
}}
[data-testid="stMetric"] {{
    background-color: {BG_CARD};
    border: 1px solid {BORDER_CARD};
    border-radius: 10px;
    padding: 14px 16px 10px 16px;
}}
[data-testid="stMetricLabel"] {{ color: {TEXT_SUBTLE}; }}
[data-testid="stMetricValue"] {{ color: {TEXT_TITLE}; }}
.sv-card {{
    background-color: {BG_CARD};
    border: 1px solid {BORDER_CARD};
    border-radius: 10px;
    padding: 14px 18px;
    margin-bottom: 10px;
}}
h1, h2, h3 {{ color: {TEXT_TITLE} !important; }}
.sv-subtitle {{ color: {TEXT_SUBTLE}; font-size: 0.85rem; }}
div[data-testid="stDataFrame"] {{ border: 1px solid {BORDER_CARD}; border-radius: 8px; }}
.stButton>button {{
    background-color: {BG_CARD};
    color: {TEXT_TITLE};
    border: 1px solid {BORDER_CARD};
    border-radius: 8px;
}}
.stButton>button:hover {{ border-color: {PRIMARY}; color: {PRIMARY}; }}
</style>
"""
