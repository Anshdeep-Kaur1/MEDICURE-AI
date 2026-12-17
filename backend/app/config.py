import os

from dotenv import load_dotenv

load_dotenv()

_DEFAULT_SECRET = "dev-only-secret-change-me-dev-only-secret"


class Settings:
    APP_ENV = os.getenv("APP_ENV", "development")
    SECRET_KEY = os.getenv("SECRET_KEY", _DEFAULT_SECRET)
    ALGORITHM = "HS256"
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./mediguard.db")
    CORS_ORIGINS = [o.strip() for o in os.getenv(
        "CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000").split(",") if o.strip()]
    ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
    REMEMBER_ME_EXPIRE_MINUTES = int(os.getenv("REMEMBER_ME_EXPIRE_MINUTES", str(60 * 24 * 7)))
    RESET_TOKEN_EXPIRE_MINUTES = 30
    TIMEZONE = os.getenv("TIMEZONE", "Asia/Kolkata")
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
    GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
    MAX_UPLOAD_BYTES = 5 * 1024 * 1024
    REMINDER_GRACE_MINUTES = 60

    @property
    def is_dev(self) -> bool:
        return self.APP_ENV.lower() != "production"


settings = Settings()

if not settings.is_dev and settings.SECRET_KEY == _DEFAULT_SECRET:
    raise RuntimeError("Set a strong SECRET_KEY in the environment for production.")
