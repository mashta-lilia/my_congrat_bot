from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

def get_main_menu(i18n=None):
    txt_create = "➕ Створити"
    txt_delete = "❌ Видалити"
    txt_check = "📋 Перевірити"
    placeholder = "Оберіть дію..."

    if i18n:
        txt_create = i18n.get("create") or txt_create
        txt_delete = i18n.get("delete") or txt_delete
        txt_check = i18n.get("check") or txt_check

    kb = ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text=txt_create),
                KeyboardButton(text=txt_delete)
            ],
            [
                KeyboardButton(text=txt_check)
            ]
        ],
        resize_keyboard=True,
        input_field_placeholder=placeholder
    )
    return kb