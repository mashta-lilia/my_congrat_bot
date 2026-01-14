from aiogram import Router, F
from aiogram.types import (
    Message, 
    ReplyKeyboardMarkup, 
    KeyboardButton, 
    ReplyKeyboardRemove,
    KeyboardButtonRequestChat,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton
)
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.enums import ChatMemberStatus
# 👇 Додано StateFilter
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.filters import ChatMemberUpdatedFilter, JOIN_TRANSITION
from aiogram.types import ChatMemberUpdated
from .states import CongratFSM
from datetime import datetime
from database.methods import add_congratulation_task, get_all_chats, add_chat, mark_task_as_done, get_tasks_by_user
from aiogram_calendar import SimpleCalendar, SimpleCalendarCallback
import re

router = Router()

LOCALE_MAP = {
    "uk": "uk_UA.UTF-8",
    "ua": "uk_UA.UTF-8", 
    "de": "de_DE.UTF-8",
    "en": "en_US.UTF-8"
}

# --- ДОПОМІЖНА ФУНКЦІЯ: БЕЗПЕЧНЕ ВИДАЛЕННЯ ---
async def safe_delete(message: Message):
    if message.chat.type != "private":
        try:
            await message.delete()
        except Exception as e:
            print(f"Delete failed: {e}")

# --- ДОПОМІЖНА ФУНКЦІЯ: ЗБЕРЕЖЕННЯ ЛОКАЛІ ПРИ ОЧИСТЦІ ---
async def clear_state_keep_locale(state: FSMContext):
    data = await state.get_data()
    locale = data.get("locale", "en")
    await state.clear()
    # Відновлюємо локаль і скидаємо лічильники попереджень
    await state.update_data(locale=locale, warning_sent=False, menu_warned=False)

# --- ДОПОМІЖНА ФУНКЦІЯ: ПІДСУМОК ---
async def approve_congratulation(message: Message, state: FSMContext, i18n):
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
    
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=btn_yes_text), KeyboardButton(text=btn_no_text)]
        ],
        resize_keyboard=True,
        one_time_keyboard=True
    )
    
    await message.answer(summary_text, reply_markup=keyboard)
    await state.set_state(CongratFSM.confirm)


# --- ПЕРЕГЛЯД ТА ВИДАЛЕННЯ ---
@router.message(Command("check"))
@router.message(F.text == "📋 Перевірити")
async def cmd_check_my_tasks(message: Message, i18n):
    if not message.from_user: return
    tasks = await get_tasks_by_user(message.from_user.id)
    if not tasks:
        await message.answer(i18n.get("no_planned"))
        return
    text_lines = [f"📋 **{i18n.get('list_header')}**\n"]
    for i, task in enumerate(tasks, start=1):
        dt_str = task.send_datetime.strftime("%d.%m.%Y %H:%M")
        line = (f"{i}. {task.target_name}\n   📅 {i18n.get('date_label')}: {dt_str}\n   🆔 {i18n.get('task_id')}: {task.task_id}")
        text_lines.append(line)
    text_lines.append("\n/del")
    await message.answer("\n\n".join(text_lines), parse_mode="HTML")

@router.message(Command("del"))
@router.message(F.text == "❌ Видалити")
async def cmd_delete_my_tasks(message: Message, i18n):
    if not message.from_user: return
    tasks = await get_tasks_by_user(message.from_user.id)
    if not tasks:
        await message.answer(i18n.get("no_active_del"))
        return
    builder = InlineKeyboardBuilder()
    for task in tasks:
        dt_str = task.send_datetime.strftime("%d.%m %H:%M")
        btn_text = f"❌ {task.target_name} | {dt_str}"
        builder.row(InlineKeyboardButton(text=btn_text, callback_data=f"del_task_{task.task_id}"))
    builder.row(InlineKeyboardButton(text="Cancel", callback_data="cancel_del"))
    await message.answer(i18n.get("click_del"), reply_markup=builder.as_markup())

@router.callback_query(F.data.startswith("del_task_"))
async def process_delete(callback: CallbackQuery, i18n):
    if not callback.data: return
    try: task_id = int(callback.data.split("_")[-1])
    except: return
    if await mark_task_as_done(task_id):
        await callback.message.edit_text(i18n.get("deleted_ok"))
    else:
        await callback.message.edit_text(i18n.get("del_error"))
    await callback.answer()

# --- АДМІН/ДЕБАГ ---
@router.message(Command("chats"))
async def cmd_check_db(message: Message):
    try:
        chats = await get_all_chats()
        if not chats: await message.answer("Empty DB"); return
        text_lines = ["📂 Groups:"] + [f"- {chat.title} ({chat.chat_id})" for chat in chats]
        await message.answer("\n".join(text_lines))
    except Exception as e: await message.answer(f"Error: {e}")

@router.my_chat_member(ChatMemberUpdatedFilter(member_status_changed=JOIN_TRANSITION))
async def on_bot_joined(event: ChatMemberUpdated):
    await add_chat(event.chat.id, event.chat.title)
    if event.bot: await event.bot.send_message(event.chat.id, "Hello!")

# --- СТВОРЕННЯ ЗАДАЧІ ---
@router.message(Command("create"))
@router.message(F.text == "➕ Створити")
async def cmd_create_congrat(message: Message, state: FSMContext, i18n):
    await clear_state_keep_locale(state)
    
    btn = KeyboardButton(text=i18n.get("btn-choose-group"), request_chat=KeyboardButtonRequestChat(request_id=1, chat_is_channel=False, bot_is_member=True))
    await message.answer(i18n.get("step-1-choose"), reply_markup=ReplyKeyboardMarkup(keyboard=[[btn]], resize_keyboard=True, one_time_keyboard=True))
    await state.set_state(CongratFSM.choose_chat)

@router.message(CongratFSM.choose_chat, F.chat_shared)
async def process_chat_choice(message: Message, state: FSMContext, i18n):
    if not message.chat_shared: return
    shared_chat_id = message.chat_shared.chat_id
    try:
        bot_member = await message.bot.get_chat_member(shared_chat_id, message.bot.id)
        if bot_member.status in [ChatMemberStatus.LEFT, ChatMemberStatus.KICKED]:
            await message.answer(i18n.get("err-bot-not-in-chat")); return
    except: await message.answer(i18n.get("err-bot-no-access")); return

    title = "Group"
    try: title = (await message.bot.get_chat(shared_chat_id)).title
    except: pass
    
    await state.update_data(target_chat_id=shared_chat_id, target_chat=title, warning_sent=False)
    await message.answer(i18n.get("step-2-choose-user"), reply_markup=ReplyKeyboardRemove())
    await state.set_state(CongratFSM.choose_user)

# --- АНТИ-СПАМ: Вибір чату ---
@router.message(CongratFSM.choose_chat)
async def process_chat_invalid(message: Message, state: FSMContext, i18n):
    await safe_delete(message)
    data = await state.get_data()
    if not data.get("warning_sent"):
        await message.answer(i18n.get("err-use-buttons"))
        await state.update_data(warning_sent=True)

@router.message(CongratFSM.choose_user)
async def process_user_choice(message: Message, state: FSMContext, i18n):
    await state.update_data(target_user=message.text)
    await message.answer(i18n.get("step-3-reason"))
    await state.set_state(CongratFSM.input_reason)

@router.message(CongratFSM.input_reason)
async def process_reason_input(message: Message, state: FSMContext, i18n):
    await state.update_data(target_reason=message.text)
    await message.answer(i18n.get("step-4-style"))
    await state.set_state(CongratFSM.choose_style)

@router.message(CongratFSM.choose_style)
async def process_style_choice(message: Message, state: FSMContext, i18n):
    await state.update_data(target_style=message.text)
    await message.answer(i18n.get("step-5-template"))
    await state.set_state(CongratFSM.choose_template)

@router.message(CongratFSM.choose_template)
async def process_template_choice(message: Message, state: FSMContext, i18n):
    await state.update_data(target_template=message.text)
    await message.answer(i18n.get("step-6-photo"))
    await state.set_state(CongratFSM.input_photo)

@router.message(CongratFSM.input_photo)
async def process_photo_input(message: Message, state: FSMContext, i18n):
    if message.photo: await state.update_data(target_photo=message.photo[-1].file_id)
    elif message.text and message.text.lower() in ['no', 'нет', '-', 'skip', 'ні']: await state.update_data(target_photo=None)
    else: await message.answer(i18n.get("err-photo")); return 

    data = await state.get_data()
    sys_loc = LOCALE_MAP.get(data.get("locale", "en"), "en_US.UTF-8")
    
    try: calendar = SimpleCalendar(locale=sys_loc, show_alerts=True)
    except: calendar = SimpleCalendar(locale="en_US.UTF-8", show_alerts=True)
    
    await message.answer(i18n.get("step-7-date"), reply_markup=await calendar.start_calendar())
    await state.set_state(CongratFSM.choose_date)

@router.callback_query(CongratFSM.choose_date, SimpleCalendarCallback.filter())
async def process_date_choice(callback: CallbackQuery, callback_data: SimpleCalendarCallback, state: FSMContext, i18n):
    data = await state.get_data()
    sys_loc = LOCALE_MAP.get(data.get("locale", "en"), "en_US.UTF-8")
    calendar = SimpleCalendar(locale=sys_loc, show_alerts=True)
    selected, date = await calendar.process_selection(callback, callback_data)

    if selected:
        date_str = date.strftime("%Y-%m-%d")
        await state.update_data(target_date=date_str)
        await callback.message.edit_text(f"✅ {i18n.get('date_label')}: {date_str}")
        
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=i18n.get("btn-now"), callback_data="time_now")]
        ])
        await callback.message.answer(
            i18n.get("step-8-time-simple"), 
            reply_markup=kb
        )
        await state.set_state(CongratFSM.choose_time)

@router.callback_query(CongratFSM.choose_time, F.data == "time_now")
async def process_time_now(callback: CallbackQuery, state: FSMContext, i18n):
    now_time = datetime.now().strftime("%H:%M")
    await state.update_data(target_time=now_time, warning_sent=False)
    
    await callback.message.edit_text(f"✅ Time: {now_time}")
    if isinstance(callback.message, Message):
        await approve_congratulation(callback.message, state, i18n)

@router.message(CongratFSM.choose_time)
async def process_time_text(message: Message, state: FSMContext, i18n):
    text = message.text.strip()
    if not re.match(r"^(?:[01]\d|2[0-3]):[0-5]\d$", text):
        await message.answer(i18n.get("err-time-format"))
        return

    await state.update_data(target_time=text, warning_sent=False)
    await approve_congratulation(message, state, i18n)

# --- ПІДТВЕРДЖЕННЯ ---
@router.message(CongratFSM.confirm)
async def process_confirm(message: Message, state: FSMContext, i18n):
    btn_yes = i18n.get("btn-confirm")
    
    if message.text == btn_yes:
        data = await state.get_data()
        try:
            if not message.from_user: return
            dt_str = f"{data.get('target_date')} {data.get('target_time')}"
            send_dt = datetime.strptime(dt_str, "%Y-%m-%d %H:%M")
            
            await add_congratulation_task(
                data.get('target_chat_id'), message.from_user.id, 
                data.get('target_user'), send_dt, data.get('target_reason', '')
            )
            await message.answer(i18n.get("final_ok"), reply_markup=ReplyKeyboardRemove())
        except ValueError:
            await message.answer("Error date format")
        
        await clear_state_keep_locale(state)

    elif message.text == i18n.get("btn-cancel"):
        await message.answer(i18n.get("final_not_ok"), reply_markup=ReplyKeyboardRemove())
        await clear_state_keep_locale(state)
    else:
        # --- АНТИ-СПАМ: Підтвердження ---
        await safe_delete(message)
        data = await state.get_data()
        if not data.get("warning_sent"):
            await message.answer(i18n.get("err-use-buttons"))
            await state.update_data(warning_sent=True)


@router.message(StateFilter(None))
async def process_menu_invalid(message: Message, state: FSMContext, i18n):
    await safe_delete(message)
    
    data = await state.get_data()
    if not data.get("menu_warned"):
        await message.answer(i18n.get("err-use-buttons"))
        await state.update_data(menu_warned=True)