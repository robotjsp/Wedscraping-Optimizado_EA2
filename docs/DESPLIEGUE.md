# Despliegue de la aplicación

La aplicación es un sitio web estático (HTML + CSS + JavaScript con Chart.js) generado por `src/scraper/reporte.py` a partir de los CSV de `data/`. Se despliega de dos formas:

| Entorno | Servicio | URL |
|---|---|---|
| **Producción (nube)** | GitHub Pages | https://robotjsp.github.io/Wedscraping-Optimizado_EA2/ |
| **Contenedor** | Docker (local o cualquier nube con contenedores) | http://localhost:8000 |

**Archivos que publica el sitio:**

| Ruta | Contenido |
|---|---|
| `/` | Tablero interactivo |
| `/api/resumen.json` | Estado del servicio: versión, commit, indicadores y última ejecución |
| `/datos.csv` | Datos para descargar |
| `/historial.csv` | Historial de ejecuciones |

---

## 1. GitHub Pages (producción)

### 1.1 Configuración del servicio (una sola vez)
1. **Activa Pages:** en el repositorio ve a **Settings → Pages → Build and deployment → Source: GitHub Actions**.
2. **Revisa el entorno:** en **Settings → Environments** aparece `github-pages`, creado por GitHub. Por defecto, solo la rama `main` puede desplegar en él.
3. **Permisos del token:** en **Settings → Actions → General → Workflow permissions** elige **Read and write permissions**. Lo necesita el scraping programado para guardar `data/`; el CD declara sus propios permisos en el YAML.
4. **Variables (opcional):** en **Settings → Secrets and variables → Actions → Variables** puedes crear `PRODUCTO` y `FECHA_LIMITE`. Si no existen, se usan `JBL Tune 520BT` y `2026-12-09`.

**No se necesitan secretos:** no hay contraseñas ni tokens personales. GitHub Pages usa el token de identidad (`id-token: write`) y los commits usan el `GITHUB_TOKEN` automático.

### 1.2 Proceso de despliegue
1. **Fusión:** un pull request se fusiona en `main`.
2. **Disparo:** se ejecuta **CD - Desplegar tablero**, con los trabajos pruebas → docker → construir → desplegar.
3. **Publicación:** `actions/deploy-pages@v4` publica la carpeta `site/`.
4. **Verificación:** el último paso hace `curl` a `api/resumen.json` en la URL publicada.

### 1.3 Verificar el despliegue
```bash
curl https://robotjsp.github.io/Wedscraping-Optimizado_EA2/api/resumen.json
```
Debe responder con `"estado": "ok"` y, en `"commit"`, los 7 primeros caracteres del último commit de `main`. El pie de página del tablero muestra el mismo dato.

### 1.4 Volver a una versión anterior (rollback)
1. **Desde GitHub:** abre el pull request que causó el problema y haz clic en **Revert**. Esto crea un pull request que deshace el cambio; al fusionarlo en `main`, el CD vuelve a publicar la versión anterior.
2. **Desde la terminal:** `git revert <commit>` y luego `git push` (por medio de un pull request), con el mismo efecto.

El entorno `github-pages` solo acepta despliegues desde `main`, así que la forma correcta de volver atrás es llevar el cambio a `main`.

---

## 2. Docker (contenedor)

### 2.1 Qué hace el `Dockerfile`
| Instrucción | Explicación |
|---|---|
| `FROM python:3.12-slim` | Imagen base oficial y liviana de Python |
| `ENV PYTHONPATH=/app/src PUERTO=8000 ORIGEN=Docker ...` | Variables de entorno del contenedor |
| `COPY requirements.txt` + `RUN pip install` | Instala las dependencias en una capa aparte. Si no cambian, Docker la reutiliza |
| `COPY src/ data/` | Copia solo lo necesario. `.dockerignore` excluye pruebas, documentación, `.git`, etc. |
| `RUN python -m scraper.reporte --salida site` | Genera el tablero dentro de la imagen |
| `USER app` | Corre sin permisos de administrador (seguridad) |
| `CMD python -m http.server ${PUERTO} --directory site` | Sirve el sitio en el puerto 8000 |

### 2.2 Ejecutarlo en tu computador
Necesitas Docker Desktop instalado.
```bash
docker build -t tablero-jbl .                        # Construye la imagen
docker run --rm -p 8000:8000 tablero-jbl             # La ejecuta
# Abre http://localhost:8000 y http://localhost:8000/api/resumen.json
docker run --rm -p 9000:9000 -e PUERTO=9000 tablero-jbl   # Otro puerto con una variable de entorno
```

### 2.3 Docker en el pipeline
El trabajo `docker` de `cd.yml` construye la imagen y la ejecuta en cada despliegue. Luego prueba con `curl` que `api/resumen.json` responde `"estado": "ok"`. Si la imagen no funciona, **no se publica** en GitHub Pages.

---

## 3. Evidencias del despliegue (capturas para el informe)
1. **Settings → Pages:** "Your site is live at https://robotjsp.github.io/Wedscraping-Optimizado_EA2/".
2. **Actions → CD - Desplegar tablero:** ejecución en verde, con los 4 trabajos y el enlace del despliegue.
3. **El tablero abierto en el navegador.**
4. **`api/resumen.json` abierto en el navegador.**
5. **Actions → Scraping programado:** ejecución manual en verde y su resumen.
6. **Settings → Environments → github-pages:** historial de despliegues.
