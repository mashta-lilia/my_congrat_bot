from aiogram import Router, F
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, KeyboardButtonRequestChat, KeyboardButtonRequestUsers, WebAppInfo
from aiogram.fsm.context import FSMContext
from keyboards.reply import get_main_menu
from .utils import make_back_keyboard, LOCALE_MAP
from aiogram_calendar import SimpleCalendar
from handlers.states import CongratFSM

WEB_APP_URL = "https://mashta-lilia.github.io/time-picker/"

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

    elif current_state == CongratFSM.custom_style:
        await state.set_state(CongratFSM.choose_style)
        await _show_style_keyboard(message, i18n)

    elif current_state == CongratFSM.choose_template:
        await state.set_state(CongratFSM.choose_style)
        await _show_style_keyboard(message, i18n)

    elif current_state == CongratFSM.input_photo:
        await state.set_state(CongratFSM.choose_template)
        
        btn_balloons = KeyboardButton(text=i18n.get("btn-balloons"))
        btn_cake = KeyboardButton(text=i18n.get("btn-cake"))
        btn_space = KeyboardButton(text=i18n.get("btn-space"))
        btn_neutral = KeyboardButton(text=i18n.get("btn-neutral"))
        btn_back = KeyboardButton(text=i18n.get("btn-back"))

        keyboard = ReplyKeyboardMarkup(
            keyboard=[
                [btn_balloons, btn_cake],
                [btn_space, btn_neutral],
                [btn_back]
            ],
            resize_keyboard=True,
            one_time_keyboard=True
        )
        await message.answer(i18n.get("step-5-template"), reply_markup=keyboard)

    elif current_state == CongratFSM.choose_date:
        await state.set_state(CongratFSM.input_photo)
        await message.answer(i18n.get("step-6-photo"), reply_markup=make_back_keyboard(i18n))

    elif current_state == CongratFSM.choose_time:
        await state.set_state(CongratFSM.choose_date)
        
        data = await state.get_data()
        short_lang = data.get("locale", "en")
        system_locale = LOCALE_MAP.get(short_lang, "en_US.UTF-8")
        
        try:
            calendar = SimpleCalendar(locale=system_locale, show_alerts=True)
            markup = await calendar.start_calendar()
        except:
            calendar = SimpleCalendar(locale="en_US.UTF-8", show_alerts=True)
            markup = await calendar.start_calendar()
        
        await message.answer("🔙", reply_markup=make_back_keyboard(i18n))
        await message.answer(i18n.get("step-7-date"), reply_markup=markup)
        
    elif current_state == CongratFSM.adding_description:
        await state.set_state(CongratFSM.choose_time)
        
        data = await state.get_data()
        date_str = data.get('target_date', 'Unknown')
        short_lang = data.get("locale", "en")
        
        full_url = f"{WEB_APP_URL}?lang={short_lang}"
        btn_clock_text = "⏰ " + (i18n.get("btn-choose-time") or "Set Time")
        
        keyboard = ReplyKeyboardMarkup(
            keyboard=[
                [KeyboardButton(text=btn_clock_text, web_app=WebAppInfo(url=full_url))],
                [KeyboardButton(text=back_key_text)]
            ],
            resize_keyboard=True
        )
        
        await message.answer(i18n.get("step-8-time", date=date_str), reply_markup=keyboard)

    elif current_state == CongratFSM.confirm:
        await state.set_state(CongratFSM.adding_description)
        await message.answer(
            i18n.get("step-9-description") or "Ваши пожелания к поздравлению?", 
            reply_markup=make_back_keyboard(i18n)
        )

async def _show_style_keyboard(message: Message, i18n):
    btn_funny = KeyboardButton(text=i18n.get("btn-funny"))
    btn_formal = KeyboardButton(text=i18n.get("btn-formal"))
    btn_heartfelt = KeyboardButton(text=i18n.get("btn-heartfelt"))
    btn_custom = KeyboardButton(text=i18n.get("btn-custom"))
    btn_back = KeyboardButton(text=i18n.get("btn-back"))

    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [btn_funny, btn_formal],
            [btn_heartfelt, btn_custom],
            [btn_back]
        ],
        resize_keyboard=True,
        one_time_keyboard=True 
    )
    await message.answer(i18n.get("step-4-style"), reply_markup=keyboard)