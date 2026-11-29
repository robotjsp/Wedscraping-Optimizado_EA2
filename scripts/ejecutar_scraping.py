"""Ejecuta el pipeline de scraping desde la terminal.

Uso:   python scripts/ejecutar_scraping.py
La configuración se toma de variables de entorno (PRODUCTO, FECHA_LIMITE, ORIGEN...).
Si Amazon bloquea la petición, NO borra los datos anteriores y termina sin error,
para que el workflow de GitHub Actions siga con los pasos siguientes.
"""
import os  # os: variables de entorno (GITHUB_OUTPUT)
import sys  # sys: código de salida del programa
from pathlib import Path  # Path: rutas de archivos

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))  # Permite importar el paquete "scraper"

from scraper.config import cargar_config  # noqa: E402  (import después de ajustar la ruta)
from scraper.pipeline import ejecutar_pipeline  # noqa: E402
from scraper.registro import configurar_registro  # noqa: E402


def main():
    config = cargar_config()  # Lee las variables de entorno
    configurar_registro(config.ruta_log)  # Activa el registro en logs/pipeline.log
    resultado = ejecutar_pipeline(config)  # Corre el pipeline completo
    print("Resultado:", resultado)  # Resumen en pantalla
    salida_github = os.environ.get("GITHUB_OUTPUT")  # Archivo especial de GitHub Actions
    if salida_github:  # Solo existe cuando corre dentro de un workflow
        with open(salida_github, "a", encoding="utf-8") as f:
            f.write(f"estado={resultado['estado']}\n")  # Los pasos siguientes pueden leer steps.<id>.outputs.estado
    return 0  # Siempre 0: un bloqueo de Amazon no es un error del programa


if __name__ == "__main__":
    sys.exit(main())  # Ejecutamos y devolvemos el código de salida
