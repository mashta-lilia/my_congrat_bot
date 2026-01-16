from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, Message # <--- Додано Message
from aiogram.filters import Filter # <--- ДОДАЙТЕ ЦЕЙ РЯДОК ОБОВ'ЯЗКОВО!

LOCALE_MAP = {
    "uk": "uk_UA.UTF-8",
    "ua": "uk_UA.UTF-8", 
    "de": "de_DE.UTF-8",
    "en": "en_US.UTF-8"
}

def make_back_keyboard(i18n):
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=i18n.get("btn-back"))]],
        resize_keyboard=True
    )

def is_back_button(text, i18n):
    return text in ["⬅️ Назад", "Back", "Zurück", i18n.get("btn-back")]

class LocalizedText(Filter):
    def __init__(self, key: str):
        self.key = key
    async def __call__(self, message: Message, i18n) -> bool:
        if not i18n: return False
        return message.text == i18n.get(self.key)