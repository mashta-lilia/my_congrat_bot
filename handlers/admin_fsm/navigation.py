from aiogram import Router, F
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, KeyboardButtonRequestChat, KeyboardButtonRequestUsers
from aiogram.fsm.context import FSMContext
from keyboards.reply import get_main_menu
from .utils import make_back_keyboard, LOCALE_MAP
from aiogram.filters import Command, StateFilter
from aiogram_calendar import SimpleCalendar
from handlers.states import CongratFSM

router = Router()


@router.message(F.text.in_(["⬅️ Назад", "Back", "Zurück"]))
async def process_back_step(message: Message, state: FSMContext, i18n):
    current_state = await state.get_state()
    
    if current_state is None:
        return

    back_key_text = i18n.get("btn-back")

    if current_state == CongratFSM.choose_chat:
        await message.answer(i18n.get("cancelled"), reply_markup=get_main_menu(i18n))
        await state.clear()
        
    elif current_state == CongratFSM.choose_user:
        await state.set_state(CongratFSM.choose_chat)
        
        btn_request = KeyboardButton(
            text=i18n.get("btn-choose-group"), 
            request_chat=KeyboardButtonRequestChat(request_id=1, chat_is_channel=False, bot_is_member=True)
        )
        keyboard = ReplyKeyboardMarkup(
            keyboard=[[btn_request], [KeyboardButton(text=back_key_text)]],
            resize_keyboard=True
        )
        await message.answer(i18n.get("step-1-choose"), reply_markup=keyboard)

    elif current_state == CongratFSM.input_reason:
        await state.set_state(CongratFSM.choose_user)
        btn_select_user = KeyboardButton(
            text=i18n.get("btn-choose-user"), 
            request_users=KeyboardButtonRequestUsers(request_id=2, user_is_bot=False, request_name=True)
        )
        keyboard = ReplyKeyboardMarkup(
            keyboard=[[btn_select_user], [KeyboardButton(text=back_key_text)]],
            resize_keyboard=True
        )
        await message.answer(i18n.get("step-2-choose-user"), reply_markup=keyboard)

    elif current_state == CongratFSM.choose_style:
        await state.set_state(CongratFSM.input_reason)
        await message.answer(i18n.get("step-3-reason"), reply_markup=make_back_keyboard(i18n))

    elif current_state == CongratFSM.choose_template:
        await state.set_state(CongratFSM.choose_style)
        await message.answer(i18n.get("step-4-style"), reply_markup=make_back_keyboard(i18n))

    elif current_state == CongratFSM.input_photo:
        await state.set_state(CongratFSM.choose_template)
        await message.answer(i18n.get("step-5-template"), reply_markup=make_back_keyboard(i18n))

    elif current_state == CongratFSM.choose_date:
        await state.set_state(CongratFSM.input_photo)
        await message.answer(i18n.get("step-6-photo"), reply_markup=make_back_keyboard(i18n))

    elif current_state == CongratFSM.choose_time:
        await state.set_state(CongratFSM.choose_date)
        
        data = await state.get_data()
        short_lang = data.get("locale", "en")
        system_locale = LOCALE_MAP.get(short_lang, "en_US.UTF-8")
        calendar = SimpleCalendar(locale=system_locale, show_alerts=True)
        markup = await calendar.start_calendar()
        
        await message.answer("🔙", reply_markup=make_back_keyboard(i18n))
        await message.answer(i18n.get("step-7-date"), reply_markup=markup)

    elif current_state == CongratFSM.confirm:
        await state.set_state(CongratFSM.choose_time)
        await message.answer(i18n.get("step-8-time"), reply_markup=make_back_keyboard(i18n))

