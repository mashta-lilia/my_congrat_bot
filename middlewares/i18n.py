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
        
        user_lang = None
        

        state: FSMContext = data.get("state")
        
        if state:
            user_data = await state.get_data()
            user_lang = user_data.get("locale")

        if not user_lang:
             user_lang = 'en' 

        i18n = hub.get_translator_by_locale(locale=user_lang)
        
        data["i18n"] = i18n
        
        return await handler(event, data)