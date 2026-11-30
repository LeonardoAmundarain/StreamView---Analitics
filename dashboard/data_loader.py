# -*- coding: utf-8 -*-
"""Carga (con caché) de las tablas procesadas por src/etl.py."""
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
PROCESSED = ROOT / "data" / "processed"


@st.cache_data(show_spinner="Cargando datos de StreamView Analytics...")
def load_all():
    if not (PROCESSED / "fact_catalogo.parquet").exists():
        from src.etl import run as run_etl  # ejecuta el ETL si aún no existe la data procesada
        run_etl()

    fact = pd.read_parquet(PROCESSED / "fact_catalogo.parquet")
    bridge_genres = pd.read_parquet(PROCESSED / "bridge_genres.parquet")
    bridge_countries = pd.read_parquet(PROCESSED / "bridge_countries.parquet")
    bridge_directors = pd.read_parquet(PROCESSED / "bridge_directors.parquet")
    bridge_cast = pd.read_parquet(PROCESSED / "bridge_cast.parquet")
    dim_idiomas = pd.read_parquet(PROCESSED / "dim_idiomas.parquet")

    fact["release_year"] = fact["release_year"].astype("Int64")
    return fact, bridge_genres, bridge_countries, bridge_directors, bridge_cast, dim_idiomas
