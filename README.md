# espana-sin-petroleo

España sin petróleo: hoja de ruta y gemelo digital de descarbonización.

## Autoría

- **Autor:** Lázaro López Paz, El Prat de Llobregat, Barcelona, España
- **ORCID:** [0000-0001-8601-1963](https://orcid.org/0000-0001-8601-1963)
- Elaborado con asistencia de inteligencia artificial
- Sin afiliaciones institucionales

## Estado

Proyecto en desarrollo. Las cifras de proyectos industriales de `app_estrategia.py` proceden del borrador original y no tienen fuente primaria enlazada en el repositorio: se muestran como datos del borrador pendientes de verificación. Las series de Eurostat de `data/eurostat_es.json` sí están descargadas de la API pública (ver `REFERENCIAS.md`). Los datos de escenario que faltan están marcados como pendientes en `DATOS_PENDIENTES.md`.

## Contenido

```
app_estrategia.py             App Streamlit: dashboard con filtros, mapa, documentación y carta MITECO
data/eurostat_es.json         Series Eurostat España (petróleo, total, dependencia importadora)
data/table_20260925.csv       Inventario documental que muestra la app
data/parametros_simbolicos.csv Parámetros simbólicos del auditor multiescala
data/auditor_config.json      Configuración del auditor pre-commit
DATOS_PENDIENTES.md           Datos de escenario pendientes
datos_pendientes.yaml         Valores pendientes (campo `valor`)
docs/                         Documento fuente de la app y dependencias originales
eurostat_es/                  Módulo de datos Eurostat y trayectoria de reducción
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
- Verificación con fuente primaria de las cifras y coordenadas de los proyectos del borrador.

## Licencia

Código bajo licencia MIT (ver `LICENSE`), copyright Lázaro López Paz. Documentación bajo CC BY 4.0.

## Origen

Importado desde Google Drive (`_CANONICO_2026-09-13`): carpeta https://drive.google.com/drive/folders/1apLiGHng0INnEFXyOuuqtsBEkvOMgJIl
