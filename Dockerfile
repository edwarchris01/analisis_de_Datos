FROM python:3.12-slim

# Establecer directorio de trabajo
WORKDIR /app

# Evitar buffering de salida de Python
ENV PYTHONUNBUFFERED=1

# Instalar dependencias de sistema necesarias (si hacen falta)
RUN apt-get update \
    && apt-get install -y --no-install-recommends build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copiar e instalar requirements
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

# Copiar el código de la aplicación
COPY . /app

# Exponer el puerto que usa Flask / gunicorn
EXPOSE 5000

# Comando por defecto: usar gunicorn para producción ligera
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]
