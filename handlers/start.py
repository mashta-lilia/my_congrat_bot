from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command

router = Router()

# --- 1. Команда /start ---
@router.message(Command("start"))
async def cmd_start(message: Message, i18n):
    # Создаем клавиатуру с выбором языка
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🇺🇸 English", callback_data="lang_en"),
            InlineKeyboardButton(text="🇺🇦 Українська", callback_data="lang_ua"),
            InlineKeyboardButton(text="🇩🇪 Deutsch", callback_data="lang_dt"),
        ]
    ])
    await message.answer(i18n.get("start-hello"), reply_markup=keyboard)


# --- 2. Обработка нажатия кнопок ---
@router.callback_query(F.data.startswith("lang_"))
async def language_selection(callback: CallbackQuery, state, i18n):
    # Получаем код языка из data (например, 'en', 'ua', 'dt')
    selected_lang = callback.data.split("_")[1]
    
    await state.update_data(locale=selected_lang)
    
    # Отвечаем пользователю (убираем часики загрузки)
    await callback.answer()
    
    await callback.message.edit_reply_markup(reply_markup=None)

    await callback.message.answer(i18n.get("lang-selected"))