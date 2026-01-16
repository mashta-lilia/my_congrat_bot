import sys
import traceback
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.enums import ChatType
from fluentogram import TranslatorHub

# Защита от ошибок импорта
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
    # Устанавливаем состояние, но оно теперь не обязательно для работы кнопок
    await state.set_state(SetupState.choosing_language) 

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🇺🇸 English", callback_data="lang_en"),
            InlineKeyboardButton(text="🇺🇦 Українська", callback_data="lang_ua"),
            InlineKeyboardButton(text="🇩🇪 Deutsch", callback_data="lang_de"),
        ]
    ])
    await message.answer(i18n.get("start-hello"), reply_markup=keyboard)


# start.py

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
        
        # 1. Get code from button
        selected_lang = callback.data.split("_")[1] # 'en', 'uk', 'de'

        # FIX: Ensure compatibility if your locales folder is named "ua" instead of "uk"
        # Try to match what is in your Fluentogram hub
        available_locales = _translator_hub.locales_map.keys() if hasattr(_translator_hub, 'locales_map') else []
        
        # If 'uk' is selected but hub has 'ua', swap it.
        if selected_lang == 'uk' and 'uk' not in available_locales and 'ua' in available_locales:
            print("DEBUG: Swapping 'uk' to 'ua' to match locales folder")
            selected_lang = 'ua'

        # 2. Save to DB
        chat_id = callback.message.chat.id
        username = callback.from_user.username or "Unknown"
        
        try:
            # We save the exact code to DB. 
            await add_user(chat_id, username, selected_lang)
            await set_chat_language(chat_id, selected_lang)
            print(f"DEBUG: DB updated to {selected_lang}")
        except Exception as db_err:
            print(f"ERROR DB: {db_err}")

        # 3. Reset state
        await state.clear()
        await state.update_data(locale=selected_lang)

        # 4. Remove buttons
        try:
            await callback.message.edit_reply_markup(reply_markup=None)
        except Exception:
            pass 

        # 5. Get new translator
        try:
            new_i18n = _translator_hub.get_translator_by_locale(selected_lang)
            print(f"DEBUG: Translator switched to {selected_lang}")
        except Exception as e:
            print(f"ERROR: Could not switch translator to '{selected_lang}'. Error: {e}")
            print(f"Available locales in hub seem to be: {available_locales}")
            new_i18n = i18n # Fallback only if real error

        # 6. Get Main Menu
        try:
            menu = get_main_menu(new_i18n)
        except TypeError:
            menu = get_main_menu()
        except Exception as e:
            print(f"Error creating menu: {e}")
            menu = None 

        # 7. Send response
        # Use a safe key access or fallback string
        text_response = new_i18n.get("lang-selected") 
        if not text_response or text_response.startswith("err-"):
            text_response = f"Language selected: {selected_lang}"

        await callback.message.answer(text_response, reply_markup=menu)

    except Exception:
        print("!!! CRITICAL HANDLER ERROR !!!")
        traceback.print_exc()

# Этот хендлер ловит текст ТОЛЬКО если мы в процессе выбора
@router.message(SetupState.choosing_language)
async def reject_messages_until_lang_selected(message: Message, i18n):
    if message.text and message.text.startswith("/"):
        return
    try:
        await message.delete()
        await message.answer(i18n.get("err-use-buttons"))
    except:
        pass