# app/config/settings.py
import os
from dotenv import load_dotenv

load_dotenv()

# Example URLs:
# MySQL (PyMySQL): mysql+pymysql://user:pass@localhost:3306/library_reservation
# SQLite (for quick bootstrapping): sqlite:///./dev.db
SQLALCHEMY_DATABASE_URL = os.getenv(
    "SQLALCHEMY_DATABASE_URL",
    "sqlite:///./dev.db"  # safe default
)

# Lib hours & limits (can be moved to DB later)
LIB_OPEN = "08:00"
LIB_CLOSE = "20:45"
MAX_RESERVATIONS_PER_DAY = 2
