import sys
import traceback
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.enums import ChatType
from fluentogram import TranslatorHub

try:
    from keyboards.reply import get_main_menu
    from database.methods import add_user, set_chat_language
except ImportError as e:
    print(f"CRITICAL IMPORT ERROR: {e}")

router = Router()

class SetupState(StatesGroup):
    choosing_language = State()

@router.message(Command("start"), F.chat.type == ChatType.PRIVATE)
async def cmd_start(message: Message, i18n, state: FSMContext):
    await state.set_state(SetupState.choosing_language) 

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🇺🇸 English", callback_data="lang_en"),
            InlineKeyboardButton(text="🇺🇦 Українська", callback_data="lang_ua"),
            InlineKeyboardButton(text="🇩🇪 Deutsch", callback_data="lang_de"),
        ]
    ])
    welcome_text = i18n.get("start-hello") or "Hello! Please choose your language:"
    await message.answer(welcome_text, reply_markup=keyboard)


@router.callback_query(F.data.startswith("lang_"))
async def language_selection(
    callback: CallbackQuery, 
    state: FSMContext, 
    i18n, 
    _translator_hub: TranslatorHub
):
    print(f"DEBUG: Button clicked! Data: {callback.data}")
    
    try:
        await callback.answer()
    
        selected_lang = callback.data.split("_")[1] 

        if selected_lang == 'uk':
            selected_lang = 'ua'

        chat_id = callback.message.chat.id
        username = callback.from_user.username or "Unknown"
        

        try:
            await add_user(chat_id, username, selected_lang)
            await set_chat_language(chat_id, selected_lang)
            print(f"DEBUG: DB updated to {selected_lang}")
        except Exception as db_err:
            print(f"ERROR DB: {db_err}")

        await state.clear()
        await state.update_data(locale=selected_lang)

        try:
            await callback.message.edit_reply_markup(reply_markup=None)
        except Exception:
            pass 

        try:
            new_i18n = _translator_hub.get_translator_by_locale(selected_lang)
            print(f"DEBUG: Translator switched to {selected_lang}")
        except Exception as e:
            print(f"ERROR: Could not switch translator to '{selected_lang}'. Using default. Error: {e}")
            new_i18n = i18n 

        text_response = f"Language selected: {selected_lang}" 
        
        try:
            translated_text = new_i18n.get("lang-selected")
            if translated_text and not translated_text.startswith("lang-selected"):
                text_response = translated_text
        except Exception as e:
            print(f"Fluentogram fetch error: {e}")

        try:
            menu = get_main_menu(new_i18n)
        except Exception as e:
            print(f"Error creating menu: {e}")
            menu = None 

        await callback.message.answer(text_response, reply_markup=menu)

    except Exception:
        print("!!! CRITICAL HANDLER ERROR !!!")
        traceback.print_exc()

@router.message(SetupState.choosing_language)
async def reject_messages_until_lang_selected(message: Message, i18n):
    if message.text and message.text.startswith("/"):
        return
    try:
        await message.delete()
        await message.answer(i18n.get("err-use-buttons") or "Please use buttons!")
    except:
        pass