# Scraper de Amazon: audífonos JBL Tune 520BT

[![CI](https://github.com/TU_USUARIO/amazon-scraper-jbl/actions/workflows/ci.yml/badge.svg)](https://github.com/TU_USUARIO/amazon-scraper-jbl/actions/workflows/ci.yml)
[![CD](https://github.com/TU_USUARIO/amazon-scraper-jbl/actions/workflows/cd.yml/badge.svg)](https://github.com/TU_USUARIO/amazon-scraper-jbl/actions/workflows/cd.yml)

**Tablero publicado:** https://TU_USUARIO.github.io/amazon-scraper-jbl/

Proyecto de la asignatura **Programación para Análisis de Datos** (IU Digital de Antioquia).
Autor: **Josue Sanmartín Polo** · Docente: **Andrés Felipe Palacio**

- **Evidencia 1:** web scraping de Amazon con BeautifulSoup, Selenium y Scrapy (ver `notebooks/`).
- **Evidencia 2 (este repositorio):** el scraper convertido en un proyecto de software con control de versiones en Git/GitHub, pruebas automatizadas y un pipeline de CI/CD en GitHub Actions que publica un tablero en GitHub Pages.

## ¿Qué hace?
1. Descarga la búsqueda "JBL Tune 520BT" de amazon.com (`requests`).
2. Lee cada resultado con **BeautifulSoup**: ASIN, título, precio, descuento, calificación, número de calificaciones, compras del mes, Prime, envío gratis y anuncio patrocinado.
3. Limpia los textos y los convierte en números (`"$1,249.99"` → `1249.99`, `"(6.6K)"` → `6600`).
4. Filtra el artículo (título con **JBL** y **520**) y calcula indicadores de precio y reputación.
5. Genera un **tablero web** que GitHub Actions publica automáticamente en GitHub Pages.

## Estructura
```
amazon-scraper-jbl/
├── src/scraper/
│   ├── limpieza.py       # Texto -> números (precios, estrellas, cantidades)
│   ├── parser_bs4.py     # Lectura del HTML de Amazon con BeautifulSoup
│   ├── descarga.py       # Descarga con requests (sesión + cookies)
│   ├── analisis.py       # Filtro del artículo e indicadores
│   └── reporte.py        # Genera el tablero web (site/index.html)
├── tests/                # Pruebas automatizadas con pytest (no usan internet)
├── data/                 # Resultados de la Evidencia 1 (CSV)
├── scripts/              # Scraping en vivo desde la terminal
├── notebooks/            # Cuaderno de la Evidencia 1 (BeautifulSoup, Selenium, Scrapy)
├── docs/                 # Flujo DevOps y guía de Git
└── .github/workflows/    # Pipelines de GitHub Actions (CI, CD y scraping manual)
```

## Cómo ejecutarlo en tu computador
```bash
pip install -r requirements-dev.txt                 # Instala las librerías
pytest                                              # Corre las pruebas
ruff check .                                        # Revisa el estilo del código
PYTHONPATH=src python -m scraper.reporte            # Genera el tablero en site/index.html
python scripts/ejecutar_scraping.py                 # Scraping en vivo (Amazon puede bloquearlo)
```
En Windows (PowerShell), en lugar de `PYTHONPATH=src ...` usa: `$env:PYTHONPATH="src"; python -m scraper.reporte`.

## Flujo DevOps
| Pipeline | Cuándo corre | Qué hace |
|---|---|---|
| **CI** (`ci.yml`) | En cada `push` y en cada pull request a `develop` o `main` | Instala dependencias, revisa estilo con **ruff** y corre **pytest** con cobertura mínima de 70 % en Python 3.10, 3.11 y 3.12 |
| **CD** (`cd.yml`) | Cuando se fusiona algo en `main` | Vuelve a probar; si todo pasa, genera el tablero y lo **despliega en GitHub Pages** |
| **Scraping manual** (`scraping.yml`) | A mano, desde la pestaña *Actions* | Intenta un scraping en vivo y guarda el CSV como artefacto |

Ramas: `main` (producción, lo que está publicado) ← `develop` (integración) ← `feature/*` (cada funcionalidad).
Cada cambio entra por **pull request**, y solo se fusiona si el CI está en verde. Detalle en [`docs/flujo_devops.md`](docs/flujo_devops.md).

## Datos
`data/resultados_amazon.csv` contiene los 12 resultados de BeautifulSoup que mostró la ejecución del cuaderno de la Evidencia 1 (28 de octubre de 2026, en vivo). Los títulos están recortados tal como aparecían en esa salida.

## Nota ética
Proyecto académico. Se consulta muy poco a Amazon, con pausas; no se evaden CAPTCHAs ni se recogen datos personales. Las pruebas automáticas usan una página de muestra guardada, así que el pipeline no hace peticiones a Amazon.
