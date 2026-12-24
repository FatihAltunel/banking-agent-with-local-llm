import logging
import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from psycopg.rows import dict_row

from agent import config

# .env proje kökünde. utf-8-sig, Windows editörlerinin eklediği BOM'u yok sayar
load_dotenv(Path(__file__).resolve().parent.parent / ".env", encoding="utf-8-sig")
logger = logging.getLogger(__name__)

class DatabaseError(Exception):
    """Veritabanından veri alınamadığında fırlatılır."""


def fetch_all(sql: str, params: tuple | dict | None = None) -> list[dict]:
    """SELECT çalıştırır, her satırı kolon adı -> değer sözlüğü olarak döndürür."""
    try:
        with psycopg.connect(
            host=os.environ["DB_HOST"],
            port=os.environ["DB_PORT"],
            dbname=os.environ["DB_NAME"],
            user=os.environ["DB_USER"],
            password=os.environ["DB_PASSWORD"],
            connect_timeout=config.DB_CONNECT_TIMEOUT_SECONDS,
            options=f"-c statement_timeout={config.DB_STATEMENT_TIMEOUT_MS}",
            row_factory=dict_row,
        ) as conn:
            return conn.execute(sql, params).fetchall()
    except psycopg.Error as e:
        logger.error("veritabanı hatası: %s", type(e).__name__)
        raise DatabaseError("Veritabanına ulaşılamadı.") from e