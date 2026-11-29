"""Pruebas de las funciones de limpieza (convierten texto en números)."""
import pytest  # pytest: framework de pruebas

from scraper.limpieza import a_cantidad, a_decimal, a_precio, comprados_del_texto, limpiar_registro


@pytest.mark.parametrize("texto, esperado", [  # Varios casos con una sola prueba
    ("$39.95", 39.95),  # Formato normal
    ("US$1,249.99", 1249.99),  # Con separador de miles
    ("Precio: $29", 29.0),  # Sin decimales
    ("", None),  # Vacío
    (None, None),  # Sin dato
    ("sin precio", None),  # Texto sin números
])
def test_a_precio(texto, esperado):
    assert a_precio(texto) == esperado  # El resultado debe ser el esperado


@pytest.mark.parametrize("texto, esperado", [
    ("4.6 out of 5 stars", 4.6),  # Amazon en inglés
    ("4,6 de 5 estrellas", 4.6),  # Amazon en español
    (None, None),
])
def test_a_decimal(texto, esperado):
    assert a_decimal(texto) == esperado


@pytest.mark.parametrize("texto, esperado", [
    ("(12,345)", 12345),  # Con paréntesis y coma
    ("(6.6K)", 6600),  # Abreviado en miles
    ("1 mil", 1000),  # En español
    ("714", 714),  # Número simple
    (None, None),
])
def test_a_cantidad(texto, esperado):
    assert a_cantidad(texto) == esperado


def test_comprados_del_texto():
    assert comprados_del_texto("10K+ bought in past month") == 10000  # Inglés
    assert comprados_del_texto("Más de 200 comprados el mes pasado") == 200  # Español
    assert comprados_del_texto("sin información") is None  # Sin la frase


def test_limpiar_registro_calcula_descuento_y_enlace():
    r = limpiar_registro({"asin": "B0D9KS8RNN", "titulo": "  JBL   Tune 520BT ",
                          "precio_actual": "$29.00", "precio_anterior": "$59.95",
                          "envio": "FREE delivery"})  # Datos crudos como los da Amazon
    assert r["titulo"] == "JBL Tune 520BT"  # Quita espacios dobles
    assert r["descuento_pct"] == 52  # 1 - 29/59.95 = 52 %
    assert r["envio_gratis"] is True  # "FREE" = envío gratis
    assert r["enlace"] == "https://www.amazon.com/dp/B0D9KS8RNN"  # Enlace armado con el ASIN


def test_sin_descuento_si_precio_anterior_es_menor():
    r = limpiar_registro({"precio_actual": "$50", "precio_anterior": "$40"})  # Caso raro
    assert r["descuento_pct"] is None  # No es un descuento
