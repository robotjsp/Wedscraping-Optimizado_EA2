"""Genera el tablero web (sitio estático) que se despliega en GitHub Pages."""
import argparse  # argparse: lee opciones desde la terminal
import html  # html: escapa textos para mostrarlos de forma segura en la página
import os  # os: variables de entorno (versión del commit)
import shutil  # shutil: copia archivos
from datetime import datetime, timezone  # Fecha y hora de la publicación
from pathlib import Path  # Path: manejo de rutas de archivos

from scraper.analisis import cargar_datos, completitud, filtrar_articulo, indicadores


def _usd(valor):
    """Formatea un número como precio: 29.0 -> "US$29.00"."""
    return "—" if valor is None or valor != valor else f"US${valor:,.2f}"  # valor != valor detecta NaN


def _entero(valor):
    """Formatea un número entero con separador de miles: 16400 -> "16,400"."""
    return "—" if valor is None or valor != valor else f"{int(valor):,}"  # NaN o vacío -> guion


def _tarjeta(etiqueta, valor):
    """HTML de un indicador (cuadro con número grande)."""
    return f'<div class="kpi"><span>{html.escape(etiqueta)}</span><strong>{html.escape(str(valor))}</strong></div>'


def construir_html(df, fecha_datos, version):
    """Arma el HTML completo del tablero a partir de la tabla de resultados."""
    art = filtrar_articulo(df)  # Solo el JBL Tune 520BT
    ind = indicadores(art)  # Indicadores del artículo
    tope = art["precio_actual"].max() or 1  # Precio más alto, para escalar las barras

    filas = []  # Filas de la tabla del artículo
    for _, r in art.sort_values("precio_actual", na_position="last").iterrows():  # De más barato a más caro
        ancho = 0 if r["precio_actual"] != r["precio_actual"] else round(100 * r["precio_actual"] / tope)  # % de barra
        filas.append(
            "<tr>"
            f'<td><a href="{html.escape(str(r["enlace"]))}">{html.escape(str(r["asin"]))}</a></td>'
            f'<td>{html.escape(str(r["titulo"]))}</td>'
            f'<td class="num">{_usd(r["precio_actual"])}<div class="bar"><i style="width:{ancho}%"></i></div></td>'
            f'<td class="num">{r["calificacion"]}</td>'
            f'<td class="num">{_entero(r["opiniones"])}</td>'
            "</tr>"
        )

    kpis = "".join([  # Cuadros de indicadores
        _tarjeta("Publicaciones del artículo", ind["publicaciones"]),
        _tarjeta("Precio mínimo", _usd(ind["precio_min"])),
        _tarjeta("Precio promedio", _usd(ind["precio_prom"])),
        _tarjeta("Precio máximo", _usd(ind["precio_max"])),
        _tarjeta("Calificación promedio", ind["calificacion_prom"]),
        _tarjeta("Completitud de los datos", f'{completitud(df)} %'),
    ])

    return f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>JBL Tune 520BT en Amazon</title>
<style>
:root{{--bg:#f6f7f9;--card:#fff;--ink:#16202b;--muted:#5b6673;--line:#dde2e8;--accent:#2e5c8a}}
@media (prefers-color-scheme:dark){{:root{{--bg:#11161c;--card:#1a2129;--ink:#e8edf2;--muted:#9aa6b2;--line:#2c3540;--accent:#7fb0e0}}}}
body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,-apple-system,Segoe UI,Roboto,sans-serif}}
main{{max-width:1000px;margin:auto;padding:24px 16px}}
h1{{margin:0 0 4px;font-size:1.6rem}} p.sub{{margin:0 0 20px;color:var(--muted)}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin-bottom:24px}}
.kpi{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 14px}}
.kpi span{{display:block;color:var(--muted);font-size:.8rem}} .kpi strong{{font-size:1.35rem}}
.tabla{{overflow-x:auto;background:var(--card);border:1px solid var(--line);border-radius:10px}}
table{{border-collapse:collapse;width:100%;font-size:.9rem}}
th,td{{padding:8px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}}
th{{color:var(--muted);font-weight:600}} td.num{{text-align:right;white-space:nowrap}}
.bar{{height:6px;background:var(--line);border-radius:3px;margin-top:4px;min-width:90px}}
.bar i{{display:block;height:100%;background:var(--accent);border-radius:3px}}
a{{color:var(--accent)}} footer{{margin-top:20px;color:var(--muted);font-size:.8rem}}
</style></head>
<body><main>
<h1>Audífonos JBL Tune 520BT en Amazon</h1>
<p class="sub">Datos obtenidos con web scraping (Evidencia 1) y publicados automáticamente con GitHub Actions (Evidencia 2).</p>
<section class="grid">{kpis}</section>
<h2>Publicaciones del artículo</h2>
<div class="tabla"><table>
<thead><tr><th>ASIN</th><th>Título</th><th>Precio</th><th>Calif.</th><th>N.º calif.</th></tr></thead>
<tbody>{"".join(filas)}</tbody></table></div>
<footer>Datos del {html.escape(fecha_datos)} · {len(df)} resultados de búsqueda ·
versión {html.escape(version)} · publicado {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC ·
<a href="datos.csv">descargar CSV</a></footer>
</main></body></html>"""


def generar_sitio(ruta_csv, carpeta_salida, fecha_datos, version):
    """Crea la carpeta del sitio con index.html y una copia del CSV."""
    salida = Path(carpeta_salida)  # Carpeta donde queda el sitio
    salida.mkdir(parents=True, exist_ok=True)  # La creamos si no existe
    df = cargar_datos(ruta_csv)  # Leemos los datos
    (salida / "index.html").write_text(construir_html(df, fecha_datos, version), encoding="utf-8")  # Página
    shutil.copy(ruta_csv, salida / "datos.csv")  # Copia del CSV para descargar
    return salida / "index.html"  # Ruta de la página creada


if __name__ == "__main__":  # Se ejecuta con: python -m scraper.reporte
    p = argparse.ArgumentParser(description="Genera el tablero web del proyecto")  # Opciones de la terminal
    p.add_argument("--datos", default="data/resultados_amazon.csv")  # CSV de entrada
    p.add_argument("--salida", default="site")  # Carpeta de salida
    p.add_argument("--fecha", default="28 de octubre de 2026")  # Fecha de los datos
    a = p.parse_args()  # Leemos las opciones
    version = os.environ.get("GITHUB_SHA", "local")[:7]  # En GitHub Actions: los 7 primeros caracteres del commit
    print("Sitio generado en:", generar_sitio(a.datos, a.salida, a.fecha, version))  # Confirmación
