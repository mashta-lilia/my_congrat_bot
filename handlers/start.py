from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from fluentogram import TranslatorHub
from keyboards.reply import get_main_menu

router = Router()

class SetupState(StatesGroup):
    choosing_language = State()

# --- 1. Команда /start ---
@router.message(Command("start"))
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


@router.message(SetupState.choosing_language)
async def reject_messages_until_lang_selected(message: Message, i18n, state: FSMContext):
    try:
        await message.delete()
    except:
        pass 
    
    data = await state.get_data()
    already_warned = data.get("lang_warning_sent", False)

    if not already_warned:
        await message.answer(i18n.get("err-use-buttons"))
        await state.update_data(lang_warning_sent=True)


@router.callback_query(F.data.startswith("lang_"))
async def language_selection(
    callback: CallbackQuery, 
    state: FSMContext, 
    i18n, 
    _translator_hub: TranslatorHub
):
    selected_lang = callback.data.split("_")[1]
    
    await state.update_data(locale=selected_lang)
    
    await state.set_state(None) 
    
    await callback.answer()
    await callback.message.edit_reply_markup(reply_markup=None)

    new_i18n = _translator_hub.get_translator_by_locale(selected_lang)

    await callback.message.answer(
        new_i18n.get("lang-selected"),
        reply_markup=get_main_menu() 
    )