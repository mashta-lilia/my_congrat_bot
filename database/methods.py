from datetime import datetime, timedelta
import aiosqlite
from sqlalchemy import select, and_, update, delete
from sqlalchemy.exc import SQLAlchemyError
from database.models import async_session, Task, Chat, CanceledTask
from services.logger import save
import sys

DB_NAME = "data/bot.db"

async def restore_task_from_archive(task_id):
    try:
        async with async_session() as session:
            stmt = select(CanceledTask).where(CanceledTask.task_id == task_id)
            result = await session.execute(stmt)
            canceled_task = result.scalar_one_or_none()

            if canceled_task:
                restored_task = Task(
                    user_id=canceled_task.user_id,
                    chat_id=canceled_task.chat_id,
                    target_name=canceled_task.target_name,
                    template_path=canceled_task.template_path,
                    send_datetime=canceled_task.send_datetime,
                    generated_text=canceled_task.generated_text,
                    status="pending"
                )

                session.add(restored_task)
                await session.delete(canceled_task)
                await session.commit()
                
                save(f"🔄 Task {task_id} restored to active list.")
                return True

            save(f"⚠️ Canceled task {task_id} not found for restoration.")
            return False

    except Exception as e:
        save(f"❌ Error restoring task {task_id}: {e}")
        return False

async def clean_old_canceled_tasks():
    try:
        async with async_session() as session:
            threshold = datetime.now() - timedelta(days=10)
            
            stmt = delete(CanceledTask).where(CanceledTask.canceled_at < threshold)
            result = await session.execute(stmt)
            await session.commit()

            if result.rowcount > 0:
                save(f"🧹 Auto-cleanup: Deleted {result.rowcount} tasks older than 10 days.")
            else:
                save("🧹 Auto-cleanup: No old tasks to delete.")
            
            return True

    except Exception as e:
        save(f"❌ Error during auto-cleanup: {e}")
        return False

async def move_task_to_cancel(task_id):
    try:
        async with async_session() as session:
            stmt = select(Task).where(Task.task_id == task_id)
            result = await session.execute(stmt)
            task = result.scalar_one_or_none()

            if task:
                canceled_task = CanceledTask(
                    task_id=task.task_id,
                    user_id=task.user_id,
                    chat_id=task.chat_id,
                    target_name=task.target_name,
                    template_path=task.template_path,
                    send_datetime=task.send_datetime,
                    generated_text=task.generated_text,
                    canceled_at=datetime.now()
                )

                session.add(canceled_task)
                await session.delete(task)
                await session.commit()
                
                save(f"✅ Task {task_id} moved to archive (canceled).")
                return True
            
            save(f"⚠️ Task {task_id} not found for cancellation.")
            return False

    except Exception as e:
        save(f"❌ Error moving task {task_id}: {e}")
        return False

async def delete_task(task_id):
    try:
        async with async_session() as session:
            task_to_delete = await session.get(Task, task_id)
            if task_to_delete:
                await session.delete(task_to_delete)
                await session.commit() 
                save(f"✅ Active Task {task_id} permanently deleted.")
                return True
            
            canceled_to_delete = await session.get(CanceledTask, task_id)
            if canceled_to_delete:
                await session.delete(canceled_to_delete)
                await session.commit()
                save(f"✅ Archived Task {task_id} permanently deleted.")
                return True

            save(f"⚠️ Task {task_id} not found in Active or Archive for deletion.")
            return False
            
    except Exception as e:
        save(f"❌ Error when deleting task {task_id}: {e}")
        return False


async def add_congratulation_task(chat_id, user_id, target_name, send_dt, generated_text="", template="") -> tuple[bool, str]:
    try:
        async with async_session() as session:
            chat_stmt = select(Chat).where(Chat.chat_id == chat_id)
            chat_res = await session.execute(chat_stmt)
            if not chat_res.scalar_one_or_none():
                session.add(Chat(chat_id=chat_id, title="New Chat"))
                save(f"➕ Auto-created chat {chat_id} while adding task.")

            new_task = Task(
                chat_id=chat_id,
                user_id=user_id,
                target_name=target_name,
                send_datetime=send_dt,
                generated_text=generated_text,
                template_path=template,
                status="pending"
            )
            session.add(new_task)
            await session.commit()
            
            save(f"📅 Task added: '{target_name}' for Chat {chat_id} at {send_dt}.")
            return True, f"Successful: Task for {target_name} is added at {send_dt}!"
    except Exception as e:
        save(f"❌ Error adding task for {target_name}: {e}")
        return False, f"Error: {e}"

async def get_pending_tasks():
    try:
        async with async_session() as session:
            check_time = datetime.now() + timedelta(minutes=1)

            query = select(Task).where(
                Task.status == 'pending',
                Task.send_datetime <= check_time
            )
            
            result = await session.execute(query)
            tasks_objects = result.scalars().all()
            
            if tasks_objects:
                save(f"🔎 Found {len(tasks_objects)} pending tasks ready for execution.")
            
            clean_tasks = []
            for t in tasks_objects:
                clean_tasks.append({
                    'chat_id': t.chat_id,
                    'generated_text': t.generated_text,
                    'task_id': t.task_id,
                })
            
            return clean_tasks

    except Exception as e:
        save(f"⚠️ Error getting pending tasks: {e}")
        return []
        
async def get_days_until_deletion(task_id):
    try:
        async with async_session() as session:
            stmt = select(CanceledTask.canceled_at).where(CanceledTask.task_id == task_id)
            result = await session.execute(stmt)
            canceled_at = result.scalar_one_or_none()

            if canceled_at:
                deletion_date = canceled_at + timedelta(days=10)
                remaining = deletion_date - datetime.now()
                return max(0, remaining.days)
            
            return None

    except Exception as e:
        print(f"❌ Error calculating time left for {task_id}: {e}")
        return None

async def add_chat(chat_id: int, title: str):
    try:
        async with async_session() as session:
            stmt = select(Chat).where(Chat.chat_id == chat_id)
            result = await session.execute(stmt)
            existing_chat = result.scalar_one_or_none()

            if existing_chat is not None:
                if existing_chat.title != title:
                    old_title = existing_chat.title
                    existing_chat.title = title
                    await session.commit()
                    save(f"✏️ Chat {chat_id} title updated: '{old_title}' -> '{title}'.")
                else:
                    save(f"ℹ️ Chat {chat_id} checked, title unchanged.")
            else:
                new_chat = Chat(chat_id=chat_id, title=title)
                session.add(new_chat)
                await session.commit()
                save(f"🆕 New chat registered: {chat_id} ('{title}').")
    except Exception as e:
        save(f"❌ Error adding/updating chat {chat_id}: {e}")

async def get_all_chats():
    try:
        async with async_session() as session:
            result = await session.execute(select(Chat))
            chats = result.scalars().all()
            save(f"📂 Retrieved all chats. Count: {len(chats)}.")
            return chats
    except Exception as e:
        save(f"❌ Error retrieving all chats: {e}")
        return []

async def get_tasks_by_user(user_id: int):
    try:
        async with async_session() as session:
            stmt = select(Task).where(
                and_(
                    Task.user_id == user_id,
                    Task.status == 'pending'
                )
            ).order_by(Task.send_datetime)
            
            result = await session.execute(stmt)
            tasks = result.scalars().all()
            save(f"📂 Retrieved {len(tasks)} pending tasks for user {user_id}.")
            return tasks
    except Exception as e:
        save(f"❌ Error retrieving tasks for user {user_id}: {e}")
        return []

async def get_chat_language(chat_id: int):
    try:
        async with async_session() as session:
            stmt = select(Chat).where(Chat.chat_id == chat_id)
            result = await session.execute(stmt)
            chat_obj = result.scalar_one_or_none()
            
            lang = chat_obj.language if chat_obj else None
            # save(f"ℹ️ Retrieved language '{lang}' for chat {chat_id}.") 
            # (Можно раскомментировать, если нужно логировать каждое чтение языка)
            return lang

    except SQLAlchemyError as e:
        save(f"❌ Database error in get_chat_language: {e}")
        return None
        
    except Exception as e:
        save(f"❌ Unexpected error in get_chat_language: {e}")
        return None

async def add_user(chat_id: int, username: str = "", lang: str = "en"):
    try:
        async with async_session() as session:
            result = await session.execute(select(Chat).where(Chat.chat_id == chat_id))
            user = result.scalar()

            if not user:
                new_user = Chat(
                    chat_id=chat_id,
                    title=username,
                    language=lang 
                )
                session.add(new_user)
                await session.commit()
                save(f"✅ New user registered: {chat_id} ({lang}).")
                return True
            
            save(f"ℹ️ User {chat_id} already exists, skipping registration.")
            return False
    except Exception as e:
        save(f"❌ Error adding user {chat_id}: {e}")
        return False

async def get_user_ids_from_chat_tasks(chat_id: int):
    try:
        async with async_session() as session:
            stmt = (
                select(Task.user_id)
                .where(Task.chat_id == chat_id)
                .distinct()
            )
            
            result = await session.execute(stmt)
            users = result.scalars().all()
            save(f"📂 Found {len(users)} unique users with tasks in chat {chat_id}.")
            return users

    except SQLAlchemyError as e:
        save(f"❌ Database error getting users from tasks: {e}")
        return []
    except Exception as e:
        save(f"❌ Unexpected error getting users from tasks: {e}")
        return []
    
async def set_chat_language(chat_id: int, new_lang: str) -> bool: 
    async with async_session() as session:
        try:
            stmt = (
                update(Chat)
                .where(Chat.chat_id == chat_id)
                .values(language=new_lang)  
            )
            
            await session.execute(stmt)
            await session.commit()
            save(f"🌐 Language for chat {chat_id} updated to '{new_lang}'.")
            return True
            
        except Exception as e:
            save(f"❌ Error changing language for {chat_id}: {e}")
            await session.rollback()
            return False
        
async def get_tasks_by_chat(chat_id: int):
    try:
        async with async_session() as session:
            stmt = select(Task).where(Task.chat_id == chat_id)
            result = await session.execute(stmt)
            tasks = result.scalars().all()
            return tasks
    except Exception as e:
        save(f"❌ Ошибка получения задач чата {chat_id}: {e}")
        return []
    
async def get_canceled_tasks_by_user(user_id: int):
    try:
        async with async_session() as session:
            stmt = select(CanceledTask).where(
                CanceledTask.user_id == user_id
            ).order_by(CanceledTask.send_datetime)
            
            result = await session.execute(stmt)
            tasks = result.scalars().all()
            return tasks
    except Exception as e:
        save(f"❌ Ошибка получения архивных задач для {user_id}: {e}")
        return []
    
async def get_canceled_tasks_by_chat(chat_id: int):
    try:
        async with async_session() as session:
            stmt = select(CanceledTask).where(
                CanceledTask.chat_id == chat_id
            ).order_by(CanceledTask.send_datetime)
            
            result = await session.execute(stmt)
            tasks = result.scalars().all()
            save(f"📂 Retrieved {len(tasks)} archived tasks for chat {chat_id}.")
            return tasks
            
    except Exception as e:
        save(f"❌ Error getting archived tasks for chat {chat_id}: {e}")
        return []

