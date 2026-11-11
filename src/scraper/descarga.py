"""Descarga de la página de búsqueda de Amazon con requests."""
import time  # time: pausas entre peticiones
from urllib.parse import quote_plus  # quote_plus: "JBL Tune 520BT" -> "JBL+Tune+520BT"

import requests  # requests: hace las peticiones HTTP

from scraper.limpieza import DOMINIO  # Dominio de Amazon

HEADERS = {
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"),  # Nos identificamos como Chrome
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",  # Queremos HTML
    "Accept-Language": "es-CO,es;q=0.9,en-US;q=0.8,en;q=0.7",  # Idioma preferido: español
}


def url_busqueda(producto):
    """Arma la URL de búsqueda de Amazon para un producto."""
    return f"{DOMINIO}/s?k={quote_plus(producto)}"  # Ej.: https://www.amazon.com/s?k=JBL+Tune+520BT


def descargar_busqueda(producto, pausa=2, timeout=30):
    """Visita la portada (cookies) y luego la búsqueda. Devuelve (código HTTP, html)."""
    sesion = requests.Session()  # La sesión guarda cookies, como un navegador
    sesion.headers.update(HEADERS)  # Usamos nuestros encabezados en todas las peticiones
    sesion.get(DOMINIO, timeout=timeout)  # 1) Portada: recibimos cookies
    time.sleep(pausa)  # Pausa corta, como una persona
    respuesta = sesion.get(url_busqueda(producto), timeout=timeout)  # 2) La búsqueda
    return respuesta.status_code, respuesta.text  # Código (200 = bien, 503 = bloqueo) y HTML
