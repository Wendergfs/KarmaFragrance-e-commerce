import os
from pathlib import Path
from decouple import config
from ultralytics import YOLO

BASE_DIR = Path(__file__).resolve().parent.parent

# -------------------------------
# Sécurité et debug
# -------------------------------
SECRET_KEY = config('SECRET_KEY', default='dev-secret-key')
DEBUG = config('DEBUG', default=True, cast=bool)
ALLOWED_HOSTS = ['*']

# -------------------------------
# Applications installées
# -------------------------------
INSTALLED_APPS = [
    'corsheaders',
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.sites',
    'rest_framework',

    # Tes apps
    'products',
    'orders',
    'ai_assistant',
    'users',
    'cart',

    # Allauth
    'allauth',
    'allauth.account',
    'allauth.socialaccount',
    'allauth.socialaccount.providers.google',
    'allauth.socialaccount.providers.facebook',
    'allauth.socialaccount.providers.apple',
    'dashboard',
]

# -------------------------------
# Middleware
# -------------------------------
MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'allauth.account.middleware.AccountMiddleware',  # Obligatoire
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'ecommerce_parfum.urls'

# -------------------------------
# Templates
# -------------------------------
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / "templates"],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',  # nécessaire pour allauth
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

# -------------------------------
# WSGI & ASGI
# -------------------------------
WSGI_APPLICATION = 'ecommerce_parfum.wsgi.application'
ASGI_APPLICATION = 'ecommerce_parfum.asgi.application'

# -------------------------------
# Base de données
# -------------------------------
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

<<<<<<< Updated upstream
# -------------------------------
=======
AUTH_USER_MODEL = 'users.CustomUser'

>>>>>>> Stashed changes
# Password validation
# -------------------------------
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# -------------------------------
# Internationalisation
# -------------------------------
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

# -------------------------------
# Static & media
# -------------------------------
STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# -------------------------------
# Django REST Framework
# -------------------------------
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework.authentication.SessionAuthentication',
        'rest_framework.authentication.TokenAuthentication',
    ),
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.AllowAny',
    ]
}

# -------------------------------
# CORS
# -------------------------------
CORS_ALLOW_ALL_ORIGINS = True

# -------------------------------
# Sites & authentication
# -------------------------------
SITE_ID = 1

AUTHENTICATION_BACKENDS = [
    'django.contrib.auth.backends.ModelBackend',
    'allauth.account.auth_backends.AuthenticationBackend',
]

LOGIN_REDIRECT_URL = '/'
ACCOUNT_LOGOUT_REDIRECT_URL = '/login/'

# -------------------------------
# Configuration moderne allauth
# -------------------------------
ACCOUNT_LOGIN_METHODS = {'username', 'email'}
ACCOUNT_SIGNUP_FIELDS = ['email*', 'username*', 'password1*', 'password2*']
ACCOUNT_EMAIL_VERIFICATION = 'optional'

# -------------------------------
# Social accounts
# -------------------------------
SOCIALACCOUNT_PROVIDERS = {
    'google': {
        'SCOPE': ['profile', 'email'],
        'AUTH_PARAMS': {'access_type': 'online'},
        'APP': {
            'client_id': config('GOOGLE_CLIENT_ID', default=''),
            'secret': config('GOOGLE_CLIENT_SECRET', default=''),
            'key': ''
        }
    },
    'facebook': {
        'METHOD': 'oauth2',
        'APP': {
            'client_id': config('FACEBOOK_APP_ID', default=''),
            'secret': config('FACEBOOK_APP_SECRET', default=''),
            'key': ''
        }
    },
    'apple': {
        'APP': {
            'client_id': config('APPLE_CLIENT_ID', default=''),
            'secret': config('APPLE_SECRET', default=''),
            'key': ''
        }
    }
}

# -------------------------------
# Celery
# -------------------------------
CELERY_BROKER_URL = config('CELERY_BROKER_URL', default='redis://localhost:6379/0')
CELERY_RESULT_BACKEND = config('CELERY_RESULT_BACKEND', default='redis://localhost:6379/0')

# ---------------------------------------------------
# Dossier de base pour le projet AI Assistant
# ---------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent
AI_ASSISTANT_DIR = BASE_DIR / "ai_assistant"
AI_ASSISTANT_MODELS_DIR = AI_ASSISTANT_DIR / "models"

# Création des dossiers s'ils n'existent pas
AI_ASSISTANT_MODELS_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------
# Chemin complet du modèle YOLO
# ---------------------------------------------------
AI_ASSISTANT_MODEL_PATH = AI_ASSISTANT_MODELS_DIR / "yolov8n.pt"

# ---------------------------------------------------
# Téléchargement automatique si le modèle est absent
# ---------------------------------------------------
if not AI_ASSISTANT_MODEL_PATH.exists():
    print("Le modèle YOLO n'existe pas, téléchargement en cours...")
    try:
        # YOLO télécharge automatiquement depuis ultralytics si chemin inexistant
        model = YOLO("yolov8n.pt")
        model.save(AI_ASSISTANT_MODEL_PATH)  # Sauvegarde dans ton dossier
        print(f"Modèle téléchargé et sauvegardé dans {AI_ASSISTANT_MODEL_PATH}")
    except Exception as e:
        print("Erreur lors du téléchargement du modèle YOLO:", e)

# ---------------------------------------------------
# Chargement du modèle YOLO
# ---------------------------------------------------
try:
    MODEL = YOLO(str(AI_ASSISTANT_MODEL_PATH))
    print("Modèle YOLO chargé avec succès.")
except EOFError:
    print("Le fichier du modèle YOLO est vide ou corrompu. Supprimez-le et relancez le projet.")
    MODEL = None
except Exception as e:
    print("Erreur lors du chargement du modèle YOLO:", e)
    MODEL = None
