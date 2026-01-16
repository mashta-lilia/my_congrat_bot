from typing import Callable, Dict, Any, Awaitable
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Message, CallbackQuery
from aiogram.fsm.context import FSMContext

# Импортируем функцию получения языка (убедитесь, что она есть в database/methods.py)
# Если функция называется иначе, поправьте импорт
from database.methods import get_chat_language 

class TranslatorRunnerMiddleware(BaseMiddleware):
    async def __call__(
        self, 
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]], 
        event: TelegramObject, 
        data: Dict[str, Any]
    ) -> Any:
        
        hub = data.get("_translator_hub")
        state: FSMContext = data.get("state")
        user_lang = None
        
        # 1. Сначала ищем в FSM (оперативная память)
        if state:
            user_data = await state.get_data()
            user_lang = user_data.get("locale")

        # 2. Если в памяти нет, ищем в Базе Данных
        if not user_lang:
            chat_id = None
            if isinstance(event, Message):
                chat_id = event.chat.id
            elif isinstance(event, CallbackQuery):
                chat_id = event.message.chat.id
            
            if chat_id:
                try:
                    # Получаем язык из БД
                    # Функция должна возвращать строку ('ua', 'en', 'de') или None
                    db_lang = await get_chat_language(chat_id)
                    if db_lang:
                        user_lang = db_lang
                        # Сохраняем найденный язык обратно в память, чтобы не дергать БД каждый раз
                        if state:
                            await state.update_data(locale=user_lang)
                except Exception as e:
                    print(f"Middleware DB Error: {e}")

        # 3. Если нигде не нашли — ставим английский по умолчанию
        if not user_lang:
             user_lang = 'en' 

        # Получаем переводчик
        i18n = hub.get_translator_by_locale(locale=user_lang)
        
        data["i18n"] = i18n
        
        return await handler(event, data)