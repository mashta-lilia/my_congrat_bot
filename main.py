import asyncio
import logging
import os
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher

from database.models import init_db
from handlers.admin_fsm import router as admin_router

from utils.i18n import create_translator_hub
from middlewares.i18n import TranslatorRunnerMiddleware

async def main():
    load_dotenv()
    logging.basicConfig(level=logging.INFO)
    token = os.getenv("BOT_TOKEN")

    if not token:
        raise ValueError("Error: Token not found! Check the .env file")

    bot = Bot(token=token)
    dp = Dispatcher()

    translator_hub = create_translator_hub()

    dp.message.middleware(TranslatorRunnerMiddleware())
    dp.callback_query.middleware(TranslatorRunnerMiddleware())

    dp["_translator_hub"] = translator_hub

    dp.include_router(admin_router)

    print("Cheking DateBase...")
    await init_db()
    
    # --- ТЕСТ БЭКЕНДА ---------------------------
    from database.methods import get_pending_tasks
    tasks = await get_pending_tasks()
    print(f"Бэкенд-тест: Найдено задач к отправке: {len(tasks)}")
    # ------------------------------------

    print("Bot is started with language support! Type /create")
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Bot stopped")
