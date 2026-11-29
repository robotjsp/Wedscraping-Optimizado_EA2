# Imagen de producción del tablero: genera el sitio y lo sirve en el puerto 8000.
# Construir:  docker build -t tablero-jbl .
# Ejecutar:   docker run --rm -p 8000:8000 tablero-jbl      -> abrir http://localhost:8000

# 1. Imagen base oficial de Python, versión liviana ("slim")
FROM python:3.12-slim

# 2. Variables de entorno del contenedor
ENV PYTHONPATH=/app/src \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PUERTO=8000 \
    ORIGEN=Docker

# 3. Carpeta de trabajo dentro del contenedor
WORKDIR /app

# 4. Dependencias primero (Docker guarda esta capa en caché si requirements.txt no cambia)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 5. Código y datos del proyecto
COPY src/ src/
COPY data/ data/

# 6. Genera el tablero dentro de la imagen (carpeta /app/site)
ARG VERSION=docker
RUN GITHUB_SHA=${VERSION} python -m scraper.reporte --salida site

# 7. Usuario sin privilegios de administrador (buena práctica de seguridad)
RUN useradd --create-home app && chown -R app /app
USER app

# 8. Puerto que expone el contenedor y comando que lo arranca
EXPOSE 8000
CMD ["sh", "-c", "python -m http.server ${PUERTO} --directory site"]
