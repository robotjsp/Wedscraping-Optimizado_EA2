"""Pruebas de la aplicación web (tablero) y del resumen JSON que usa la prueba de humo de Docker."""
import json
from pathlib import Path

import pandas as pd

from scraper.reporte import construir_html, fecha_de_datos, generar_sitio

FIXTURES = Path(__file__).parent / "fixtures"  # Copias fijas: no cambian con el scraping programado
DATOS = FIXTURES / "resultados_ea1.csv"
HISTORIAL = FIXTURES / "historial_ejemplo.csv"


def test_sitio_completo(tmp_path):
    generar_sitio(DATOS, tmp_path, "28 de octubre de 2026", "abc1234", HISTORIAL)
    assert (tmp_path / "index.html").exists()
    assert (tmp_path / "historial.csv").exists()
    resumen = json.loads((tmp_path / "api" / "resumen.json").read_text(encoding="utf-8"))
    assert resumen["estado"] == "ok" and resumen["commit"] == "abc1234"
    assert resumen["indicadores"]["precio_min"] == 29.0
    assert resumen["ultima_ejecucion"]["codigo_http"] == "503"  # Última fila del historial


def test_tablero_muestra_historial_y_automatizacion(tmp_path):
    pagina = generar_sitio(DATOS, tmp_path, "28 de octubre de 2026", "abc1234", HISTORIAL)
    contenido = pagina.read_text(encoding="utf-8")
    assert "Bloqueado por Amazon" in contenido  # Estado del historial con texto amigable
    assert "9 de diciembre de 2026" in contenido  # Fecha límite de la programación
    assert "chart.js@4.4.1" in contenido  # Versión fija de la librería del gráfico


def test_titulo_malicioso_no_rompe_la_pagina():
    df = pd.DataFrame([{"asin": "X1", "titulo": "JBL 520 </script><script>alert(1)</script>",
                        "precio_actual": 10.0, "precio_anterior": None, "descuento_pct": None,
                        "calificacion": 4.0, "opiniones": 1, "envio_gratis": True, "enlace": "https://x"}])
    pagina = construir_html(df, "hoy", "abc1234")
    assert "</script><script>alert(1)" not in pagina  # El texto quedó escapado dentro del JSON


def test_fecha_de_datos_toma_la_ultima_actualizacion():
    assert fecha_de_datos(HISTORIAL, "sin fecha") == "2026-10-28"
    assert fecha_de_datos(None, "sin fecha") == "sin fecha"
