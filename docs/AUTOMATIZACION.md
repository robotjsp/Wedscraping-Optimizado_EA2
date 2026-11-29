# Automatización con GitHub Actions

Este documento explica, paso a paso, los tres workflows del proyecto. Todos están en `.github/workflows/`, y cada línea del YAML tiene un comentario.

**Conceptos básicos:**
- **Workflow:** un archivo YAML que describe un proceso automático.
- **Evento (`on:`):** lo que lo dispara, por ejemplo un push, un pull request, una hora programada o un botón.
- **Trabajo (`job`):** un grupo de pasos que corre en una máquina virtual nueva (`runs-on: ubuntu-latest`).
- **Paso (`step`):** un comando (`run:`) o una acción ya hecha por otros (`uses:`).
- **`needs:`:** hace que un trabajo espere a otro. Si el primero falla, el segundo no corre.

---

## 1. CI: integración continua (`ci.yml`)

**Se dispara con:** `push` a cualquier rama (`branches: ["**"]`) y con pull requests hacia `main` o `develop`.
**Permisos:** `contents: read`, solo lectura (principio de mínimo privilegio).

| # | Paso | Comando / acción | Para qué |
|---|---|---|---|
| 1 | Descargar el código | `actions/checkout@v4` | Copia el repositorio en la máquina virtual |
| 2 | Instalar Python | `actions/setup-python@v5` con `cache: pip` | Instala la versión de la matriz y reutiliza las librerías ya descargadas |
| 3 | Instalar dependencias | `pip install -r requirements-dev.txt` | requests, beautifulsoup4, pandas, pytest, pytest-cov, ruff |
| 4 | Revisar estilo | `ruff check .` | Detecta errores de estilo, imports sin usar y variables sin definir |
| 5 | Pruebas | `pytest -v --cov=scraper --cov-report=term-missing --cov-fail-under=80` | Corre las 55 pruebas. Falla si la cobertura baja de 80 % |

**Matriz:** `python-version: ["3.10", "3.11", "3.12"]` crea tres trabajos en paralelo. Con `fail-fast: false`, si una versión falla las otras terminan igual, y se ven todos los errores de una vez.

**Resultado:** en cada pull request aparece el chequeo **CI** con ✅ o ❌. Solo se fusiona lo que está en verde.

---

## 2. CD: entrega y despliegue continuo (`cd.yml`)

**Se dispara con:** `push` a `main` (cada fusión de un pull request) y con `workflow_dispatch` (botón manual; también lo usa el scraping programado).

**Permisos:**
- `contents: read`
- `pages: write`: publicar en GitHub Pages
- `id-token: write`: token de identidad que exige `deploy-pages`

**Concurrencia:** `group: pages` hace que haya un solo despliegue a la vez.

Tiene cuatro trabajos encadenados:

```
pruebas ──► docker ─────────┐
       └──► construir ──────┴──► desplegar
```

### 2.1 Trabajo `pruebas`
Repite `pytest -q` con Python 3.12. Si algo falla, **no se despliega nada**: el sitio publicado sigue con la última versión buena.

### 2.2 Trabajo `docker` (empaquetado y prueba de humo)
| Paso | Comando | Explicación |
|---|---|---|
| Construir | `docker build --build-arg VERSION=${GITHUB_SHA::7} -t tablero-jbl:${GITHUB_SHA::7} .` | Crea la imagen con el `Dockerfile`. `${GITHUB_SHA::7}` son los 7 primeros caracteres del commit, que sirven como etiqueta de versión |
| Arrancar | `docker run -d --name tablero -p 8000:8000 tablero-jbl:...` | Inicia el contenedor en segundo plano y expone el puerto 8000 |
| Prueba de humo | `curl -fs http://localhost:8000/api/resumen.json \| grep '"estado": "ok"'` | Comprueba que el servicio responde y que la página principal carga. Reintenta hasta 10 veces |
| Limpieza | `docker logs tablero; docker rm -f tablero` (`if: always()`) | Muestra el registro del contenedor y lo borra, aunque algo haya fallado |

### 2.3 Trabajo `construir`
| Paso | Comando | Explicación |
|---|---|---|
| Variable de entorno | `env: PYTHONPATH: src` | Indica a Python dónde está el paquete `scraper` |
| Generar el sitio | `python -m scraper.reporte --salida site` | Crea `index.html`, `datos.csv`, `historial.csv` y `api/resumen.json` |
| Configurar Pages | `actions/configure-pages@v5` | Prepara la configuración de GitHub Pages |
| Subir artefacto | `actions/upload-pages-artifact@v3` con `path: site` | Empaqueta la carpeta `site/` para publicarla |

### 2.4 Trabajo `desplegar`
- **Requisitos:** `needs: [construir, docker]`, así que solo publica si el sitio se generó **y** el contenedor funcionó.
- **Publicar:** `actions/deploy-pages@v4` publica el sitio, y su salida `page_url` aparece como enlace en el resumen del workflow (`environment: github-pages`).
- **Verificar:** `curl -fsS "<page_url>api/resumen.json"` comprueba que la versión publicada responde en internet.

---

## 3. Scraping programado (`scraping_programado.yml`)

**Se dispara con:**
- `schedule: cron: "0 0 * * 4"`, es decir, minuto 0, hora 0, cualquier día del mes, cualquier mes, día 4 (jueves) en **UTC**. Como Colombia está en UTC−5, eso equivale al **miércoles a las 7:00 p. m.** en Colombia.
- `workflow_dispatch`, con un campo `producto` para probar otro artículo desde el botón **Run workflow**.

> GitHub puede retrasar unos minutos las ejecuciones programadas cuando hay mucha carga. Además, en repositorios públicos sin actividad durante 60 días, desactiva las programaciones.

**Permisos:**
- `contents: write`, para hacer commit de los datos con el `GITHUB_TOKEN`;
- `actions: write`, para lanzar el CD al terminar.

**Variables de entorno (`env:`)**, leídas por `src/scraper/config.py`:
```yaml
PRODUCTO: ${{ inputs.producto || vars.PRODUCTO || 'JBL Tune 520BT' }}   # 1) botón  2) variable del repo  3) valor fijo
FECHA_LIMITE: ${{ vars.FECHA_LIMITE || '2026-12-09' }}
ORIGEN: GitHub Actions          # Queda escrito en el historial
PAUSA_SEGUNDOS: "3"
PYTHONPATH: src
```

| # | Paso | Qué hace |
|---|---|---|
| 1 | Descargar el código | `actions/checkout@v4` |
| 2 | Validar fecha límite | Compara `date -u +%Y-%m-%d` con `FECHA_LIMITE`. Si ya pasó, escribe un aviso (`::notice::`) y `vigente=false`, y los pasos siguientes se saltan **sin marcar error** |
| 3–4 | Python y dependencias | Solo si `vigente == 'true'` |
| 5 | Ejecutar el pipeline | `python scripts/ejecutar_scraping.py`: descarga, audita el código HTTP, extrae, guarda datos e historial, y escribe `estado=...` en `$GITHUB_OUTPUT` |
| 6 | Guardar el log | `actions/upload-artifact@v4` sube `logs/pipeline.log` como artefacto `pipeline-log-<número>` |
| 7 | Commit de `data/` | `git add data/`. Si hay cambios (`git diff --cached --quiet` falla), hace commit `auto(data): ...` y `git push` con el `GITHUB_TOKEN` |
| 8 | Relanzar el CD | `gh workflow run cd.yml --ref main`. Hace falta porque un push hecho con `GITHUB_TOKEN` no dispara otros workflows (así GitHub evita ciclos infinitos) |
| 9 | Resumen | Escribe el producto, el estado y si hubo cambios en `$GITHUB_STEP_SUMMARY` (se ve en la página de la ejecución) |

**¿Qué pasa si Amazon bloquea?** El pipeline registra `HTTP 503 - Amazon bloqueó la petición` en el log y agrega una fila `bloqueado` al historial. No toca los datos buenos. El workflow termina en verde porque el bloqueo es un resultado esperado, no un error del programa. El tablero muestra esa fila en "Historial de ejecuciones".

---

## 4. Cómo ejecutar y revisar los workflows
1. **Ver ejecuciones:** pestaña **Actions** del repositorio.
2. **Lanzar el scraping a mano:** Actions → *Scraping programado* → **Run workflow** → (opcional) escribe otro producto → **Run workflow**.
3. **Ver el log del pipeline:** entra a la ejecución → sección **Artifacts** → descarga `pipeline-log-N`.
4. **Ver el enlace del despliegue:** ejecución de *CD - Desplegar tablero* → trabajo *desplegar* → enlace en el resumen.

## 5. Problemas frecuentes
| Síntoma | Causa | Solución |
|---|---|---|
| CD falla en *desplegar* con "Pages not enabled" | GitHub Pages no está activado | *Settings → Pages → Source: GitHub Actions* |
| El scraping falla en `git push` con error 403 | El repositorio limita los permisos del token | *Settings → Actions → General → Workflow permissions → Read and write permissions* |
| `gh workflow run` falla | No se encuentra `cd.yml` en `main` | Fusionar primero el PR que agrega `cd.yml` |
| El historial dice `bloqueado` | Amazon bloqueó a los servidores de GitHub | Es esperado: los datos anteriores se conservan. Se puede correr el pipeline desde Colab o desde el computador |
