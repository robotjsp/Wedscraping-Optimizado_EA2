"""Funciones para convertir los textos de Amazon en números limpios."""
import re  # re: expresiones regulares para encontrar números dentro del texto

DOMINIO = "https://www.amazon.com"  # Tienda de Amazon que usamos para armar los enlaces


def a_precio(texto):
    """Convierte "$1,249.99" o "US$49.95" en 1249.99 (número decimal)."""
    if not texto:  # Si no hay texto...
        return None  # ...no hay precio
    encontrado = re.search(r"\d[\d,]*\.?\d*", texto)  # Buscamos el número (comas de miles y punto decimal)
    if not encontrado:  # Si el texto no tiene números...
        return None  # ...no hay precio
    return float(encontrado.group().replace(",", ""))  # Quitamos las comas y lo pasamos a número


def a_decimal(texto):
    """Convierte "4.6 out of 5 stars" o "4,6 de 5 estrellas" en 4.6."""
    if not texto:  # Si no hay texto...
        return None  # ...devolvemos vacío
    encontrado = re.search(r"\d+(?:[.,]\d+)?", texto)  # Primer número del texto (con punto o coma)
    if not encontrado:  # Si no hay número...
        return None  # ...vacío
    return float(encontrado.group().replace(",", "."))  # Coma -> punto y a número


def a_cantidad(texto):
    """Convierte "(12,345)" -> 12345, "(6.6K)" -> 6600 y "1 mil" -> 1000."""
    if not texto:  # Si no hay texto...
        return None  # ...vacío
    t = texto.lower().replace("\xa0", " ")  # Minúsculas y espacios normales
    m = re.search(r"(\d[\d.,]*)\s*(k|mil)?", t)  # Número y, si existe, el sufijo de miles
    if not m:  # Si no hay número...
        return None  # ...vacío
    numero, sufijo = m.group(1), m.group(2)  # Separamos número y sufijo
    if sufijo:  # Si dice "K" o "mil"...
        return int(float(numero.replace(",", ".")) * 1000)  # ...multiplicamos por mil
    return int(re.sub(r"[.,]", "", numero))  # Si no, quitamos separadores de miles


def comprados_del_texto(texto):
    """Lee frases como "10K+ bought in past month" y devuelve 10000."""
    patron = r"(\d[\d.,]*\s*(?:k|mil)?)\+?\s*(?:bought|comprad)"  # Número antes de "bought" o "comprados"
    m = re.search(patron, (texto or "").lower())  # Buscamos la frase en minúsculas
    return a_cantidad(m.group(1)) if m else None  # Convertimos el número o devolvemos vacío


def limpiar_registro(r):
    """Recibe un diccionario con textos "crudos" y devuelve los datos limpios."""
    actual = a_precio(r.get("precio_actual"))  # Precio actual en USD
    anterior = a_precio(r.get("precio_anterior"))  # Precio anterior (tachado) en USD
    asin = r.get("asin") or None  # Código único del producto en Amazon
    texto = r.get("texto_completo") or ""  # Todo el texto de la tarjeta
    hay_descuento = bool(actual and anterior and anterior > actual)  # Solo hay descuento si antes costaba más
    return {
        "asin": asin,  # Código del producto
        "titulo": re.sub(r"\s+", " ", r.get("titulo") or "").strip(),  # Título sin espacios dobles
        "precio_actual": actual,  # USD
        "precio_anterior": anterior,  # USD
        "descuento_pct": round(100 * (1 - actual / anterior)) if hay_descuento else None,  # % de descuento
        "calificacion": a_decimal(r.get("calificacion")),  # Estrellas de 1 a 5
        "opiniones": a_cantidad(r.get("opiniones")),  # Número de calificaciones
        "comprados_mes": comprados_del_texto(texto),  # Compras del último mes
        "prime": bool(r.get("prime")),  # True si tiene el ícono de Prime
        "envio_gratis": any(p in (r.get("envio") or "").lower() for p in ("free", "gratis")),  # Envío gratis
        "patrocinado": bool(r.get("patrocinado")) or texto.strip().lower().startswith(("sponsored", "patrocinado")),
        "enlace": f"{DOMINIO}/dp/{asin}" if asin else None,  # Enlace corto y estable al producto
    }
