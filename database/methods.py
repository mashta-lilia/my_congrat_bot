from datetime import datetime, timedelta
import aiosqlite
from sqlalchemy import select, and_, update, delete
from sqlalchemy.exc import SQLAlchemyError
from database.models import async_session, Task, Chat, CanceledTask
from services.logger import save
import sys

DB_NAME = "data/bot.db"

async def restore_task(task_id):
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

            save(f"⚠️ Canceled task {task_id} not found.")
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
                
                save(f"✅ Task {task_id} moved to archive.")
                return True
            
            save(f"⚠️ Task {task_id} not found.")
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
            save(f"✅ Task {task_id} deleted.")
            return True
            
    except Exception as e:
        save(f"❌ Error when deleting task {task_id}: {e}")
        return False

async def add_congratulation_task(chat_id, user_id, target_name, send_dt, generated_text="", template="") -> tuple[bool, str]:
    async with async_session() as session:
        chat_stmt = select(Chat).where(Chat.chat_id == chat_id)
        chat_res = await session.execute(chat_stmt)
        if not chat_res.scalar_one_or_none():
            session.add(Chat(chat_id=chat_id, title="New Chat"))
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
        return True, f"Successful: Task for {target_name} is added at {send_dt}!"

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
            clean_tasks = []
            for t in tasks_objects:
                clean_tasks.append({
                    'chat_id': t.chat_id,
                    'generated_text': t.generated_text,
                    'task_id': t.task_id,
                })
            
            return clean_tasks

    except Exception as e:
        save(f"⚠️ Error getting tasks: {e}")
        return []

async def add_chat(chat_id: int, title: str):
    async with async_session() as session:
        stmt = select(Chat).where(Chat.chat_id == chat_id)
        result = await session.execute(stmt)
        existing_chat = result.scalar_one_or_none()

        if existing_chat is not None:
            if existing_chat.title != title:  # type: ignore
                existing_chat.title = title # type: ignore
                await session.commit()
        else:
            new_chat = Chat(chat_id=chat_id, title=title)
            session.add(new_chat)
            await session.commit()

async def get_all_chats():
    async with async_session() as session:
        result = await session.execute(select(Chat))
        return result.scalars().all()

async def get_tasks_by_user(user_id: int):
    async with async_session() as session:
        stmt = select(Task).where(
            and_(
                Task.user_id == user_id,
                Task.status == 'pending'
            )
        ).order_by(Task.send_datetime)
        
        result = await session.execute(stmt)
        return result.scalars().all()

async def get_chat_language(chat_id: int):
    try:
        async with async_session() as session:
            stmt = select(Chat).where(Chat.chat_id == chat_id)
            result = await session.execute(stmt)
            chat_obj = result.scalar_one_or_none()
            return chat_obj.language if chat_obj else None

    except SQLAlchemyError as e: # type: ignore
        save(f"Database error in get_chat_language: {e}")
        return None
        
    except Exception as e:
        save(f"Unexpected error in get_chat_language: {e}")
        return None

async def add_user(chat_id: int, username: str = "", lang: str = "en"):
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
            save(f"✅ New user registered: {chat_id} ({lang})")
            return True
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
            return result.scalars().all()

    except SQLAlchemyError as e: # type: ignore
        save(f"Database error: {e}")
        return []
    except Exception as e:
        save(f"Unexpected error: {e}")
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
            return True
            
        except Exception as e:
            save(f"❌ Error changing language: {e}")
            await session.rollback()
            return False
