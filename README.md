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
app_estrategia.py
data/
DATOS_PENDIENTES.md
datos_pendientes.yaml
docs/
eurostat_es/
LICENSE
proyecto_espana_unificado.txt
README.md
REFERENCIAS.md
requirements.txt
src/
tests/
web/
```

## Instalación

```bash
pip install -r requirements.txt
```

## Uso

Archivos Python principales (revisar cada uno antes de ejecutar):
- `app_estrategia.py`
- `eurostat_es/__init__.py`
- `eurostat_es/pendientes.py`
- `src/bots/repo_auditor.py`
- `tests/conftest.py`
- `tests/test_eurostat_es.py`

## Licencia y Uso Nominativo de Marcas

- **Licencia:** Ver archivo `LICENSE` en la raíz. Documentación bajo CC BY 4.0 cuando aplique; código bajo licencia MIT, salvo indicación contraria.
- **Marcas registradas:** Las marcas comerciales, denominaciones sociales y entidades citadas en la documentación o datos del proyecto (incluyendo, entre otras, **IBM®**, **NTT DATA®**, **IDENER**, **ICIQ**, **Moeve®**, **Petronor®**, **BP®** y **Repsol®**) pertenecen a sus respectivos titulares y se mencionan bajo **uso nominativo con fines estrictamente informativos y de propuesta técnica** (art. 37 de la Ley de Marcas 17/2001 y Reglamento (UE) 2017/1001), sin patrocinio, representación ni vinculación comercial o institucional.
