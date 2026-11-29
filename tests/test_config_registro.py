"""Pruebas de la configuración por variables de entorno y del registro (log)."""
from datetime import date

import pytest

from scraper.config import cargar_config
from scraper.registro import configurar_registro


def test_config_usa_valores_por_defecto():
    c = cargar_config({})  # Sin variables de entorno
    assert c.producto == "JBL Tune 520BT"
    assert c.fecha_limite == date(2026, 12, 9)  # Fecha límite del cronograma
    assert c.pausa == 2.0


def test_config_lee_variables_de_entorno():
    c = cargar_config({"PRODUCTO": "JBL Tune 720BT", "FECHA_LIMITE": "2026-12-31", "ORIGEN": "GitHub Actions"})
    assert c.producto == "JBL Tune 720BT"  # Cambia sin tocar el código
    assert c.fecha_limite == date(2026, 12, 31)
    assert c.origen == "GitHub Actions"


def test_config_variable_vacia_usa_el_valor_por_defecto():
    assert cargar_config({"PRODUCTO": ""}).producto == "JBL Tune 520BT"  # GitHub manda "" si la variable no existe


def test_config_fecha_mal_escrita():
    with pytest.raises(ValueError, match="AAAA-MM-DD"):  # Mensaje claro para quien configure mal
        cargar_config({"FECHA_LIMITE": "9 de diciembre"})


def test_registro_escribe_en_archivo(tmp_path):
    ruta = tmp_path / "logs" / "pipeline.log"  # Carpeta que todavía no existe
    log = configurar_registro(str(ruta))
    log.info("HTTP 200 OK - prueba")
    for manejador in log.handlers:
        manejador.flush()  # Asegura que se escriba en el disco
    assert "[INFO] HTTP 200 OK - prueba" in ruta.read_text(encoding="utf-8")


def test_registro_no_duplica_lineas(tmp_path):
    ruta = tmp_path / "pipeline.log"
    configurar_registro(str(ruta))
    log = configurar_registro(str(ruta))  # Configurarlo dos veces (como al re-ejecutar una celda de Jupyter)
    log.info("una sola vez")
    for manejador in log.handlers:
        manejador.flush()
    assert ruta.read_text(encoding="utf-8").count("una sola vez") == 1
