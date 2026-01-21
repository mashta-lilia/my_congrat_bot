# 🤖 AI Congratulation Bot

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python)
![Aiogram](https://img.shields.io/badge/Aiogram-3.x-2ca5e0?style=for-the-badge&logo=telegram)
![Docker](https://img.shields.io/badge/Docker-Enabled-2496ed?style=for-the-badge&logo=docker)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-SQLAlchemy-336791?style=for-the-badge&logo=postgresql)

**AI Congratulation Bot** — это асинхронный Telegram-бот, который автоматизирует процесс поздравлений. Он не просто напоминает о датах, но и использует искусственный интеллект для генерации уникальных, персонализированных текстов поздравлений.

Проект разработан с упором на современные практики Python-разработки: асинхронность, контейнеризация и чистая архитектура.

---

## ⚡ Функционал

* 🧠 **AI-генерация:** Интеграция с LLM для создания уникальных поздравлений (не шаблонные фразы).
* 📅 **Планировщик:** Использование **APScheduler** для точной отправки сообщений в заданный день и час.
* 🗄 **База данных:** Хранение пользователей и событий через **SQLAlchemy** (ORM).
* 🔄 **FSM (Машина состояний):** Удобный пошаговый интерфейс для добавления дней рождения.
* 🐳 **Docker:** Полная поддержка Docker и Docker Compose для быстрого деплоя.

## 🛠 Технический стек

* **Core:** Python 3.11, `asyncio`
* **Framework:** `aiogram 3.x`
* **Database:** PostgreSQL / SQLite + `SQLAlchemy` (Async) + `Alembic` (Migrations)
* **Scheduling:** `APScheduler`
* **DevOps:** Docker, Docker Compose
* **AI Integration:** OpenAI API / Anthropic / Custom LLM API

## 🚀 Установка и запуск

### Вариант 1: Запуск через Docker (Рекомендуется)

Это самый быстрый способ развернуть бота.

1.  **Клонируйте репозиторий:**
    ```bash
    git clone [https://github.com/YOUR_USERNAME/my_congrat_bot.git](https://github.com/YOUR_USERNAME/my_congrat_bot.git)
    cd my_congrat_bot
    ```

2.  **Настройте переменные окружения:**
    Переименуйте `.env.example` в `.env` и укажите свои данные:
    ```env
    BOT_TOKEN=ващ_токен_от_botfather
    DB_USER=postgres
    DB_PASS=postgres
    DB_NAME=postgres
    DB_HOST=db
    AI_API_KEY=ваш_ключ_api
    ```

3.  **Запустите контейнеры:**
    ```bash
    docker-compose up --build -d
    ```

### Вариант 2: Локальный запуск (без Docker)

1.  Создайте виртуальное окружение:
    ```bash
    python -m venv venv
    source venv/bin/activate  # Для Windows: venv\Scripts\activate
    ```
2.  Установите зависимости:
    ```bash
    pip install -r requirements.txt
    ```
3.  Запустите бота:
    ```bash
    python main.py
    ```

## 📂 Структура проекта

```text
├── bot.py             # Точка входа (Entry point)
├── Dockerfile         # Инструкции для сборки образа
├── docker-compose.yml # Оркестрация контейнеров
├── requirements.txt   # Зависимости
├── .env               # Конфигурация (не комитится в репо!)
├── handlers/          # Обработчики команд и состояний (FSM)
├── keyboards/         # Инлайн и текстовые клавиатуры
├── database/          # Модели SQLAlchemy и подключение к БД
├── services/          # Бизнес-логика (Scheduler, AI request)
└── middlewares/       # Промежуточные слои (Logging, Throttling)
