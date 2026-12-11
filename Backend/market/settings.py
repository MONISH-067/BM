import os
import secrets
from pathlib import Path
from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parents[2]
LOCAL = BASE_DIR / ".local"
LOCAL.mkdir(exist_ok=True)
PRODUCTION = os.getenv("BM_ENV", "local") == "production"
DEBUG = not PRODUCTION
SECRET_KEY = os.getenv("DJANGO_SECRET_KEY")
if not SECRET_KEY:
    if PRODUCTION:
        raise ImproperlyConfigured("Set DJANGO_SECRET_KEY for production.")
    key_file = LOCAL / "django-key"
    if not key_file.exists():
        key_file.write_text(secrets.token_urlsafe(64), encoding="ascii")
    SECRET_KEY = key_file.read_text(encoding="ascii")

ALLOWED_HOSTS = os.getenv("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1,[::1]").split(",")
INSTALLED_APPS = [
    "django.contrib.admin", "django.contrib.auth", "django.contrib.contenttypes",
    "django.contrib.sessions", "django.contrib.messages", "django.contrib.staticfiles",
    "allauth", "allauth.account", "allauth.socialaccount",
    "allauth.socialaccount.providers.google", "allauth.mfa", "market", "Database",
]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware", "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware", "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware", "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware", "allauth.account.middleware.AccountMiddleware",
    "Security.access.SessionPolicy",
]
ROOT_URLCONF = "API.urls"
WSGI_APPLICATION = "market.wsgi.application"
TEMPLATES = [{"BACKEND": "django.template.backends.django.DjangoTemplates",
              "DIRS": [BASE_DIR / "Frontend" / "templates"], "APP_DIRS": True, "OPTIONS": {
                  "context_processors": ["django.template.context_processors.request",
                      "django.contrib.auth.context_processors.auth",
                      "django.contrib.messages.context_processors.messages"]}}]
DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": LOCAL / "site.sqlite3",
                          "OPTIONS": {"transaction_mode": "IMMEDIATE", "timeout": 10}}}
if os.getenv("PGDATABASE"):
    DATABASES["default"] = {"ENGINE": "django.db.backends.postgresql", "NAME": os.environ["PGDATABASE"],
                            "USER": os.getenv("PGUSER"), "PASSWORD": os.getenv("PGPASSWORD"),
                            "HOST": os.getenv("PGHOST", "localhost"), "PORT": os.getenv("PGPORT", "5432")}
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
LANGUAGE_CODE = "en"
TIME_ZONE = "Asia/Kolkata"
USE_TZ = True
STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "UI" / "UX" / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"

GOOGLE_ID = os.getenv("GOOGLE_CLIENT_ID", "")
GOOGLE_SECRET = os.getenv("GOOGLE_CLIENT_SECRET", "")
GOOGLE_ENABLED = bool(GOOGLE_ID and GOOGLE_SECRET)
LOCAL_PREVIEW = not PRODUCTION and not GOOGLE_ENABLED
EMAIL_HOST = os.getenv("EMAIL_HOST", "")
EMAIL_PORT = int(os.getenv("EMAIL_PORT", "587"))
EMAIL_HOST_USER = os.getenv("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = os.getenv("EMAIL_HOST_PASSWORD", "")
EMAIL_USE_TLS = True
EMAIL_TIMEOUT = 12
DEFAULT_FROM_EMAIL = os.getenv("DEFAULT_FROM_EMAIL", EMAIL_HOST_USER or "Black Market <hello@localhost>")
EMAIL_FILE_PATH = LOCAL / "mail"
EMAIL_BACKEND = ("django.core.mail.backends.smtp.EmailBackend" if EMAIL_HOST
                 else "django.core.mail.backends.filebased.EmailBackend")
if PRODUCTION and not (GOOGLE_ENABLED and EMAIL_HOST):
    raise ImproperlyConfigured("Production requires Google OAuth credentials and an SMTP host.")

AUTHENTICATION_BACKENDS = ["django.contrib.auth.backends.ModelBackend", "allauth.account.auth_backends.AuthenticationBackend"]
# Only the two Google OAuth endpoints are exposed by SessionPolicy.
SOCIALACCOUNT_PROVIDERS = {"google": {"APP": {"client_id": GOOGLE_ID, "secret": GOOGLE_SECRET, "key": ""},
                                      "SCOPE": ["profile", "email"], "OAUTH_PKCE_ENABLED": True}}
SOCIALACCOUNT_ADAPTER = "Security.auth.GoogleAdapter"
ACCOUNT_ADAPTER = "Security.auth.AccountAdapter"
ACCOUNT_EMAIL_VERIFICATION = "none"
ACCOUNT_SESSION_REMEMBER = True
LOGIN_URL = "/sign-in/"
LOGIN_REDIRECT_URL = "/account/"
ACCOUNT_SIGNUP_REDIRECT_URL = LOGIN_REDIRECT_URL
ACCOUNT_LOGOUT_REDIRECT_URL = "/"
ADMIN_EMAILS = {v.strip().lower() for v in os.getenv("BM_ADMIN_EMAILS", "").split(",") if v.strip()}
SESSION_COOKIE_AGE = 30 * 86400
SESSION_COOKIE_SECURE = CSRF_COOKIE_SECURE = SECURE_SSL_REDIRECT = PRODUCTION
SECURE_HSTS_SECONDS = 31536000 if PRODUCTION else 0
SECURE_REFERRER_POLICY = "same-origin"



# Enable only behind a trusted proxy that overwrites this header.
if os.getenv("BM_TRUST_HTTPS_PROXY") == "1":
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
