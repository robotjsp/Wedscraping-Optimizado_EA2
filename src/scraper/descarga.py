"""Descarga de la página de búsqueda de Amazon con requests, con auditoría de códigos HTTP."""
import time  # time: pausas entre peticiones
from urllib.parse import quote_plus  # quote_plus: "JBL Tune 520BT" -> "JBL+Tune+520BT"

import requests  # requests: hace las peticiones HTTP

from scraper.limpieza import DOMINIO  # Dominio de Amazon
from scraper.registro import obtener_registro  # Registro (log) del proyecto

HEADERS = {
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"),  # Nos identificamos como Chrome
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",  # Queremos HTML
    "Accept-Language": "es-CO,es;q=0.9,en-US;q=0.8,en;q=0.7",  # Idioma preferido: español
}


def url_busqueda(producto):
    """Arma la URL de búsqueda de Amazon para un producto."""
    return f"{DOMINIO}/s?k={quote_plus(producto)}"  # Ej.: https://www.amazon.com/s?k=JBL+Tune+520BT


def auditar_codigo(codigo, url):
    """Clasifica el código HTTP y lo deja en el registro (auditoría, como en el código del docente).

    Devuelve una de estas categorías: "exito", "bloqueado", "no_encontrado",
    "error_servidor", "sin_conexion" o "inesperado".
    """
    log = obtener_registro()  # Registro del proyecto
    if codigo is None:  # Ni siquiera hubo respuesta
        log.critical("Sin conexión: no se obtuvo respuesta de %s", url)
        return "sin_conexion"
    if codigo == 200:  # Todo bien
        log.info("HTTP 200 OK - página descargada (%s)", url)
        return "exito"
    if codigo in (403, 429, 503):  # Códigos con los que Amazon suele bloquear robots
        log.warning("HTTP %s - Amazon bloqueó la petición (%s)", codigo, url)
        return "bloqueado"
    if codigo == 404:  # La página no existe
        log.warning("HTTP 404 Not Found - la página no existe (%s)", url)
        return "no_encontrado"
    if codigo >= 500:  # Falla del servidor
        log.error("HTTP %s - error del servidor (%s)", codigo, url)
        return "error_servidor"
    log.error("HTTP %s - respuesta inesperada (%s)", codigo, url)  # Cualquier otro código
    return "inesperado"


def descargar_busqueda(producto, pausa=2, timeout=30):
    """Visita la portada (cookies) y luego la búsqueda. Devuelve (código HTTP, html).

    Si no hay conexión, devuelve (None, "") en lugar de detener el programa.
    """
    sesion = requests.Session()  # La sesión guarda cookies, como un navegador
    sesion.headers.update(HEADERS)  # Usamos nuestros encabezados en todas las peticiones
    url = url_busqueda(producto)  # URL de la búsqueda
    try:
        sesion.get(DOMINIO, timeout=timeout)  # 1) Portada: recibimos cookies
        time.sleep(pausa)  # Pausa corta, como una persona
        respuesta = sesion.get(url, timeout=timeout)  # 2) La búsqueda
    except requests.exceptions.RequestException as error:  # Sin internet, tiempo agotado, DNS, etc.
        obtener_registro().critical("Fallo de conexión: %s", error)  # Lo registramos
        return None, ""  # Sin código y sin HTML
    return respuesta.status_code, respuesta.text  # Código (200 = bien, 503 = bloqueo) y HTML
