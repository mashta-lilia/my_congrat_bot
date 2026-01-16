from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, ReplyKeyboardRemove, KeyboardButton, ReplyKeyboardMarkup, WebAppInfo
from aiogram.fsm.context import FSMContext
from aiogram_calendar import SimpleCalendar, SimpleCalendarCallback
from datetime import datetime, timedelta

from handlers.states import CongratFSM
from database.methods import add_congratulation_task
from keyboards.reply import get_main_menu
from .utils import make_back_keyboard, is_back_button, LOCALE_MAP


WEB_APP_URL = "https://mashta-lilia.github.io/time-picker/" 

router = Router()


@router.callback_query(CongratFSM.choose_date, SimpleCalendarCallback.filter())
async def process_date_choice(callback: CallbackQuery, callback_data: SimpleCalendarCallback, state: FSMContext, i18n):
    data = await state.get_data()
    short_lang = data.get("locale", "en")
    system_locale = LOCALE_MAP.get(short_lang, "en_US.UTF-8")
    
    calendar = SimpleCalendar(locale=system_locale, show_alerts=True)
    selected, date_obj = await calendar.process_selection(callback, callback_data)

    if selected:
        today = datetime.now().date()
        selected_date = date_obj.date()
        limit_date = today + timedelta(days=365)

        if selected_date < today:
            await callback.answer(i18n.get("err-date-past"), show_alert=True)
            markup = await calendar.start_calendar(year=selected_date.year, month=selected_date.month)
            await callback.message.edit_reply_markup(reply_markup=markup) # type: ignore
            return

        if selected_date > limit_date:
            await callback.answer(i18n.get("err-date-future"), show_alert=True)
            markup = await calendar.start_calendar(year=selected_date.year, month=selected_date.month)
            await callback.message.edit_reply_markup(reply_markup=markup) # type: ignore
            return

        date_str = date_obj.strftime("%Y-%m-%d")
        await state.update_data(target_date=date_str)

        if callback.message and isinstance(callback.message, Message):
            await callback.message.edit_text(f"✅ {i18n.get('date_label')}: {date_str}")
            
            text_msg = i18n.get("step-8-time", date=date_str)
            
            full_url = f"{WEB_APP_URL}?lang={short_lang}"
            
            btn_clock_text = "⏰ " + (i18n.get("btn-choose-time") or "Set Time")
            btn_back_text = i18n.get("btn-back")

            keyboard = ReplyKeyboardMarkup(
                keyboard=[
                    [KeyboardButton(text=btn_clock_text, web_app=WebAppInfo(url=full_url))],
                    [KeyboardButton(text=btn_back_text)]
                ],
                resize_keyboard=True
            )
            
            await callback.message.answer(text_msg, reply_markup=keyboard)
        
        await state.set_state(CongratFSM.choose_time)


@router.message(CongratFSM.choose_time, F.web_app_data)
async def process_time_webapp(message: Message, state: FSMContext, i18n):
    time_str = message.web_app_data.data # type: ignore
    
    await finalize_time_step(message, state, i18n, time_str)


@router.message(CongratFSM.choose_time)
async def process_time_text(message: Message, state: FSMContext, i18n):
    if is_back_button(message.text, i18n): return

    await finalize_time_step(message, state, i18n, message.text) # type: ignore


async def finalize_time_step(message: Message, state: FSMContext, i18n, time_val: str):
    await state.update_data(target_time=time_val)
    
    data = await state.get_data()
    
    caption = i18n.get("summary-caption")
    confirm_q = i18n.get("summary-confirm")
    has_photo = "✅ Yes" if data.get('target_photo') else "❌ No"
    
    summary_text = (
        f"{caption}\n\n"
        f"💬 Chat: {data.get('target_chat')}\n" 
        f"👤 User: {data.get('target_user')}\n"
        f"🎉 Reason: {data.get('target_reason')}\n"
        f"🎨 Style: {data.get('target_style')}\n"
        f"🖼  Template: {data.get('target_template')}\n"
        f"📸 Photo: {has_photo}\n"
        f"📅 Date: {data.get('target_date')}\n"
        f"⏰ Time: {time_val}\n\n"
        f"{confirm_q}"
    )
    
    btn_yes_text = i18n.get("btn-confirm") 
    btn_no_text = i18n.get("btn-cancel")
    btn_back_text = i18n.get("btn-back")
    
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=btn_yes_text), KeyboardButton(text=btn_no_text)],
            [KeyboardButton(text=btn_back_text)]
        ],
        resize_keyboard=True,
        one_time_keyboard=True
    )
    
    await message.answer(summary_text, reply_markup=keyboard)
    await state.set_state(CongratFSM.confirm)


@router.message(CongratFSM.confirm)
async def process_confirm(message: Message, state: FSMContext, i18n):
    btn_yes_text = i18n.get("btn-confirm")
    btn_no_text = i18n.get("btn-cancel")
    
    if message.text == btn_yes_text:
        data = await state.get_data()
        time_str = f"{data.get('target_date')} {data.get('target_time')}"

        try:
            if not message.from_user:
                return
            
            success, result_text = await add_congratulation_task(
                chat_id=data.get('target_chat_id'), 
                user_id=message.from_user.id,
                target_name=data.get('target_user'),
                send_dt=datetime.strptime(time_str, "%Y-%m-%d %H:%M"),
                reason=data.get('target_reason') or "",
                style=data.get('target_style') or "душевный"  # type: ignore
            )
            
            if success:
                # --- ИЗМЕНЕНО: Возвращаем get_main_menu(i18n) вместо ReplyKeyboardRemove() ---
                await message.answer(i18n.get("final_ok"), reply_markup=get_main_menu(i18n))
                await state.clear()
            else:
                await message.answer(f"Ошибка БД: {result_text}") 
            
        except ValueError:
            await message.answer("Error: Wrong format date/time. Need YYYY-MM-DD HH:MM")
        except TypeError as e:
            await message.answer(f"Ошибка кода: Функция БД не принимает стиль. {e}")

    elif message.text == btn_no_text:
        # --- ИЗМЕНЕНО: Возвращаем get_main_menu(i18n) ---
        await message.answer(i18n.get("final_not_ok"), reply_markup=get_main_menu(i18n))
        await state.clear()

    else:
        if is_back_button(message.text, i18n): return
        try: await message.delete()
        except: pass
        await message.answer(i18n.get("err-use-buttons"))