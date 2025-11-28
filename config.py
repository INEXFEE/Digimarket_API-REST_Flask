"""Configuration de l'application Flask."""
import os
from datetime import timedelta
from pathlib import Path


class Config:
    """Configuration de base."""
    
    BASE_DIR = Path(__file__).parent
    
    # Base de données SQLite
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{BASE_DIR / 'digimarket.db'}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Clé secrète pour JWT
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")
    JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY", "jwt-secret-key-change-in-production")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=1)
