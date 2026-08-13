# Dockerfile — environnement de test isolé pour Gaia-Supervisor.
# On fige opencv-contrib-python==4.9.0.80 pour MATCHER le venv hôte D:\Gaia\.venv
# (le venv Hermes fuit cv2 5.0 -> à éviter, cf Oublis-Recurrents.md).
FROM python:3.11-slim

ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
        libgl1 libglib2.0-0 portaudio19-dev gcc \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements-test.txt ./
RUN pip install --no-cache-dir -r requirements-test.txt

# Le code projet + poids face_engine sont montés au run (pas copiés).
CMD ["python", "tests/unit_tests.py"]
