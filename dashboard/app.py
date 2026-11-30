# -*- coding: utf-8 -*-
"""
StreamView Analytics — Suite de Dashboards (Streamlit)
Examen Transversal ADY1104 · Visualización de Datos

App multiplataforma (PC / tablet / teléfono) que replica, en Python, las 4
páginas y las medidas DAX del modelo Power BI entregado (StreamView_Analytics_EP2.pbix),
incluyendo las correcciones encontradas en la auditoría EP3:
  - Treemap de géneros recoloreado (ámbar -> violeta, por Calificación Ponderada)
  - Ganancia Neta USD con la fórmula corregida (misma base de filtro para
    presupuesto y recaudación: Movies con budget > 0), evitando el error de
    contexto de filtro inconsistente detectado en la auditoría.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent))
import theme
from data_loader import load_all

st.set_page_config(
    page_title="StreamView Analytics",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="auto",
)
st.markdown(theme.CSS, unsafe_allow_html=True)

PAGES = ["01. Ejecutivo", "02. Catálogo", "03. Popularidad y Valoración", "04. Financiero Películas"]

# ---------------------------------------------------------------------------
# Estado de filtros (sincronizados entre las 4 páginas, como en Power BI)
# ---------------------------------------------------------------------------
DEFAULTS = {"page": PAGES[0], "f_years": (2010, 2025), "f_type": [], "f_country": [], "f_genre": [],
            "f_min_votes": 100}
for k, v in DEFAULTS.items():
    st.session_state.setdefault(k, v)


def limpiar_filtros():
    for k, v in DEFAULTS.items():
        if k != "page":
            st.session_state[k] = v


# ---------------------------------------------------------------------------
# Datos
# ---------------------------------------------------------------------------
fact, bridge_genres, bridge_countries, bridge_directors, bridge_cast, dim_idiomas = load_all()

ALL_TYPES = sorted(fact["type"].unique().tolist())
ALL_COUNTRIES = sorted(bridge_countries["country"].unique().tolist())
ALL_GENRES = sorted(bridge_genres["genres"].unique().tolist())
YEAR_MIN, YEAR_MAX = 2010, 2025

# ---------------------------------------------------------------------------
# Sidebar: Logo + navegación + filtros sincronizados + limpiar filtros
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown(theme.LOGO_SVG, unsafe_allow_html=True)
    st.markdown("---")
    st.session_state["page"] = st.radio("Navegación", PAGES, index=PAGES.index(st.session_state["page"]),
                                         label_visibility="collapsed")
    st.markdown("---")
    st.markdown("**Filtros sincronizados**")
    st.session_state["f_years"] = st.slider("Año de estreno", YEAR_MIN, YEAR_MAX, st.session_state["f_years"])
    st.session_state["f_type"] = st.multiselect("Tipo", ALL_TYPES, default=st.session_state["f_type"])
    st.session_state["f_country"] = st.multiselect("País", ALL_COUNTRIES, default=st.session_state["f_country"])
    st.session_state["f_genre"] = st.multiselect("Género", ALL_GENRES, default=st.session_state["f_genre"])
    st.markdown("---")
    st.button("🧹 Limpiar Filtros", on_click=limpiar_filtros, use_container_width=True)
    st.caption("ADY1104 · Examen Transversal · StreamView Analytics")

# ---------------------------------------------------------------------------
# Aplicar filtros sincronizados
# ---------------------------------------------------------------------------
def apply_filters(df):
    out = df[(df["release_year"] >= st.session_state["f_years"][0]) &
              (df["release_year"] <= st.session_state["f_years"][1])]
    if st.session_state["f_type"]:
        out = out[out["type"].isin(st.session_state["f_type"])]
    if st.session_state["f_country"]:
        keys = bridge_countries[bridge_countries["country"].isin(st.session_state["f_country"])]["content_key"]
        out = out[out["content_key"].isin(keys)]
    if st.session_state["f_genre"]:
        keys = bridge_genres[bridge_genres["genres"].isin(st.session_state["f_genre"])]["content_key"]
        out = out[out["content_key"].isin(keys)]
    return out


f = apply_filters(fact)

if f.empty:
    st.warning("No hay títulos que cumplan con la combinación de filtros seleccionada.")
    st.stop()


def weighted_rating(df):
    if df["vote_count"].sum() == 0:
        return 0.0
    return float((df["vote_average"] * df["vote_count"]).sum() / df["vote_count"].sum())


def fmt_money(x):
    return f"${x:,.0f}".replace(",", ".")


def fmt_money_b(x):
    return f"${x/1e9:,.2f} Mil M".replace(",", "X").replace(".", ",").replace("X", ".")


# ===========================================================================
# PÁGINA 1 — EJECUTIVO
# ===========================================================================
def page_ejecutivo(f):
    st.title("01. Ejecutivo — Visión Macro")
    theme.page_kicker("Qué tan grande es el catálogo, cómo se reparte entre películas y series, "
                       "y qué tan bien calificado está — la foto completa para la Dirección General.")
    total = f["content_key"].nunique()
    n_mov = (f["type"] == "Movie").sum()
    n_tv = (f["type"] == "TV Show").sum()
    pct_mov = n_mov / total * 100 if total else 0
    pct_tv = n_tv / total * 100 if total else 0
    cp = weighted_rating(f)
    cp_simple = f["vote_average"].mean() if len(f) else 0
    paises_cubiertos = bridge_countries[bridge_countries["content_key"].isin(f["content_key"])]["country"].nunique()
    cobertura = paises_cubiertos / 195 * 100

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Títulos", f"{total:,}".replace(",", "."), f"{n_mov:,} Movies · {n_tv:,} Series".replace(",", "."))
    c2.metric("Proporción Catálogo", f"{pct_mov:.0f}% / {pct_tv:.0f}%", "Películas / Series")
    c3.metric("Calificación Ponderada", f"{cp:.2f} / 10", f"vs. {cp_simple:.2f} promedio simple")
    c4.metric("Cobertura Geográfica", f"{cobertura:.1f}%", f"{paises_cubiertos} países activos")

    col1, col2 = st.columns([2, 1])
    with col1:
        with theme.chart_card("Evolución anual de incorporaciones"):
            eve = f.groupby(["release_year", "type"]).size().reset_index(name="titulos")
            fig = px.area(eve, x="release_year", y="titulos", color="type",
                          color_discrete_map={"Movie": theme.PRIMARY, "TV Show": theme.SECONDARY},
                          groupnorm=None)
            fig.update_traces(line_shape="spline", line_width=3)
            fig.for_each_trace(lambda t: t.update(fillcolor=t.line.color))
            fig.update_layout(**theme.PLOTLY_LAYOUT, legend_title_text="", hovermode="x unified")
            st.plotly_chart(fig, use_container_width=True)
    with col2:
        with theme.chart_card("Distribución por tipo"):
            dist = f.groupby("type").size().reset_index(name="titulos")
            fig = px.pie(dist, names="type", values="titulos", hole=0.6,
                         color="type", color_discrete_map={"Movie": theme.PRIMARY, "TV Show": theme.SECONDARY})
            fig.update_traces(textinfo="percent+label", hovertemplate="%{label}: %{value} títulos<extra></extra>")
            fig.update_layout(**theme.PLOTLY_LAYOUT, showlegend=True)
            st.plotly_chart(fig, use_container_width=True)

    col3, col4 = st.columns(2)
    with col3:
        with theme.chart_card("Densidad de producción mundial"):
            bc = bridge_countries[bridge_countries["content_key"].isin(f["content_key"])]
            cc = bc.groupby("country").size().reset_index(name="titulos")
            fig = px.choropleth(cc, locations="country", locationmode="country names", color="titulos",
                                 color_continuous_scale=[theme.BG_CARD, theme.SECONDARY, theme.PRIMARY])
            fig.update_geos(bgcolor=theme.BG_CARD, showframe=False, showcountries=True,
                             landcolor=theme.BG_CANVAS, countrycolor=theme.GRID)
            fig.update_layout(**theme.PLOTLY_LAYOUT)
            st.plotly_chart(fig, use_container_width=True)
    with col4:
        with theme.chart_card("Top 10 países generadores de contenido"):
            top10 = cc.sort_values("titulos", ascending=False).head(10).sort_values("titulos")
            fig = px.bar(top10, x="titulos", y="country", orientation="h",
                         color_discrete_sequence=[theme.PRIMARY])
            fig.update_layout(**theme.PLOTLY_LAYOUT)
            st.plotly_chart(fig, use_container_width=True)


# ===========================================================================
# PÁGINA 2 — CATÁLOGO
# ===========================================================================
def page_catalogo(f):
    st.title("02. Catálogo — Gerencia de Contenidos")
    theme.page_kicker("Qué contenido compone el catálogo: géneros, idiomas y audiencias — "
                       "para decidir qué producir, licenciar o promocionar.")
    bg = bridge_genres[bridge_genres["content_key"].isin(f["content_key"])]
    n_generos = bg["genres"].nunique()
    n_idiomas = f["language"].nunique()
    pct_no_ingles = (f["language"] != "en").mean() * 100 if len(f) else 0
    genero_dom = bg["genres"].value_counts().idxmax() if not bg.empty else "—"
    genero_dom_n = bg["genres"].value_counts().max() if not bg.empty else 0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Géneros Únicos", n_generos)
    c2.metric("Idiomas Originales", n_idiomas)
    c3.metric("% Contenido No-Inglés", f"{pct_no_ingles:.1f}%")
    c4.metric("Género Dominante", genero_dom, f"{genero_dom_n:,} títulos".replace(",", "."))

    col1, col2 = st.columns([1.3, 1])
    with col1:
        with theme.chart_card("Treemap de géneros", "Tamaño: Nº de títulos · Color: Calificación Ponderada"):
            gmerge = bg.merge(f[["content_key", "vote_average", "vote_count"]], on="content_key")
            agg = gmerge.groupby("genres").apply(
                lambda d: pd.Series({"titulos": d["content_key"].nunique(), "calif": weighted_rating(d)})
            ).reset_index()
            fig = px.treemap(agg, path=["genres"], values="titulos", color="calif",
                              color_continuous_scale=theme.GENRE_GRADIENT,
                              range_color=(6.3, 8.0))
            fig.update_layout(**theme.PLOTLY_LAYOUT)
            st.plotly_chart(fig, use_container_width=True)
    with col2:
        with theme.chart_card("Audiencia estimada por tipo"):
            aud = f.groupby(["audiencia_estimada", "type"]).size().reset_index(name="titulos")
            fig = px.bar(aud, x="titulos", y="audiencia_estimada", color="type", barmode="group",
                         color_discrete_map={"Movie": theme.PRIMARY, "TV Show": theme.SECONDARY})
            fig.update_layout(**theme.PLOTLY_LAYOUT, legend_title_text="", yaxis_title="")
            st.plotly_chart(fig, use_container_width=True)

    col3, col4 = st.columns([1, 1.3])
    with col3:
        with theme.chart_card("Top 10 idiomas", "Movie vs TV Show"):
            top_lang = f["language_name"].value_counts().head(10).index
            lg = f[f["language_name"].isin(top_lang)].groupby(["language_name", "type"]).size().reset_index(name="n")
            totals = lg.groupby("language_name")["n"].transform("sum")
            lg["pct"] = lg["n"] / totals * 100
            fig = px.bar(lg, x="pct", y="language_name", color="type", orientation="h",
                         color_discrete_map={"Movie": theme.PRIMARY, "TV Show": theme.SECONDARY})
            fig.update_layout(**theme.PLOTLY_LAYOUT, barmode="stack", legend_title_text="", yaxis_title="",
                               xaxis_title="% del idioma")
            st.plotly_chart(fig, use_container_width=True)
    with col4:
        with theme.chart_card("Matriz de detalle de catálogo"):
            det = f[["title", "type", "release_year", "genres", "popularity", "vote_average"]].sort_values(
                "popularity", ascending=False).head(200)
            st.dataframe(
                det, use_container_width=True, height=360, hide_index=True,
                column_config={
                    "popularity": st.column_config.ProgressColumn(
                        "Popularidad", min_value=0, max_value=float(f["popularity"].max() or 1), format="%.0f"),
                    "vote_average": st.column_config.NumberColumn("Calificación", format="%.1f ⭐"),
                    "release_year": st.column_config.NumberColumn("Año", format="%d"),
                },
            )


# ===========================================================================
# PÁGINA 3 — POPULARIDAD Y VALORACIÓN
# ===========================================================================
def page_popularidad(f):
    st.title("03. Popularidad y Valoración — Marketing y Producto")
    theme.page_kicker("Qué títulos y qué creadores enganchan de verdad a la audiencia — "
                       "para priorizar campañas y decisiones de catálogo.")
    min_votes = st.slider("Filtro de página · mínimo de votos (significancia estadística)", 0, 2000,
                           st.session_state["f_min_votes"], step=50, key="f_min_votes")
    fp = f[f["vote_count"] >= min_votes]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Volumen Total Votos", f"{fp['vote_count'].sum():,.0f}".replace(",", "."))
    c2.metric("Popularidad Promedio", f"{fp['popularity'].mean():.1f}" if len(fp) else "—")
    c3.metric("Calificación Ponderada", f"{weighted_rating(fp):.2f} / 10")
    aclamados = ((fp["vote_average"] >= 8.0) & (fp["vote_count"] > 100)).sum()
    c4.metric("Títulos Aclamados", f"{aclamados:,}".replace(",", "."), "Nota ≥ 8.0 y > 100 votos")

    col1, col2 = st.columns([1.3, 1])
    with col1:
        with theme.chart_card("Popularidad vs. Calificación", "Tamaño del punto = volumen de votos"):
            fig = px.scatter(fp, x="vote_average", y="popularity", size="vote_count", color="type",
                              hover_name="title", size_max=40, opacity=0.6,
                              color_discrete_map={"Movie": theme.PRIMARY, "TV Show": theme.SECONDARY})
            fig.add_vline(x=fp["vote_average"].mean(), line_dash="dot", line_color=theme.TEXT_SUBTLE)
            fig.add_hline(y=fp["popularity"].mean(), line_dash="dot", line_color=theme.TEXT_SUBTLE)
            fig.update_layout(**theme.PLOTLY_LAYOUT, legend_title_text="")
            st.plotly_chart(fig, use_container_width=True)
    with col2:
        with theme.chart_card("Top 10 contenidos"):
            criterio = st.radio("Escalafón por:", ["popularity", "Calificación Ponderada"], horizontal=True)
            if criterio == "popularity":
                top = fp.nlargest(10, "popularity")[["title", "popularity"]].sort_values("popularity")
                fig = px.bar(top, x="popularity", y="title", orientation="h", color_discrete_sequence=[theme.AMBER])
            else:
                tmp = fp.copy()
                tmp["calif_tit"] = tmp["vote_average"]
                top = tmp.nlargest(10, "calif_tit")[["title", "calif_tit"]].sort_values("calif_tit")
                fig = px.bar(top, x="calif_tit", y="title", orientation="h", color_discrete_sequence=[theme.AMBER])
            fig.update_layout(**theme.PLOTLY_LAYOUT, yaxis_title="")
            st.plotly_chart(fig, use_container_width=True)

    col3, col4 = st.columns(2)
    with col3:
        with theme.chart_card("Top 10 directores con mayor presencia"):
            bdir = bridge_directors[bridge_directors["content_key"].isin(fp["content_key"])]
            topdir = bdir["director"].value_counts().head(10).sort_values()
            fig = px.bar(x=topdir.values, y=topdir.index, orientation="h", color_discrete_sequence=[theme.TEAL])
            fig.update_layout(**theme.PLOTLY_LAYOUT, xaxis_title="Títulos", yaxis_title="")
            st.plotly_chart(fig, use_container_width=True)
    with col4:
        with theme.chart_card("Catálogo por tramo de volumen de votos"):
            order = ["0 votos", "1-50", "51-500", "501-5.000", ">5.000 votos"]
            h = f["tramo_votos"].value_counts().reindex(order).fillna(0).reset_index()
            h.columns = ["tramo", "titulos"]
            fig = px.bar(h, x="tramo", y="titulos", color_discrete_sequence=[theme.SECONDARY])
            fig.update_layout(**theme.PLOTLY_LAYOUT, xaxis_title="")
            st.plotly_chart(fig, use_container_width=True)


# ===========================================================================
# PÁGINA 4 — FINANCIERO PELÍCULAS
# ===========================================================================
def page_financiero(f):
    st.title("04. Financiero Películas — Gerencia de Finanzas")
    theme.page_kicker("Cómo rinde económicamente el catálogo de películas — presupuesto, "
                       "recaudación y rentabilidad real, con la fórmula de ganancia auditada y corregida.")
    st.caption("Página filtrada automáticamente a type = \"Movie\".")
    solo_con_datos = st.toggle("Solo películas con datos financieros reportados (budget > 0)", value=True)

    movies = f[f["type"] == "Movie"].copy()
    base = movies[movies["budget"] > 0] if solo_con_datos else movies

    presupuesto = base["budget"].sum()
    # Recaudación Total USD (KPI independiente): se filtra por revenue>0
    recaudacion_kpi = movies.loc[movies["revenue"] > 0, "revenue"].sum()
    # Ganancia Neta USD — fórmula CORREGIDA EP3: misma base de filtro (budget>0) para ambas piernas
    recaudacion_misma_base = base["revenue"].sum()
    ganancia_neta = recaudacion_misma_base - presupuesto
    roi_consolidado = (ganancia_neta / presupuesto * 100) if presupuesto else 0
    valid = movies[(movies["budget"] >= 10000) & (movies["revenue"] > 0)]
    roi_limpio = ((valid["revenue"] - valid["budget"]) / valid["budget"] * 100).mean() if len(valid) else 0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Presupuesto Total USD", fmt_money_b(presupuesto))
    c2.metric("Recaudación Total USD", fmt_money_b(recaudacion_kpi))
    c3.metric("Ganancia Neta USD", fmt_money_b(ganancia_neta), "fórmula corregida (EP3)")
    c4.metric("ROI Consolidado", f"{roi_consolidado:.1f}%", f"Limpio (sin outliers): {roi_limpio:.1f}%")

    col1, col2 = st.columns([1.3, 1])
    with col1:
        with theme.chart_card("Costo–Beneficio por género", "Barras: presupuesto y recaudación · Línea: ROI"):
            bg = bridge_genres[bridge_genres["content_key"].isin(base["content_key"])]
            gm = bg.merge(base[["content_key", "budget", "revenue"]], on="content_key")
            agg = gm.groupby("genres").agg(presupuesto=("budget", "sum"), recaudacion=("revenue", "sum")).reset_index()
            agg["roi"] = np.where(agg["presupuesto"] > 0, (agg["recaudacion"] - agg["presupuesto"]) / agg["presupuesto"] * 100, 0)
            agg = agg.sort_values("recaudacion", ascending=False).head(12)
            fig = go.Figure()
            fig.add_bar(x=agg["genres"], y=agg["presupuesto"], name="Presupuesto", marker_color=theme.SECONDARY)
            fig.add_bar(x=agg["genres"], y=agg["recaudacion"], name="Recaudación", marker_color=theme.PRIMARY)
            fig.add_trace(go.Scatter(x=agg["genres"], y=agg["roi"], name="ROI %", yaxis="y2",
                                      line=dict(color=theme.GREEN, width=3)))
            fig.update_layout(**theme.PLOTLY_LAYOUT, barmode="group", hovermode="x unified",
                               yaxis2=dict(overlaying="y", side="right", showgrid=False, color=theme.GREEN, rangemode="tozero"))
            st.plotly_chart(fig, use_container_width=True)
    with col2:
        with theme.chart_card("Presupuesto vs. Recaudación", "Punto de equilibrio (línea punteada = ni gana ni pierde)"):
            bep = base[(base["budget"] > 0)]
            fig = px.scatter(bep, x="budget", y="revenue", size=bep["roi_titulo_pct"].clip(-100, 500).abs() + 1,
                              color_discrete_sequence=[theme.PRIMARY], hover_name="title", opacity=0.55)
            mx = float(max(bep["budget"].max(), bep["revenue"].max())) if len(bep) else 1
            fig.add_trace(go.Scatter(x=[0, mx], y=[0, mx], mode="lines", name="Equilibrio",
                                      line=dict(color=theme.RED, dash="dash")))
            fig.update_layout(**theme.PLOTLY_LAYOUT, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)

    col3, col4 = st.columns([1, 1.3])
    with col3:
        with theme.chart_card("Evolución anual de rentabilidad"):
            ev = base.groupby("release_year").agg(budget=("budget", "sum"), revenue=("revenue", "sum")).reset_index()
            ev["ganancia"] = ev["revenue"] - ev["budget"]
            ev["roi"] = np.where(ev["budget"] > 0, ev["ganancia"] / ev["budget"] * 100, 0)
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=ev["release_year"], y=ev["ganancia"], name="Ganancia Neta", fill="tozeroy",
                                      line=dict(color=theme.PRIMARY)))
            fig.add_trace(go.Scatter(x=ev["release_year"], y=ev["roi"], name="ROI %", yaxis="y2",
                                      line=dict(color=theme.GREEN)))
            fig.update_layout(**theme.PLOTLY_LAYOUT, hovermode="x unified",
                               yaxis2=dict(overlaying="y", side="right", showgrid=False, color=theme.GREEN, rangemode="tozero"))
            st.plotly_chart(fig, use_container_width=True)
    with col4:
        with theme.chart_card("Top 15 películas más rentables"):
            top15 = base.nlargest(15, "ganancia_neta_titulo")[
                ["title", "release_year", "budget", "revenue", "ganancia_neta_titulo", "roi_titulo_pct"]
            ].copy()
            top15.columns = ["Título", "Año", "Presupuesto", "Recaudación", "Ganancia Neta", "ROI %"]
            st.dataframe(
                top15, use_container_width=True, height=400, hide_index=True,
                column_config={
                    "Presupuesto": st.column_config.NumberColumn(format="$%.0f"),
                    "Recaudación": st.column_config.NumberColumn(format="$%.0f"),
                    "Ganancia Neta": st.column_config.NumberColumn(format="$%.0f"),
                    "ROI %": st.column_config.ProgressColumn(min_value=0, max_value=500, format="%.0f%%"),
                },
            )


ROUTES = {
    "01. Ejecutivo": page_ejecutivo,
    "02. Catálogo": page_catalogo,
    "03. Popularidad y Valoración": page_popularidad,
    "04. Financiero Películas": page_financiero,
}
ROUTES[st.session_state["page"]](f)
