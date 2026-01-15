from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton, ChatMemberUpdated
from aiogram.filters import Command, StateFilter, ChatMemberUpdatedFilter, JOIN_TRANSITION
from aiogram.utils.keyboard import InlineKeyboardBuilder

from database.methods import get_tasks_by_user, mark_task_as_done, get_all_chats, add_chat
from keyboards.reply import get_main_menu

router = Router()
router.message.filter(F.chat.type == "private")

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
        print("Error reading DB:", e)


@router.my_chat_member(ChatMemberUpdatedFilter(member_status_changed=JOIN_TRANSITION))
async def on_bot_joined(event: ChatMemberUpdated):
    try:
        await add_chat(event.chat.id, event.chat.title) # type: ignore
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
        await message.answer(
            i18n.get("err-use-buttons"), 
            reply_markup=get_main_menu()
        )