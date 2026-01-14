from aiogram import Router, F
from aiogram.types import (
    Message, 
    ReplyKeyboardMarkup, 
    KeyboardButton, 
    ReplyKeyboardRemove,
    KeyboardButtonRequestChat,
    CallbackQuery,
    KeyboardButtonRequestUsers
)
from datetime import datetime, timedelta
from aiogram.filters import StateFilter, Command, ChatMemberUpdatedFilter, JOIN_TRANSITION
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardButton, ChatMemberUpdated
from aiogram.enums import ChatMemberStatus

from keyboards.reply import get_main_menu 
from .states import CongratFSM
from database.methods import add_congratulation_task, get_all_chats, add_chat, mark_task_as_done, get_tasks_by_user
from aiogram_calendar import SimpleCalendar, SimpleCalendarCallback

router = Router()

LOCALE_MAP = {
    "uk": "uk_UA.UTF-8",
    "ua": "uk_UA.UTF-8", 
    "de": "de_DE.UTF-8",
    "en": "en_US.UTF-8"
}

def make_back_keyboard(i18n):
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=i18n.get("btn-back", "⬅️ Назад"))]],
        resize_keyboard=True
    )

@router.message(F.text.in_(["⬅️ Назад", "Back", "Zurück"]))
async def process_back_step(message: Message, state: FSMContext, i18n):
    current_state = await state.get_state()
    
    if current_state is None:
        return

    if current_state == CongratFSM.choose_chat:
        await message.answer(i18n.get("cancelled", "Operation cancelled"), reply_markup=get_main_menu())
        await state.clear()
        
    elif current_state == CongratFSM.choose_user:
        await state.set_state(CongratFSM.choose_chat)
        
        btn_request = KeyboardButton(
            text=i18n.get("btn-choose-group"), 
            request_chat=KeyboardButtonRequestChat(request_id=1, chat_is_channel=False, bot_is_member=True)
        )
        keyboard = ReplyKeyboardMarkup(
            keyboard=[[btn_request], [KeyboardButton(text=i18n.get("btn-back", "⬅️ Назад"))]],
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
            keyboard=[[btn_select_user], [KeyboardButton(text=i18n.get("btn-back", "⬅️ Назад"))]],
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

@router.message(CongratFSM.choose_date)
async def reject_text_on_date_selection(message: Message, state: FSMContext, i18n):
    back_words = ["⬅️ Назад", "Back", "Zurück", i18n.get("btn-back")]
    if message.text in back_words:
        return 

    try:
        await message.delete()
    except:
        pass
    
    data = await state.get_data()
    short_lang = data.get("locale", "en")
    system_locale = LOCALE_MAP.get(short_lang, "en_US.UTF-8")

    calendar = SimpleCalendar(locale=system_locale, show_alerts=True)
    markup = await calendar.start_calendar()

    await message.answer(i18n.get("err-use-buttons"), reply_markup=markup)

@router.message(Command("create"))
@router.message(F.text == "➕ Створити")
async def cmd_create_congrat(message: Message, state: FSMContext, i18n):
    data = await state.get_data()
    current_locale = data.get("locale", "en") 
    
    await state.clear()
    await state.update_data(locale=current_locale)
    
    btn_request = KeyboardButton(
        text=i18n.get("btn-choose-group"), 
        request_chat=KeyboardButtonRequestChat(
            request_id=1,
            chat_is_channel=False, 
            bot_is_member=True     
        )
    )
    btn_back = KeyboardButton(text=i18n.get("btn-back", "⬅️ Назад"))
    
    keyboard = ReplyKeyboardMarkup(
        keyboard=[[btn_request], [btn_back]],
        resize_keyboard=True,
        one_time_keyboard=True
    )
    
    await message.answer(i18n.get("step-1-choose"), reply_markup=keyboard)
    await state.set_state(CongratFSM.choose_chat)

@router.message(CongratFSM.choose_chat, F.chat_shared)
async def process_chat_choice(message: Message, state: FSMContext, i18n):
    err_no_access = i18n.get("err-bot-no-access")
    
    if not message.chat_shared:
        await message.answer(err_no_access)
        return
    
    shared_chat_id = message.chat_shared.chat_id
    
    try:
        if not message.bot:
            await message.answer(err_no_access)
            return
            
        bot_member = await message.bot.get_chat_member(
            chat_id=shared_chat_id, 
            user_id=message.bot.id
        )
        
        if bot_member.status in [ChatMemberStatus.LEFT, ChatMemberStatus.KICKED]:
            await message.answer(i18n.get("err-bot-not-in-chat"))
            return

    except Exception:
        await message.answer(err_no_access)
        return

    target_chat_title = "Selected Group"
    try:
        chat_info = await message.bot.get_chat(shared_chat_id)
        target_chat_title = chat_info.title
    except Exception:
        pass

    await state.update_data(target_chat_id=shared_chat_id)
    await state.update_data(target_chat=target_chat_title) 
    
    btn_select_user = KeyboardButton(
        text=i18n.get("btn-choose-user"), 
        request_users=KeyboardButtonRequestUsers(
            request_id=2, 
            user_is_bot=False,
            request_name=True 
        )
    )
    btn_back = KeyboardButton(text=i18n.get("btn-back", "⬅️ Назад"))

    keyboard = ReplyKeyboardMarkup(
        keyboard=[[btn_select_user], [btn_back]],
        resize_keyboard=True,
        one_time_keyboard=True,
        input_field_placeholder="Оберіть людину або введіть ім'я..."
    )
    
    await message.answer(i18n.get("step-2-choose-user"), reply_markup=keyboard)
    await state.set_state(CongratFSM.choose_user)

@router.message(CongratFSM.choose_user, F.users_shared)
async def process_user_choice_button(message: Message, state: FSMContext, i18n):
    if not message.users_shared or not message.users_shared.users:
        await message.answer("Помилка вибору користувача.")
        return

    selected_user = message.users_shared.users[0]
    user_id = selected_user.user_id

    data = await state.get_data()
    target_chat_id = data.get('target_chat_id')
    user_name = "User"

    try:
        member_info = await message.bot.get_chat_member(chat_id=target_chat_id, user_id=user_id)
        user_name = member_info.user.full_name
    except Exception:
        user_name = f"User (ID: {user_id})"

    await state.update_data(target_user=user_name)
    
    await message.answer(
        f"✅ Обрано: {user_name}\n\n{i18n.get('step-3-reason')}", 
        reply_markup=make_back_keyboard(i18n)
    )
    await state.set_state(CongratFSM.input_reason)

@router.message(CongratFSM.choose_chat)
async def process_chat_choice_invalid(message: Message, i18n):
    back_words = ["⬅️ Назад", "Back", "Zurück", i18n.get("btn-back")]
    if message.text in back_words:
        return 

    try:
        await message.delete()
    except:
        pass

    await message.answer(i18n.get("err-use-buttons"))

@router.message(CongratFSM.choose_user, F.text)
async def process_user_choice_text(message: Message, state: FSMContext, i18n):
    back_words = ["⬅️ Назад", "Back", "Zurück", i18n.get("btn-back")]
    if message.text in back_words:
        return 

    text = message.text.strip()
    
    if len(text) < 2:
        await message.answer("⚠️ Ім'я занадто коротке.")
        return

    await state.update_data(target_user=text)
    
    await message.answer(
        f"✅ Введено: {text}\n\n{i18n.get('step-3-reason')}", 
        reply_markup=make_back_keyboard(i18n)
    )
    await state.set_state(CongratFSM.input_reason)

@router.message(CongratFSM.input_reason)
async def process_reason_input(message: Message, state: FSMContext, i18n):
    if message.text == i18n.get("btn-back", "⬅️ Назад"): return

    await state.update_data(target_reason=message.text)
    await message.answer(i18n.get("step-4-style"), reply_markup=make_back_keyboard(i18n))
    await state.set_state(CongratFSM.choose_style)

@router.message(CongratFSM.choose_style)
async def process_style_choice(message: Message, state: FSMContext, i18n):
    await state.update_data(target_style=message.text)
    await message.answer(i18n.get("step-5-template"), reply_markup=make_back_keyboard(i18n))
    await state.set_state(CongratFSM.choose_template)

@router.message(CongratFSM.choose_template)
async def process_template_choice(message: Message, state: FSMContext, i18n):
    await state.update_data(target_template=message.text)
    await message.answer(i18n.get("step-6-photo"), reply_markup=make_back_keyboard(i18n))
    await state.set_state(CongratFSM.input_photo)

@router.message(CongratFSM.input_photo)
async def process_photo_input(message: Message, state: FSMContext, i18n):
    if message.photo:
        photo_id = message.photo[-1].file_id
        await state.update_data(target_photo=photo_id)
    elif message.text and message.text.lower() in ['no', 'нет', '-', 'skip', 'ні', 'nein']:
        await state.update_data(target_photo=None)
    else:
        back_words = ["⬅️ Назад", "Back", "Zurück", i18n.get("btn-back")]
        if message.text in back_words: return 
        
        await message.answer(i18n.get("err-photo"))
        return 

    data = await state.get_data()
    short_lang = data.get("locale", "en")
    system_locale = LOCALE_MAP.get(short_lang, "en_US.UTF-8")

    try:
        calendar = SimpleCalendar(locale=system_locale, show_alerts=True)
        markup = await calendar.start_calendar()
    except Exception as e:
        print(f"Locale error: {e}, using default")
        calendar = SimpleCalendar(locale="en_US.UTF-8", show_alerts=True)
        markup = await calendar.start_calendar()
    
    await message.answer("📅", reply_markup=make_back_keyboard(i18n))
    await message.answer(i18n.get("step-7-date"), reply_markup=markup)

    await state.set_state(CongratFSM.choose_date)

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
            await callback.message.edit_reply_markup(reply_markup=markup)
            return

        if selected_date > limit_date:
            await callback.answer(i18n.get("err-date-future"), show_alert=True)
            markup = await calendar.start_calendar(year=selected_date.year, month=selected_date.month)
            await callback.message.edit_reply_markup(reply_markup=markup)
            return

        date_str = date_obj.strftime("%Y-%m-%d")
        await state.update_data(target_date=date_str)

        if callback.message and isinstance(callback.message, Message):
            await callback.message.edit_text(f"✅ {i18n.get('date_label')}: {date_str}")
            
            text_msg = i18n.get("step-8-time") + f" ({date_str})" 
            await callback.message.answer(text_msg, reply_markup=make_back_keyboard(i18n))
        
        await state.set_state(CongratFSM.choose_time)

@router.message(CongratFSM.choose_time)
async def process_time_choice(message: Message, state: FSMContext, i18n):
    back_words = ["⬅️ Назад", "Back", "Zurück", i18n.get("btn-back")]
    if message.text in back_words: return

    await state.update_data(target_time=message.text)
    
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
        f"⏰ Time: {data.get('target_time')}\n\n"
        f"{confirm_q}"
    )
    
    btn_yes_text = i18n.get("btn-confirm") 
    btn_no_text = i18n.get("btn-cancel")
    btn_back_text = i18n.get("btn-back", "⬅️ Назад")
    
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
            
            send_dt = datetime.strptime(time_str, "%Y-%m-%d %H:%M")
            target_chat_id = data.get('target_chat_id')
            
            success, result_text = await add_congratulation_task(
                chat_id=target_chat_id, 
                user_id=message.from_user.id,
                target_name=data.get('target_user'),
                send_dt=send_dt,
                reason=data.get('target_reason') or ""
            )
            
            await message.answer(i18n.get("final_ok"), reply_markup=ReplyKeyboardRemove())
            
        except ValueError:
            await message.answer("Error: Wrong format date/time. Need YYYY-MM-DD HH:MM")
        
        await state.clear()

    elif message.text == btn_no_text:
        await message.answer(i18n.get("final_not_ok"), reply_markup=ReplyKeyboardRemove())
        await state.clear()

    else:
        back_words = ["⬅️ Назад", "Back", "Zurück", i18n.get("btn-back")]
        if message.text in back_words: return

        try:
            await message.delete()
        except:
            pass

        await message.answer(i18n.get("err-use-buttons"))

@router.message(Command("check"))
@router.message(F.text == "📋 Перевірити")
async def cmd_check_my_tasks(message: Message, i18n):
    if not message.from_user:
        await message.answer("Error: User information not available")
        return
    
    user_id = message.from_user.id
    tasks = await get_tasks_by_user(user_id)

    if not tasks:
        await message.answer(i18n.get("no_planned"))
        return

    text_lines = [f"📋 **{i18n.get('list_header')}**\n"]
    
    for i, task in enumerate(tasks, start=1):
        dt_str = task.send_datetime.strftime("%d.%m.%Y %H:%M")
        
        line = (
            f"{i}. {task.target_name}\n"
            f"   📅 {i18n.get('date_label')}: {dt_str}\n"
            f"   💬 {i18n.get('reason_label')}: {task.reason}\n"
            f"   🆔 {i18n.get('task_id')}: {task.task_id}"
        )
        text_lines.append(line)

    text_lines.append("\n/del")
    await message.answer("\n\n".join(text_lines), parse_mode="HTML")

@router.message(Command("del"))
@router.message(F.text == "❌ Видалити")
async def cmd_delete_my_tasks(message: Message, i18n):
    if not message.from_user:
        return

    tasks = await get_tasks_by_user(message.from_user.id)

    if not tasks:
        await message.answer(i18n.get("no_active_del"))
        return

    builder = InlineKeyboardBuilder()

    for task in tasks:
        dt_str = task.send_datetime.strftime("%d.%m %H:%M")
        btn_text = f"❌ {task.target_name} | {dt_str}"
        
        builder.row(InlineKeyboardButton(
            text=btn_text, 
            callback_data=f"del_task_{task.task_id}"
        ))

    builder.row(InlineKeyboardButton(text="Cancel", callback_data="cancel_del"))
    
    await message.answer(
        i18n.get("click_del"), 
        reply_markup=builder.as_markup()
    )

@router.callback_query(F.data.startswith("del_task_"))
async def process_delete(callback: CallbackQuery, i18n):
    if not callback.data:
        await callback.answer()
        return
    
    try:
        task_id = int(callback.data.split("_")[-1])
    except (ValueError, IndexError):
        await callback.answer("Error parsing ID")
        return

    is_deleted = await mark_task_as_done(task_id)

    if callback.message and isinstance(callback.message, Message):
        if is_deleted:
            await callback.message.edit_text(i18n.get("deleted_ok"))
        else:
            await callback.message.edit_text(i18n.get("del_error"))
            
    await callback.answer()

@router.message(Command("chats"))
async def cmd_check_db(message: Message):
    try:
        chats = await get_all_chats()
        if not chats:
            await message.answer("The database is currently empty 🤷‍♂️")
            return
        text_lines = ["📂 Groups in database:"]
        for chat in chats:
            text_lines.append(f"- {chat.title} (ID: {chat.chat_id})")
        await message.answer("\n".join(text_lines))
    except Exception as e:
        await message.answer(f"Error reading DB: {e}")

@router.my_chat_member(ChatMemberUpdatedFilter(member_status_changed=JOIN_TRANSITION))
async def on_bot_joined(event: ChatMemberUpdated):
    try:
        await add_chat(event.chat.id, event.chat.title) 
    except Exception as e:
        print(f"Error saving chat: {e}")

    if event.bot:
        await event.bot.send_message(
            chat_id=event.chat.id, 
            text="Hello it is me"
        )

@router.message(StateFilter(None))
async def reject_unknown_text_in_menu(message: Message, i18n):
    try:
        await message.delete()
    except:
        pass

    await message.answer(
        i18n.get("err-use-buttons"), 
        reply_markup=get_main_menu()
    )