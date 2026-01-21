# 🤖 AI Birthday Congratulation Bot

Telegram-бот для автоматических поздравлений с днем рождения. Бот использует AI для генерации уникальных текстов поздравлений, позволяет сохранять даты и автоматически рассылает сообщения в нужное время.

## ✨ Основные возможности

* **Умные поздравления:** Интеграция с AI API для генерации персонализированных текстов (не шаблонные фразы, а уникальный контент).
* **Планировщик задач:** Использование `APScheduler` для точной отправки сообщений в заданное время.
* **Управление базой данных:** Хранение пользователей и дат через `SQLAlchemy` (ORM).
* **FSM (Finite State Machine):** Удобный пошаговый интерфейс для ввода данных пользователем.
* **Контейнеризация:** Полная поддержка `Docker` и `Docker Compose` для быстрого развертывания.

## 🛠 Технический стек

* **Язык:** Python 3.10+
* **Фреймворк:** aiogram 3.x (Asynchronous)
* **База данных:** PostgreSQL / SQLite (via SQLAlchemy)
* **Планировщик:** APScheduler
* **DevOps:** Docker, Docker Compose

## 🚀 Установка и запуск

### Предварительные требования
* Docker & Docker Compose

### Запуск через Docker (Рекомендуется)

1.  **Клонируйте репозиторий:**
    ```bash
    git clone [https://github.com/your-username/my_congrat_bot.git](https://github.com/your-username/my_congrat_bot.git)
    cd my_congrat_bot
    ```

2.  **Создайте файл `.env`** на основе `.env.example`:
    ```bash
    BOT_TOKEN=your_telegram_bot_token
    DB_URL=postgresql+asyncpg://user:pass@db/dbname
    AI_API_KEY=your_ai_api_key
    ```

3.  **Запустите проект:**
    ```bash
    docker-compose up --build -d
    ```

## 📂 Структура проекта

* `/handlers` - Обработчики команд и состояний (FSM).
* `/database` - Модели SQLAlchemy и миграции.
* `/services` - Логика взаимодействия с AI и планировщиком.
* `/middlewares` - Промежуточное ПО для логирования и проверок.

---
*Project developed by Student of KNU Faculty of Computer Science and Cybernetics.*
