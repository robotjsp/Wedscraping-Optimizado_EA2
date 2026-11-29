# Tablero JBL Tune 520BT: web scraping con CI/CD en GitHub Actions

[![CI](https://github.com/robotjsp/Wedscraping-Optimizado_EA2/actions/workflows/ci.yml/badge.svg)](https://github.com/robotjsp/Wedscraping-Optimizado_EA2/actions/workflows/ci.yml)
[![CD](https://github.com/robotjsp/Wedscraping-Optimizado_EA2/actions/workflows/cd.yml/badge.svg)](https://github.com/robotjsp/Wedscraping-Optimizado_EA2/actions/workflows/cd.yml)
[![Scraping programado](https://github.com/robotjsp/Wedscraping-Optimizado_EA2/actions/workflows/scraping_programado.yml/badge.svg)](https://github.com/robotjsp/Wedscraping-Optimizado_EA2/actions/workflows/scraping_programado.yml)

**Aplicación publicada:** https://robotjsp.github.io/Wedscraping-Optimizado_EA2/
**Estado del servicio (JSON):** https://robotjsp.github.io/Wedscraping-Optimizado_EA2/api/resumen.json

Asignatura **Programación para Análisis de Datos** · IU Digital de Antioquia
Autor: **Josue Sanmartín Polo** · Docente: **Andrés Felipe Palacio**

---

## Contenido
1. [Introducción](#1-introducción)
2. [Estructura del proyecto](#2-estructura-del-proyecto)
3. [Instalación](#3-instalación)
4. [Uso](#4-uso)
5. [Configuración (variables de entorno)](#5-configuración-variables-de-entorno)
6. [Automatización con GitHub Actions](#6-automatización-con-github-actions)
7. [Despliegue](#7-despliegue)
8. [Pruebas](#8-pruebas)
9. [Relación con el código de referencia del docente](#9-relación-con-el-código-de-referencia-del-docente)
10. [Nota ética](#10-nota-ética)

---

## 1. Introducción
Este proyecto une las tres evidencias del curso:

| Evidencia | Qué se hizo |
|---|---|
| **1. Extracción de datos** | Web scraping de la búsqueda "JBL Tune 520BT" en Amazon con BeautifulSoup, Selenium y Scrapy (cuaderno en `notebooks/`). |
| **2. Control de versiones** | El scraper se convirtió en un paquete de Python con pruebas, ramas, pull requests y un pipeline de CI/CD. |
| **3. Automatización y despliegue** | Aplicación web (tablero interactivo), scraping programado cada semana, registro (log) con auditoría HTTP, imagen de Docker y despliegue continuo en GitHub Pages. |

**La aplicación web** muestra:
- los indicadores del artículo (precio mínimo, promedio y máximo, y calificación);
- un gráfico de precios;
- un explorador de productos con buscador, filtro y orden;
- el historial de cada ejecución automática del pipeline.

## 2. Estructura del proyecto
```
├── src/scraper/
│   ├── config.py          # Lee la configuración de variables de entorno
│   ├── registro.py        # Registro (log) en logs/pipeline.log
│   ├── descarga.py        # Descarga con requests + auditoría de códigos HTTP
│   ├── parser_bs4.py      # Lectura del HTML de Amazon con BeautifulSoup
│   ├── limpieza.py        # Texto -> números (precios, estrellas, cantidades)
│   ├── analisis.py        # Filtro del artículo (JBL + 520) e indicadores
│   ├── pipeline.py        # Fecha límite -> descarga -> extracción -> datos + historial
│   └── reporte.py         # Genera la aplicación web (site/)
├── scripts/ejecutar_scraping.py   # Ejecuta el pipeline desde la terminal
├── data/
│   ├── resultados_amazon.csv      # Últimos datos buenos
│   └── historial_ejecuciones.csv  # Una fila por cada ejecución del pipeline
├── tests/                 # 55 pruebas con pytest (no usan internet)
├── .github/workflows/     # ci.yml, cd.yml, scraping_programado.yml
├── Dockerfile             # Imagen de producción del tablero
├── .env.example           # Variables de entorno disponibles
├── notebooks/             # Cuadernos de las Evidencias 1 y 3 (Colab)
└── docs/                  # AUTOMATIZACION.md, DESPLIEGUE.md, GUIA_GIT.md
```

## 3. Instalación
Requisitos: Python 3.10 o superior y Git. Docker es opcional.

**Mac / Linux**
```bash
git clone https://github.com/robotjsp/Wedscraping-Optimizado_EA2.git
cd Wedscraping-Optimizado_EA2
python3 -m venv .venv && source .venv/bin/activate     # Entorno virtual
pip install -r requirements-dev.txt                    # Librerías
```

**Windows (PowerShell)**
```powershell
git clone https://github.com/robotjsp/Wedscraping-Optimizado_EA2.git
cd Wedscraping-Optimizado_EA2
python -m venv .venv; .venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
```

**Google Colab:** abre `notebooks/SanmartinPolo_Josue_Actividad_EA3.ipynb` y ejecuta las celdas en orden.

## 4. Uso
| Tarea | Comando (Mac/Linux) |
|---|---|
| Correr las pruebas | `pytest` |
| Revisar el estilo | `ruff check .` |
| Ejecutar el scraping (pipeline completo) | `PYTHONPATH=src python scripts/ejecutar_scraping.py` |
| Generar la aplicación web | `PYTHONPATH=src python -m scraper.reporte` |
| Ver la aplicación | `open site/index.html` (Windows: `start site\index.html`) |
| Ver el registro | `cat logs/pipeline.log` |
| Ejecutar con Docker | `docker build -t tablero-jbl . && docker run --rm -p 8000:8000 tablero-jbl` → http://localhost:8000 |

En PowerShell, `PYTHONPATH=src ...` se escribe `$env:PYTHONPATH="src"; python ...`.

Ejemplo del registro (`logs/pipeline.log`):
```
2026-11-26 00:01:12 [INFO] Inicio del pipeline: producto='JBL Tune 520BT', origen=GitHub Actions
2026-11-26 00:01:16 [WARNING] HTTP 503 - Amazon bloqueó la petición (https://www.amazon.com/s?k=JBL+Tune+520BT)
2026-11-26 00:01:16 [WARNING] Estado 'bloqueado': se conservan los datos anteriores.
```

## 5. Configuración (variables de entorno)
El código no tiene valores "quemados": todo se lee en `src/scraper/config.py`. Si una variable no existe, se usa el valor por defecto. La lista completa está en `.env.example`.

| Variable | Por defecto | Para qué sirve |
|---|---|---|
| `PRODUCTO` | `JBL Tune 520BT` | Texto que se busca en Amazon |
| `MARCA` / `MODELO` | `JBL` / `520` | Filtro del artículo (evita que se cuele el Sony WH-CH520) |
| `FECHA_LIMITE` | `2026-12-09` | Después de esta fecha el scraping programado no se ejecuta |
| `RUTA_DATOS` | `data/resultados_amazon.csv` | Datos del último scraping exitoso |
| `RUTA_HISTORIAL` | `data/historial_ejecuciones.csv` | Historial de ejecuciones |
| `RUTA_LOG` | `logs/pipeline.log` | Archivo de registro |
| `PAUSA_SEGUNDOS` | `2` | Pausa entre la portada y la búsqueda |
| `ORIGEN` | `local` | Dónde corre: local, Colab, GitHub Actions, Docker |

**En GitHub:** ve a *Settings → Secrets and variables → Actions → Variables* y crea, si quieres cambiarlas, `PRODUCTO` y `FECHA_LIMITE`. **No se necesita ningún secreto:** el workflow usa el `GITHUB_TOKEN` automático, con permisos mínimos.

## 6. Automatización con GitHub Actions
| Workflow | Cuándo corre | Qué hace |
|---|---|---|
| **CI** (`ci.yml`) | En cada `push` y en cada pull request a `develop`/`main` | ruff + 55 pruebas con pytest en Python 3.10, 3.11 y 3.12, con cobertura mínima de 80 % |
| **CD** (`cd.yml`) | Cada fusión en `main`, o lanzado por el scraping programado | Pruebas → imagen de Docker y prueba de humo → genera el sitio → publica en GitHub Pages → verifica el enlace |
| **Scraping programado** (`scraping_programado.yml`) | Cada miércoles a las 7:00 p. m. de Colombia (`cron: "0 0 * * 4"`), hasta el 9-dic-2026, o con el botón *Run workflow* | Valida la fecha límite → ejecuta el pipeline → guarda el log como artefacto → hace commit de `data/` → relanza el CD |

```mermaid
flowchart LR
    A[push / PR] --> CI[CI: ruff + pytest x3]
    CI -->|merge en main| CD
    R[cron miércoles 7 p. m.] --> S[Scraping programado]
    S --> L[logs/pipeline.log + historial]
    S -->|commit data/| D[gh workflow run cd.yml]
    D --> CD[CD: pruebas -> Docker -> sitio]
    CD --> P[GitHub Pages]
```

La explicación paso a paso de cada workflow está en [`docs/AUTOMATIZACION.md`](docs/AUTOMATIZACION.md).

## 7. Despliegue
- **Producción: GitHub Pages.** Es un hosting en la nube gratuito y con HTTPS. Se activa una vez en *Settings → Pages → Source: GitHub Actions*. A partir de ahí, cada fusión en `main` publica la aplicación.
- **Contenedor: Docker.** El `Dockerfile` genera el sitio y lo sirve en el puerto 8000. El CD construye la imagen y la prueba en cada despliegue. Sirve para correr la aplicación en cualquier servidor o nube que acepte contenedores.

La guía completa, con la configuración, las variables, las verificaciones y la solución de problemas, está en [`docs/DESPLIEGUE.md`](docs/DESPLIEGUE.md).

## 8. Pruebas
| Archivo | Qué prueba |
|---|---|
| `test_limpieza.py` | Conversión de precios, estrellas y cantidades |
| `test_parser.py` | Lectura del HTML de muestra y detección de CAPTCHA |
| `test_analisis_reporte.py` | Filtro JBL + 520 e indicadores con los datos de la Evidencia 1 |
| `test_config_registro.py` | Variables de entorno y archivo de registro |
| `test_pipeline.py` | Auditoría HTTP (200, 403, 404, 429, 5xx, sin conexión), fecha límite, bloqueo e historial |
| `test_tablero.py` | Aplicación web, `api/resumen.json` y protección contra textos maliciosos |

Las pruebas usan copias fijas en `tests/fixtures/`. Así no fallan cuando el scraping programado actualiza `data/`.

## 9. Relación con el código de referencia del docente
Se tomó como referencia el repositorio [`andrespalacio-IUD123/webscraping2026`](https://github.com/andrespalacio-IUD123/webscraping2026). Se adoptaron sus ideas y se ajustaron algunos detalles:

| Idea del código de referencia | Cómo se aplicó aquí |
|---|---|
| Registro en `logs/pipeline.log` con auditoría de códigos HTTP | `registro.py` + `auditar_codigo()`, con pruebas para cada código |
| Scraping semanal los miércoles con fecha límite del 9-dic-2026 | `cron: "0 0 * * 4"`: el cron `0 19 * * 3` corresponde a las 2:00 p. m. de Colombia, no a las 7:00 p. m. Pasado el plazo, el flujo se salta sin marcarse en rojo |
| El workflow programado hace commit de los datos | Además ejecuta el scraping y regenera el tablero, que en la referencia no se llamaban |
| Empaquetado en Docker (`scraping_ci.yml`) | Ese archivo no tiene `on:` ni `jobs:` y no hay `Dockerfile`. Aquí la imagen y su prueba de humo están dentro de `cd.yml` |
| Token personal (`PAT_TOKEN`) para hacer push | Se usa el `GITHUB_TOKEN` automático con `permissions: contents: write`: no hay que crear ni guardar tokens |
| Pruebas con pytest en el CI | Las pruebas de referencia dependen de una URL de ejemplo y de un CSV que no se genera. Aquí usan archivos de muestra y no dependen de internet |
| Tablero BI con Chart.js y buscador | El tablero se genera desde el CSV. Usa `textContent` en lugar de `innerHTML` y fija la versión de Chart.js. En la referencia, `\${...}` dentro del template literal mostraba el texto literal en la tabla |

## 10. Nota ética
Proyecto académico. Se hace una consulta por semana, con pausas. No se evaden CAPTCHAs: si Amazon bloquea, el pipeline lo registra y conserva los datos anteriores. No se recogen datos personales.
