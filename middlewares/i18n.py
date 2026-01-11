from aiogram import BaseMiddleware
from aiogram.types import TelegramObject
from typing import Callable, Dict, Any, Awaitable

class TranslatorRunnerMiddleware(BaseMiddleware):
    async def __call__(
        self, 
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]], 
        event: TelegramObject, 
        data: Dict[str, Any]
    ) -> Any:
        
        # 1. Достаем хаб (мы его передадим из main.py)
        hub = data.get("_translator_hub")
        
        # 2. Опрделяем язык пользователя
        # Сначала пробуем взять из state (если мы его туда сохранили через "хак")
        # Или берем язык телеграма по умолчанию
        user_lang = data.get("locale") 
        if not user_lang and event.from_user:
             user_lang = event.from_user.language_code

        # 3. Получаем объект перевода (i18n) для этого языка
        # Если языка нет в хабе, fluentogram сам выберет английский
        i18n = hub.get_translator_by_locale(locale=user_lang)
        
        # 4. Кладем i18n в данные, чтобы хендлер его увидел
        data["i18n"] = i18n
        
        # 5. Пропускаем сообщение дальше к хендлеру
        return await handler(event, data)