
import importlib.util
import os
import sys
from pathlib import Path
from urllib.parse import urlparse
from django.core.exceptions import ImproperlyConfigured

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None

# ============================================================
# BASE CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

if load_dotenv is not None:
    load_dotenv(BASE_DIR / '.env', override=False)

# ============================================================
# ENVIRONMENT CONFIGURATION
# ============================================================

DEBUG = os.environ.get('DEBUG', 'True').lower() in (
    'true', '1', 't', 'yes'
)

SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY')

if not SECRET_KEY:
    if DEBUG:
        SECRET_KEY = 'django-insecure-local-development-only-key'
    else:
        raise ImproperlyConfigured(
            'DJANGO_SECRET_KEY must be configured in production.'
        )

ALLOWED_HOSTS = [
    host.strip()
    for host in os.environ.get(
        'ALLOWED_HOSTS',
        'localhost,127.0.0.1'
    ).split(',')
    if host.strip()
]

for platform_host_var in ('RENDER_EXTERNAL_HOSTNAME', 'RAILWAY_PUBLIC_DOMAIN'):
    platform_host = os.environ.get(platform_host_var, '').strip()
    if platform_host and platform_host not in ALLOWED_HOSTS:
        ALLOWED_HOSTS.append(platform_host)

CSRF_TRUSTED_ORIGINS = [
    origin.strip()
    for origin in os.environ.get(
        'CSRF_TRUSTED_ORIGINS', ''
    ).split(',')
    if origin.strip()
]

for platform_host_var in ('RENDER_EXTERNAL_HOSTNAME', 'RAILWAY_PUBLIC_DOMAIN'):
    platform_host = os.environ.get(platform_host_var, '').strip()
    if platform_host:
        https_origin = f'https://{platform_host}'
        if https_origin not in CSRF_TRUSTED_ORIGINS:
            CSRF_TRUSTED_ORIGINS.append(https_origin)

# ============================================================
# WINDOWS GDAL / GEOS LIBRARY DETECTION
# ============================================================

if sys.platform == 'win32':
    site_pkgs = os.path.join(
        sys.prefix, 'Lib', 'site-packages'
    )

    for lib_folder in ['rasterio.libs', 'pyogrio.libs']:
        cand_dir = os.path.join(site_pkgs, lib_folder)

        if os.path.isdir(cand_dir):
            if hasattr(os, 'add_dll_directory'):
                try:
                    os.add_dll_directory(cand_dir)
                except Exception:
                    pass

            for f in os.listdir(cand_dir):
                if (
                    f.startswith('gdal')
                    and f.endswith('.dll')
                    and 'GDAL_LIBRARY_PATH' not in locals()
                ):
                    GDAL_LIBRARY_PATH = os.path.join(
                        cand_dir, f
                    )

                elif (
                    f.startswith('geos_c')
                    and f.endswith('.dll')
                    and 'GEOS_LIBRARY_PATH' not in locals()
                ):
                    GEOS_LIBRARY_PATH = os.path.join(
                        cand_dir, f
                    )

# ============================================================
# APPLICATION DEFINITION
# ============================================================

HAS_WHITENOISE = importlib.util.find_spec('whitenoise') is not None

DB_ENGINE = os.environ.get('DB_ENGINE', 'sqlite').lower()
DATABASE_URL = os.environ.get('DATABASE_URL', '').strip()
if DATABASE_URL and DB_ENGINE == 'sqlite':
    if DATABASE_URL.startswith('postgis://'):
        DB_ENGINE = 'postgis'
    elif DATABASE_URL.startswith(('postgres://', 'postgresql://')):
        DB_ENGINE = os.environ.get('DB_ENGINE_FROM_URL', 'postgis').lower()

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    *(['django.contrib.gis'] if DB_ENGINE == 'postgis' else []),

    # Third-party applications
    'rest_framework',

    # UrbanCadastral AI applications
    'accounts.apps.AccountsConfig',
    'dashboard.apps.DashboardConfig',
    'projects.apps.ProjectsConfig',
    'datasets.apps.DatasetsConfig',
    'preprocessing.apps.PreprocessingConfig',
    'ai_engine.apps.AiEngineConfig',
    'gis_engine.apps.GisEngineConfig',
    'validation.apps.ValidationConfig',
    'mapviewer.apps.MapviewerConfig',
    'ground_truth.apps.GroundTruthConfig',
    'reports.apps.ReportsConfig',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    *(['whitenoise.middleware.WhiteNoiseMiddleware'] if HAS_WHITENOISE else []),
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'dashboard.context_processors.app_branding',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'
ASGI_APPLICATION = 'config.asgi.application'

# ============================================================
# DATABASE CONFIGURATION
# SQLite for local development
# PostgreSQL / PostGIS for production
# ============================================================

if DATABASE_URL and DB_ENGINE in ('postgis', 'postgresql'):
    parsed_db = urlparse(DATABASE_URL)
    DATABASES = {
        'default': {
            'ENGINE': (
                'django.contrib.gis.db.backends.postgis'
                if DB_ENGINE == 'postgis'
                else 'django.db.backends.postgresql'
            ),
            'NAME': parsed_db.path.lstrip('/'),
            'USER': parsed_db.username or 'postgres',
            'PASSWORD': parsed_db.password or '',
            'HOST': parsed_db.hostname or 'localhost',
            'PORT': str(parsed_db.port or 5432),
            'CONN_MAX_AGE': int(os.environ.get('DB_CONN_MAX_AGE', '60')),
            'OPTIONS': (
                {'sslmode': 'require'}
                if os.environ.get(
                    'DB_SSL_REQUIRE', 'False'
                ).lower() in ('true', '1', 'yes')
                else {}
            ),
        }
    }

elif DB_ENGINE in ('postgis', 'postgresql'):

    DATABASES = {
        'default': {
            'ENGINE': (
                'django.contrib.gis.db.backends.postgis'
                if DB_ENGINE == 'postgis'
                else 'django.db.backends.postgresql'
            ),
            'NAME': os.environ.get(
                'DB_NAME', 'urbancadastral_db'
            ),
            'USER': os.environ.get('DB_USER', 'postgres'),
            'PASSWORD': os.environ.get('DB_PASSWORD', ''),
            'HOST': os.environ.get('DB_HOST', 'localhost'),
            'PORT': os.environ.get('DB_PORT', '5432'),

            'CONN_MAX_AGE': int(os.environ.get('DB_CONN_MAX_AGE', '60')),

            'OPTIONS': (
                {'sslmode': 'require'}
                if os.environ.get(
                    'DB_SSL_REQUIRE', 'False'
                ).lower() in ('true', '1', 'yes')
                else {}
            ),
        }
    }

else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }

# ============================================================
# CUSTOM USER MODEL
# ============================================================

AUTH_USER_MODEL = 'accounts.User'

# ============================================================
# PASSWORD VALIDATION
# ============================================================

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': (
            'django.contrib.auth.password_validation.'
            'UserAttributeSimilarityValidator'
        ),
    },
    {
        'NAME': (
            'django.contrib.auth.password_validation.'
            'MinimumLengthValidator'
        ),
        'OPTIONS': {'min_length': 8},
    },
    {
        'NAME': (
            'django.contrib.auth.password_validation.'
            'CommonPasswordValidator'
        ),
    },
    {
        'NAME': (
            'django.contrib.auth.password_validation.'
            'NumericPasswordValidator'
        ),
    },
]

# ============================================================
# INTERNATIONALIZATION
# ============================================================

LANGUAGE_CODE = 'en-in'
TIME_ZONE = 'Asia/Kolkata'

USE_I18N = True
USE_TZ = True

# ============================================================
# STATIC FILES
# ============================================================

STATIC_URL = '/static/'

STATICFILES_DIRS = [
    BASE_DIR / 'static',
]

STATIC_ROOT = BASE_DIR / 'staticfiles'

if HAS_WHITENOISE:
    STORAGES = {
        'default': {
            'BACKEND': 'django.core.files.storage.FileSystemStorage',
        },
        'staticfiles': {
            'BACKEND': 'whitenoise.storage.CompressedStaticFilesStorage',
        },
    }

# ============================================================
# MEDIA FILES
# ============================================================

MEDIA_URL = '/media/'
MEDIA_ROOT = Path(os.environ.get('MEDIA_ROOT', str(BASE_DIR / 'media')))
SERVE_MEDIA = os.environ.get('SERVE_MEDIA', 'True').lower() in ('true', '1', 't', 'yes')

# Upload limits
FILE_UPLOAD_MAX_MEMORY_SIZE = 262144000
DATA_UPLOAD_MAX_MEMORY_SIZE = 262144000
DATA_UPLOAD_MAX_NUMBER_FIELDS = 10000

# ============================================================
# AUTHENTICATION REDIRECTS
# ============================================================

LOGIN_URL = 'login'
LOGIN_REDIRECT_URL = 'dashboard'
LOGOUT_REDIRECT_URL = 'login'

# ============================================================
# DJANGO REST FRAMEWORK
# ============================================================

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.SessionAuthentication',
        'rest_framework.authentication.BasicAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    'DEFAULT_PAGINATION_CLASS': (
        'rest_framework.pagination.PageNumberPagination'
    ),
    'PAGE_SIZE': 20,
}

# ============================================================
# PRODUCTION SECURITY
# ============================================================

SECURE_PROXY_SSL_HEADER = (
    'HTTP_X_FORWARDED_PROTO',
    'https'
)

SECURE_SSL_REDIRECT = os.environ.get(
    'SECURE_SSL_REDIRECT', str(not DEBUG)
).lower() in ('true', '1', 't', 'yes')

SESSION_COOKIE_SECURE = os.environ.get(
    'SESSION_COOKIE_SECURE', str(not DEBUG)
).lower() in ('true', '1', 't', 'yes')

CSRF_COOKIE_SECURE = os.environ.get(
    'CSRF_COOKIE_SECURE', str(not DEBUG)
).lower() in ('true', '1', 't', 'yes')

SECURE_HSTS_SECONDS = int(
    os.environ.get('SECURE_HSTS_SECONDS', '31536000' if SECURE_SSL_REDIRECT else '0')
)
SECURE_HSTS_INCLUDE_SUBDOMAINS = SECURE_HSTS_SECONDS > 0
SECURE_HSTS_PRELOAD = SECURE_HSTS_SECONDS > 0

SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = 'DENY'

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'standard': {
            'format': '[%(asctime)s] %(levelname)s %(name)s: %(message)s',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'standard',
        },
    },
    'root': {
        'handlers': ['console'],
        'level': os.environ.get('LOG_LEVEL', 'INFO'),
    },
}

# ============================================================
# DEFAULT PRIMARY KEY
# ============================================================

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# ============================================================
# URBAN CADASTRAL AI PLATFORM INFORMATION
# ============================================================

APP_NAME = "UrbanCadastral AI"

APP_SUBTITLE = (
    "AI-Powered Urban Land Intelligence Platform"
)

APP_ORGANIZATION = "Ministry of Rural Development"

APP_DEPARTMENT = (
    "Department of Land Resources (DoLR), "
    "Government of India"
)
