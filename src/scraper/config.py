"""Configuración del proyecto leída desde variables de entorno.

Así el mismo código funciona en el computador, en Google Colab, en Docker y en
GitHub Actions: solo cambian las variables, no el código.
"""
import os  # os.environ: las variables de entorno del sistema
from dataclasses import dataclass  # dataclass: crea una clase de datos sin escribir __init__
from datetime import date  # date: fechas sin hora


@dataclass(frozen=True)  # frozen=True: la configuración no se puede cambiar por accidente
class Config:
    producto: str  # Texto que se busca en Amazon
    marca: str  # Marca que debe tener el título para contar como el artículo
    modelo: str  # Modelo que debe tener el título
    fecha_limite: date  # Última fecha en que corre el scraping programado
    ruta_datos: str  # CSV con los resultados del último scraping exitoso
    ruta_historial: str  # CSV con una fila por cada ejecución del pipeline
    ruta_log: str  # Archivo de registro (log) del pipeline
    pausa: float  # Segundos de espera entre la portada y la búsqueda
    origen: str  # Dónde corre: "local", "Colab", "GitHub Actions", "Docker"


VALORES_POR_DEFECTO = {  # Valores que se usan si la variable de entorno no existe
    "PRODUCTO": "JBL Tune 520BT",
    "MARCA": "JBL",
    "MODELO": "520",
    "FECHA_LIMITE": "2026-12-09",  # Igual que en el código de referencia del docente
    "RUTA_DATOS": "data/resultados_amazon.csv",
    "RUTA_HISTORIAL": "data/historial_ejecuciones.csv",
    "RUTA_LOG": "logs/pipeline.log",
    "PAUSA_SEGUNDOS": "2",
    "ORIGEN": "local",
}


def cargar_config(entorno=None):
    """Lee la configuración. `entorno` permite pasar un diccionario en las pruebas."""
    entorno = os.environ if entorno is None else entorno  # Por defecto, las variables reales del sistema

    def valor(nombre):  # Toma la variable o, si está vacía, el valor por defecto
        return (entorno.get(nombre) or VALORES_POR_DEFECTO[nombre]).strip()

    try:
        fecha_limite = date.fromisoformat(valor("FECHA_LIMITE"))  # "2026-12-09" -> date(2026, 12, 9)
    except ValueError as error:  # Si la fecha viene mal escrita...
        raise ValueError("FECHA_LIMITE debe tener el formato AAAA-MM-DD, por ejemplo 2026-12-09") from error

    return Config(
        producto=valor("PRODUCTO"),
        marca=valor("MARCA"),
        modelo=valor("MODELO"),
        fecha_limite=fecha_limite,
        ruta_datos=valor("RUTA_DATOS"),
        ruta_historial=valor("RUTA_HISTORIAL"),
        ruta_log=valor("RUTA_LOG"),
        pausa=float(valor("PAUSA_SEGUNDOS")),
        origen=valor("ORIGEN"),
    )
