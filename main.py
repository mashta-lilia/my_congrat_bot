import asyncio
import logging
import os
import sys
import traceback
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
    init_log_file()
    
    load_dotenv()
    
    logging.basicConfig(level=logging.INFO)
    
    token = os.getenv("BOT_TOKEN")
    if not token:
        save("КРИТИЧЕСКАЯ ОШИБКА: Токен не найден! Проверь файл .env")
        return

    save("СИСТЕМА: Инициализация бота и Redis...")
    bot = Bot(token=token)
    
    try:
        redis = Redis(host='redis', port=6379)
        storage = RedisStorage(redis=redis)
    except Exception as e:
        save(f"КРИТИЧЕСКАЯ ОШИБКА REDIS: {e}")
        return

    dp = Dispatcher(storage=storage)

    translator_hub = create_translator_hub()

    dp.message.outer_middleware(TranslatorRunnerMiddleware())
    dp.callback_query.outer_middleware(TranslatorRunnerMiddleware())
    
    dp["_translator_hub"] = translator_hub

    save("СИСТЕМА: Подключение роутеров...")
    dp.include_router(start_router)

    root_private_router = Router()
    root_private_router.message.filter(F.chat.type == ChatType.PRIVATE)
    root_private_router.include_router(admin_router)

    dp.include_router(root_private_router)
    dp.include_router(error_router)

    save("БД: Подключение и проверка таблиц...")
    try:
        await init_db()
        save("БД: Успешное подключение")
    except Exception as e:
        save(f"ОШИБКА БД: Не удалось инициализировать базу: {e}")
        return

    asyncio.create_task(start_scheduler(bot))
    save("ШЕДУЛЕР: Планировщик задач запущен")

    save("СИСТЕМА: Бот запущен и готов к работе!")
    
    await bot.delete_webhook(drop_pending_updates=True) 
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        save("СИСТЕМА: Бот остановлен вручную (Ctrl+C)")
    except Exception:
        error_trace = traceback.format_exc()
        print(error_trace) 
        save(f"!!! НЕОБРАБОТАННОЕ ИСКЛЮЧЕНИЕ (CRASH) !!!\n{error_trace}")