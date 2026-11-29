"""Pruebas del análisis y del tablero web, con los datos reales de la Evidencia 1."""
from pathlib import Path

import pandas as pd

from scraper.analisis import cargar_datos, completitud, filtrar_articulo, indicadores
from scraper.reporte import generar_sitio

# Copia fija de los datos de la Evidencia 1: así las pruebas no cambian cuando el
# scraping programado actualiza data/resultados_amazon.csv
DATOS = Path(__file__).parent / "fixtures" / "resultados_ea1.csv"


def test_filtro_excluye_sony_wh_ch520():
    df = cargar_datos(DATOS)  # Datos reales
    art = filtrar_articulo(df)  # Solo JBL + 520
    assert "B0BS1RT9S2" not in set(art["asin"])  # El Sony WH-CH520 ya no se cuela
    assert len(art) == 6  # Seis publicaciones del JBL Tune 520BT
    assert art["titulo"].str.contains("JBL").all()  # Todas son JBL


def test_indicadores_del_articulo():
    ind = indicadores(filtrar_articulo(cargar_datos(DATOS)))
    assert ind["precio_min"] == 29.00  # Oferta más barata
    assert ind["precio_max"] == 59.95  # Más cara
    assert ind["precio_prom"] == 42.10  # (59.95 + 34.44 + 29.00 + 44.99) / 4 = 42.095 -> 42.10
    assert ind["con_precio"] == 4  # 2 de las 6 no muestran precio
    assert ind["calificacion_prom"] == 4.67


def test_completitud():
    df = pd.DataFrame({"titulo": ["a", "b", "", "c"], "precio_actual": [1.0, None, 2.0, 3.0]})
    assert completitud(df) == 50.0  # Solo 2 de 4 tienen título y precio
    assert completitud(df.iloc[0:0]) == 0.0  # Tabla vacía


def test_generar_sitio(tmp_path):
    pagina = generar_sitio(DATOS, tmp_path, "28 de octubre de 2026", "abc1234")  # Carpeta temporal
    contenido = pagina.read_text(encoding="utf-8")
    assert "JBL Tune 520BT" in contenido  # Título del tablero
    assert "US$29.00" in contenido  # Precio mínimo visible
    assert "abc1234" in contenido  # Versión del commit
    assert (tmp_path / "datos.csv").exists()  # CSV descargable
