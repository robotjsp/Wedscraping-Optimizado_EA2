"""Pipeline completo: revisar fecha límite -> descargar -> auditar -> extraer -> guardar -> historial.

Lo usan el script `scripts/ejecutar_scraping.py`, el workflow programado de GitHub
Actions y el cuaderno de Colab. Nunca borra los datos buenos: si Amazon bloquea,
solo deja constancia en el historial y en el registro.
"""
import csv  # csv: para agregar filas al historial
from datetime import datetime, timezone  # Fecha y hora en UTC (la misma que usa GitHub Actions)
from pathlib import Path  # Path: rutas de archivos

import pandas as pd  # pandas: tablas

from scraper.analisis import filtrar_articulo  # Filtro JBL + 520
from scraper.descarga import auditar_codigo, descargar_busqueda, url_busqueda
from scraper.parser_bs4 import esta_bloqueado, extraer_con_bs4
from scraper.registro import obtener_registro

COLUMNAS_DATOS = ["asin", "titulo", "precio_actual", "precio_anterior", "descuento_pct", "calificacion",
                  "opiniones", "comprados_mes", "prime", "envio_gratis", "patrocinado", "enlace",
                  "herramienta", "fuente"]  # Mismas columnas del CSV de la Evidencia 1
COLUMNAS_HISTORIAL = ["fecha_utc", "origen", "producto", "codigo_http", "estado",
                      "resultados", "del_articulo", "precio_min_usd"]  # Una fila por ejecución


def _agregar_historial(ruta, fila):
    """Agrega una fila al historial (crea el archivo con encabezados si no existe)."""
    ruta = Path(ruta)  # Ruta del historial
    ruta.parent.mkdir(parents=True, exist_ok=True)  # Crea la carpeta si hace falta
    nuevo = not ruta.exists()  # ¿Es la primera fila?
    with ruta.open("a", newline="", encoding="utf-8") as f:  # "a": agrega al final sin borrar
        escritor = csv.DictWriter(f, fieldnames=COLUMNAS_HISTORIAL)  # Escritor por nombre de columna
        if nuevo:
            escritor.writeheader()  # Encabezados solo la primera vez
        escritor.writerow(fila)  # La fila de esta ejecución


def ejecutar_pipeline(config, ahora=None, descargar=descargar_busqueda):
    """Ejecuta el pipeline y devuelve un diccionario con el resultado.

    `ahora` y `descargar` se pueden reemplazar en las pruebas para no depender
    de la fecha real ni de internet.
    """
    log = obtener_registro()  # Registro del proyecto
    ahora = ahora or datetime.now(timezone.utc)  # Fecha y hora de esta ejecución
    fila = {"fecha_utc": ahora.strftime("%Y-%m-%d %H:%M"), "origen": config.origen,
            "producto": config.producto, "codigo_http": "", "estado": "",
            "resultados": 0, "del_articulo": 0, "precio_min_usd": ""}  # Fila del historial

    # 1) Fecha límite: después de esta fecha el scraping programado ya no debe correr
    if ahora.date() > config.fecha_limite:
        log.warning("Fecha límite %s superada: no se ejecuta el scraping.", config.fecha_limite)
        fila["estado"] = "fuera_de_plazo"
        _agregar_historial(config.ruta_historial, fila)
        return fila

    # 2) Descarga y auditoría del código HTTP
    log.info("Inicio del pipeline: producto='%s', origen=%s", config.producto, config.origen)
    codigo, html = descargar(config.producto, pausa=config.pausa)  # Petición a Amazon
    categoria = auditar_codigo(codigo, url_busqueda(config.producto))  # exito / bloqueado / ...
    fila["codigo_http"] = codigo if codigo is not None else ""

    # 3) Si no hubo éxito o llegó un CAPTCHA, se conservan los datos anteriores
    if categoria != "exito" or esta_bloqueado(html):
        fila["estado"] = "bloqueado" if categoria in ("exito", "bloqueado") else categoria
        log.warning("Estado '%s': se conservan los datos anteriores.", fila["estado"])
        _agregar_historial(config.ruta_historial, fila)
        return fila

    # 4) Extracción con BeautifulSoup y filtro del artículo
    df = pd.DataFrame(extraer_con_bs4(html))  # Tabla con todos los resultados de la búsqueda
    if df.empty:  # Página válida pero sin tarjetas
        fila["estado"] = "sin_resultados"
        log.warning("La página no trajo resultados: se conservan los datos anteriores.")
        _agregar_historial(config.ruta_historial, fila)
        return fila
    df["herramienta"], df["fuente"] = "BeautifulSoup", "en vivo"  # Origen de los datos
    articulo = filtrar_articulo(df, config.marca, config.modelo)  # Solo el artículo elegido

    # 5) Guardar los datos nuevos y el historial
    Path(config.ruta_datos).parent.mkdir(parents=True, exist_ok=True)
    df.reindex(columns=COLUMNAS_DATOS).to_csv(config.ruta_datos, index=False, encoding="utf-8")
    precios = articulo["precio_actual"].dropna()  # Precios del artículo
    fila.update(estado="actualizado", resultados=len(df), del_articulo=len(articulo),
                precio_min_usd=f"{precios.min():.2f}" if len(precios) else "")
    _agregar_historial(config.ruta_historial, fila)
    log.info("Resumen -> %s resultados, %s del artículo, precio mínimo US$%s",
             fila["resultados"], fila["del_articulo"], fila["precio_min_usd"] or "—")
    return fila
