"""Lectura del HTML de una búsqueda de Amazon con BeautifulSoup."""
from bs4 import BeautifulSoup  # BeautifulSoup: convierte el HTML en un árbol que se puede recorrer

from scraper.limpieza import limpiar_registro  # Función común de limpieza

# Selectores CSS de cada dato dentro de una tarjeta de resultado de Amazon
SEL_TARJETA = 'div[data-component-type="s-search-result"]'  # Cada resultado de la búsqueda
SELECTORES = {
    "precio_actual": ["span.a-price:not(.a-text-price) span.a-offscreen"],  # Precio que se paga hoy
    "precio_anterior": ["span.a-price.a-text-price span.a-offscreen"],  # Precio tachado
    "calificacion": ["span.a-icon-alt"],  # "4.6 out of 5 stars"
    "opiniones": ["span.a-size-base.s-underline-text", "a[href*='customerReviews'] span"],  # "(6.6K)"
    "envio": ["[data-cy='delivery-recipe']", ".s-align-children-center"],  # Texto de entrega
}
SEL_PRIME = "i.a-icon-prime, [aria-label='Amazon Prime']"  # Ícono de Prime (no tiene texto)
SEL_PATROCINADO = ".puis-sponsored-label-text, .s-sponsored-label-text"  # Etiqueta "Patrocinado"


def esta_bloqueado(html):
    """True si Amazon respondió con un CAPTCHA o con una página sin resultados."""
    if not html:  # Sin contenido...
        return True  # ...lo tratamos como bloqueo
    bajo = html.lower()  # Minúsculas para buscar sin importar mayúsculas
    if "captcha" in bajo or "api-services-support@amazon.com" in bajo:  # Señales típicas del CAPTCHA
        return True  # ...bloqueado
    return 'data-component-type="s-search-result"' not in html  # Sin tarjetas = bloqueo


def _texto(nodo, selectores):
    """Devuelve el texto del primer selector que exista dentro del nodo."""
    for sel in selectores:  # Probamos los selectores en orden
        e = nodo.select_one(sel)  # Primer elemento que coincide
        if e and e.get_text(strip=True):  # Si existe y tiene texto...
            return e.get_text(" ", strip=True)  # ...lo devolvemos
    return None  # Ninguno coincidió


def extraer_con_bs4(html):
    """Recibe el HTML de una búsqueda y devuelve la lista de resultados limpios."""
    sopa = BeautifulSoup(html, "html.parser")  # Árbol del HTML (parser incluido en Python)
    registros = []  # Aquí irán los resultados
    for t in sopa.select(SEL_TARJETA):  # Recorremos cada tarjeta
        if not t.get("data-asin"):  # Tarjetas vacías sin ASIN...
            continue  # ...se saltan
        crudo = {campo: _texto(t, sels) for campo, sels in SELECTORES.items()}  # Textos de cada campo
        crudo["asin"] = t["data-asin"]  # ASIN: atributo de la tarjeta
        crudo["titulo"] = " ".join(h.get_text(" ", strip=True) for h in t.select("h2"))  # Marca + nombre
        crudo["prime"] = t.select_one(SEL_PRIME) is not None  # Prime: basta con que exista el ícono
        crudo["patrocinado"] = t.select_one(SEL_PATROCINADO) is not None  # Anuncio pagado
        crudo["texto_completo"] = t.get_text(" ", strip=True)  # Todo el texto (para "comprados")
        registros.append(limpiar_registro(crudo))  # Limpiamos y guardamos
    return registros  # Lista de diccionarios
