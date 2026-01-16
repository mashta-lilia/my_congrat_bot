from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from fluentogram import TranslatorHub
from keyboards.reply import get_main_menu
from database.methods import add_user, set_chat_language
from aiogram.enums import ChatType

router = Router()

class SetupState(StatesGroup):
    choosing_language = State()

# --- 1. Команда /start ---
@router.message(Command("start"), F.chat.type == ChatType.PRIVATE)
async def cmd_start(message: Message, i18n, state: FSMContext):
    
    await state.set_state(SetupState.choosing_language) 

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🇺🇸 English", callback_data="lang_en"),
            InlineKeyboardButton(text="🇺🇦 Українська", callback_data="lang_ua"),
            InlineKeyboardButton(text="🇩🇪 Deutsch", callback_data="lang_dt"),
        ]
    ])
    await message.answer(i18n.get("start-hello"), reply_markup=keyboard)


# --- 1.5. ПЕРЕХВАТЧИК СООБЩЕНИЙ ---
@router.message(SetupState.choosing_language)
async def reject_messages_until_lang_selected(message: Message, i18n):
    try:
        await message.delete()
    except:
        pass 

    await message.answer(i18n.get("err-use-buttons"))
    

# --- 2. Обработка нажатия кнопок ---
@router.callback_query(F.data.startswith("lang_"))
async def language_selection(
    callback: CallbackQuery, 
    state: FSMContext, 
    i18n, 
    _translator_hub: TranslatorHub
):
    selected_lang = callback.data.split("_")[1] # type: ignore
    ser_lang = callback.from_user.language_code or "en" # type: ignore

    if not await add_user(
        chat_id=callback.message.chat.id,  # type: ignore
        username=callback.from_user.username,  # type: ignore
        lang=selected_lang
    ):
        await set_chat_language(
            chat_id=callback.message.chat.id,  # type: ignore
            new_lang=selected_lang
        )
        print(f"User existed, updated lang for {selected_lang}") # type: ignore
        
    await state.update_data(locale=selected_lang)
    
    await state.set_state(None) 
    
    await callback.answer()
    await callback.message.edit_reply_markup(reply_markup=None) # type: ignore

    new_i18n = _translator_hub.get_translator_by_locale(selected_lang)
    await callback.message.answer( # type: ignore
        new_i18n.get("lang-selected"),
        reply_markup=get_main_menu() 
    )
