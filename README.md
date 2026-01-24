# 🤖 AI Congratulation Bot

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python)
![Aiogram](https://img.shields.io/badge/Aiogram-3.x-2ca5e0?style=for-the-badge&logo=telegram)
![Docker](https://img.shields.io/badge/Docker-Enabled-2496ed?style=for-the-badge&logo=docker)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-SQLAlchemy-336791?style=for-the-badge&logo=postgresql)

**AI Congratulation Bot** is an asynchronous Telegram bot designed to automate the congratulation process. It goes beyond simple date reminders by utilizing artificial intelligence to generate unique, personalized congratulatory messages.

The project is built with a focus on modern Python development practices: asynchrony, containerization, and clean architecture.

---

## ⚡ Features

* 🧠 **AI Generation:** Integration with LLMs to create unique messages (no generic template phrases).
* 📅 **Scheduler:** Uses **APScheduler** for precise message delivery on specific days and times.
* 🗄 **Database:** User and event storage via **SQLAlchemy** (ORM).
* 🔄 **FSM (Finite State Machine):** A convenient, step-by-step interface for adding birthdays/events.
* 🐳 **Docker:** Full Docker and Docker Compose support for quick deployment.

## 🛠 Tech Stack

* **Core:** Python 3.11, `asyncio`
* **Framework:** `aiogram 3.x`
* **Database:** PostgreSQL / SQLite + `SQLAlchemy` (Async) + `Alembic` (Migrations)
* **Scheduling:** `APScheduler`
* **DevOps:** Docker, Docker Compose
* **AI Integration:** OpenAI API / Anthropic / Custom LLM API

## 🚀 Installation and Setup

### Option 1: Docker (Recommended)

This is the fastest way to deploy the bot.

1.  **Clone the repository:**
    ```bash
    git clone [https://github.com/YOUR_USERNAME/my_congrat_bot.git](https://github.com/YOUR_USERNAME/my_congrat_bot.git)
    cd my_congrat_bot
    ```

2.  **Configure environment variables:**
    Rename `.env.example` to `.env` and fill in your details:
    ```env
    BOT_TOKEN=your_token_from_botfather
    DB_USER=postgres
    DB_PASS=postgres
    DB_NAME=postgres
    DB_HOST=db
    AI_API_KEY=your_api_key
    ```

3.  **Start the containers:**
    ```bash
    docker-compose up --build -d
    ```

### Option 2: Local Run (without Docker)

1.  **Create a virtual environment:**
    ```bash
    python -m venv venv
    source venv/bin/activate  # For Windows: venv\Scripts\activate
    ```
2.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```
3.  **Run the bot:**
    ```bash
    python main.py
    ```

## 📂 Project Structure

```text
├── main.py             # Entry point
├── Dockerfile         # Image build instructions
├── docker-compose.yml # Container orchestration
├── requirements.txt   # Dependencies
├── venv/
├── data/              # Your DB and log file (created auto)
├── assets/
├── locales/
├──.dockerignore
├──.gitignore
├── utils/
├── config.py
├── .env               # Configuration (do not commit to repo!)
├── handlers/          # Command and state handlers (FSM)
├── keyboards/         # Inline and text keyboards
├── database/          # SQLAlchemy models and DB connection
├── services/          # Business logic (Scheduler, AI request)
└── middlewares/       # Middleware layers (Logging, Throttling)
