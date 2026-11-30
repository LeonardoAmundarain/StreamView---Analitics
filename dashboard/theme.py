# -*- coding: utf-8 -*-
"""Paleta e identidad visual StreamView Analytics (Dark UI, WCAG AAA)."""
import streamlit as st

BG_CANVAS = "#0B0F19"
BG_CARD = "#151C2C"
BORDER_CARD = "#263147"
BG_SIDEBAR = "#070A12"

PRIMARY = "#8B5CF6"       # Violeta Eléctrico - Películas
SECONDARY = "#38BDF8"     # Celeste del logo (ANALYTICS)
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
    margin=dict(l=10, r=10, t=10, b=10),
    xaxis=dict(gridcolor=GRID, zerolinecolor=GRID, color=TEXT_SUBTLE),
    yaxis=dict(gridcolor=GRID, zerolinecolor=GRID, color=TEXT_SUBTLE),
    hoverlabel=dict(
        bgcolor=BG_CANVAS,
        bordercolor=PRIMARY,
        font=dict(color=TEXT_TITLE, size=13, family="Segoe UI, sans-serif"),
        align="left",
    ),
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
:root, html, body {{ color-scheme: dark; }}
.stApp {{ background-color: {BG_CANVAS}; }}
@media (max-width: 600px) {{
    [data-testid="stMetric"] {{ padding: 10px 12px 8px 12px; }}
    .sv-card {{ padding: 10px 14px; }}
    h1 {{ font-size: 1.4rem !important; }}
    h2 {{ font-size: 1.15rem !important; }}
}}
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
[data-testid="stMetricLabel"] {{
    color: {TEXT_SUBTLE};
    white-space: normal !important;
    overflow: visible !important;
    text-overflow: unset !important;
}}
[data-testid="stMetricValue"] {{
    color: {TEXT_TITLE};
    white-space: normal !important;
    overflow: visible !important;
    text-overflow: unset !important;
    font-size: 1.3rem !important;
    line-height: 1.25 !important;
    word-break: break-word;
}}
[data-testid="stMetricDelta"] {{
    white-space: normal !important;
    overflow: visible !important;
    text-overflow: unset !important;
}}
[data-testid="stMetricDelta"] svg {{ flex-shrink: 0; }}
/* Streamlit trunca el texto de métricas con esta clase interna - hay que
   anularla ahí, no solo en el contenedor exterior. */
[data-testid="stMetricValue"] .stMarkdownEllipsis,
[data-testid="stMetricLabel"] .stMarkdownEllipsis,
[data-testid="stMetricDelta"] .stMarkdownEllipsis {{
    white-space: normal !important;
    overflow: visible !important;
    text-overflow: unset !important;
}}
@media (max-width: 950px) {{
    [data-testid="stMetricValue"] {{ font-size: 1.1rem !important; }}
}}
.sv-card {{
    background-color: {BG_CARD};
    border: 1px solid {BORDER_CARD};
    border-radius: 10px;
    padding: 14px 18px;
    margin-bottom: 10px;
}}
h1, h2, h3 {{ color: {TEXT_TITLE} !important; }}
h1 {{ text-align: center; margin-bottom: 0.15rem !important; }}
.sv-subtitle {{ color: {TEXT_SUBTLE}; font-size: 0.85rem; }}
.sv-kicker {{
    text-align: center;
    color: {TEXT_SUBTLE};
    font-size: 0.92rem;
    font-style: italic;
    max-width: 760px;
    margin: 0 auto 1.6rem auto;
}}
div[data-testid="stDataFrame"] {{ border: 1px solid {BORDER_CARD}; border-radius: 8px; }}
.stButton>button {{
    background-color: {BG_CARD};
    color: {TEXT_TITLE};
    border: 1px solid {BORDER_CARD};
    border-radius: 8px;
}}
.stButton>button:hover {{ border-color: {PRIMARY}; color: {PRIMARY}; }}

/* ---- Tarjetas de gráficos: encabezado redondeado ("ovalado") y centrado ---- */
[data-testid="stVerticalBlockBorderWrapper"] {{
    border-radius: 18px !important;
    border-color: {BORDER_CARD} !important;
    background-color: {BG_CARD} !important;
    overflow: hidden;
}}
.sv-card-header {{
    margin: -1rem -1rem 0.85rem -1rem;
    padding: 16px 20px 13px 20px;
    text-align: center;
    background: linear-gradient(135deg, rgba(139,92,246,0.20), rgba(59,130,246,0.12));
    border-bottom: 1px solid {BORDER_CARD};
    border-radius: 18px 18px 0 0;
}}
.sv-card-title {{
    font-size: 1.02rem;
    font-weight: 700;
    color: {TEXT_TITLE};
    letter-spacing: 0.2px;
    line-height: 1.3;
}}
.sv-card-subtitle {{
    font-size: 0.78rem;
    color: {TEXT_SUBTLE};
    margin-top: 3px;
}}
@media (max-width: 600px) {{
    .sv-card-header {{ padding: 13px 14px 10px 14px; }}
    .sv-card-title {{ font-size: 0.92rem; }}
    .sv-kicker {{ font-size: 0.82rem; margin-bottom: 1.1rem; }}
}}
</style>
"""


def chart_card(title, subtitle=None):
    """Contenedor con borde redondeado y encabezado centrado tipo 'card' para
    envolver un gráfico Plotly o una tabla, dando una presentación consistente
    (PC, tablet, teléfono) y un remate superior más ovalado.

    Uso:
        with theme.chart_card("Título del gráfico"):
            st.plotly_chart(fig, use_container_width=True)
    """
    container = st.container(border=True)
    sub_html = f'<div class="sv-card-subtitle">{subtitle}</div>' if subtitle else ""
    container.markdown(
        f'<div class="sv-card-header"><div class="sv-card-title">{title}</div>{sub_html}</div>',
        unsafe_allow_html=True,
    )
    return container


def page_kicker(text: str):
    """Línea narrativa centrada bajo el título de página (continuidad del
    storytelling entre las 4 pantallas)."""
    st.markdown(f'<div class="sv-kicker">{text}</div>', unsafe_allow_html=True)
