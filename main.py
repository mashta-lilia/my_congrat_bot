import asyncio
import logging
import sys

from aiogram.client.default import DefaultBotProperties
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

# Импортируем наши файлы
from utils.i18n import create_translator_hub
from middlewares.i18n import TranslatorRunnerMiddleware

# Импортируем роутеры
from handlers.admin_fsm import router as admin_router
from handlers.start import router as start_router

async def main():
    # 1. Настройка логгера
    logging.basicConfig(level=logging.INFO, stream=sys.stdout)

    # 2. Создаем бота
    bot = Bot(
        token="8270732124:AAGYGYO_0JqxVpv0QK26huh4RLCIJ8pGGyo",  # Лучше спрятать в .env!
        default=DefaultBotProperties(parse_mode="HTML")
    )
    
    # 3. Сначала создаем Диспетчер!
    dp = Dispatcher(storage=MemoryStorage())

    # --- НАСТРОЙКА I18N (Fluentogram) ---
    translator_hub = create_translator_hub()
    
    dp.workflow_data.update({"_translator_hub": translator_hub})

  
    dp.message.outer_middleware(TranslatorRunnerMiddleware())
    dp.callback_query.outer_middleware(TranslatorRunnerMiddleware())

    dp.include_router(start_router)
    dp.include_router(admin_router)

    print("🤖 Бот запускается...")
   
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Бот остановлен")