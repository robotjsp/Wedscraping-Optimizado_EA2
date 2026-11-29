# Guía de Git y GitHub: versión 2.0.0 (Evidencia 3)

Comandos para llevar el proyecto a la versión 2.0.0 en el repositorio `robotjsp/Wedscraping-Optimizado_EA2`, con ramas y pull requests. Están escritos para la **terminal de VS Code en Mac**: los mismos comandos sirven en Git Bash de Windows.

**Flujo de ramas:** `feature/*` → pull request → `develop` → pull request de release → `main` → despliegue automático.

**Convención de commits** (Conventional Commits): `feat:` funcionalidad, `test:` pruebas, `ci:`/`cd:` pipelines, `build:` Docker, `docs:` documentación, `auto(data):` commits del robot.

---

## Paso 0. Preparar
1. Descomprime `Wedscraping-Optimizado_EA3.zip` en **Descargas**. Queda la carpeta `~/Downloads/proyecto-ea3`.
2. En VS Code abre la carpeta de **tu repositorio**, la que ya está conectada con GitHub, y abre la terminal con **Ctrl + `**.
3. Actualiza `main`, crea `develop` y copia la versión nueva encima, sin tocar la carpeta `.git`:
```bash
git checkout main
git pull
git checkout -B develop                               # Crea (o reinicia) la rama de integración desde main
git push -u origin develop
rsync -a --exclude .git ~/Downloads/proyecto-ea3/ ./  # Copia todos los archivos nuevos, incluidos los ocultos
git status                                            # Verás archivos modificados y nuevos (todavía sin commit)
```

## Cómo se hace cada pull request (pasos 1 a 5)
Después de cada `git push -u origin <rama>`:
1. En GitHub haz clic en **Compare & pull request** y revisa que diga **base: develop**.
2. Pon el título indicado y haz clic en **Create pull request**.
3. Espera el ✅ de **CI** (1 a 2 minutos). Si sale ❌, entra a *Details* para ver el error.
4. Haz clic en **Merge pull request** → **Confirm merge**.
5. En la terminal, actualiza `develop`:
```bash
git checkout develop
git pull
```

## Paso 1. PR #1: pruebas e integración continua
```bash
git checkout -b feature/pruebas-ci
git rm --cached --ignore-unmatch src/.DS_Store                     # Quita el archivo de sistema del Mac
git add .gitignore pyproject.toml requirements-dev.txt tests/test_limpieza.py tests/test_parser.py tests/test_analisis_reporte.py tests/fixtures/amazon_busqueda_muestra.html tests/fixtures/resultados_ea1.csv
git commit -m "test: agrega pruebas automatizadas con datos de muestra fijos"
git add .github/workflows/ci.yml .github/pull_request_template.md
git commit -m "ci: agrega integración continua con ruff y pytest en tres versiones de Python"
git push -u origin feature/pruebas-ci
```
Título del PR: **"Pruebas automatizadas e integración continua"**.

## Paso 2. PR #2: pipeline, registro y variables de entorno
```bash
git checkout -b feature/pipeline-registro
git add src/scraper/config.py src/scraper/registro.py .env.example tests/test_config_registro.py
git commit -m "feat: agrega configuración por variables de entorno y registro (log)"
git add src/scraper/analisis.py src/scraper/descarga.py src/scraper/pipeline.py scripts/ejecutar_scraping.py data/historial_ejecuciones.csv tests/test_pipeline.py
git commit -m "feat: agrega auditoría HTTP y pipeline con historial de ejecuciones"
git push -u origin feature/pipeline-registro
```
Título del PR: **"Pipeline con registro, auditoría HTTP y variables de entorno"**.

## Paso 3. PR #3: aplicación web, Docker y despliegue continuo
```bash
git checkout -b feature/tablero-docker
git add src/scraper/__init__.py src/scraper/reporte.py tests/test_tablero.py tests/fixtures/historial_ejemplo.csv
git commit -m "feat: agrega aplicación web interactiva y api/resumen.json"
git add Dockerfile .dockerignore
git commit -m "build: agrega imagen de Docker del tablero"
git add .github/workflows/cd.yml
git commit -m "cd: despliega en GitHub Pages con prueba de humo del contenedor"
git push -u origin feature/tablero-docker
```
Título del PR: **"Aplicación web, Docker y despliegue continuo"**.

## Paso 4. PR #4: scraping programado
```bash
git checkout -b feature/scraping-programado
git add .github/workflows/scraping_programado.yml
git commit -m "ci: agrega scraping programado semanal con fecha límite"
git push -u origin feature/scraping-programado
```
Título del PR: **"Scraping programado (miércoles 7 p. m., hasta el 9-dic-2026)"**.

## Paso 5. PR #5: documentación y cuaderno
```bash
git checkout -b docs/ea3
git rm --ignore-unmatch docs/flujo_devops.md                      # Reemplazado por docs/AUTOMATIZACION.md
git add README.md docs/AUTOMATIZACION.md docs/DESPLIEGUE.md docs/GUIA_GIT.md notebooks/SanmartinPolo_Josue_Actividad_EA3.ipynb
git commit -m "docs: documenta automatización, despliegue y guía de Git (EA3)"
git push -u origin docs/ea3
git status                                                         # Debe decir "nothing to commit, working tree clean"
```
Título del PR: **"Documentación de la Evidencia 3"**.

## Paso 6. Configurar GitHub (una sola vez, antes del release)
1. **Pages:** en **Settings → Pages → Source**, elige **GitHub Actions**.
2. **Permisos de los workflows:** en **Settings → Actions → General → Workflow permissions**, elige **Read and write permissions** y luego **Save**.
3. **Variables (opcional):** en **Settings → Secrets and variables → Actions → Variables → New repository variable**, crea `PRODUCTO` = `JBL Tune 520BT` y `FECHA_LIMITE` = `2026-12-09`.

## Paso 7. PR #6: release a producción
1. **Abre el PR:** en GitHub, **Pull requests → New pull request**, con **base: main ← compare: develop**.
2. **Fusiónalo:** título **"release: versión 2.0.0"** → espera el ✅ → **Merge**.
3. **Despliegue:** en **Actions** corre **CD - Desplegar tablero**, con cuatro trabajos en verde. La aplicación queda en https://robotjsp.github.io/Wedscraping-Optimizado_EA2/
4. **Marca la versión:**
```bash
git checkout main
git pull
git tag -a v2.0.0 -m "Versión 2.0.0: aplicación web, Docker y scraping programado"
git push origin v2.0.0
```

## Paso 8. Probar la automatización
1. **Lanza el scraping:** en **Actions → Scraping programado → Run workflow → Run workflow**.
2. **Revisa el resultado:** al terminar, mira el **resumen** (estado del pipeline) y descarga el artefacto `pipeline-log-N`.
3. **Despliegue automático:** si guardó datos, se lanza solo **CD - Desplegar tablero**, y el historial del tablero muestra la nueva fila con origen **GitHub Actions**.

## Capturas para el informe
| Figura | Dónde tomarla |
|---|---|
| Actions con CI, CD y Scraping programado en verde | https://github.com/robotjsp/Wedscraping-Optimizado_EA2/actions |
| Detalle de CD con los 4 trabajos y el enlace | Clic en la ejecución de *CD - Desplegar tablero* |
| Resumen y artefacto del scraping programado | Clic en la ejecución de *Scraping programado* |
| Settings → Pages ("Your site is live") | https://github.com/robotjsp/Wedscraping-Optimizado_EA2/settings/pages |
| Tablero publicado y `api/resumen.json` | https://robotjsp.github.io/Wedscraping-Optimizado_EA2/ |
| Pull requests cerrados | https://github.com/robotjsp/Wedscraping-Optimizado_EA2/pulls?q=is%3Apr+is%3Aclosed |
| Gráfico de ramas | https://github.com/robotjsp/Wedscraping-Optimizado_EA2/network |
