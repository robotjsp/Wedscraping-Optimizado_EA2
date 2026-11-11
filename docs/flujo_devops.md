# Flujo de trabajo DevOps

## 1. Modelo de ramas
```mermaid
gitGraph
   commit id: "README inicial"
   branch develop
   checkout develop
   branch feature/limpieza-datos
   commit id: "feat: limpieza"
   checkout develop
   merge feature/limpieza-datos id: "PR #1"
   branch feature/ci-cd
   commit id: "ci: pipeline CI"
   commit id: "cd: GitHub Pages"
   checkout develop
   merge feature/ci-cd id: "PR #2"
   branch feature/parser-amazon
   commit id: "feat: parser"
   commit id: "feat: descarga"
   checkout develop
   merge feature/parser-amazon id: "PR #3"
   branch feature/analisis-tablero
   commit id: "feat: análisis"
   commit id: "feat: tablero"
   checkout develop
   merge feature/analisis-tablero id: "PR #4"
   branch docs/flujo-devops
   commit id: "docs: flujo"
   checkout develop
   merge docs/flujo-devops id: "PR #5"
   checkout main
   merge develop id: "PR #6 release v1.0.0" tag: "v1.0.0"
```

| Rama | Para qué sirve |
|---|---|
| `main` | Producción: lo que está publicado en GitHub Pages. Solo recibe cambios desde `develop` por pull request. |
| `develop` | Integración: aquí se juntan las funcionalidades terminadas y probadas. |
| `feature/*`, `docs/*` | Una rama por funcionalidad. Nace de `develop` y vuelve a `develop` por pull request. |

**Mensajes de commit** (convención *Conventional Commits*): `feat:` funcionalidad nueva, `fix:` corrección, `ci:`/`cd:` pipelines, `docs:` documentación, `test:` pruebas.

## 2. Pipeline CI/CD
```mermaid
flowchart LR
    A[git push / pull request] --> B[CI: checkout + Python 3.10-3.12]
    B --> C[ruff: estilo]
    C --> D[pytest: 30 pruebas + cobertura >= 70%]
    D -->|falla| X[PR bloqueado: se corrige y se vuelve a subir]
    D -->|pasa| E[Merge del PR]
    E -->|merge en main| F[CD: pytest otra vez]
    F --> G[Genera tablero site/index.html]
    G --> H[Despliega en GitHub Pages]
```

1. **Integración continua (CI):** cada `push` y cada pull request dispara `ci.yml`. Si una prueba falla, el PR muestra una ❌ y no se fusiona.
2. **Entrega/despliegue continuo (CD):** cuando un PR se fusiona en `main`, `cd.yml` vuelve a probar, genera el tablero con los datos de `data/` y lo publica en GitHub Pages. El pie de página del tablero muestra el commit desplegado.
3. **Scraping manual:** `scraping.yml` permite intentar un scraping en vivo desde GitHub. Amazon suele bloquear los servidores de GitHub, por eso el resultado se guarda como artefacto para revisarlo, y no reemplaza los datos automáticamente.

## 3. Pruebas automatizadas
| Archivo | Qué prueba |
|---|---|
| `tests/test_limpieza.py` | Conversión de precios, estrellas y cantidades; cálculo del descuento y del enlace |
| `tests/test_parser.py` | Lectura del HTML con una página de muestra, detección de CAPTCHA y descarga simulada (sin internet) |
| `tests/test_analisis_reporte.py` | Filtro JBL + 520 (ya no incluye el Sony WH-CH520), indicadores con los datos reales y generación del tablero |
