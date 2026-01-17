import asyncio
import logging
import os
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, Router, F
from aiogram.enums import ChatType
from aiogram.fsm.storage.redis import RedisStorage
from redis.asyncio import Redis

from database.models import init_db
from handlers.admin_fsm import admin_fsm_router as admin_router
from handlers.start import router as start_router 
from services.logger import init_log_file, save

from utils.error_handler import router as error_router
from services.scheduler import start_scheduler
from utils.i18n import create_translator_hub
from middlewares.i18n import TranslatorRunnerMiddleware




async def main():
    load_dotenv()
    logging.basicConfig(level=logging.INFO)
    token = os.getenv("BOT_TOKEN")

    if not token:
        raise ValueError("Error: Token not found! Check the .env file")

    bot = Bot(token=token)
    
    redis = Redis(host='redis', port=6379)
    storage = RedisStorage(redis=redis)
    dp = Dispatcher(storage=storage)

    translator_hub = create_translator_hub()

    # --- ВИПРАВЛЕННЯ 1: outer_middleware ---
    # Це дозволяє використовувати i18n всередині фільтрів (LocalizedText)
    dp.message.outer_middleware(TranslatorRunnerMiddleware())
    dp.callback_query.outer_middleware(TranslatorRunnerMiddleware())
    # ---------------------------------------

    dp["_translator_hub"] = translator_hub

    # --- ВИПРАВЛЕННЯ 2: Структура роутерів ---
    # Підключаємо start_router напряму
    dp.include_router(start_router)

    root_private_router = Router()
    root_private_router.message.filter(F.chat.type == ChatType.PRIVATE)
    
    # Підключаємо адмінку всередину приватного роутера
    root_private_router.include_router(admin_router)

    dp.include_router(root_private_router)
    dp.include_router(error_router)
    # ----------------------------------------

    save("Checking DataBase...")
    await init_db()
    init_log_file()
    asyncio.create_task(start_scheduler(bot))
    save("Scheduler is started...")

    save("Language support is started!")
    
    await bot.delete_webhook(drop_pending_updates=True) 
    
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        save(f"Bot stopped by KeyboardInterrupt")