"""Registro (log) del pipeline: guarda en un archivo y muestra en pantalla qué pasó y cuándo.

Idea tomada del código de referencia del docente (logs/pipeline.log), organizada en
una función para poder usarla desde el script, el cuaderno y las pruebas.
"""
import logging  # logging: librería estándar de Python para registros
from pathlib import Path  # Path: rutas de archivos

NOMBRE = "scraper"  # Nombre del registro del proyecto
FORMATO = "%(asctime)s [%(levelname)s] %(message)s"  # Ej.: 2026-11-29 10:00:00 [INFO] HTTP 200 OK


def configurar_registro(ruta_log="logs/pipeline.log"):
    """Devuelve el registro del proyecto, escribiendo en `ruta_log` y en la consola."""
    Path(ruta_log).parent.mkdir(parents=True, exist_ok=True)  # Crea la carpeta logs/ si no existe
    registro = logging.getLogger(NOMBRE)  # Registro con nombre propio (no el global de Python)
    registro.setLevel(logging.INFO)  # Guarda mensajes de nivel INFO o más graves
    for manejador in list(registro.handlers):  # Si ya estaba configurado (por ejemplo, en Jupyter)...
        registro.removeHandler(manejador)  # ...quitamos los manejadores viejos para no duplicar líneas
        manejador.close()
    formato = logging.Formatter(FORMATO)  # Formato de cada línea
    archivo = logging.FileHandler(ruta_log, encoding="utf-8")  # Manejador que escribe en el archivo
    consola = logging.StreamHandler()  # Manejador que escribe en pantalla
    for manejador in (archivo, consola):
        manejador.setFormatter(formato)  # Mismo formato para ambos
        registro.addHandler(manejador)  # Lo conectamos al registro
    return registro


def obtener_registro():
    """Registro del proyecto (si nadie lo configuró, los mensajes no se pierden: van a Python)."""
    return logging.getLogger(NOMBRE)
