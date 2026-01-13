from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

def get_main_menu():
    kb = ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text="➕ Створити"),
                KeyboardButton(text="❌ Видалити")
            ],
            [
                KeyboardButton(text="📋 Перевірити")
            ]
        ],
        resize_keyboard=True,
        input_field_placeholder="Оберіть дію..."
    )
    return kb