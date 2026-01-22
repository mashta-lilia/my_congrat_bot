from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, ReplyKeyboardRemove, KeyboardButton, ReplyKeyboardMarkup, WebAppInfo
from aiogram.fsm.context import FSMContext
from aiogram_calendar import SimpleCalendar, SimpleCalendarCallback
from datetime import datetime, timedelta

from handlers.states import CongratFSM
from database.methods import add_congratulation_task
from keyboards.reply import get_main_menu
from .utils import make_back_keyboard, is_back_button, LOCALE_MAP

from services.ai_text import get_congratulation
from services.logger import save 

WEB_APP_URL = "https://mashta-lilia.github.io/time-picker/" 

router = Router()

# ==========================================
#            STEP 7: DATE SELECTION
# ==========================================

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
        
        save(f"ДАТАТАЙМ: Пользователь выбрал дату: {date_str}")
        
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


# ==========================================
#            STEP 8: TIME SELECTION
# ==========================================

@router.message(CongratFSM.choose_time, F.web_app_data)
async def process_time_webapp(message: Message, state: FSMContext, i18n):
    time_str = message.web_app_data.data # type: ignore
    
    save(f"ДАТАТАЙМ: Получено время из WebApp: {time_str}")
    
    await finalize_time_step(message, state, i18n, time_str)


@router.message(CongratFSM.choose_time)
async def process_time_text(message: Message, state: FSMContext, i18n):
    if is_back_button(message.text, i18n): return

    save(f"ДАТАТАЙМ: Получено время текстом: {message.text}")
    
    await finalize_time_step(message, state, i18n, message.text) # type: ignore

async def finalize_time_step(message: Message, state: FSMContext, i18n, time_val: str):
    await state.update_data(target_time=time_val)
    
    btn_skip = KeyboardButton(text="-") 
    btn_back = KeyboardButton(text=i18n.get("btn-back"))

    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [btn_skip],
            [btn_back]
        ],
        resize_keyboard=True,
        one_time_keyboard=True
    )

    await message.answer(i18n.get("step-9-description"), reply_markup=keyboard)
    await state.set_state(CongratFSM.adding_description)


# ==========================================
#         STEP 9: ADD DESCRIPTION & CONFIRM
# ==========================================

@router.message(CongratFSM.adding_description)
async def process_description(message: Message, state: FSMContext, i18n):
    if not message.text:
        await message.answer(i18n.get("err-text-only"))
        return

    if is_back_button(message.text, i18n):
        return

    user_text = message.text.strip()
    
    if user_text in ["-", "skip", "no", "нет", "—", "ні", "nein"]:
        description = None
        feedback = i18n.get("feedback-desc-skipped")

        save("ДАТАТАЙМ: Описание пропущено")
        
    else:
        description = user_text
        feedback = i18n.get("feedback-desc-saved")
        
        save("ДАТАТАЙМ: Добавлено описание поздравления")

    await state.update_data(target_description=description)

    data = await state.get_data()
    
    caption = i18n.get("summary-caption")
    confirm_q = i18n.get("summary-confirm")
    
    has_photo = "✅" if data.get('target_photo') else "❌"
    
    desc_label = i18n.get("summary-wishes")
    desc_text = description if description else "-"
    
    summary_text = (
        f"{caption}\n\n"
        f"{i18n.get('summary-chat')}: {data.get('target_chat')}\n" 
        f"{i18n.get('summary-user')}: {data.get('target_user')}\n"
        f"{i18n.get('summary-reason')}: {data.get('target_reason')}\n"
        f"{i18n.get('summary-style')}: {data.get('target_style')}\n"
        f"{i18n.get('summary-template')}: {data.get('target_template')}\n"
        f"{i18n.get('summary-photo')}: {has_photo}\n"
        f"{i18n.get('summary-date')}: {data.get('target_date')}\n"
        f"{i18n.get('summary-time')}: {data.get('target_time')}\n"
        f"{i18n.get('summary-wishes')}: {desc_text}\n\n" 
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
    
    await message.answer(feedback)
    await message.answer(summary_text, reply_markup=keyboard)
    
    await state.set_state(CongratFSM.confirm)


@router.message(CongratFSM.confirm)
async def process_confirm(message: Message, state: FSMContext, i18n):
    btn_yes_text = i18n.get("btn-confirm")
    btn_no_text = i18n.get("btn-cancel")
    
    if is_back_button(message.text, i18n):
        return 

    if message.text == btn_no_text:
        save("ДАТАТАЙМ: Пользователь отменил создание на финальном этапе")
        
        await message.answer(i18n.get("cancelled"), reply_markup=get_main_menu(i18n))
        await state.clear()
        return

    if message.text == btn_yes_text:
        save("AI: Начинаем генерацию поздравления...")
        wait_msg = await message.answer(i18n.get("wait-ai-generating"))
        
        data = await state.get_data()

        name = data.get('target_user', 'Friend')
        reason = data.get('target_reason', 'Holiday')
        description = data.get('target_description') or "" 
        lang = data.get('locale', 'en')

        try:
            ai_text = await get_congratulation(
                name=name, 
                reason=reason, 
                description=description, 
                language=lang
            )
            save("AI: Генерация успешна")
        except Exception as e:
            save(f"AI ERROR: Ошибка генерации: {e}")
            ai_text = "Error generating text. Please try again."

        try:
            await wait_msg.delete()
        except:
            pass

        await state.update_data(final_generated_text=ai_text)

        btn_approve = KeyboardButton(text=i18n.get("btn-approve"))
        btn_regen = KeyboardButton(text=i18n.get("btn-regenerate"))
        btn_back = KeyboardButton(text=i18n.get("btn-back"))

        keyboard = ReplyKeyboardMarkup(
            keyboard=[
                [btn_approve],
                [btn_regen],
                [btn_back]
            ],
            resize_keyboard=True
        )
        photo_id = data.get('target_photo')
        
        if photo_id:
            try:
                caption_text = ai_text[:1024] 
                await message.answer_photo(
                    photo=photo_id,
                    caption=i18n.get("ai-result-header", text=caption_text), 
                    reply_markup=keyboard,
                    parse_mode="HTML"
                )
            except Exception as e:
                save(f"ОШИБКА ОТПРАВКИ ФОТО: {e}")

                await message.answer(
                    i18n.get("ai-result-header", text=ai_text), 
                    reply_markup=keyboard,
                    parse_mode="HTML"
                )
        else:

            await message.answer(
                i18n.get("ai-result-header", text=ai_text), 
                reply_markup=keyboard,
                parse_mode="HTML"
            )
        
        await state.set_state(CongratFSM.wait_for_ai_approval)
    else:
        await message.answer(i18n.get("err-use-buttons"))


@router.message(CongratFSM.wait_for_ai_approval)
async def process_ai_decision(message: Message, state: FSMContext, i18n):
    text = message.text
    btn_approve = i18n.get("btn-approve")
    btn_regen = i18n.get("btn-regenerate")
    
    if is_back_button(text, i18n):
        await state.set_state(CongratFSM.confirm)
        
        btn_yes = KeyboardButton(text=i18n.get("btn-confirm"))
        btn_no = KeyboardButton(text=i18n.get("btn-cancel"))
        kb = ReplyKeyboardMarkup(keyboard=[[btn_yes, btn_no]], resize_keyboard=True)
        
        await message.answer(i18n.get("confirm-back-label"), reply_markup=kb)
        return

    if text == btn_regen:
        save("AI: Пользователь запросил регенерацию")
        wait_msg = await message.answer(i18n.get("wait-ai-regenerating"))
        data = await state.get_data()
        
        try:
            ai_text = await get_congratulation(
                name=data.get('target_user'), 
                reason=data.get('target_reason'), 
                description=data.get('target_description') or "", 
                language=data.get('locale', 'en')
            )
        except Exception as e:
            save(f"AI REGEN ERROR: {e}")
            ai_text = "Error regenerating text."
        
        try: 
            await wait_msg.delete() 
        except: 
            pass

        await state.update_data(final_generated_text=ai_text)
        
        btn_approve = KeyboardButton(text=i18n.get("btn-approve"))
        btn_regen_btn = KeyboardButton(text=i18n.get("btn-regenerate")) 
        btn_back = KeyboardButton(text=i18n.get("btn-back"))

        keyboard = ReplyKeyboardMarkup(
            keyboard=[
                [btn_approve],
                [btn_regen_btn],
                [btn_back]
            ],
            resize_keyboard=True
        )

        photo_id = data.get('target_photo')
        
        if photo_id:
             try:
                caption_text = ai_text[:1024]
                await message.answer_photo(
                    photo=photo_id,
                    caption=i18n.get("ai-new-result", text=caption_text),
                    parse_mode="HTML",
                    reply_markup=keyboard
                )
             except Exception as e:
                save(f"ОШИБКА ОТПРАВКИ ФОТО (REGEN): {e}")
                await message.answer(
                    i18n.get("ai-new-result", text=ai_text), 
                    parse_mode="HTML",
                    reply_markup=keyboard
                )
        else:
            await message.answer(
                i18n.get("ai-new-result", text=ai_text), 
                parse_mode="HTML",
                reply_markup=keyboard
            )

        return

    if text == btn_approve:
        data = await state.get_data()
        time_str = f"{data.get('target_date')} {data.get('target_time')}"
        final_text = data.get('final_generated_text')
        
        save(f"БД: Попытка сохранить задачу для чата {data.get('target_chat_id')} на {time_str}")

        try:
            if not message.from_user: return
            
            success, result_text = await add_congratulation_task(
                chat_id=data.get('target_chat_id'), 
                user_id=message.from_user.id,
                target_name=data.get('target_user'),
                send_dt=datetime.strptime(time_str, "%Y-%m-%d %H:%M"),
                generated_text=final_text 
            )
            
            if success:
                save("БД: Задача успешно сохранена!")
                await message.answer(i18n.get("success-created"), reply_markup=get_main_menu(i18n))
            else:
                save(f"БД ОШИБКА сохранения: {result_text}")
                await message.answer(f"Database Error: {result_text}", reply_markup=get_main_menu(i18n))
                
        except Exception as e:
            save(f"ФИНАЛ ОШИБКА: {e}")
            await message.answer(f"Error: {e}", reply_markup=get_main_menu(i18n))
        
        await state.clear()
    else:
        await message.answer(i18n.get("err-use-buttons"))