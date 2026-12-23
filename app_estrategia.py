# -*- coding: utf-8 -*-
"""Aplicación Streamlit «Estrategia Nacional Descarbonización 2026» (espana-sin-petroleo).

Reparación 2026-12-24: se recuperan, desde el documento fuente del propio repositorio
(`docs/Python_eliminar_petroleo_en_Espana.md`), las partes que faltaban en esta versión:
filtros por tipo y estado, fichas emergentes del mapa, dosier LaTeX descargable y carta al
MITECO con descarga. El inventario `data/table_20260925.csv` se lee con ruta relativa al
archivo (antes se buscaba en el directorio de trabajo y la tabla salía vacía).

Las cifras de proyectos proceden del borrador original y no tienen fuente enlazada en el
repositorio: se muestran como datos del borrador pendientes de verificación.

Autoría: Lázaro López Paz, El Prat de Llobregat, Barcelona, España
(ORCID 0000-0001-8601-1963), con asistencia de IA. Licencia MIT.
"""
import inspect
from pathlib import Path

import folium
import pandas as pd
import plotly.express as px
import streamlit as st
from streamlit_folium import st_folium

BASE_DIR = Path(__file__).resolve().parent
INVENTARIO = BASE_DIR / "data" / "table_20260925.csv"
COLUMNAS_INVENTARIO = ["Archivo", "Formato", "Uso"]

st.set_page_config(
    page_title="Estrategia Nacional Descarbonización 2026",
    page_icon="🇪🇸",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_data
def cargar_datos_proyectos():
    return pd.DataFrame([
    {"Proyecto": "Moeve Biocombustibles 2G", "Ubicación": "Palos de la Frontera (Huelva)", "Tipo": "Biocombustible", "Producción (t/año)": 500000, "Inversión (M€)": 1200, "Estado": "Construcción", "Lat": 37.229, "Lon": -6.895, "Descripción": "Mayor complejo de biocombustibles 2G del sur de Europa. SAF y diésel renovable."},
    {"Proyecto": "Dreexo Energy Hub", "Ubicación": "Zona Franca de Cádiz", "Tipo": "Biocombustible", "Producción (t/año)": 100000, "Inversión (M€)": 46, "Estado": "Permisos", "Lat": 36.500, "Lon": -6.250, "Descripción": "Primera planta de pretratamiento de doble cómputo para UCO y grasas animales."},
    {"Proyecto": "Bioetanol Galicia", "Ubicación": "Curtis (A Coruña)", "Tipo": "Biocombustible", "Producción (t/año)": 150000, "Inversión (M€)": 60, "Estado": "Operativo", "Lat": 43.150, "Lon": -8.150, "Descripción": "Bioetanol a partir de maíz y biomasa + captura de 150.000 t/año de CO₂."},
    {"Proyecto": "Valle Andaluz H₂ Verde", "Ubicación": "Andalucía (Huelva)", "Tipo": "H₂ verde", "Producción (t/año)": 300000, "Inversión (M€)": 3000, "Estado": "Construcción", "Lat": 37.177, "Lon": -3.598, "Descripción": "2.000 MW de electrólisis. Proyecto de país. 300.000 t/año de H₂ verde."},
    {"Proyecto": "COMPOSTILLA GREEN", "Ubicación": "Cubillos del Sil (León)", "Tipo": "H₂ verde", "Producción (t/año)": 36208, "Inversión (M€)": 261, "Estado": "Construcción", "Lat": 42.633, "Lon": -6.633, "Descripción": "220 MWe de electrólisis. 36.208 t/año de H₂ renovable."},
    {"Proyecto": "QUIXOTGEN", "Ubicación": "Villarrobledo (Albacete)", "Tipo": "H₂ verde", "Producción (t/año)": 0, "Inversión (M€)": 50.2, "Estado": "Aprobado", "Lat": 39.267, "Lon": -2.600, "Descripción": "30 MW de electrólisis para H₂ verde."},
    {"Proyecto": "H2Pro / Sun Systems", "Ubicación": "Tarragona", "Tipo": "H₂ verde", "Producción (t/año)": 0, "Inversión (M€)": 300, "Estado": "Planificado", "Lat": 41.118, "Lon": 1.244, "Descripción": "150 MW de electrólisis previstos para 2032."},
    {"Proyecto": "H2Duero Garray", "Ubicación": "Garray (Soria)", "Tipo": "H₂ verde", "Producción (t/año)": 300, "Inversión (M€)": 0, "Estado": "Operativo", "Lat": 41.817, "Lon": -2.450, "Descripción": "Electrolizador PEM de 3 MW."},
    {"Proyecto": "Armonia Green Castellón", "Ubicación": "Castellón de la Plana", "Tipo": "Amoníaco NH₃", "Producción (t/año)": 861236, "Inversión (M€)": 1425, "Estado": "Tramitación", "Lat": 39.986, "Lon": -0.051, "Descripción": "861.236 t/año de NH₃ verde. 1.425 M€. Fases 2027, 2029, 2031."},
    {"Proyecto": "Armonia Green Burgos", "Ubicación": "Melgar de Fernamental (Burgos)", "Tipo": "Amoníaco NH₃", "Producción (t/año)": 0, "Inversión (M€)": 0, "Estado": "Tramitación", "Lat": 42.400, "Lon": -4.250, "Descripción": "500 MW eléctricos renovables para amoníaco verde."},
    {"Proyecto": "Green Ammonia Asturias", "Ubicación": "Avilés (Asturias)", "Tipo": "Amoníaco NH₃", "Producción (t/año)": 180000, "Inversión (M€)": 0, "Estado": "Financial Close", "Lat": 43.556, "Lon": -5.925, "Descripción": "180.000 t/año de amoníaco verde."},
    {"Proyecto": "Moeve Amoníaco San Roque", "Ubicación": "San Roque (Cádiz)", "Tipo": "Amoníaco NH₃", "Producción (t/año)": 600000, "Inversión (M€)": 0, "Estado": "Aprobado 2030", "Lat": 36.210, "Lon": -5.385, "Descripción": "600.000 t/año de amoníaco verde para transporte marítimo."},
    {"Proyecto": "Petronor e-Fuels", "Ubicación": "Puerto de Bilbao (Bizkaia)", "Tipo": "e-Fuels", "Producción (t/año)": 2000, "Inversión (M€)": 146, "Estado": "Construcción", "Lat": 43.263, "Lon": -2.935, "Descripción": "2.000 t/año de e-diésel, e-SAF y e-nafta. Operativo 2027."},
    {"Proyecto": "La Robla Green", "Ubicación": "La Robla (León)", "Tipo": "e-Metanol", "Producción (t/año)": 140000, "Inversión (M€)": 750, "Estado": "Aprobado", "Lat": 42.800, "Lon": -5.633, "Descripción": "140.000 t/año de e-metanol verde. 750 M€."},
    {"Proyecto": "Metabarri", "Ubicación": "Artigas (Bizkaia)", "Tipo": "Biogás", "Producción (t/año)": 50000, "Inversión (M€)": 25, "Estado": "Operativo 2026", "Lat": 43.300, "Lon": -2.900, "Descripción": "Transforma residuos orgánicos en biometano. 12.700 hogares."},
    {"Proyecto": "Cemex SOMZERO", "Ubicación": "Alcanar (Tarragona)", "Tipo": "Captura CO₂", "Producción (t/año)": 500000, "Inversión (M€)": 450, "Estado": "Desarrollo", "Lat": 40.542, "Lon": 0.478, "Descripción": "Captura de >500.000 t/año de CO₂. Hub de CO₂ en Cataluña."}
    ])


def cargar_metadatos_archivos(ruta=INVENTARIO):
    """Devuelve (DataFrame, aviso). Si falta el inventario, DataFrame vacío y aviso claro."""
    ruta = Path(ruta)
    if not ruta.is_file():
        return pd.DataFrame(columns=COLUMNAS_INVENTARIO), f"PENDIENTE: no se encontró el inventario {ruta.name} en data/."
    df = pd.read_csv(ruta, encoding="utf-8-sig")
    df.columns = df.columns.str.strip()
    faltan = [c for c in COLUMNAS_INVENTARIO if c not in df.columns]
    if faltan:
        return pd.DataFrame(columns=COLUMNAS_INVENTARIO), "El inventario no contiene las columnas: " + ", ".join(faltan)
    return df.loc[:, COLUMNAS_INVENTARIO].dropna(how="all"), ""


def _ancho(funcion):
    """Argumento de ancho compatible con Streamlit >= 1.30 (use_container_width) y >= 1.49 (width)."""
    try:
        parametro = inspect.signature(funcion).parameters.get("width")
        modulo = inspect.getmodule(funcion)
        acepta_texto = parametro is not None and "stretch" in str(getattr(modulo, "Width", ""))
    except (ValueError, TypeError):
        acepta_texto = False
    if acepta_texto:
        return {"width": "stretch"}
    return {"use_container_width": True}


def grafico(fig):
    st.plotly_chart(fig, **_ancho(st.plotly_chart))


def tabla(df):
    st.dataframe(df, hide_index=True, **_ancho(st.dataframe))


df_proyectos = cargar_datos_proyectos()
df_archivos, aviso_inventario = cargar_metadatos_archivos()

colores = {"Biocombustible": "#2E8B57", "H₂ verde": "#1F77B4", "Amoníaco NH₃": "#8E44AD", "e-Fuels": "#E67E22", "e-Metanol": "#C0392B", "Biogás": "#17A2B8", "Captura CO₂": "#7F8C8D"}

LATEX_PROPUESTA = r"""\documentclass[11pt,a4paper]{article}
% ---------- PAQUETES ----------
\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage[spanish,es-tabla]{babel}
\usepackage[margin=2.2cm]{geometry}
\usepackage{xcolor}
\usepackage{tabularx}
\usepackage{booktabs}
\usepackage{tcolorbox}
\usepackage{hyperref}

\definecolor{azul}{HTML}{0B3D91}
\definecolor{gris}{HTML}{F2F2F2}

\title{\color{azul}\Huge\textbf{Estrategia Nacional para la Descarbonización del Transporte}}
\author{\textbf{Documento Técnico}}
\date{Septiembre 2026}

\begin{document}
\maketitle

\begin{tcolorbox}[colback=gris, colframe=azul, title=\textbf{Resumen Ejecutivo}]
Esta propuesta articula una estrategia nacional para reducir la dependencia del petróleo en un \textbf{30--40\% para 2030} combinando combustibles renovables y computación cuántica.
\end{tcolorbox}

\section{Hoja de Ruta 2026--2040}
\begin{table}[h!]
\centering
\begin{tabularx}{\textwidth}{@{}lXXr@{}}
\toprule
\textbf{Fase} & \textbf{Periodo} & \textbf{Acciones clave} & \textbf{Inversión} \\
\midrule
1. Despliegue & 2026--2027 & Moeve Huelva, Petronor, Dual-Fuel & 2.500 M€ \\
2. Escalado & 2027--2030 & Castellón, Valle Andaluz H\textsubscript{2} & 6.000 M€ \\
\bottomrule
\end{tabularx}
\end{table}
\end{document}"""

CARTA_MITECO = """**ENTREGABLE 1: Carta de Presentación al Ministerio**
**Destinatario:** Ministerio para la Transición Ecológica y el Reto Demográfico (MITECO)
**Asunto:** Propuesta de Estrategia Nacional para la Descarbonización del Transporte mediante Combustibles Renovables y Computación Cuántica

---
Excelentísima Señora Ministra:

Me dirijo a usted en calidad de ciudadano/a comprometido/a con la transición energética de España, para presentar una propuesta técnica que considero de interés estratégico nacional. El documento articula un plan integral para reducir la dependencia del petróleo importado mediante un ecosistema de combustibles renovables, hidrógeno y amoníaco verdes, biogás y computación cuántica aplicada a la optimización industrial.

**Lo que solicitamos:**
1. Declarar los combustibles renovables como infraestructura crítica de interés general.
2. Crear un fondo de 500 millones de euros para la conversión de flotas diésel a tecnología Dual-Fuel GNC.
3. Impulsar un programa nacional de computación cuántica aplicada a la energía dotado con 100 millones de euros.
4. Establecer un marco regulatorio estable que garantice la viabilidad económica a largo plazo.
5. Lanzar un plan de formación profesional para cubrir la demanda de especialistas industriales.

España tiene hoy la oportunidad histórica de liderar la transición energética mundial. Los proyectos ya están en marcha, la financiación ya está asignada y la tecnología ya está probada. Lo que falta es voluntad política para coordinar y acelerar."""

st.sidebar.title("🇪🇸 Panel de Control")
st.sidebar.markdown("---")
seccion = st.sidebar.radio("Navegación:", ["📊 Dashboard y Análisis", "🗺️ Mapa Interactivo", "📑 Documentación Técnica", "✉️ Carta MITECO"])

if seccion == "📊 Dashboard y Análisis":
    st.title("Estrategia Nacional para la Descarbonización (2026)")
    st.markdown("Visualización de proyectos industriales para la transición energética en España (2026).")
    st.caption("Cifras tomadas del borrador original del proyecto; pendientes de verificación con fuente primaria.")

    col_f1, col_f2 = st.columns(2)
    tipo_sel = col_f1.selectbox("Filtrar por Tipo de Proyecto", ["Todos"] + sorted(df_proyectos["Tipo"].unique().tolist()))
    estado_sel = col_f2.selectbox("Filtrar por Estado", ["Todos"] + sorted(df_proyectos["Estado"].unique().tolist()))

    df_filtrado = df_proyectos.copy()
    if tipo_sel != "Todos":
        df_filtrado = df_filtrado[df_filtrado["Tipo"] == tipo_sel]
    if estado_sel != "Todos":
        df_filtrado = df_filtrado[df_filtrado["Estado"] == estado_sel]

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Proyectos", len(df_filtrado))
    k2.metric("Inversión (M€)", f"{df_filtrado['Inversión (M€)'].sum():,.0f}")
    k3.metric("Producción (t/año)", f"{df_filtrado['Producción (t/año)'].sum():,}")
    k4.metric("Tecnologías", df_filtrado["Tipo"].nunique())

    col_g1, col_g2 = st.columns(2)
    with col_g1:
        st.subheader("Inversión por Proyecto (M€)")
        df_inv = df_filtrado[df_filtrado["Inversión (M€)"] > 0].sort_values("Inversión (M€)", ascending=True)
        if not df_inv.empty:
            fig1 = px.bar(df_inv, x="Inversión (M€)", y="Proyecto", orientation="h", color="Tipo", color_discrete_map=colores, text="Inversión (M€)")
            fig1.update_traces(texttemplate="%{text:,.0f} M€", textposition="outside")
            fig1.update_layout(height=450, showlegend=False, margin=dict(l=0, r=0, t=30, b=0))
            grafico(fig1)
        else:
            st.info("No hay inversiones registradas para este filtro.")
    with col_g2:
        st.subheader("Producción Agregada por Tipo")
        df_prod = df_filtrado[df_filtrado["Producción (t/año)"] > 0].groupby("Tipo")["Producción (t/año)"].sum().reset_index()
        if not df_prod.empty:
            fig2 = px.pie(df_prod, values="Producción (t/año)", names="Tipo", color="Tipo", color_discrete_map=colores, hole=0.4)
            fig2.update_traces(textinfo="percent+label", textposition="inside")
            fig2.update_layout(height=450, showlegend=True, margin=dict(l=0, r=0, t=30, b=0))
            grafico(fig2)
        else:
            st.info("No hay producción registrada para este filtro.")

    st.subheader("Proyectos")
    tabla(df_filtrado.drop(columns=["Lat", "Lon"]))

elif seccion == "🗺️ Mapa Interactivo":
    st.title("Mapa de Proyectos")
    st.markdown("Distribución territorial de las infraestructuras de descarbonización (coordenadas del borrador original).")
    m = folium.Map(location=[40.0, -3.5], zoom_start=6, tiles="OpenStreetMap", control_scale=True)
    for _, row in df_proyectos.dropna(subset=["Lat", "Lon"]).iterrows():
        popup_html = f"""
        <div style="font-family:Arial; width:220px;">
            <h4 style="color:#0B3D91; margin:0 0 5px 0;">{row["Proyecto"]}</h4>
            <b>Ubicación:</b> {row["Ubicación"]}<br>
            <b>Tipo:</b> {row["Tipo"]}<br>
            <b>Producción:</b> {row["Producción (t/año)"]:,} t/año<br>
            <b>Inversión:</b> {row["Inversión (M€)"]} M€<br>
            <b>Estado:</b> {row["Estado"]}<br>
        </div>
        """
        folium.Marker(
            location=[row["Lat"], row["Lon"]],
            popup=folium.Popup(popup_html, max_width=300),
            tooltip=f"{row['Proyecto']} — {row['Tipo']}",
            icon=folium.Icon(color="blue", icon="bolt", prefix="fa"),
        ).add_to(m)
    st_folium(m, height=650, returned_objects=[], **_ancho(st_folium))

elif seccion == "📑 Documentación Técnica":
    st.title("Documentación y Entregables")
    st.subheader("Archivos del Proyecto (Metadatos)")
    st.markdown("Tabla generada a partir de `data/table_20260925.csv`:")
    if aviso_inventario:
        st.warning(aviso_inventario)
    tabla(df_archivos)
    st.caption("Los entregables binarios (PDF, PPTX, MP4, PNG) siguen en Google Drive: pendiente.")

    st.markdown("---")
    st.subheader("Dosier Técnico (Sintaxis LaTeX)")
    st.markdown("Código fuente del documento `03_propuesta.tex` (del borrador original), para compilar con `xelatex 03_propuesta.tex`.")
    st.code(LATEX_PROPUESTA, language="latex")
    st.download_button("📥 Descargar 03_propuesta.tex", data=LATEX_PROPUESTA, file_name="03_propuesta.tex", mime="text/plain")

elif seccion == "✉️ Carta MITECO":
    st.title("Carta de Presentación Institucional")
    st.markdown("Propuesta de Estrategia Nacional dirigida al MITECO (borrador del documento original; no enviada).")
    st.markdown(CARTA_MITECO)
    st.download_button("📥 Descargar Carta (Markdown)", data=CARTA_MITECO, file_name="carta_miteco.md", mime="text/markdown")

st.sidebar.markdown("---")
st.sidebar.caption("Lázaro López Paz · El Prat de Llobregat, Barcelona, España · ORCID 0000-0001-8601-1963 · MIT")
