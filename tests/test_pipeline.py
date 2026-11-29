"""Pruebas del pipeline completo y de la auditoría HTTP, sin internet (descarga simulada)."""
import csv
import logging
from datetime import datetime, timezone
from pathlib import Path

import pytest
import requests

from scraper import descarga
from scraper.config import cargar_config
from scraper.descarga import auditar_codigo
from scraper.pipeline import ejecutar_pipeline

MUESTRA = (Path(__file__).parent / "fixtures" / "amazon_busqueda_muestra.html").read_text(encoding="utf-8")
ANTES_DEL_LIMITE = datetime(2026, 11, 26, 0, 0, tzinfo=timezone.utc)  # Un miércoles de la programación
DESPUES_DEL_LIMITE = datetime(2026, 12, 10, 0, 0, tzinfo=timezone.utc)  # Ya pasó el 9 de diciembre


@pytest.fixture
def config(tmp_path):
    """Configuración que escribe en una carpeta temporal (no toca los datos reales)."""
    return cargar_config({"RUTA_DATOS": str(tmp_path / "datos.csv"),
                          "RUTA_HISTORIAL": str(tmp_path / "historial.csv"),
                          "PAUSA_SEGUNDOS": "0", "ORIGEN": "pruebas"})


def descarga_falsa(codigo, html):
    """Crea una función que imita a descargar_busqueda sin conectarse a Amazon."""
    def _descargar(producto, pausa):
        return codigo, html
    return _descargar


def leer_historial(config):
    with open(config.ruta_historial, encoding="utf-8") as f:
        return list(csv.DictReader(f))


@pytest.mark.parametrize("codigo, categoria", [
    (200, "exito"), (503, "bloqueado"), (429, "bloqueado"), (404, "no_encontrado"),
    (500, "error_servidor"), (301, "inesperado"), (None, "sin_conexion"),
])
def test_auditar_codigo(codigo, categoria):
    assert auditar_codigo(codigo, "https://www.amazon.com/s?k=x") == categoria


def test_auditoria_registra_bloqueo_como_advertencia(caplog):
    with caplog.at_level(logging.WARNING, logger="scraper"):
        auditar_codigo(503, "https://www.amazon.com/s?k=x")
    assert "HTTP 503" in caplog.text and "bloqueó" in caplog.text


def test_pipeline_exitoso_guarda_datos_e_historial(config):
    r = ejecutar_pipeline(config, ANTES_DEL_LIMITE, descarga_falsa(200, MUESTRA))
    assert r["estado"] == "actualizado"
    assert r["resultados"] == 2 and r["del_articulo"] == 1  # La muestra tiene 1 JBL 520 y 1 Soundcore
    assert r["precio_min_usd"] == "39.95"
    assert Path(config.ruta_datos).exists()  # Se escribió el CSV de datos
    assert leer_historial(config)[0]["codigo_http"] == "200"


def test_pipeline_bloqueado_conserva_los_datos(config):
    Path(config.ruta_datos).write_text("datos buenos anteriores", encoding="utf-8")
    r = ejecutar_pipeline(config, ANTES_DEL_LIMITE, descarga_falsa(503, "<html>captcha</html>"))
    assert r["estado"] == "bloqueado"
    assert Path(config.ruta_datos).read_text(encoding="utf-8") == "datos buenos anteriores"  # No se borró nada
    assert leer_historial(config)[0]["estado"] == "bloqueado"


def test_pipeline_captcha_con_codigo_200(config):
    r = ejecutar_pipeline(config, ANTES_DEL_LIMITE, descarga_falsa(200, "<html>Type the characters - captcha</html>"))
    assert r["estado"] == "bloqueado"  # Amazon a veces responde 200 pero con CAPTCHA


def test_pipeline_sin_conexion(config):
    r = ejecutar_pipeline(config, ANTES_DEL_LIMITE, descarga_falsa(None, ""))
    assert r["estado"] == "sin_conexion"


def test_pipeline_respeta_fecha_limite(config):
    def no_debe_llamarse(producto, pausa):
        raise AssertionError("No debe descargar después de la fecha límite")
    r = ejecutar_pipeline(config, DESPUES_DEL_LIMITE, no_debe_llamarse)
    assert r["estado"] == "fuera_de_plazo"


def test_historial_acumula_ejecuciones(config):
    ejecutar_pipeline(config, ANTES_DEL_LIMITE, descarga_falsa(503, ""))
    ejecutar_pipeline(config, ANTES_DEL_LIMITE, descarga_falsa(200, MUESTRA))
    estados = [f["estado"] for f in leer_historial(config)]
    assert estados == ["bloqueado", "actualizado"]  # Una fila por ejecución, en orden


def test_descarga_sin_internet_no_detiene_el_programa(monkeypatch):
    class SesionSinRed:  # Imita una sesión que no puede conectarse
        headers = {}

        def get(self, url, timeout):
            raise requests.exceptions.ConnectionError("sin red")

    monkeypatch.setattr(descarga.requests, "Session", SesionSinRed)
    assert descarga.descargar_busqueda("JBL", pausa=0) == (None, "")
