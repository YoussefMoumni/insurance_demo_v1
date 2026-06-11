"""Application configuration."""
import os

# Database
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./app.db")

# Auth
SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")

# CORS
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:5173")

# API
API_BASE_PATH = "/api/v1"
