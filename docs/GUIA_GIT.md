# Guía paso a paso: Git, GitHub, pull requests y despliegue

Esta guía es el registro de cómo se construyó el repositorio. Los comandos se escriben en **Git Bash** (Windows) o en la terminal (Mac/Linux), dentro de la carpeta del proyecto.

> Donde diga `TU_USUARIO`, escribe tu usuario de GitHub.

## Paso 0. Preparar
1. Instala Git: https://git-scm.com/downloads (en Windows deja todas las opciones por defecto).
2. Descomprime el proyecto. Abre `README.md` con el Bloc de notas, usa **Reemplazar** para cambiar `TU_USUARIO` por tu usuario de GitHub y guarda.
3. En GitHub: botón **New repository** → nombre `amazon-scraper-jbl` → **Public** → **no** marques README, .gitignore ni licencia → **Create repository**.
4. En la carpeta del proyecto: clic derecho → **Open Git Bash here**.

## Paso 1. Primer commit en `main` y rama `develop`
```bash
git config --global user.name "Josue Sanmartín Polo"         # Tu nombre en los commits
git config --global user.email "TU_CORREO_DE_GITHUB"          # El correo de tu cuenta de GitHub
git init -b main                                              # Crea el repositorio local con la rama main
git add README.md .gitignore                                  # Elige los archivos del primer commit
git commit -m "docs: agrega README inicial y .gitignore"      # Guarda el cambio con un mensaje claro
git remote add origin https://github.com/TU_USUARIO/amazon-scraper-jbl.git   # Conecta con GitHub
git push -u origin main                                       # Sube main (la primera vez pide iniciar sesión)
git checkout -b develop                                       # Crea la rama de integración
git push -u origin develop                                    # La sube a GitHub
```

## Cómo se hace cada pull request (se repite en los pasos 2 a 6)
1. Después del `git push` de la rama, entra a tu repositorio en GitHub: aparece el botón amarillo **Compare & pull request**.
2. Revisa que diga **base: develop ← compare: (tu rama)**.
3. Escribe el título (el que indica cada paso) y una descripción corta → **Create pull request**.
4. Desde el paso 3, espera a que aparezca el ✅ verde de **CI**. Si sale ❌, abre *Details* para ver el error.
5. **Merge pull request** → **Confirm merge**.
6. En Git Bash, actualiza `develop`:
```bash
git checkout develop
git pull
```

## Paso 2. PR #1: limpieza de datos
```bash
git checkout -b feature/limpieza-datos
git add pyproject.toml requirements.txt requirements-dev.txt src/scraper/__init__.py src/scraper/limpieza.py tests/test_limpieza.py
git commit -m "feat: agrega funciones de limpieza de datos con pruebas"
git push -u origin feature/limpieza-datos
```
Pull request: **"Funciones de limpieza de datos"** → merge → `git checkout develop` y `git pull`.

## Paso 3. PR #2: pipeline CI/CD
```bash
git checkout -b feature/ci-cd
git add .github/workflows/ci.yml
git commit -m "ci: agrega integración continua con ruff y pytest"
git add .github/workflows/cd.yml .github/workflows/scraping.yml .github/pull_request_template.md
git commit -m "cd: agrega despliegue en GitHub Pages y scraping manual"
git push -u origin feature/ci-cd
```
Pull request: **"Pipeline de CI/CD con GitHub Actions"**. Desde aquí el PR muestra el chequeo **CI** ✅ → merge → `git checkout develop` y `git pull`.

## Paso 4. PR #3: lector de Amazon
```bash
git checkout -b feature/parser-amazon
git add src/scraper/parser_bs4.py tests/fixtures/amazon_busqueda_muestra.html
git commit -m "feat: agrega lector del HTML de Amazon con BeautifulSoup"
git add src/scraper/descarga.py scripts/ejecutar_scraping.py tests/test_parser.py
git commit -m "feat: agrega descarga con requests, script de scraping y pruebas"
git push -u origin feature/parser-amazon
```
Pull request: **"Lector de resultados de Amazon"** → esperar ✅ → merge → `git checkout develop` y `git pull`.

## Paso 5. PR #4: análisis y tablero
```bash
git checkout -b feature/analisis-tablero
git add src/scraper/analisis.py data/resultados_amazon.csv
git commit -m "feat: agrega análisis de indicadores y corrige filtro (JBL + 520)"
git add src/scraper/reporte.py tests/test_analisis_reporte.py
git commit -m "feat: agrega generador del tablero web con pruebas"
git add notebooks/SanmartinPolo_Josue_Analizando_EA1.ipynb
git commit -m "docs: agrega cuaderno de la Evidencia 1"
git push -u origin feature/analisis-tablero
```
Pull request: **"Análisis y tablero web"** → esperar ✅ → merge → `git checkout develop` y `git pull`.

## Paso 6. PR #5: documentación
```bash
git checkout -b docs/flujo-devops
git add docs/flujo_devops.md docs/GUIA_GIT.md
git commit -m "docs: documenta el flujo DevOps y la guía de Git"
git push -u origin docs/flujo-devops
```
Pull request: **"Documentación del flujo DevOps"** → esperar ✅ → merge → `git checkout develop` y `git pull`.

## Paso 7. Activar GitHub Pages (una sola vez)
En GitHub: **Settings → Pages → Build and deployment → Source: GitHub Actions**.

## Paso 8. PR #6: release a producción (`develop` → `main`)
1. En GitHub: **Pull requests → New pull request** → **base: main ← compare: develop**.
2. Título: **"release: versión 1.0.0"** → Create → esperar ✅ → **Merge pull request**.
3. En la pestaña **Actions** se ejecuta **"CD - Desplegar tablero"**. Al terminar, el enlace del tablero aparece en el paso *desplegar*: `https://TU_USUARIO.github.io/amazon-scraper-jbl/`.
4. Marca la versión con una etiqueta:
```bash
git checkout main
git pull
git tag -a v1.0.0 -m "Versión 1.0.0: scraper de Amazon con CI/CD"
git push origin v1.0.0
git status                                                     # Debe decir "nothing to commit, working tree clean"
```

## Evidencias (capturas para el informe)
1. **Insights → Network**: gráfico de ramas y fusiones.
2. **Pull requests → Closed**: los 6 PR fusionados.
3. Un PR abierto con el chequeo **CI** ✅.
4. **Actions**: ejecuciones de CI y CD en verde.
5. El **tablero publicado** en GitHub Pages.
