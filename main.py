import asyncio
import logging
import sys

# Импорт класса настроек
from aiogram.client.default import DefaultBotProperties
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

# Импортируем наши новые файлы
from utils.i18n import create_translator_hub
from middlewares.i18n import TranslatorRunnerMiddleware

# Импортируем роутеры
from handlers.admin_fsm import router as admin_router
from handlers.start import router as start_router

async def main():
    # Настройка логгера
    logging.basicConfig(level=logging.INFO, stream=sys.stdout)

    # Создаем бота
    bot = Bot(
        token="8270732124:AAGYGYO_0JqxVpv0QK26huh4RLCIJ8pGGyo", 
        default=DefaultBotProperties(parse_mode="HTML")
    )
    
    dp = Dispatcher(storage=MemoryStorage())

    # --- НАСТРОЙКА ЯЗЫКОВ ---
    translator_hub = create_translator_hub()
    
    # ------------------------------------------------------
    # Регистрируем мидлварь на типы событий, где есть 'from_user'
    dp.message.outer_middleware(TranslatorRunnerMiddleware())
    dp.callback_query.outer_middleware(TranslatorRunnerMiddleware())
    # ------------------------------------------------------
    
    dp["_translator_hub"] = translator_hub

    # --- РЕГИСТРАЦИЯ РОУТЕРОВ ---
    dp.include_router(start_router)
    dp.include_router(admin_router)

    print("🤖 Бот запускается...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Бот остановлен")