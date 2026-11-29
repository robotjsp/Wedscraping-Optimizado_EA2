"""Filtro del artículo e indicadores de precio y reputación."""
from decimal import ROUND_HALF_UP, Decimal  # Decimal: redondeo exacto de dinero (42.095 -> 42.10)

import pandas as pd  # pandas: tablas de datos


def _dinero(valor):
    """Redondea a 2 decimales como se hace con el dinero (la mitad sube)."""
    return float(Decimal(str(valor)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def cargar_datos(ruta_csv):
    """Lee el CSV de resultados y devuelve una tabla de pandas."""
    return pd.read_csv(ruta_csv, encoding="utf-8")  # Lectura con tildes correctas


def filtrar_articulo(df, marca="JBL", modelo="520"):
    """Deja solo las filas cuyo título tiene la marca Y el modelo.

    En la Evidencia 1 se filtraba solo por "520" y se coló el Sony WH-CH520.
    Exigir también la marca corrige ese error.
    """
    titulo = df["titulo"].fillna("").str.lower()  # Títulos en minúsculas (vacíos -> "")
    es_articulo = titulo.str.contains(marca.lower(), regex=False) & titulo.str.contains(modelo, regex=False)
    return df[es_articulo].drop_duplicates(subset="asin").copy()  # Un ASIN = un producto


def indicadores(df_articulo):
    """Calcula los indicadores del artículo. Devuelve un diccionario."""
    con_precio = df_articulo["precio_actual"].dropna()  # Solo filas con precio
    n = len(df_articulo)  # Número de publicaciones

    def pct(serie):  # Porcentaje de valores verdaderos
        return round(float(100 * serie.mean()), 1) if n else 0.0  # float(): número normal de Python

    return {
        "publicaciones": n,  # Publicaciones únicas del artículo
        "con_precio": int(con_precio.size),  # Cuántas muestran precio
        "precio_min": _dinero(con_precio.min()) if con_precio.size else None,  # Precio más bajo
        "precio_prom": _dinero(con_precio.mean()) if con_precio.size else None,  # Precio promedio
        "precio_max": _dinero(con_precio.max()) if con_precio.size else None,  # Precio más alto
        "pct_descuento": pct(df_articulo["descuento_pct"].notna()),  # % con descuento
        "pct_envio_gratis": pct(df_articulo["envio_gratis"].astype(bool)),  # % con envío gratis
        "calificacion_prom": round(float(df_articulo["calificacion"].mean()), 2) if n else None,  # Estrellas
        "max_opiniones": int(df_articulo["opiniones"].max()) if n else None,  # Publicación más reseñada
    }


def completitud(df):
    """% de filas que tienen título y precio a la vez (métrica de éxito)."""
    if df.empty:  # Sin filas...
        return 0.0  # ...0 %
    completas = df["titulo"].fillna("").ne("") & df["precio_actual"].notna()  # Título Y precio
    return round(100 * completas.mean(), 1)  # Porcentaje con un decimal
