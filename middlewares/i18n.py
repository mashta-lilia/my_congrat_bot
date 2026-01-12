from aiogram import BaseMiddleware
from aiogram.types import TelegramObject
from typing import Callable, Dict, Any, Awaitable
from aiogram.fsm.context import FSMContext

class TranslatorRunnerMiddleware(BaseMiddleware):
    async def __call__(
        self, 
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]], 
        event: TelegramObject, 
        data: Dict[str, Any]
    ) -> Any:
        
        hub = data.get("_translator_hub")
        
        # --- ИСПРАВЛЕНИЕ: Достаем язык из State ---
        user_lang = None
        
        # 1. Получаем объект состояния
        state: FSMContext = data.get("state")
        
        # 2. Если состояние есть, проверяем, выбирал ли юзер язык раньше
        if state:
            user_data = await state.get_data()
            user_lang = user_data.get("locale")
        # -------------------------------------------

        # 3. ИЗМЕНЕНИЕ ЗДЕСЬ
        # Было: брали язык телефона (event.from_user.language_code)
        # Стало: если язык не сохранен в state, принудительно ставим 'en'
        if not user_lang:
             user_lang = 'en' 

        # 4. Получаем переводчик
        i18n = hub.get_translator_by_locale(locale=user_lang)
        
        data["i18n"] = i18n
        
        return await handler(event, data)