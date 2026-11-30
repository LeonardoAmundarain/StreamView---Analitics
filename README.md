# StreamView Analytics — Examen Transversal (ADY1104)

Proyecto integrador de Visualización de Datos para la empresa ficticia
**StreamView Analytics**, que consolida el trabajo de las 3 evaluaciones
anteriores (EP1, EP2 y EP3) en un único entregable: un modelo analítico de
catálogo Netflix (2010–2025, 31.991 títulos) disponible en **dos formatos
equivalentes**:

1. **Power BI** (`dashboard/powerbi/StreamView_Analytics_EP2.pbix`) — el
   modelo original, con las correcciones de la auditoría EP3 ya aplicadas.
2. **Streamlit** (`dashboard/app.py`) — una aplicación web multiplataforma
   (PC, tablet o teléfono) que replica las mismas 4 páginas, los mismos
   filtros sincronizados y las mismas medidas/correcciones del modelo
   Power BI, para que el dashboard pueda verse igual en cualquier equipo sin
   necesidad de tener Power BI Desktop instalado.

## Mapeo a los 6 entregables oficiales del ET

| # | Entregable oficial | Dónde está en esta carpeta |
|---|---|---|
| 1 | Informe Ejecutivo Integrador (.pdf, 8-12 pág., 10 apartados) | `docs/Informe_Ejecutivo_Integrador/` |
| 2 | Suite de Dashboards (.pbix / Streamlit) + capturas + infografía | `dashboard/` + `images/` |
| 3 | Presentación Ejecutiva para la defensa (.pptx/.pdf, máx. 10 slides) | `docs/Presentacion_Ejecutiva/` |
| 4 | Archivos del proyecto y código reproducible (.ipynb/.py) | `notebooks/` + `src/` + `dashboard/` |
| 5 | Conjunto de datos y archivos complementarios | `data/` |
| 6 | Carpeta del proyecto con estructura profesional | esta misma carpeta (`StreamView_Analytics/`) |

Para el envío final, el enunciado pide un único .zip llamado
`ADY1104_EFT_GrupoXX.zip`. Esta carpeta ya puede renombrarse/comprimirse tal
cual para cumplir ese formato.

## Estructura del proyecto

```
StreamView_Analytics/
├── data/
│   ├── raw/                  CSV originales (Netflix movies/TV shows 2010-2025)
│   └── processed/            Tablas limpias (Fact_Catalogo + bridges), .parquet y .csv
├── notebooks/
│   └── 01_ETL_y_Validacion.ipynb   ETL reproducible + validación de cifras clave
├── dashboard/
│   ├── app.py                 App Streamlit (4 páginas + filtros sincronizados)
│   ├── theme.py                Paleta e identidad visual (Dark UI StreamView)
│   ├── data_loader.py          Carga cacheada de los datos procesados
│   └── powerbi/
│       └── StreamView_Analytics_EP2.pbix   Modelo Power BI (versión EP3 corregida)
├── images/
│   ├── dashboard_streamlit/    Capturas .jpg de las 4 páginas de la app Streamlit
│   ├── dashboard_powerbi/      Capturas .jpg de las 4 páginas del modelo Power BI
│   └── infografia/             Infografía ejecutiva del catálogo (.jpg)
├── docs/
│   ├── Informe_Ejecutivo_Integrador/   Informe Ejecutivo Integrador ET (10 apartados, .docx/.pdf)
│   ├── Presentacion_Ejecutiva/         Presentación Ejecutiva para la defensa (.pptx/.pdf, 10 slides)
│   └── EP3_auditoria_previa/           Informe Ejecutivo y Decision Brief de la auditoría EP3
├── src/
│   └── etl.py                  Script de limpieza de datos (Python/Pandas)
└── requirements.txt
```

## Cómo correr la app Streamlit

```bash
pip install -r requirements.txt
streamlit run dashboard/app.py
```

Se abre en `http://localhost:8501` y es responsiva: funciona igual desde un
PC, una tablet o el navegador de un teléfono.

## Las 4 páginas (idénticas en Power BI y Streamlit)

| Página | Enfoque | KPIs principales |
|---|---|---|
| **01. Ejecutivo** | Visión macro del catálogo | Total Títulos (31.991), Calificación Ponderada (6,97/10), Cobertura Geográfica (75,4% · 147 países) |
| **02. Catálogo** | Gerencia de Contenidos | Géneros únicos (28), Idiomas (83), % contenido no-inglés (56,3%), Género dominante (Drama) |
| **03. Popularidad y Valoración** | Marketing y Producto | Volumen de votos, Popularidad promedio, Títulos aclamados (nota ≥ 8,0 y > 100 votos) |
| **04. Financiero Películas** | Gerencia de Finanzas | Presupuesto Total USD ($140,27 Mil M), Recaudación Total USD ($391,41 Mil M), **Ganancia Neta USD ($227,10 Mil M — fórmula corregida)**, ROI Consolidado (161,9%) |

## Limpieza de datos (ETL) — anomalías corregidas

Los CSV de origen (16.000 filas cada uno) traían 5 anomalías respecto al
diccionario teórico, corregidas en `src/etl.py` (y originalmente en Power
Query M para el modelo `.pbix`):

1. **Colisión de `show_id`** entre Movies y TV Shows + 9 duplicados exactos
   en TV Shows → se crea una clave compuesta `content_key = type-show_id`
   (resultado: 31.991 títulos únicos).
2. **`rating` no es clasificación de edad** (venía igual a `vote_average`) →
   se deriva `audiencia_estimada` (por género) y `tramo_calificacion` (por
   nota).
3. **`duration` anómala** (null en Movies, "1 Seasons" en TV Shows) → se
   normaliza a `duration_num` (entero).
4. **Nulos** en `director`/`cast`/`country`/`genres`/`description` →
   "Desconocido" / "Sin información"; TV Shows recibe `budget=0`/`revenue=0`
   antes de consolidar `Fact_Catalogo`.
5. **Tablas puente (bridge)** por `content_key`: géneros (28 únicos),
   países (147 únicos), directores y reparto — construidas separando listas
   por coma.

## Corrección de auditoría EP3 (heredada en ambas versiones)

La medida `Ganancia Neta USD` original restaba dos medidas calculadas con
contextos de filtro ligeramente distintos (`Recaudación Total USD` filtraba
`revenue > 0`, `Presupuesto Total USD` filtraba `budget > 0`), lo que
sobreestimaba la ganancia en 9,6% ($251,14 Mil M en vez de $227,10 Mil M).
La fórmula corregida usa **una única base consistente** (películas con
`budget > 0`) para ambas piernas del cálculo, tanto en DAX (Power BI) como
en `pandas` (Streamlit, ver `dashboard/app.py::page_financiero`).

## Datos

Fuente: `netflix_movies_detailed_up_to_2025.csv` /
`netflix_tv_shows_detailed_up_to_2025.csv` (dataset sintético con fines
académicos, 2010–2025, 32.000 filas crudas → 31.991 títulos únicos tras
limpieza).

---
Grupo Amundarain · Villalobos — ADY1104 Visualización de Datos — Duoc UC
