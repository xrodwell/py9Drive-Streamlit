import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    # Changed default to SQLite for ease of development for final project
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///./9drive.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    APP_PORT = int(os.getenv("APP_PORT", 4000))
    FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")

    JWT_ACCESS_SECRET = os.getenv("JWT_ACCESS_SECRET", "your-super-secret-access-key")
    JWT_ACCESS_TTL_SECONDS = int(os.getenv("JWT_ACCESS_TTL_SECONDS", 900))  # 15 minutes
    JWT_REFRESH_TTL_DAYS = int(os.getenv("JWT_REFRESH_TTL_DAYS", 30))  # 30 days

    TOKEN_ENCRYPTION_KEY = os.getenv("TOKEN_ENCRYPTION_KEY", "your-32-byte-encryption-key-for-fernet!")

    GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID", "your-google-client-id")
    GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET", "your-google-client-secret")
    GOOGLE_REDIRECT_URI = os.getenv("GOOGLE_REDIRECT_URI", "http://localhost:4000/connected-accounts/google/callback")

    MAX_UPLOAD_BYTES = int(os.getenv("MAX_UPLOAD_BYTES", 5368709120))  # 5GB
