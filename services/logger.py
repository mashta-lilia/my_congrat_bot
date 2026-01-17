import os
from datetime import datetime

LOG_FILE = "data/bot_log.txt"


def init_log_file():
    if not os.path.exists("data"):
        os.makedirs("data")
    
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        f.write(f"=== Бот запущен: {datetime.now()} ===\n")

def save(text):
    time_now = datetime.now().strftime("%H:%M:%S")
    line = f"[{time_now}] {text}"
    
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line + "\n")