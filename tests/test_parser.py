"""Pruebas del lector de HTML con una página de muestra guardada (no usa internet)."""
from pathlib import Path  # Path: rutas de archivos

import pytest

from scraper.descarga import url_busqueda
from scraper.parser_bs4 import esta_bloqueado, extraer_con_bs4

MUESTRA = Path(__file__).parent / "fixtures" / "amazon_busqueda_muestra.html"  # Página de prueba


@pytest.fixture
def resultados():
    return extraer_con_bs4(MUESTRA.read_text(encoding="utf-8"))  # Extraemos una sola vez por prueba


def test_salta_tarjetas_sin_asin(resultados):
    assert [r["asin"] for r in resultados] == ["B0BQPNMXQV", "B0XYZ12345"]  # La tarjeta vacía no cuenta


def test_extrae_campos_del_primer_resultado(resultados):
    r = resultados[0]  # Primer producto de la muestra
    assert r["titulo"].startswith("JBL Tune 520BT")  # Marca + nombre unidos
    assert r["precio_actual"] == 39.95
    assert r["precio_anterior"] == 49.95
    assert r["descuento_pct"] == 20
    assert r["calificacion"] == 4.5
    assert r["opiniones"] == 6600  # "(6.6K)"
    assert r["comprados_mes"] == 10000  # "10K+ bought in past month"
    assert r["prime"] is True and r["patrocinado"] is False


def test_detecta_anuncio_patrocinado(resultados):
    assert resultados[1]["patrocinado"] is True  # Tiene la etiqueta "Sponsored"


@pytest.mark.parametrize("html, bloqueado", [
    ("", True),  # Página vacía
    ("<html>Enter the characters you see below - captcha</html>", True),  # CAPTCHA
    ("<html><body>Sin resultados</body></html>", True),  # Sin tarjetas
    ('<div data-component-type="s-search-result" data-asin="X"></div>', False),  # Página normal
])
def test_esta_bloqueado(html, bloqueado):
    assert esta_bloqueado(html) is bloqueado


def test_url_busqueda():
    assert url_busqueda("JBL Tune 520BT") == "https://www.amazon.com/s?k=JBL+Tune+520BT"


def test_descargar_busqueda_sin_internet(monkeypatch):
    """Simula a Amazon con un objeto falso: la prueba no depende de internet."""
    from scraper import descarga  # Módulo que vamos a probar

    class RespuestaFalsa:  # Imita la respuesta de requests
        status_code = 200
        text = "<html>ok</html>"

    class SesionFalsa:  # Imita requests.Session y guarda las URL visitadas
        def __init__(self):
            self.headers, self.visitadas = {}, []

        def get(self, url, timeout):
            self.visitadas.append(url)
            return RespuestaFalsa()

    sesion = SesionFalsa()
    monkeypatch.setattr(descarga.requests, "Session", lambda: sesion)  # Reemplazamos la sesión real
    codigo, html = descarga.descargar_busqueda("JBL Tune 520BT", pausa=0)
    assert codigo == 200 and html == "<html>ok</html>"
    # Primero la portada (cookies) y luego la búsqueda
    assert sesion.visitadas == ["https://www.amazon.com", "https://www.amazon.com/s?k=JBL+Tune+520BT"]
