# Usar una imagen base ligera de Python
FROM python:3.12-slim

# Variables de entorno para Python
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1

# Directorio de trabajo
WORKDIR /app

# Instalar librerías del sistema necesarias para OpenCV, PyTorch y YOLO
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    gcc \
    libxcb1 \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Copiar e instalar las dependencias de Python
COPY requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt

# Copiar el resto del código fuente
COPY . .

# Exponer el puerto del backend
EXPOSE 8000

# Comando por defecto para arrancar FastAPI
CMD ["uvicorn", "tfm.backend_api.main:app", "--host", "0.0.0.0", "--port", "8000"]