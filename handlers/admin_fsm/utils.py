
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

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