import sys
import traceback
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.enums import ChatType
from fluentogram import TranslatorHub
from services.logger import save

from keyboards.reply import get_main_menu
from database.methods import add_user, set_chat_language

router = Router()

class SetupState(StatesGroup):
    choosing_language = State()

@router.message(Command("start"), F.chat.type == ChatType.PRIVATE)
async def cmd_start(message: Message, i18n, state: FSMContext):
    user_info = f"id={message.from_user.id}, username={message.from_user.username}"

    save(f"СТАРТ: Пользователь запустил бота ({user_info})")

    await state.set_state(SetupState.choosing_language) 

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🇺🇸 English", callback_data="lang_en"),
            InlineKeyboardButton(text="🇺🇦 Українська", callback_data="lang_ua"),
            InlineKeyboardButton(text="🇩🇪 Deutsch", callback_data="lang_de"),
        ]
    ])
    await message.answer(i18n.get("start-hello"), reply_markup=keyboard)

@router.message(SetupState.choosing_language)
async def message_filter_during_setup(message: Message, i18n):
    if message.text and message.text.startswith("/"):
        return
    
    try:
        await message.delete()    
        warning_text = i18n.get("err-use-buttons")
        await message.answer(warning_text)
    except Exception as e:
        save(f"ОШИБКА ФИЛЬТРА СООБЩЕНИЙ: {e}")

@router.callback_query(F.data.startswith("lang_"))
async def language_selection(
    callback: CallbackQuery, 
    state: FSMContext, 
    i18n, 
    _translator_hub: TranslatorHub
):
    save(f"CALLBACK: Пользователь {callback.from_user.id} нажал кнопку {callback.data}")
    
    try:
        await callback.answer()
        selected_lang = callback.data.split("_")[1] 

        chat_id = callback.message.chat.id
        username = callback.from_user.username or "Неизвестный"
        
        try:
            await add_user(chat_id, username, selected_lang)
            await set_chat_language(chat_id, selected_lang)
            save(f"БД ОБНОВЛЕНИЕ: Язык пользователя {chat_id} установлен на {selected_lang}")
        except Exception as e:
            save(f"ОШИБКА БД (add_user/set_lang): {e}")

        await state.clear()
        await state.update_data(locale=selected_lang)

        try:
            await callback.message.edit_reply_markup(reply_markup=None)
        except Exception as e:
            save(f"UI ПРЕДУПРЕЖДЕНИЕ: Не удалось удалить кнопки выбора язика: {e}")

        new_i18n = _translator_hub.get_translator_by_locale(selected_lang)
        menu = get_main_menu(new_i18n)

        text_response = new_i18n.get("lang-selected")
        await callback.message.answer(text_response, reply_markup=menu)

    except Exception:
        error_trace = traceback.format_exc()
        save(f"!!! КРИТИЧЕСКАЯ ОШИБКА ХЕНДЛЕРА в language_selection !!!\n{error_trace}")
        

async def on_task_created(message: Message, i18n):
    save(f"ЗАДАЧА СОЗДАНА: Пользователь {message.chat.id} создал задачу")
    success_text = i18n.get("success-created") or "✅ Created!"
    await message.answer(success_text)