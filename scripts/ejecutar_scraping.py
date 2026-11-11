"""Ejecuta el scraping en vivo y guarda los resultados en data/.

Uso:  python scripts/ejecutar_scraping.py --producto "JBL Tune 520BT"
Si Amazon bloquea la petición, NO borra los datos anteriores y termina sin error.
"""
import argparse  # argparse: opciones de la terminal
import sys  # sys: código de salida del programa
from pathlib import Path  # Path: rutas de archivos

import pandas as pd  # pandas: tablas

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))  # Permite importar el paquete "scraper"

from scraper.descarga import descargar_busqueda  # noqa: E402  (import después de ajustar la ruta)
from scraper.parser_bs4 import esta_bloqueado, extraer_con_bs4  # noqa: E402


def main():
    p = argparse.ArgumentParser(description="Scraping en vivo de Amazon")  # Opciones
    p.add_argument("--producto", default="JBL Tune 520BT")  # Producto a buscar
    p.add_argument("--salida", default="data/resultados_amazon.csv")  # Archivo de salida
    a = p.parse_args()  # Leemos las opciones

    codigo, html = descargar_busqueda(a.producto)  # Descargamos la búsqueda
    print("Código HTTP:", codigo)  # 200 = bien, 503 = bloqueo
    if esta_bloqueado(html):  # ¿CAPTCHA o sin resultados?
        print("Amazon bloqueó la petición: se conservan los datos anteriores.")  # Avisamos
        return 0  # Terminamos sin error para no romper el pipeline

    df = pd.DataFrame(extraer_con_bs4(html))  # Extraemos y armamos la tabla
    df["herramienta"], df["fuente"] = "BeautifulSoup", "en vivo"  # Origen de los datos
    df.to_csv(a.salida, index=False, encoding="utf-8")  # Guardamos el CSV
    print(f"{len(df)} resultados guardados en {a.salida}")  # Confirmación
    return 0  # Todo bien


if __name__ == "__main__":
    sys.exit(main())  # Ejecutamos y devolvemos el código de salida
