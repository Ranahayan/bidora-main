from .base import *

DEBUG = True

ALLOWED_HOSTS = ['*']

# Use SQLite for local development without Docker
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# Allow CORS from Nuxt frontend
CORS_ALLOWED_ORIGINS = [
    'http://localhost:3000',
    'http://localhost:3001',
    'http://localhost:3002',
    'http://127.0.0.1:3000',
    'http://127.0.0.1:3001',
    'http://127.0.0.1:3002',
]
CORS_ALLOW_CREDENTIALS = True

# CSRF trusted origins for cookie-based auth
CSRF_TRUSTED_ORIGINS = [
    'http://localhost:3000',
    'http://localhost:3001',
    'http://localhost:3002',
    'http://127.0.0.1:3000',
    'http://127.0.0.1:3001',
    'http://127.0.0.1:3002',
]

# CSRF cookie settings - allow JavaScript to read the CSRF token
CSRF_COOKIE_HTTPONLY = False  # Allow JS to read CSRF cookie
CSRF_COOKIE_SAMESITE = 'Lax'

# JWT cookie - disable Secure in development (allows HTTP)
JWT_COOKIE_SECURE = False

# Debug toolbar
INSTALLED_APPS += ['debug_toolbar']
MIDDLEWARE.insert(0, 'debug_toolbar.middleware.DebugToolbarMiddleware')

INTERNAL_IPS = ['127.0.0.1']

# Email backend for development (prints to console)
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
DEFAULT_FROM_EMAIL = 'noreply@bidora.com'

# Frontend URL for password reset links
FRONTEND_URL = 'http://localhost:3001'

# Disable password validators in development
AUTH_PASSWORD_VALIDATORS = []
