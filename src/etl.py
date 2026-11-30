# -*- coding: utf-8 -*-
"""
StreamView Analytics - ETL (IE16)
----------------------------------
Replica en Python/Pandas las mismas 5 correcciones de anomalías de datos
que se aplicaron en Power Query (M) para el modelo de Power BI (EP2/EP3),
de modo que el dashboard Streamlit y el modelo .pbix sean 100% consistentes
para el Examen Transversal.

Anomalías corregidas (ver /notebooks/01_ETL_Exploracion.ipynb para el detalle):
  1. show_id duplicado/colisionado entre Movies y TV Shows -> content_key = type-show_id
  2. rating trae decimales (= vote_average) -> se deriva audiencia_estimada y tramo_calificacion
  3. duration anómala (Movies=null, TV Shows="1 Seasons") -> duration_num (entero)
  4. Nulos en director/cast/country/genres/description -> "Desconocido" / "Sin información"
     date_added -> Date ; release_year -> entero ; TV Shows obtiene budget=0 / revenue=0
  5. Tablas puente (bridge) Genres / Countries / Directors / Cast via split + trim
     + Dim_Idiomas (mapeo ISO) + Dim_Calendario

Salida: data/processed/*.parquet (+ .csv de respaldo)
"""
import re
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
RAW = BASE / "data" / "raw"
OUT = BASE / "data" / "processed"
OUT.mkdir(parents=True, exist_ok=True)

MOVIES_CSV = RAW / "netflix_movies_detailed_up_to_2025.csv"
TV_CSV = RAW / "netflix_tv_shows_detailed_up_to_2025.csv"

# ---------------------------------------------------------------------------
# Catálogo ISO -> idioma (Dim_Idiomas)
# ---------------------------------------------------------------------------
ISO_LANG = {
    "en": "Inglés", "zh": "Chino", "ja": "Japonés", "ko": "Coreano", "es": "Español",
    "fr": "Francés", "de": "Alemán", "hi": "Hindi", "it": "Italiano", "pt": "Portugués",
    "ru": "Ruso", "ar": "Árabe", "tr": "Turco", "th": "Tailandés", "id": "Indonesio",
    "pl": "Polaco", "nl": "Neerlandés", "sv": "Sueco", "ta": "Tamil", "te": "Telugu",
    "fil": "Filipino", "da": "Danés", "no": "Noruego", "fi": "Finlandés", "he": "Hebreo",
    "cn": "Chino", "ml": "Malayalam", "vi": "Vietnamita", "fa": "Persa", "el": "Griego",
    "cs": "Checo", "hu": "Húngaro", "ro": "Rumano", "uk": "Ucraniano", "ms": "Malayo",
    "bn": "Bengalí", "mr": "Maratí", "pa": "Panyabí", "ca": "Catalán", "is": "Islandés",
}


def lang_name(code):
    if pd.isna(code) or str(code).strip() == "":
        return "Desconocido"
    code = str(code).strip().lower()
    return ISO_LANG.get(code, code.upper())


# ---------------------------------------------------------------------------
# Helpers de limpieza
# ---------------------------------------------------------------------------
def fillna_text(df, cols, default="Desconocido"):
    for c in cols:
        if c in df.columns:
            df[c] = df[c].replace(r"^\s*$", np.nan, regex=True)
            df[c] = df[c].fillna(default)
    return df


def audiencia_estimada(genres: str) -> str:
    g = (genres or "").lower()
    has = lambda *xs: any(x in g for x in xs)
    if has("family", "kids", "animation") and not has("horror", "crime"):
        return "Familiar / Todo Público (TV-G / PG)"
    if has("horror", "crime", "war", "thriller"):
        return "Adultos / Mayor de 18 (TV-MA / R)"
    if has("action", "science fiction", "adventure", "romance"):
        return "Adolescentes y Jóvenes (PG-13 / TV-14)"
    return "Público General (TV-PG)"


def tramo_calificacion(vote_average, vote_count) -> str:
    if pd.isna(vote_count) or vote_count == 0:
        return "Sin Votos"
    va = vote_average or 0
    if va < 5.0:
        return "Baja (<5.0)"
    if va < 7.0:
        return "Regular (5.0 - 6.9)"
    if va < 8.0:
        return "Buena (7.0 - 7.9)"
    return "Excelente (>=8.0)"


def tramo_votos(vote_count) -> str:
    vc = vote_count or 0
    if vc == 0:
        return "0 votos"
    if vc <= 50:
        return "1-50"
    if vc <= 500:
        return "51-500"
    if vc <= 5000:
        return "501-5.000"
    return ">5.000 votos"


def duration_num_movies(x):
    # Movies: duration viene null -> 0
    try:
        return int(float(x))
    except (TypeError, ValueError):
        return 0


def duration_num_tv(x):
    # TV Shows: "1 Seasons" -> 1
    if pd.isna(x):
        return 0
    m = re.match(r"\s*(\d+)", str(x))
    return int(m.group(1)) if m else 0


# ---------------------------------------------------------------------------
# Carga + limpieza por fuente
# ---------------------------------------------------------------------------
def load_movies():
    df = pd.read_csv(MOVIES_CSV)
    before = len(df)
    df = df.drop_duplicates(subset=["show_id"]).copy()
    df["type"] = "Movie"
    df["duration_num"] = df["duration"].apply(duration_num_movies)
    print(f"Movies: {before} filas leídas -> {len(df)} tras quitar duplicados exactos")
    return df


def load_tv():
    df = pd.read_csv(TV_CSV)
    before = len(df)
    # (2) 9 filas exactamente duplicadas en TV Shows 2025
    df = df.drop_duplicates().copy()
    df = df.drop_duplicates(subset=["show_id"]).copy()
    df["type"] = "TV Show"
    df["duration_num"] = df["duration"].apply(duration_num_tv)
    df["budget"] = 0.0
    df["revenue"] = 0.0
    print(f"TV Shows: {before} filas leídas -> {len(df)} tras quitar duplicados")
    return df


def build_fact_catalogo():
    movies = load_movies()
    tv = load_tv()

    fact = pd.concat([movies, tv], ignore_index=True, sort=False)

    # content_key resuelve la colisión de show_id entre Movies y TV Shows
    fact["content_key"] = fact["type"] + "-" + fact["show_id"].astype(str)
    fact = fact.drop_duplicates(subset=["content_key"]).copy()

    # Nulos / textos
    fact = fillna_text(fact, ["director", "cast", "country", "genres"], "Desconocido")
    fact = fillna_text(fact, ["description"], "Sin información")

    # Fechas y años
    fact["date_added"] = pd.to_datetime(fact["date_added"], errors="coerce")
    fact["release_year"] = pd.to_numeric(fact["release_year"], errors="coerce").astype("Int64")

    # Numéricos
    for c in ["popularity", "vote_count", "vote_average", "budget", "revenue"]:
        fact[c] = pd.to_numeric(fact[c], errors="coerce").fillna(0)

    # Columnas derivadas de negocio (anomalía 2)
    fact["audiencia_estimada"] = fact["genres"].apply(audiencia_estimada)
    fact["tramo_calificacion"] = fact.apply(
        lambda r: tramo_calificacion(r["vote_average"], r["vote_count"]), axis=1
    )
    fact["tramo_votos"] = fact["vote_count"].apply(tramo_votos)
    fact["language_name"] = fact["language"].apply(lang_name)

    # ROI por título (solo tiene sentido en Movies con budget>0)
    fact["is_movie_valid_budget"] = (fact["type"] == "Movie") & (fact["budget"] >= 10000) & (fact["revenue"] > 0)
    fact["ganancia_neta_titulo"] = np.where(
        (fact["type"] == "Movie") & (fact["budget"] > 0), fact["revenue"] - fact["budget"], np.nan
    )
    fact["roi_titulo_pct"] = np.where(
        (fact["type"] == "Movie") & (fact["budget"] > 0),
        (fact["revenue"] - fact["budget"]) / fact["budget"] * 100,
        np.nan,
    )

    keep = [
        "content_key", "show_id", "type", "title", "director", "cast", "country",
        "date_added", "release_year", "rating", "duration", "duration_num", "genres",
        "language", "language_name", "description", "popularity", "vote_count",
        "vote_average", "budget", "revenue", "audiencia_estimada", "tramo_calificacion",
        "tramo_votos", "is_movie_valid_budget", "ganancia_neta_titulo", "roi_titulo_pct",
    ]
    fact = fact[keep].reset_index(drop=True)
    return fact


def split_bridge(fact: pd.DataFrame, col: str, exclude_unknown=False) -> pd.DataFrame:
    tmp = fact[["content_key", col]].dropna(subset=[col]).copy()
    tmp[col] = tmp[col].astype(str).str.split(",")
    tmp = tmp.explode(col)
    tmp[col] = tmp[col].str.strip()
    tmp = tmp[tmp[col] != ""]
    if exclude_unknown:
        tmp = tmp[tmp[col] != "Desconocido"]
    return tmp.reset_index(drop=True)


def build_bridges(fact: pd.DataFrame):
    bridge_genres = split_bridge(fact, "genres", exclude_unknown=True)
    bridge_countries = split_bridge(fact, "country", exclude_unknown=True)
    bridge_directors = split_bridge(fact, "director", exclude_unknown=True)
    bridge_cast = split_bridge(fact, "cast", exclude_unknown=True)
    return bridge_genres, bridge_countries, bridge_directors, bridge_cast


def build_dim_idiomas(fact: pd.DataFrame):
    codes = fact["language"].dropna().unique()
    return pd.DataFrame({"language": codes, "language_name": [lang_name(c) for c in codes]})


def build_dim_calendario():
    dates = pd.date_range("2010-01-01", "2025-12-31", freq="D")
    cal = pd.DataFrame({"date": dates})
    cal["anio"] = cal["date"].dt.year
    cal["mes"] = cal["date"].dt.month
    cal["mes_nombre"] = cal["date"].dt.strftime("%b")
    cal["anio_mes"] = cal["date"].dt.strftime("%Y-%m")
    return cal


def run():
    fact = build_fact_catalogo()
    bridge_genres, bridge_countries, bridge_directors, bridge_cast = build_bridges(fact)
    dim_idiomas = build_dim_idiomas(fact)
    dim_calendario = build_dim_calendario()

    # --- Validaciones contra el diccionario de datos (promt.md) ---
    n_total = fact["content_key"].nunique()
    n_movies = (fact["type"] == "Movie").sum()
    n_tv = (fact["type"] == "TV Show").sum()
    print(f"Total títulos únicos: {n_total} (esperado 31.991)")
    print(f"  Movies: {n_movies} (esperado 16.000) | TV Shows: {n_tv} (esperado 15.991)")
    print(f"Géneros únicos (Bridge_Genres): {bridge_genres['genres'].nunique()} (esperado 28)")
    print(f"Países únicos (Bridge_Countries): {bridge_countries['country'].nunique()} (esperado 147)")

    fact.to_parquet(OUT / "fact_catalogo.parquet", index=False)
    bridge_genres.to_parquet(OUT / "bridge_genres.parquet", index=False)
    bridge_countries.to_parquet(OUT / "bridge_countries.parquet", index=False)
    bridge_directors.to_parquet(OUT / "bridge_directors.parquet", index=False)
    bridge_cast.to_parquet(OUT / "bridge_cast.parquet", index=False)
    dim_idiomas.to_parquet(OUT / "dim_idiomas.parquet", index=False)
    dim_calendario.to_parquet(OUT / "dim_calendario.parquet", index=False)

    # CSV de respaldo para quien no tenga pyarrow / para revisar en Excel
    fact.to_csv(OUT / "fact_catalogo.csv", index=False)
    bridge_genres.to_csv(OUT / "bridge_genres.csv", index=False)
    bridge_countries.to_csv(OUT / "bridge_countries.csv", index=False)

    print("\nETL completo. Archivos escritos en", OUT)


if __name__ == "__main__":
    run()
