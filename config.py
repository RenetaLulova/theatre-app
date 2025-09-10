import os
from sqlalchemy.engine import URL


# Настройки за връзка към базата
DB = {
    "drivername": "postgresql+psycopg2",
    "username": os.getenv("DB_USER", "postgres"),   # промени ако имаш друго потребителско име
    "password": os.getenv("DB_PASS", "secret123"),    # сложи паролата си
    "host":     os.getenv("DB_HOST", "localhost"),
    "port":     os.getenv("DB_PORT", "5432"),
    "database": os.getenv("DB_NAME", "theater_db"),      # името на базата, която създаде
}

DATABASE_URL = URL.create(**DB)

