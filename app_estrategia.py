"""
Proyecto España: Transición Energética y Descarbonización
Aplicación unificada Streamlit para gestión de inventario documental,
mapa de proyectos energéticos georreferenciados, peticiones al MITECO,
carta de presentación, programa cuántico, metodología y aviso legal.
"""

from __future__ import annotations

import inspect
from collections.abc import Iterable
from pathlib import Path

import folium
import pandas as pd
import plotly.express as px
import streamlit as st

# --- Configuración de página ---
st.set_page_config(
    page_title="España: Transición Energética",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR = Path(__file__).resolve().parent
INVENTORY_PATH = BASE_DIR / "data" / "table_20260925.csv"
PROJECTS_PATH = BASE_DIR / "proyectos.csv"
PROJECTS_ALT_PATH = BASE_DIR / "proyectos_20_completos.csv"
PROJECTS_ALT_PATH_FALLBACK = BASE_DIR / "proyectos_ejemplo-v2.csv"

REQUIRED_INVENTORY_COLUMNS = {"Archivo", "Formato", "Uso"}
REQUIRED_PROJECT_COLUMNS = {
    "Proyecto", "Latitud", "Longitud", "Tecnología",
    "Capacidad", "Inversión_MEUR", "Estado", "Fuente", "Fecha_consulta",
}

PETICIONES_MITECO = {
    "Petición 01": {
        "titulo": "Declaración de Infraestructura Crítica",
        "descripcion": (
            "Declaración de interés general para agilizar licencias y tramitación "
            "prioritaria de proyectos de combustibles renovables."
        ),
        "proyectos_relacionados": [
            "Moeve Huelva (Biocombustibles y H₂)",
            "Petronor Muskiz (H₂ y Descarbonización)",
            "Valle Andaluz del Hidrógeno (San Roque)",
            "BP Castellón (e-Metanol y H₂ verde)",
        ],
        "badge": "Prioridad Regulatoria",
        "icono": "🏛️",
    },
    "Petición 02": {
        "titulo": "Fondo Dual-Fuel de 500 M€",
        "descripcion": (
            "Subvención directa para transformar 10.000 vehículos diésel pesados "
            "a sistema híbrido GNC/diésel en 18 meses."
        ),
        "proyectos_relacionados": [
            "Fondo Dual-Fuel Conversión Flotas Diésel",
            "Adaptación Dual-Fuel Buques Marítimos Vigo",
        ],
        "badge": "500 M€ Directos",
        "icono": "🚚",
    },
    "Petición 03": {
        "titulo": "Programa Cuántico de 100 M€",
        "descripcion": (
            "Programa de I+D a 3 años (100 M€) propuesto con IBM, NTT DATA, IDENER e ICIQ "
            "para simulación molecular de e-fuels y optimización logística de red."
        ),
        "proyectos_relacionados": [
            "Programa Cuántico MITECO - Madrid",
        ],
        "badge": "100 M€ I+D",
        "icono": "⚛️",
    },
    "Petición 04": {
        "titulo": "Marco Regulatorio Estable",
        "descripcion": (
            "Garantías jurídicas e incentivos de mercado para asegurar la viabilidad "
            "comercial del H₂ verde, e-fuels, SAF y amoníaco."
        ),
        "proyectos_relacionados": [
            "Planta Amoníaco Verde Ferrol",
            "Proyecto e-Fuels Aviación Madrid-Barajas",
            "Hidrogeneras Corredor Mediterráneo Valencia",
            "Planta Biometano Agrícola Valladolid",
            "Red Logística e-Metanol Sevilla",
        ],
        "badge": "Garantía Jurídica",
        "icono": "⚖️",
    },
    "Petición 05": {
        "titulo": "Plan Estatal de Formación Profesional",
        "descripcion": (
            "Capacitación técnica intensiva de soldadores de alta presión, tuberos y "
            "especialistas de obra civil para la construcción de plantas de H₂ y biocombustibles."
        ),
        "proyectos_relacionados": [
            "Biorrefinería y SAF Puertollano",
            "Moeve Huelva (Biocombustibles y H₂)",
            "Petronor Muskiz (H₂ y Descarbonización)",
        ],
        "badge": "Capital Humano",
        "icono": "🎓",
    },
}


def classify_initiative_type(row: pd.Series) -> str:
    tech = str(row.get("Tecnología", "")).lower()
    if "cuántica" in tech or "i+d" in tech:
        return "I+D e Innovación Tecnológica"
    if "dual-fuel" in tech and "h₂" not in tech:
        return "Conversión de Flotas y Transporte"
    return "Planta de Producción Industrial"


def map_peticion_miteco(row: pd.Series) -> str:
    proj = str(row.get("Proyecto", ""))
    for pet_id, info in PETICIONES_MITECO.items():
        if proj in info["proyectos_relacionados"]:
            return f"{pet_id}: {info['titulo']}"
    return "Petición 01 / 04: Despliegue Estratégico"


@st.cache_data(show_spinner=False)
def load_inventory(path: Path) -> pd.DataFrame:
    """Carga y valida el inventario documental del proyecto."""
    if not path.is_file():
        return pd.DataFrame([
            {"Archivo": "Propuesta_Espana_Sin_Petroleo_2026.pdf", "Formato": "PDF", "Uso": "Documento ejecutivo con gráficos"},
            {"Archivo": "mapa_proyectos_espana.html", "Formato": "HTML", "Uso": "Presentación interactiva (navegador)"},
            {"Archivo": "mapa_proyectos_espana.png", "Formato": "PNG", "Uso": "Imagen para insertar en Word/PPT"},
            {"Archivo": "propuesta.pdf", "Formato": "PDF", "Uso": "Versión tipográfica profesional (LaTeX)"},
        ])
    df = pd.read_csv(path, encoding="utf-8-sig")
    df.columns = df.columns.str.strip()
    if not REQUIRED_INVENTORY_COLUMNS.issubset(set(df.columns)):
        return pd.DataFrame(columns=sorted(REQUIRED_INVENTORY_COLUMNS))
    return df


@st.cache_data(show_spinner=False)
def load_projects(primary_path: Path, alt_path: Path) -> pd.DataFrame | None:
    """Carga y valida el dataset de proyectos georreferenciados."""
    candidates: Iterable[Path] = [primary_path, alt_path, PROJECTS_ALT_PATH_FALLBACK]
    target_path = next((p for p in candidates if p.is_file()), None)
    if target_path is None:
        return None

    try:
        df = pd.read_csv(target_path, encoding="utf-8-sig")
        df.columns = df.columns.str.strip()
        if not REQUIRED_PROJECT_COLUMNS.issubset(set(df.columns)):
            return None
        df["Latitud"] = pd.to_numeric(df["Latitud"], errors="coerce")
        df["Longitud"] = pd.to_numeric(df["Longitud"], errors="coerce")
        df["Inversión_MEUR"] = pd.to_numeric(df["Inversión_MEUR"], errors="coerce").fillna(0.0)
        df = df.dropna(subset=["Latitud", "Longitud"])
        df["Tipo_Iniciativa"] = df.apply(classify_initiative_type, axis=1)
        df["Peticion_MITECO"] = df.apply(map_peticion_miteco, axis=1)
        return df
    except (OSError, ValueError, UnicodeDecodeError, pd.errors.ParserError):
        return None


def _ancho(funcion) -> dict:
    """Ancho completo compatible con Streamlit >= 1.30 (use_container_width) y con width='stretch'."""
    try:
        modulo = inspect.getmodule(funcion)
        if "width" in inspect.signature(funcion).parameters and "stretch" in str(getattr(modulo, "Width", "")):
            return {"width": "stretch"}
    except (ValueError, TypeError):
        pass
    return {"use_container_width": True}


def mostrar_html(html: str, height: int) -> None:
    """Incrusta HTML (mapa folium) con st.iframe si existe; si no, con st.components.v1.html."""
    if hasattr(st, "iframe"):
        st.iframe(html, height=height)
    else:
        st.components.v1.html(html, height=height, scrolling=False)


def as_csv(dataframe: pd.DataFrame) -> bytes:
    """Convierte un DataFrame a CSV descargable UTF-8-SIG."""
    return dataframe.to_csv(index=False).encode("utf-8-sig")


def metric_card(label: str, value: str | float) -> None:
    """Muestra una métrica destacada."""
    if isinstance(value, float):
        val_str = f"{value:,.1f}".replace(",", "X").replace(".", ",").replace("X", ".")
    elif isinstance(value, int):
        val_str = f"{value:,}".replace(",", ".")
    else:
        val_str = str(value)
    st.metric(label=label, value=val_str)


def render_projects_map(df_projects: pd.DataFrame) -> None:
    """Renderiza el mapa dinámico con marcadores interactivos por tecnología y tipo de iniciativa."""
    map_obj = folium.Map(
        location=[40.15, -3.70],
        zoom_start=6,
        tiles="OpenStreetMap",
        control_scale=True,
    )

    color_map = {
        "Biocombustible / H₂ verde": "green",
        "H₂ verde / Dual-Fuel": "blue",
        "Amoníaco NH₃ / H₂ verde": "purple",
        "H₂ verde / SAF": "orange",
        "Conversión Dual-Fuel GNC": "red",
        "Captura CO₂ Industrial": "darkred",
        "Biogás / Biometano": "darkgreen",
        "e-Metanol / H₂ verde": "cadetblue",
        "I+D Computación Cuántica": "black",
        "SAF / Biocombustible": "lightgreen",
        "Amoníaco NH₃ Logística": "purple",
        "H₂ verde": "blue",
        "Amoníaco NH₃": "purple",
        "e-Fuels / SAF": "orange",
        "Infraestructura H₂": "blue",
        "Biometano": "darkgreen",
        "Conversión Dual-Fuel Marítimo": "red",
        "e-Metanol Logística": "cadetblue",
        "e-Fuels Sintéticos": "orange",
    }

    icon_map = {
        "I+D e Innovación Tecnológica": "atom",
        "Conversión de Flotas y Transporte": "truck",
        "Planta de Producción Industrial": "industry",
    }

    for _, row in df_projects.iterrows():
        inv_text = f"{row['Inversión_MEUR']} M€" if row["Inversión_MEUR"] > 0 else "Por determinar (n.d.)"
        tipo_ini = row.get("Tipo_Iniciativa", "Planta Industrial")
        pet_mit = row.get("Peticion_MITECO", "Petición MITECO")
        fuente_val = str(row.get("Fuente", "")).strip()
        if fuente_val.startswith("http"):
            fuente_html = f'<a href="{fuente_val}" target="_blank">Ver referencia oficial</a>'
        else:
            fuente_html = fuente_val

        popup_html = f"""
        <div style="font-family: sans-serif; width: 250px; line-height: 1.4;">
            <h4 style="margin: 0 0 5px 0; color: #1E3A8A;">{row['Proyecto']}</h4>
            <b>Tipo:</b> <span style="background-color:#E2E8F0; padding:2px 5px; border-radius:3px;">{tipo_ini}</span><br>
            <b>Tecnología:</b> {row['Tecnología']}<br>
            <b>Capacidad:</b> {row['Capacidad']}<br>
            <b>Inversión:</b> {inv_text}<br>
            <b>Estado:</b> {row['Estado']}<br>
            <b>MITECO:</b> {pet_mit.split(':')[0]}<br>
            <hr style="margin:6px 0; border: 0; border-top: 1px solid #ccc;">
            <small><b>Fuente:</b> {fuente_html} ({row['Fecha_consulta']})</small>
        </div>
        """

        icon_name = icon_map.get(tipo_ini, "bolt")
        marker_color = color_map.get(str(row["Tecnología"]).strip(), "cadetblue")

        folium.Marker(
            location=[row["Latitud"], row["Longitud"]],
            popup=folium.Popup(popup_html, max_width=290),
            tooltip=f"{row['Proyecto']} ({tipo_ini})",
            icon=folium.Icon(color=marker_color, icon=icon_name, prefix="fa"),
        ).add_to(map_obj)

    mostrar_html(map_obj._repr_html_(), height=560)


def render_reference_map() -> None:
    """Renderiza mapa de referencia genérico cuando no hay proyectos georreferenciados."""
    map_object = folium.Map(
        location=[40.15, -3.70],
        zoom_start=5,
        tiles="OpenStreetMap",
        control_scale=True,
    )
    folium.Marker(
        location=[40.15, -3.70],
        tooltip="España",
        popup="Ámbito territorial de referencia del proyecto nacional",
        icon=folium.Icon(color="blue", icon="info-sign"),
    ).add_to(map_object)

    mostrar_html(map_object._repr_html_(), height=500)


# --- Cargar datos ---
inventory = load_inventory(INVENTORY_PATH)
projects = load_projects(PROJECTS_PATH, PROJECTS_ALT_PATH)

# --- Interfaz Principal ---
st.title("⚡ España: Transición Energética y Descarbonización")
st.caption(
    "Propuesta técnica ciudadana dirigida al MITECO: mapa georreferenciado, "
    "peticiones estratégicas, I+D cuántica e inventario documental."
)

with st.sidebar:
    st.header("Navegación")
    page = st.radio(
        "Selecciona una sección",
        options=[
            "📊 Resumen Ejecutivo",
            "🗺️ Mapa Interactivo",
            "🏛️ 5 Peticiones MITECO",
            "✉️ Carta MITECO",
            "🎓 Formación Profesional",
            "⚛️ I+D & Programa Cuántico",
            "📑 Documentación Técnica",
            "📐 Metodología & Calidad",
            "⚖️ Aviso Legal & PI",
        ],
        label_visibility="collapsed",
    )
    st.divider()
    st.caption("Estrategia 'España sin petróleo' · 2026")

# --- Secciones ---
if page == "📊 Resumen Ejecutivo":
    st.header("Resumen Ejecutivo")
    st.write(
        "El proyecto plantea reducir la dependencia del petróleo en España (42 % del consumo final "
        "y 32,5 % de emisiones GEI) mediante el despliegue escalonado de combustibles renovables "
        "(H₂ verde, SAF, e-fuels, biogás y amoníaco) y la conversión gradual de flotas existentes."
    )

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        metric_card("Objetivo 2030", "30–40% Reducción")
    with col2:
        metric_card("Objetivo 2040", "70–80% Reducción")
    with col3:
        metric_card("Hoja de Ruta Total", "26.500 M€")
    with col4:
        n_proj = len(projects) if projects is not None else 20
        metric_card("Proyectos Catalogados", f"{n_proj} Proyectos")

    st.subheader("Visualización Estratégica")
    col_g1, col_g2 = st.columns(2)

    with col_g1:
        fases_df = pd.DataFrame([
            {"Fase": "Fase 1: Despliegue (2026–2027)", "Inversión_MEUR": 2500},
            {"Fase": "Fase 2: Escalado (2027–2030)", "Inversión_MEUR": 6000},
            {"Fase": "Fase 3: Madurez (2030–2035)", "Inversión_MEUR": 8000},
            {"Fase": "Fase 4: Autonomía (2035–2040)", "Inversión_MEUR": 10000},
        ])
        fig1 = px.bar(
            fases_df,
            x="Fase",
            y="Inversión_MEUR",
            color="Fase",
            text_auto=True,
            title="Presupuesto Estratégico por Fase (M€)",
            labels={"Inversión_MEUR": "M€"},
        )
        fig1.update_layout(showlegend=False, xaxis_title="", yaxis_title="Millones de €")
        st.plotly_chart(fig1, **_ancho(st.plotly_chart))

    with col_g2:
        prod_df = pd.DataFrame([
            {"Vector": "Amoníaco verde (NH₃)", "Producción_t_ano": 1641236},
            {"Vector": "Biocombustibles", "Producción_t_ano": 750000},
            {"Vector": "Captura CO₂ Industrial", "Producción_t_ano": 500000},
            {"Vector": "Hidrógeno verde (H₂)", "Producción_t_ano": 336508},
            {"Vector": "Biogás / Biometano", "Producción_t_ano": 150000},
            {"Vector": "e-Metanol", "Producción_t_ano": 140000},
            {"Vector": "e-Fuels Sintéticos", "Producción_t_ano": 2000},
        ])
        fig2 = px.bar(
            prod_df,
            x="Producción_t_ano",
            y="Vector",
            orientation="h",
            color="Vector",
            text_auto=True,
            title="Capacidad de Producción por Vector Limpio (t/año)",
            labels={"Producción_t_ano": "t/año", "Vector": ""},
        )
        fig2.update_layout(showlegend=False, yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(fig2, **_ancho(st.plotly_chart))

elif page == "🗺️ Mapa Interactivo":
    st.header("Mapa de Proyectos Energéticos Georreferenciados")
    if projects is not None and not projects.empty:
        st.success(
            f"Se han cargado {len(projects)} proyectos e iniciativas georreferenciadas "
            "en España con su trazabilidad documental."
        )

        col_f1, col_f2, col_f3 = st.columns(3)
        with col_f1:
            tipos_ini = sorted(projects["Tipo_Iniciativa"].unique())
            selected_tipos = st.multiselect("Tipo de Iniciativa", options=tipos_ini, default=tipos_ini)
        with col_f2:
            techs = sorted(projects["Tecnología"].unique())
            selected_techs = st.multiselect("Filtrar por Tecnología", options=techs, default=techs)
        with col_f3:
            peticiones = sorted(projects["Peticion_MITECO"].unique())
            selected_peticiones = st.multiselect("Filtrar por Petición MITECO", options=peticiones, default=peticiones)

        filtered_projects = projects[
            projects["Tipo_Iniciativa"].isin(selected_tipos)
            & projects["Tecnología"].isin(selected_techs)
            & projects["Peticion_MITECO"].isin(selected_peticiones)
        ]

        render_projects_map(filtered_projects)

        st.subheader("Tabla de Proyectos e Iniciativas Filtradas")
        st.dataframe(
            filtered_projects[
                ["Proyecto", "Tipo_Iniciativa", "Tecnología", "Capacidad", "Inversión_MEUR", "Estado", "Fuente", "Peticion_MITECO"]
            ],
            hide_index=True,
            **_ancho(st.dataframe),
        )
        st.download_button(
            "📥 Descargar Catálogo de Proyectos (CSV)",
            data=as_csv(filtered_projects),
            file_name="proyectos_descarbonizacion_filtrados.csv",
            mime="text/csv",
        )
    else:
        st.warning(
            "No se encontró un archivo `proyectos.csv` válido en la raíz del proyecto. "
            "Se muestra el mapa territorial de referencia."
        )
        render_reference_map()

elif page == "🏛️ 5 Peticiones MITECO":
    st.header("🏛️ Las 5 Peticiones Clave al MITECO")
    st.markdown("Propuestas prioritarias dirigidas al Ministerio para la Transición Ecológica y el Reto Demográfico:")

    for pet_id, pet_info in PETICIONES_MITECO.items():
        with st.expander(f"{pet_info['icono']} {pet_id}: {pet_info['titulo']}  |  [{pet_info['badge']}]", expanded=True):
            st.write(f"**Descripción:** {pet_info['descripcion']}")
            st.write("**Proyectos vinculados en el catálogo:**")
            for proj in pet_info["proyectos_relacionados"]:
                st.markdown(f"- ⚡ *{proj}*")

elif page == "✉️ Carta MITECO":
    st.header("✉️ Carta de Presentación al MITECO")
    st.markdown(
        """
        **Destinatario:** Ministerio para la Transición Ecológica y el Reto Demográfico (MITECO)  
        **Asunto:** Propuesta técnica ciudadana: *Estrategia Nacional para la Descarbonización del Transporte mediante Combustibles Renovables y Optimización Computacional*

        ---

        Excelentísima Señora Ministra:

        Me dirijo a usted en calidad de ciudadano comprometido con la transición energética de España
        para presentar una propuesta técnica y documental orientada a reducir la dependencia del petróleo
        importado en el sector del transporte mediante combustibles renovables (hidrógeno verde,
        amoníaco verde, e-fuels, biometano y SAF), conversión transitoria de flotas y herramientas de
        análisis computacional.

        Esta iniciativa recopila y estructura proyectos industriales públicos, trámites administrativos y
        cinco peticiones concretas de política pública (infraestructura crítica, fondo de conversión
        dual-fuel, programa de I+D cuántica a 3 años, marco regulatorio estable y plan de formación
        profesional) para su valoración técnica en el marco de las competencias del Ministerio.

        *Atentamente,*  
        **Lázaro López Paz** (Autor de la propuesta ciudadana)
        """
    )

elif page == "🎓 Formación Profesional":
    st.header("🎓 Petición MITECO 05: Plan Estatal de Formación Profesional")
    st.markdown(
        """
        ### Capacitación Técnica y Capital Humano
        Para ejecutar en plazo las inversiones industriales previstas, la propuesta solicita al MITECO
        y a las administraciones competentes un plan estatal de capacitación intensiva en oficios clave:

        #### Perfiles Profesionales Prioritarios:
        1. **Soldadores Especializados**: Soldadura de alta precisión para canalizaciones y tanques a alta presión (H₂ renovable, amoníaco y e-fuels).
        2. **Tuberos Industriales (Pipefitters)**: Ensamblaje, trazado y mantenimiento de redes complejas de fluidos y gases sintéticos.
        3. **Técnicos de Obra Civil y Montaje**: Construcción especializada de hidrogeneras, biorrefinerías y plantas de electrólisis.

        #### Centros de Referencia y Demandas Industriales:
        * **Centro de Desarrollo de Puertollano**: Polo de innovación y formación práctica en tecnologías de hidrógeno.
        * **Demandas del Sector**: Necesidades de personal cualificado asociadas a polos industriales como Huelva, Muskiz, Castellón y el Valle Andaluz.
        """
    )

elif page == "⚛️ I+D & Programa Cuántico":
    st.header("⚛️ Petición MITECO 03: Programa Cuántico de I+D (100 M€)")
    st.markdown(
        """
        ### Computación Cuántica Híbrida Aplicada a la Transición Energética
        Propuesta de programa de investigación a **3 años (100 M€)** en consorcio público-privado
        (candidatos propuestos: IBM, NTT DATA, IDENER, ICIQ y MITECO) para abordar dos retos científicos:
        1. **Simulación molecular (VQE / QPE):** Búsqueda de catalizadores más eficientes para síntesis de *e-fuels* y amoníaco verde.
        2. **Optimización logística (QAOA):** Planificación de redes de transporte y almacenamiento de hidrógeno.

        #### Estado Real y Rigor Científico:
        * **Software actual (`[HECHO]`):** La aplicación web actual opera al 100 % en ordenadores clásicos.
        * **Año 1 (`[SIMULADOR CLÁSICO]`):** Validación de algoritmos en simuladores locales (como el prototipo `qaoa_simulador_ano1.py` incluido en el repositorio).
        * **Año 2–3 (`[HIPÓTESIS / I+D]`):** Ejecución progresiva en procesadores cuánticos reales en la nube (IBM QPU) y validación en laboratorio antes de su transferencia industrial. Las mejoras de eficiencia (15–22 % en *e-fuels*) son objetivos de investigación pendientes de demostración experimental.
        """
    )

elif page == "📑 Documentación Técnica":
    st.header("📑 Documentación Técnica e Inventario")
    st.write("Inventario de entregables y documentos técnicos del repositorio:")

    if not inventory.empty:
        col_i1, col_i2 = st.columns([2, 1])
        with col_i1:
            search_txt = st.text_input("Buscar en el inventario", "")
        with col_i2:
            formatos = sorted(inventory["Formato"].astype(str).unique())
            sel_fmt = st.multiselect("Formato", options=formatos, default=formatos)

        filtered_inv = inventory[inventory["Formato"].astype(str).isin(sel_fmt)]
        if search_txt.strip():
            mask = (
                filtered_inv["Archivo"].astype(str).str.contains(search_txt, case=False, na=False)
                | filtered_inv["Uso"].astype(str).str.contains(search_txt, case=False, na=False)
            )
            filtered_inv = filtered_inv[mask]

        st.dataframe(filtered_inv, hide_index=True, **_ancho(st.dataframe))
        st.download_button(
            "📥 Descargar Inventario Filtrado (CSV)",
            data=as_csv(filtered_inv),
            file_name="inventario_filtrado.csv",
            mime="text/csv",
        )

    st.subheader("Módulos Complementarios del Repositorio")
    st.markdown(
        """
        * **`qaoa_simulador_ano1.py`**: Prototipo reproducible en Python (NumPy + SciPy) del algoritmo QAOA sobre 4 nodos reales de `proyectos.csv` en modo simulador clásico.
        * **`lora_agscore_pipeline.py`**: Cadena secuencial de agentes para lectura offline de caché Eurostat (`AGs-Core`), auditoría de fuentes y configuración `PEFT/LoRA` en `dry_run=True`.
        """
    )

elif page == "📐 Metodología & Calidad":
    st.header("📐 Metodología y Principios de Calidad")
    st.markdown(
        """
        ### Esquema Obligatorio para Incorporación de Proyectos
        Para que un proyecto energético sea representado en el mapa oficial, cada registro debe cumplir este esquema validado:

        | Columna | Tipo de Dato | Descripción y Uso |
        | :--- | :--- | :--- |
        | **Proyecto** | Texto | Nombre oficial de la instalación o iniciativa |
        | **Latitud** | Número | Coordenada WGS84 validada |
        | **Longitud** | Número | Coordenada WGS84 validada |
        | **Tecnología** | Texto | Ej. H₂ verde, SAF, Biogás, Dual-Fuel |
        | **Capacidad** | Texto | Cantidad, unidad y frecuencia (t/año, MW) |
        | **Inversión_MEUR** | Número | Inversión expresada en M€ |
        | **Estado** | Texto | Fase administrativa u operativa |
        | **Fuente** | URL / Ref | Enlace primario o documento público de verificación |
        | **Fecha_consulta** | Fecha ISO | Comprobación de la validez del dato (AAAA-MM-DD) |
        """
    )

elif page == "⚖️ Aviso Legal & PI":
    st.header("⚖️ Aviso Legal, Propiedad Intelectual y Cumplimiento Normativo")
    st.markdown(
        """
        ### 1. Naturaleza del Proyecto y Autoría
        * **Carácter del Dossier**: Este proyecto es una propuesta técnica y estratégica de carácter ciudadano dirigida al Ministerio para la Transición Ecológica y el Reto Demográfico (MITECO). **No constituye una comunicación oficial, acto administrativo ni publicación gubernamental del Gobierno de España.**
        * **Autoría**: Iniciativa formulada por **Lázaro López Paz** (El Prat de Llobregat, Barcelona).

        ### 2. Uso Nominativo de Marcas y Propiedad Industrial
        * **Protección de Marcas**: Todas las marcas registradas, nombres comerciales, logotipos y denominaciones sociales mencionadas en esta plataforma y en su documentación (incluyendo, entre otras, **IBM®**, **NTT DATA®**, **IDENER**, **ICIQ**, **Moeve®**, **Petronor®**, **BP®** y **Repsol®**) pertenecen de manera exclusiva a sus respectivos titulares.
        * **Uso Informativo y Referencial**: Las citas a dichas entidades se realizan en estricta conformidad con el **uso nominativo de marcas con fines informativos y de propuesta institucional**, al amparo del **Artículo 37 de la Ley de Marcas 17/2001** de España y del **Reglamento (UE) 2017/1001** del Parlamento Europeo y del Consejo.
        * **Inexistencia de Vinculación Oficial**: La inclusión de estas entidades en las propuestas de consorcio de I+D responde a su condición de actores clave e instituciones candidatas para futuras convocatorias públicas, **sin que ello implique patrocinio, representación comercial ni asociación directa** con la presente aplicación.

        ### 3. Licencia de Código Abierto
        * **Software**: El código fuente de esta aplicación, las herramientas de geolocalización y los scripts de prueba asociados se distribuyen gratuitamente bajo la **Licencia MIT (MIT License)**.

        ### 4. Fuentes de Datos
        * **Datos Públicos**: Los registros del catálogo de proyectos georreferenciados proceden de comunicados corporativos, boletines oficiales y documentos públicos verificables.
        """
    )
