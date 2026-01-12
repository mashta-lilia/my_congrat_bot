from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext  # <--- Добавил импорт
from fluentogram import TranslatorHub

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
async def language_selection(
    callback: CallbackQuery, 
    state: FSMContext, 
    i18n, 
    _translator_hub: TranslatorHub  # <--- ИСПРАВЛЕНО: добавлено подчеркивание _
):
    
    # 1. Получаем новый язык
    selected_lang = callback.data.split("_")[1]
    
    # 2. Обновляем стейт (для будущих сообщений)
    await state.update_data(locale=selected_lang)
    
    await callback.answer()
    await callback.message.edit_reply_markup(reply_markup=None)

    # 3. Генерируем переводчик "на лету" из хаба
    # Обращаемся к хабу также через _translator_hub
    new_i18n = _translator_hub.get_translator_by_locale(selected_lang)

    # 4. Отправляем ответ уже на новом языке
    await callback.message.answer(new_i18n.get("lang-selected"))