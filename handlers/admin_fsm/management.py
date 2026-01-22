from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton, ChatMemberUpdated
from aiogram.filters import Command, StateFilter, ChatMemberUpdatedFilter, JOIN_TRANSITION, Filter
from aiogram.filters.chat_member_updated import KICKED, LEFT

from aiogram.fsm.context import FSMContext
from aiogram.utils.keyboard import InlineKeyboardBuilder
from fluentogram import TranslatorHub

from database.methods import (
    get_tasks_by_user, 
    get_canceled_tasks_by_user, 
    get_all_chats, 
    add_chat, 
    set_chat_language, 
    get_user_ids_from_chat_tasks, 
    get_chat_language,
    move_task_to_cancel,   
    get_tasks_by_chat,
    get_canceled_tasks_by_chat,   
    restore_task_from_archive
)

from database.methods import delete_task
from services.logger import save
from keyboards.reply import get_main_menu
from .utils import LocalizedText

router = Router()
@router.my_chat_member(ChatMemberUpdatedFilter(member_status_changed=(KICKED | LEFT)))
async def on_bot_removed_from_group(
    event: ChatMemberUpdated, 
    bot: Bot, 
    _translator_hub: TranslatorHub
):
    chat_id = event.chat.id
    chat_title = event.chat.title or "Unknown Chat"
    
    save(f"СОБЫТИЕ: Бот удален из группы '{chat_title}' (ID: {chat_id})")

    tasks = await get_tasks_by_chat(chat_id)

    if not tasks:
        save("АРХИВАЦИЯ: Активных задач в этом чате не найдено. Уведомлять некого.")
        return

    user_ids = set(task.user_id for task in tasks)
    
    save(f"АРХИВАЦИЯ: Найдено {len(tasks)} задач. Пользователей для уведомления: {len(user_ids)}")

    for task in tasks:
        await move_task_to_cancel(task.task_id)

    for user_id in user_ids:
        try:
            user_lang = await get_chat_language(user_id) or "en"
            i18n = _translator_hub.get_translator_by_locale(user_lang)
        
            text = i18n.get("notify-bot-kicked", chat_title=chat_title)
            if not text:
                text = (f"⚠️ Bot was removed from group {chat_title}.\n"
                        f"🗑 {len(tasks)} tasks have been moved to archive.")

            await bot.send_message(chat_id=user_id, text=text, parse_mode="HTML")
            
        except Exception as e:
            save(f"ОШИБКА УВЕДОМЛЕНИЯ пользователя {user_id}: {e}")


@router.my_chat_member(ChatMemberUpdatedFilter(member_status_changed=JOIN_TRANSITION))
async def on_bot_joined(
    event: ChatMemberUpdated, 
    bot: Bot,
    _translator_hub: TranslatorHub
):
    chat_id = event.chat.id
    chat_title = event.chat.title or "Unknown"

    try:
        await add_chat(chat_id, chat_title)
        save(f"СОБЫТИЕ: Бот добавлен в группу '{chat_title}' (ID: {chat_id})")
    except Exception as e:
        save(f"ОШИБКА БД (add_chat): {e}")

    try:
        archived_tasks = await get_canceled_tasks_by_chat(chat_id)
        
        if archived_tasks:
            save(f"ВОССТАНОВЛЕНИЕ: Найдено {len(archived_tasks)} задач в архиве.")

            user_tasks_count = {}
            
            restored_total = 0

            for task in archived_tasks:
                success = await restore_task_from_archive(task.task_id)
                if success:
                    restored_total += 1
                    user_tasks_count[task.user_id] = user_tasks_count.get(task.user_id, 0) + 1
            
            save(f"ВОССТАНОВЛЕНИЕ: Всего восстановлено {restored_total} задач.")

            for user_id, count in user_tasks_count.items():
                try:
                    user_lang = await get_chat_language(user_id) or "en"
                    i18n = _translator_hub.get_translator_by_locale(user_lang)

                    msg_text = i18n.get("notify-tasks-restored", count=count, chat_title=chat_title)
                    if not msg_text:
                        msg_text = f"✅ Bot returned to {chat_title}! Restored {count} tasks."

                    await bot.send_message(chat_id=user_id, text=msg_text, parse_mode="HTML")
                except Exception as e:
                    save(f"ОШИБКА УВЕДОМЛЕНИЯ (RESTORE) user {user_id}: {e}")

    except Exception as e:
        save(f"ОШИБКА В ЛОГИКЕ ВОССТАНОВЛЕНИЯ: {e}")

    if event.bot:
        try:
            i18n_group = _translator_hub.get_translator_by_locale("en") 
            welcome_text = i18n_group.get("bot-welcome-group") or "Hello! I am ready to work."
            await bot.send_message(chat_id=chat_id, text=welcome_text)
        except Exception as e:
            save(f"ОШИБКА ПРИВЕТСТВИЯ: {e}")


@router.message(F.text.in_(["🇺🇦 Українська", "🇺🇸 English", "🇩🇪 Deutsch"]))
async def language_selection(message: Message, state: FSMContext, i18n, _translator_hub: TranslatorHub):
    lang_code = "en"
    if "Українська" in message.text:
        lang_code = "ua"  
    elif "Deutsch" in message.text:
        lang_code = "de"

    save(f"МЕНЮ: Пользователь {message.from_user.id} сменил язык на {lang_code}")

    await set_chat_language(message.chat.id, lang_code)
    
    await state.clear()
    await state.update_data(locale=lang_code) 

    try:
        new_i18n = _translator_hub.get_translator_by_locale(lang_code)
    except Exception:
        new_i18n = i18n

    responses = {
        "ua": "Мову змінено на Українську 🇺🇦",
        "en": "Language set to English 🇺🇸",
        "de": "Sprache auf Deutsch geändert 🇩🇪"
    }
    
    text_res = responses.get(lang_code, new_i18n.get("lang-selected"))
    if not text_res:
        text_res = f"Language: {lang_code}"

    await message.answer(
        text_res, 
        reply_markup=get_main_menu(new_i18n) 
    )

@router.message(Command("check"))
@router.message(LocalizedText("check")) 
async def cmd_check_my_tasks(message: Message, i18n):
    if not message.from_user:
        return
    
    user_id = message.from_user.id
    save(f"CMD_CHECK: Пользователь {user_id} запросил список задач")
    
    active_tasks = await get_tasks_by_user(user_id)
    canceled_tasks = await get_canceled_tasks_by_user(user_id)

    if not active_tasks and not canceled_tasks:
        await message.answer(i18n.get("no_planned"))
        return

    response_lines = []

    if active_tasks:
        header = f"📋 <b>{i18n.get('list_header') or 'Active Tasks:'}</b>"
        response_lines.append(header)
        
        for i, task in enumerate(active_tasks, start=1):
            dt_str = task.send_datetime.strftime("%d.%m.%Y %H:%M")
            line = (
                f"{i}. <b>{task.target_name}</b>\n"
                f"   📅 {dt_str}\n"
                f"   🆔 <code>{task.task_id}</code>"
            )
            response_lines.append(line)
        response_lines.append("") 


    if canceled_tasks:
        archive_header = i18n.get("archive_header")
        archive_note = i18n.get("archive_note") 
        
        response_lines.append(archive_header)
        response_lines.append(archive_note)

        for i, task in enumerate(canceled_tasks, start=1):
            dt_str = task.send_datetime.strftime("%d.%m.%Y %H:%M")
            line = (
                f"🗑 <b>{task.target_name}</b>\n"
                f"   📅 {dt_str} | ID: {task.task_id}"
            )
            response_lines.append(line)
    
    await message.answer("\n".join(response_lines), parse_mode="HTML")


@router.message(Command("del"))
@router.message(LocalizedText("delete")) 
async def cmd_delete_my_tasks(message: Message, i18n):
    if not message.from_user:
        return

    user_id = message.from_user.id
    save(f"CMD_DEL: Пользователь {user_id} открыл меню удаления")

    # Fetch both active and canceled tasks
    active_tasks = await get_tasks_by_user(user_id)
    canceled_tasks = await get_canceled_tasks_by_user(user_id)

    if not active_tasks and not canceled_tasks:
        await message.answer(i18n.get("no_active_del"))
        return

    builder = InlineKeyboardBuilder()

    # -- Active Tasks --
    if active_tasks:
        # Header (Active)
        header_text = f"📋 {i18n.get('list_header') or 'Active'}"
        builder.row(InlineKeyboardButton(text=header_text, callback_data="ignore_click"))
        
        for task in active_tasks:
            dt_str = task.send_datetime.strftime("%d.%m %H:%M")
            btn_text = f"🟢 {task.target_name[:10]}... | {dt_str}"
            builder.row(InlineKeyboardButton(text=btn_text, callback_data=f"del_task_{task.task_id}"))

    # -- Archive Tasks --
    if canceled_tasks:
        # Header (Archive)
        archive_header = f"🗑 {i18n.get('archive_header') or 'Archive'}"
        builder.row(InlineKeyboardButton(text=archive_header, callback_data="ignore_click"))

        for task in canceled_tasks:
            dt_str = task.send_datetime.strftime("%d.%m %H:%M")
            btn_text = f"📦 {task.target_name[:10]}... | {dt_str}"
            builder.row(InlineKeyboardButton(text=btn_text, callback_data=f"del_task_{task.task_id}"))

    builder.row(InlineKeyboardButton(text=i18n.get("btn-cancel"), callback_data="cancel_del"))
    
    await message.answer(i18n.get("click_del"), reply_markup=builder.as_markup())


@router.callback_query(F.data == "ignore_click")
async def process_ignore_click(callback: CallbackQuery):
    """Handles clicks on header buttons to prevent clock icon sticking."""
    await callback.answer()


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

    # delete_task now handles both Task and CanceledTask
    is_deleted = await delete_task(task_id)

    if callback.message and isinstance(callback.message, Message):
        if is_deleted:
            save(f"ЗАДАЧА: Задача {task_id} удалена пользователем {callback.from_user.id}")
            await callback.message.edit_text(i18n.get("deleted_ok"))
        else:
            save(f"ЗАДАЧА ОШИБКА: Не удалось удалить задачу {task_id} (возможно, уже удалена)")
            await callback.message.edit_text(i18n.get("del_error"))
            
    await callback.answer()

@router.callback_query(F.data == "cancel_del")
async def process_cancel_del(callback: CallbackQuery, i18n):
    try:
        await callback.message.delete()
    except:
        pass
    await callback.answer(i18n.get("cancelled"))

@router.message(Command("chats"))
async def cmd_check_db(message: Message):
    save(f"ADMIN_CMD: Пользователь {message.from_user.id} запросил дамп чатов (/chats)")
    try:
        chats = await get_all_chats()
        if not chats:
            await message.answer("The database is currently empty 🤷‍♂️")
            return
        
        text_lines = ["📂 Groups in database:"]
        for chat in chats:
            text_lines.append(f"- {chat.title} (ID: {chat.chat_id})")
            
        await message.answer("\n".join(text_lines), parse_mode="HTML")
    except Exception as e:
        await message.answer(f"Error reading DB: {e}")
        save(f"ОШИБКА БД (/chats): {e}")

@router.message(F.text)
async def handle_unexpected_text(message: Message, i18n):
    if message.text.startswith("/"):
        return

    save(f"UX: Пользователь пишет текст вне сценария: '{message.text}'")

    try:
        await message.delete()
    except:
        pass
    await message.answer(i18n.get("err-use-buttons"))