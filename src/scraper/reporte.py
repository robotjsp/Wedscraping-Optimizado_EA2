"""Genera la aplicación web (tablero interactivo) que se despliega en GitHub Pages y en Docker.

Salida en la carpeta indicada (por defecto `site/`):
  index.html          Tablero: indicadores, gráfico, buscador de productos e historial
  datos.csv           Copia de los datos para descargar
  historial.csv       Copia del historial de ejecuciones
  api/resumen.json    Resumen en JSON (lo usa la prueba de humo del contenedor Docker)
"""
import argparse  # argparse: lee opciones desde la terminal
import html  # html: escapa textos para mostrarlos de forma segura en la página
import json  # json: datos para el JavaScript del tablero y para api/resumen.json
import os  # os: variables de entorno (versión del commit)
import shutil  # shutil: copia archivos
from datetime import datetime, timezone  # Fecha y hora de la publicación
from pathlib import Path  # Path: rutas de archivos

import pandas as pd  # pandas: tablas

from scraper import __version__  # Versión del proyecto
from scraper.analisis import cargar_datos, completitud, filtrar_articulo, indicadores

CHART_JS = "https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.js"  # Versión fija de Chart.js
REPO = "https://github.com/robotjsp/Wedscraping-Optimizado_EA2"  # Repositorio del proyecto
ETIQUETAS_ESTADO = {  # Texto amigable para cada estado del historial
    "actualizado": "Actualizado", "bloqueado": "Bloqueado por Amazon", "sin_resultados": "Sin resultados",
    "fuera_de_plazo": "Fuera de plazo", "sin_conexion": "Sin conexión", "no_encontrado": "No encontrado",
    "error_servidor": "Error del servidor", "inesperado": "Respuesta inesperada",
}


def _usd(valor):
    """Formatea un número como precio: 29.0 -> "US$29.00"."""
    return "—" if valor is None or valor != valor else f"US${valor:,.2f}"  # valor != valor detecta NaN


def _entero(valor):
    """Formatea un número entero con separador de miles: 16400 -> "16,400"."""
    return "—" if valor is None or valor != valor else f"{int(valor):,}"


def _texto(valor):
    """Escapa un valor para ponerlo dentro del HTML (evita que un título rompa la página)."""
    return html.escape("" if valor is None or valor != valor else str(valor))


def _tarjeta(etiqueta, valor):
    """HTML de un indicador (cuadro con número grande)."""
    return f'<div class="kpi"><span>{_texto(etiqueta)}</span><strong>{_texto(valor)}</strong></div>'


def _json_seguro(datos):
    """JSON para incrustar en <script>: escapa "</" para que un texto no pueda cerrar la etiqueta."""
    return json.dumps(datos, ensure_ascii=False).replace("</", "<\\/")


def _registros(df):
    """Convierte la tabla en una lista de diccionarios sin NaN (JSON no acepta NaN)."""
    return json.loads(df.to_json(orient="records", force_ascii=False))


def cargar_historial(ruta):
    """Lee el historial de ejecuciones; si no existe, devuelve una tabla vacía."""
    if ruta and Path(ruta).exists():
        return pd.read_csv(ruta, encoding="utf-8", dtype=str).fillna("")  # Todo como texto
    return pd.DataFrame(columns=["fecha_utc", "origen", "producto", "codigo_http", "estado",
                                 "resultados", "del_articulo", "precio_min_usd"])


def construir_resumen(df, historial, fecha_datos, version):
    """Diccionario con el estado del servicio (se publica en api/resumen.json)."""
    art = filtrar_articulo(df)  # Solo el artículo
    ultima = historial.iloc[-1].to_dict() if len(historial) else {}  # Última ejecución registrada
    return {
        "servicio": "tablero-jbl-tune-520bt",
        "estado": "ok",  # Si esta página existe, el servicio responde
        "version_app": __version__,
        "commit": version,
        "fecha_datos": fecha_datos,
        "publicado_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M"),
        "resultados": int(len(df)),
        "indicadores": indicadores(art),
        "ultima_ejecucion": ultima,
    }


def construir_html(df, fecha_datos, version, historial=None):
    """Arma el HTML completo del tablero a partir de la tabla de resultados."""
    historial = cargar_historial(None) if historial is None else historial
    art = filtrar_articulo(df)  # Solo el JBL Tune 520BT
    ind = indicadores(art)  # Indicadores del artículo
    asins_articulo = set(art["asin"])  # Para marcar en la tabla cuáles son del artículo

    productos = _registros(df.drop_duplicates(subset="asin"))  # Todos los resultados (sin repetidos)
    for p in productos:
        p["es_articulo"] = p["asin"] in asins_articulo  # Marca para el filtro "Solo el artículo"
    grafico = art.dropna(subset=["precio_actual"]).sort_values("precio_actual")  # Barras de menor a mayor precio
    datos_js = {
        "productos": productos,
        "grafico": {"etiquetas": [f"{a}" for a in grafico["asin"]],
                    "titulos": list(grafico["titulo"]),
                    "precios": [float(x) for x in grafico["precio_actual"]]},
    }

    kpis = "".join([  # Cuadros de indicadores (se generan en Python: se ven aunque falle JavaScript)
        _tarjeta("Publicaciones del artículo", ind["publicaciones"]),
        _tarjeta("Precio mínimo", _usd(ind["precio_min"])),
        _tarjeta("Precio promedio", _usd(ind["precio_prom"])),
        _tarjeta("Precio máximo", _usd(ind["precio_max"])),
        _tarjeta("Calificación promedio", ind["calificacion_prom"]),
        _tarjeta("Completitud de los datos", f"{completitud(df)} %"),
    ])

    filas_historial = "".join(  # Últimas 10 ejecuciones, la más reciente arriba
        "<tr>"
        f"<td>{_texto(h['fecha_utc'])}</td><td>{_texto(h['origen'])}</td>"
        f"<td class='num'>{_texto(h['codigo_http']) or '—'}</td>"
        f"<td><span class='estado {_texto(h['estado'])}'>{_texto(ETIQUETAS_ESTADO.get(h['estado'], h['estado']))}</span></td>"
        f"<td class='num'>{_texto(h['resultados'])}</td><td class='num'>{_texto(h['del_articulo'])}</td>"
        f"<td class='num'>{_usd(float(h['precio_min_usd'])) if h['precio_min_usd'] else '—'}</td>"
        "</tr>"
        for _, h in historial.iloc[::-1].head(10).iterrows()
    ) or "<tr><td colspan='7'>Todavía no hay ejecuciones registradas.</td></tr>"

    return f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Tablero JBL Tune 520BT</title>
<style>
:root{{--bg:#f4f6f9;--card:#fff;--ink:#14202c;--muted:#5a6675;--line:#dde3ea;--accent:#2e5c8a;--ok:#1f7a4d;--warn:#a5610b;--bad:#b3261e}}
@media (prefers-color-scheme:dark){{:root{{--bg:#0f141a;--card:#18202a;--ink:#e6ebf1;--muted:#9aa7b4;--line:#2a3441;--accent:#7fb0e0;--ok:#5cc28e;--warn:#e0a54a;--bad:#f08a80}}}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}}
main{{max-width:1080px;margin:auto;padding:24px 16px 40px}}
header{{display:flex;flex-wrap:wrap;gap:12px;justify-content:space-between;align-items:flex-end;margin-bottom:20px}}
h1{{margin:0;font-size:1.7rem}} h2{{font-size:1.1rem;margin:0 0 12px}}
p.sub{{margin:4px 0 0;color:var(--muted)}}
.chip{{display:inline-block;border:1px solid var(--line);background:var(--card);border-radius:999px;padding:4px 12px;font-size:.8rem;color:var(--muted)}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin-bottom:16px}}
.kpi,.card{{background:var(--card);border:1px solid var(--line);border-radius:12px}}
.kpi{{padding:12px 14px}} .kpi span{{display:block;color:var(--muted);font-size:.8rem}} .kpi strong{{font-size:1.35rem}}
.card{{padding:16px;margin-bottom:16px}}
.dos{{display:grid;grid-template-columns:2fr 1fr;gap:16px}} .dos .card{{margin-bottom:0}}
@media (max-width:760px){{.dos{{grid-template-columns:1fr}}}}
.grafico{{position:relative;height:260px}}
dl{{margin:0;display:grid;grid-template-columns:auto 1fr;gap:6px 12px;font-size:.9rem}} dt{{color:var(--muted)}} dd{{margin:0}}
.controles{{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-bottom:12px}}
input[type=search],select{{font:inherit;color:inherit;background:var(--bg);border:1px solid var(--line);border-radius:8px;padding:8px 10px}}
input[type=search]{{flex:1;min-width:200px}}
.tabla{{overflow-x:auto}}
table{{border-collapse:collapse;width:100%;font-size:.88rem}}
th,td{{padding:8px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}}
th{{color:var(--muted);font-weight:600;white-space:nowrap}} td.num{{text-align:right;white-space:nowrap}}
tr.articulo td:first-child{{box-shadow:inset 3px 0 0 var(--accent)}}
.estado{{font-weight:600}} .estado.actualizado{{color:var(--ok)}} .estado.bloqueado,.estado.sin_resultados{{color:var(--warn)}}
.estado.sin_conexion,.estado.error_servidor,.estado.inesperado,.estado.no_encontrado,.estado.fuera_de_plazo{{color:var(--bad)}}
a{{color:var(--accent)}} footer{{color:var(--muted);font-size:.8rem}}
.nota{{color:var(--muted);font-size:.85rem;margin:8px 0 0}}
</style></head>
<body><main>
<header>
  <div><h1>Audífonos JBL Tune 520BT en Amazon</h1>
  <p class="sub">Web scraping (Evidencia 1) · CI/CD con GitHub Actions (Evidencias 2 y 3)</p></div>
  <div><span class="chip">Versión {_texto(__version__)} · commit {_texto(version)}</span>
  <span class="chip">Datos del {_texto(fecha_datos)}</span></div>
</header>

<section class="grid">{kpis}</section>

<div class="dos">
  <section class="card"><h2>Precio por publicación del artículo (USD)</h2>
    <div class="grafico"><canvas id="grafico" aria-label="Precio por publicación del JBL Tune 520BT" role="img"></canvas></div>
    <p class="nota" id="sinGrafico" hidden>No se pudo cargar la librería del gráfico; los datos siguen disponibles en la tabla.</p>
  </section>
  <section class="card"><h2>Automatización</h2>
    <dl>
      <dt>Frecuencia</dt><dd>Cada miércoles, 7:00 p. m. hora Colombia (jueves 00:00 UTC)</dd>
      <dt>Hasta</dt><dd>9 de diciembre de 2026</dd>
      <dt>Pipeline</dt><dd>GitHub Actions: scraping → pruebas → tablero → GitHub Pages</dd>
      <dt>Código</dt><dd><a href="{REPO}">Repositorio en GitHub</a></dd>
    </dl>
  </section>
</div>

<section class="card" style="margin-top:16px"><h2>Explorador de productos</h2>
  <div class="controles">
    <input type="search" id="buscador" placeholder="Buscar por nombre o ASIN…" aria-label="Buscar producto">
    <label><input type="checkbox" id="soloArticulo" checked> Solo JBL Tune 520BT</label>
    <select id="orden" aria-label="Ordenar">
      <option value="precio_asc">Precio: menor a mayor</option>
      <option value="precio_desc">Precio: mayor a menor</option>
      <option value="calificacion_desc">Mejor calificación</option>
      <option value="opiniones_desc">Más calificaciones</option>
    </select>
  </div>
  <div class="tabla"><table>
    <thead><tr><th>ASIN</th><th>Título</th><th>Precio</th><th>Antes</th><th>Calif.</th><th>N.º calif.</th><th>Envío gratis</th></tr></thead>
    <tbody id="tablaProductos"></tbody>
  </table></div>
  <p class="nota" id="conteo"></p>
</section>

<section class="card"><h2>Historial de ejecuciones del pipeline</h2>
  <div class="tabla"><table>
    <thead><tr><th>Fecha (UTC)</th><th>Origen</th><th>HTTP</th><th>Estado</th><th>Resultados</th><th>Del artículo</th><th>Precio mín.</th></tr></thead>
    <tbody>{filas_historial}</tbody>
  </table></div>
  <p class="nota">Cuando Amazon bloquea la petición, el pipeline lo registra aquí y conserva los últimos datos buenos.</p>
</section>

<footer>Publicado {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC · {len(df)} resultados de búsqueda ·
<a href="datos.csv">datos.csv</a> · <a href="historial.csv">historial.csv</a> · <a href="api/resumen.json">api/resumen.json</a></footer>
</main>

<script id="datos" type="application/json">{_json_seguro(datos_js)}</script>
<script src="{CHART_JS}"></script>
<script>
(function () {{
  const datos = JSON.parse(document.getElementById("datos").textContent);  // Datos incrustados por Python
  const usd = v => v == null ? "—" : "US$" + Number(v).toFixed(2);          // Formato de precio
  const num = v => v == null ? "—" : Number(v).toLocaleString("en-US");     // Separador de miles

  // --- Gráfico con Chart.js (si la librería no carga, la página sigue funcionando) ---
  if (window.Chart) {{
    const color = getComputedStyle(document.documentElement).getPropertyValue("--accent").trim();
    new Chart(document.getElementById("grafico"), {{
      type: "bar",
      data: {{ labels: datos.grafico.etiquetas,
              datasets: [{{ label: "Precio (USD)", data: datos.grafico.precios, backgroundColor: color, borderRadius: 4 }}] }},
      options: {{ indexAxis: "y", responsive: true, maintainAspectRatio: false,
        plugins: {{ legend: {{ display: false }},
                   tooltip: {{ callbacks: {{ title: i => datos.grafico.titulos[i[0].dataIndex], label: i => usd(i.raw) }} }} }},
        scales: {{ x: {{ beginAtZero: true, ticks: {{ callback: v => "$" + v }} }} }} }}
    }});
  }} else {{
    document.getElementById("sinGrafico").hidden = false;
  }}

  // --- Tabla con buscador, filtro y orden (se usa textContent: ningún título puede inyectar HTML) ---
  const cuerpo = document.getElementById("tablaProductos");
  const buscador = document.getElementById("buscador");
  const soloArticulo = document.getElementById("soloArticulo");
  const orden = document.getElementById("orden");
  const comparar = {{
    precio_asc: (a, b) => (a.precio_actual ?? Infinity) - (b.precio_actual ?? Infinity),
    precio_desc: (a, b) => (b.precio_actual ?? -Infinity) - (a.precio_actual ?? -Infinity),
    calificacion_desc: (a, b) => (b.calificacion ?? 0) - (a.calificacion ?? 0),
    opiniones_desc: (a, b) => (b.opiniones ?? 0) - (a.opiniones ?? 0),
  }};
  function celda(fila, texto, clase) {{
    const td = document.createElement("td"); td.textContent = texto; if (clase) td.className = clase; fila.appendChild(td); return td;
  }}
  function dibujar() {{
    const termino = buscador.value.trim().toLowerCase();
    const lista = datos.productos
      .filter(p => !soloArticulo.checked || p.es_articulo)
      .filter(p => (p.titulo + " " + p.asin).toLowerCase().includes(termino))
      .sort(comparar[orden.value]);
    cuerpo.replaceChildren();
    for (const p of lista) {{
      const tr = document.createElement("tr"); if (p.es_articulo) tr.className = "articulo";
      const enlace = document.createElement("a"); enlace.href = p.enlace; enlace.textContent = p.asin;
      celda(tr, "").appendChild(enlace);
      celda(tr, p.titulo);
      celda(tr, usd(p.precio_actual), "num");
      celda(tr, usd(p.precio_anterior), "num");
      celda(tr, p.calificacion ?? "—", "num");
      celda(tr, num(p.opiniones), "num");
      celda(tr, p.envio_gratis ? "Sí" : "No");
      cuerpo.appendChild(tr);
    }}
    document.getElementById("conteo").textContent = lista.length + " de " + datos.productos.length + " productos";
  }}
  [buscador, soloArticulo, orden].forEach(el => el.addEventListener("input", dibujar));
  dibujar();
}})();
</script>
</body></html>"""


def generar_sitio(ruta_csv, carpeta_salida, fecha_datos, version, ruta_historial=None):
    """Crea la carpeta del sitio con index.html, los CSV y api/resumen.json."""
    salida = Path(carpeta_salida)  # Carpeta donde queda el sitio
    (salida / "api").mkdir(parents=True, exist_ok=True)  # Crea site/ y site/api/
    df = cargar_datos(ruta_csv)  # Leemos los datos
    historial = cargar_historial(ruta_historial)  # Leemos el historial (puede no existir)
    (salida / "index.html").write_text(construir_html(df, fecha_datos, version, historial), encoding="utf-8")
    shutil.copy(ruta_csv, salida / "datos.csv")  # Copia del CSV para descargar
    if ruta_historial and Path(ruta_historial).exists():
        shutil.copy(ruta_historial, salida / "historial.csv")  # Copia del historial
    resumen = construir_resumen(df, historial, fecha_datos, version)  # Estado del servicio
    (salida / "api" / "resumen.json").write_text(json.dumps(resumen, ensure_ascii=False, indent=2), encoding="utf-8")
    return salida / "index.html"  # Ruta de la página creada


def fecha_de_datos(ruta_historial, por_defecto):
    """Fecha de la última ejecución que actualizó los datos (o el valor por defecto)."""
    historial = cargar_historial(ruta_historial)
    actualizadas = historial[historial["estado"] == "actualizado"]  # Solo las que trajeron datos
    return actualizadas.iloc[-1]["fecha_utc"] if len(actualizadas) else por_defecto


if __name__ == "__main__":  # Se ejecuta con: python -m scraper.reporte
    p = argparse.ArgumentParser(description="Genera el tablero web del proyecto")  # Opciones de la terminal
    p.add_argument("--datos", default=os.environ.get("RUTA_DATOS", "data/resultados_amazon.csv"))  # CSV de entrada
    p.add_argument("--historial", default=os.environ.get("RUTA_HISTORIAL", "data/historial_ejecuciones.csv"))
    p.add_argument("--salida", default="site")  # Carpeta de salida
    p.add_argument("--fecha", default=None)  # Fecha de los datos (por defecto, la del historial)
    a = p.parse_args()  # Leemos las opciones
    version = os.environ.get("GITHUB_SHA", "local")[:7]  # En GitHub Actions: los 7 primeros caracteres del commit
    fecha = a.fecha or fecha_de_datos(a.historial, "28 de octubre de 2026")
    print("Sitio generado en:", generar_sitio(a.datos, a.salida, fecha, version, a.historial))  # Confirmación
