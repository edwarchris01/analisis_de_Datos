# Contenerizar la aplicación Flask

Estos archivos permiten construir y ejecutar la aplicación Flask con Docker.

Archivos añadidos:
- `Dockerfile` — Imagen basada en Python 3.12 y gunicorn.
- `.dockerignore` — Ignora artefactos innecesarios.
- `requirements.txt` — Dependencias (Flask, pandas, gunicorn).
- `docker-compose.yml` — Composición para desarrollo.

Instrucciones rápidas

1) Construir la imagen con Docker (desde la raíz del proyecto):

```bash
docker build -t ejemplo-flask:latest .
```

2) Ejecutar la imagen:

```bash
docker run --rm -p 5000:5000 ejemplo-flask:latest
```

3) Usar docker-compose (más cómodo en desarrollo):

```bash
docker compose up --build
```

Notas
- Si tu dataset (`datos.csv`) es muy grande y no quieres incluirlo en la imagen, exclúyelo en `.dockerignore` y móntalo como volumen o usa un volumen separado.
- Para desarrollo con recarga automática puedes reemplazar el `command` en `docker-compose.yml` por `flask run --host=0.0.0.0` y definir `FLASK_APP=app.py`, pero gunicorn es preferible para servir en producción.
