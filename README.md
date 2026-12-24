# espana-sin-petroleo

España sin petróleo: hoja de ruta y gemelo digital de descarbonización.

> **Aviso Legal y Neutralidad:** Propuesta técnica ciudadana dirigida al Ministerio para la Transición Ecológica y el Reto Demográfico (MITECO). No constituye una comunicación oficial, acto administrativo ni publicación gubernamental del Gobierno de España.

**Autor:** Lázaro López Paz · **Licencia:** MIT (ver `LICENSE`)

## Autoría

- **Autor:** Lázaro López Paz, El Prat de Llobregat, Barcelona, España
- **ORCID:** [0000-0001-8601-1963](https://orcid.org/0000-0001-8601-1963)
- Elaborado con asistencia de inteligencia artificial
- Sin afiliaciones institucionales

## Estado

Proyecto en desarrollo / documentación. No afirmar validación experimental salvo que el código o los informes del propio repositorio lo demuestren. El módulo de I+D cuántica (`qaoa_simulador_ano1.py`) opera en **modo simulador clásico (Año 1)** sin conexión a hardware cuántico real (QPU).

## Contenido (raíz)

```text
app_estrategia.py             App Streamlit de 9 secciones (resumen, mapa, peticiones, carta, formación, I+D, documentación, metodología, aviso legal)
proyectos.csv                 Catálogo de 20 proyectos e iniciativas georreferenciadas con fuente y fecha de consulta
data/eurostat_es.json         Series Eurostat España (petróleo, total, dependencia importadora)
data/table_20260925.csv       Inventario documental que muestra la app
data/parametros_simbolicos.csv Parámetros simbólicos del auditor multiescala
data/auditor_config.json      Configuración del auditor pre-commit
DATOS_PENDIENTES.md           Datos de escenario pendientes
datos_pendientes.yaml         Valores pendientes (campo `valor`)
docs/                         Documento fuente original de la app y dependencias originales
eurostat_es/                  Módulo de datos Eurostat y trayectoria de reducción
lora_agscore_pipeline.py      Prototipo de agentes (caché Eurostat, auditoría de fuentes, configuración LoRA en dry-run)
qaoa_simulador_ano1.py        Prototipo QAOA p=1 en simulador clásico (NumPy + SciPy), sin hardware cuántico
proyecto_espana_unificado.txt Archivo unificado original (truncado al final en la importación)
src/bots/repo_auditor.py      Auditor pre-commit multiescala
tests/                        Tests (pytest) y smoke test de la app
web/visor_3d.html             Visor 3D PBR adaptable (Three.js)
CITATION.cff                  Cómo citar
LICENSE                       Licencia MIT
requirements.txt              Dependencias
```

## Instalación

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
```

## Uso

App Streamlit:

```bash
streamlit run app_estrategia.py
```

Módulo Eurostat (lanza `PENDIENTE: falta dato ...` mientras `datos_pendientes.yaml` esté vacío):

```bash
python3 -c "import eurostat_es as e; print(e.cuota_petroleo(e.leer(), '2024'))"
```

Prototipos:

```bash
python3 qaoa_simulador_ano1.py
python3 lora_agscore_pipeline.py
```

Visor 3D (necesita conexión para cargar Three.js desde jsDelivr):

```bash
python3 -m http.server 8000
# abrir http://127.0.0.1:8000/web/visor_3d.html
```

## Tests y auditoría

```bash
python3 -m pytest -q
python3 tests/smoke_app_streamlit.py
python3 src/bots/repo_auditor.py
```

## Pendiente

- Entregables binarios (PDF, PPTX, MP4, PNG) que siguen solo en Google Drive.
- `proyecto_espana_unificado.txt` termina truncado en el bloque README; falta el original completo.
- Dos iniciativas de `proyectos.csv` («Fondo Dual-Fuel Conversión Flotas Diésel» y «Programa Cuántico MITECO - Madrid») son propuestas ciudadanas sin URL primaria.

## Licencia y Uso Nominativo de Marcas

- **Licencia:** Ver archivo `LICENSE` en la raíz. Documentación bajo CC BY 4.0 cuando aplique; código bajo licencia MIT, salvo indicación contraria.
- **Marcas registradas:** Las marcas comerciales, denominaciones sociales y entidades citadas en la documentación o datos del proyecto (incluyendo, entre otras, **IBM®**, **NTT DATA®**, **IDENER**, **ICIQ**, **Moeve®**, **Petronor®**, **BP®** y **Repsol®**) pertenecen a sus respectivos titulares y se mencionan bajo **uso nominativo con fines estrictamente informativos y de propuesta técnica** (art. 37 de la Ley de Marcas 17/2001 y Reglamento (UE) 2017/1001), sin patrocinio, representación ni vinculación comercial o institucional.
