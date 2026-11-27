
FROM python:3.11-slim

# Python configuration
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PIP_NO_CACHE_DIR=1

WORKDIR /app

# System dependencies for Django, GIS (GDAL/GEOS/PROJ), OpenCV, PyTorch, and PostgreSQL
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    libpq5 \
    gdal-bin \
    libgdal-dev \
    libgeos-dev \
    libproj-dev \
    libgl1 \
    libglib2.0-0 \
    libgomp1 \
    libsm6 \
    libxext6 \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install CPU PyTorch first to avoid downloading multi-GB CUDA wheels, then remaining dependencies
COPY requirements.txt .

RUN pip install --upgrade pip && \
    pip install --index-url https://download.pytorch.org/whl/cpu "torch>=2.2.0" "torchvision>=0.17.0" && \
    pip install -r requirements.txt

# Copy project files
COPY . .

# Create directories for static and uploaded files, and collect static assets
RUN mkdir -p /app/staticfiles /app/media && \
    DJANGO_SECRET_KEY=build-time-collectstatic-placeholder DEBUG=True python manage.py collectstatic --noinput

# Django application port
EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD curl -fsS http://127.0.0.1:${PORT:-8000}/health/ || exit 1

# Start production server (respects platform-injected $PORT on Render/Railway)
CMD ["sh", "-c", "python manage.py migrate --noinput && gunicorn config.wsgi:application --bind 0.0.0.0:${PORT:-8000} --workers ${GUNICORN_WORKERS:-1} --threads ${GUNICORN_THREADS:-4} --timeout 180 --access-logfile -"]
