import os
import logging
import sys
from datetime import datetime

LOG_FILE = "data/bot_log.txt"


def init_log_file():
    if not os.path.exists("data"):
        os.makedirs("data")
    
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        f.write(f"=== Бот запущен: {datetime.now()} ===\n")
    
    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(message)s")

    silenced_loggers = [
        "aiogram",
        "asyncio",
        "httpcore", 
        "httpx",
        "google_genai",
        "sqlalchemy",
        "sqlalchemy.engine",
        "sqlalchemy.pool",
        "sqlalchemy.dialects",
        "sqlalchemy.orm",
        "redis",
        "aioredis"
    ]
    for logger_name in silenced_loggers:
        logging.getLogger(logger_name).setLevel(logging.WARNING)

def save(text):
    time_now = datetime.now().strftime("%H:%M:%S")
    line = f"[{time_now}] {text}"
    
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line + "\n")