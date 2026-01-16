from ast import stmt
from datetime import datetime, timedelta
import aiosqlite
from requests import session
from sqlalchemy import select, and_, update
from database.models import async_session, Task, Chat

DB_NAME = "data/bot.db"

async def delete_task(session, task_id):
    task = await session.get(Task, task_id)
    try:
        session.delete(task)
        await session.commit()
    except Exception as e:
        await session.rollback()
        print(f"Error deleting task {task_id}: {e}")

async def add_congratulation_task(chat_id, user_id, target_name, send_dt, reason="Birthday", style="душевный"):
    async with async_session() as session:
        '''now = datetime.now()
        max_future = now + timedelta(days = 365 * 10)

        if send_dt > max_future:
            return False, f"Error: Date {send_dt} is too far in the future (max 10 years)."
        
        if send_dt < now:
            return False, f"Error: Date {send_dt} has passed"
        
        start_of_day = send_dt.replace(hour=0, minute=0, second=0, microsecond=0)
        end_of_day = send_dt.replace(hour=23, minute=59, second=59, microsecond=999999)

        stmt = select(Task).where(
            and_(
                Task.chat_id == chat_id,
                Task.send_datetime >= start_of_day,
                Task.send_datetime <= end_of_day
            )
        )

        result = await session.execute(stmt)
        existing_task = result.scalar_one_or_none()
        if existing_task:
            return False, f"This day is reserved"
        '''

        chat_stmt = select(Chat).where(Chat.chat_id == chat_id)
        chat_res = await session.execute(chat_stmt)
        if not chat_res.scalar_one_or_none():
            session.add(Chat(chat_id=chat_id, title="New Chat"))
        new_task = Task(
            chat_id=chat_id,
            user_id=user_id,
            target_name=target_name,
            reason=reason,
            send_datetime=send_dt,
            style=style,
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
                    'user_id': t.user_id,
                    'task_id': t.task_id,
                    'chat_id': t.chat_id,
                    'target_name': t.target_name,
                    'reason': t.reason,
                    'style': t.style,
                    'send_datetime': t.send_datetime,
                })
            
            return clean_tasks

    except Exception as e:
        print(f"⚠️ Ошибка при получении задач: {e}")
        return []

async def mark_task_as_done(task_id: int):
    try:
        async with aiosqlite.connect(DB_NAME) as db:
            await db.execute(
                "UPDATE tasks SET status = 'done' WHERE task_id = ?", 
                (task_id,)
            )
            await delete_task(async_session, task_id)
            await db.commit()
            return True
    except Exception as e:
        print(f"Error when updating task status {task_id}: {e}")
        return False
    

async def add_chat(chat_id: int, title: str):
    async with async_session() as session:
        stmt = select(Chat).where(Chat.chat_id == chat_id)
        result = await session.execute(stmt)
        existing_chat = result.scalar_one_or_none()

        if existing_chat is not None:
            if existing_chat.title != title: # type: ignore 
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

async def get_chat_language(chat_id: int) -> str:
    async with async_session() as session:
        result = await session.execute(select(Chat).where(Chat.chat_id == chat_id))
        chat = result.scalar_one_or_none()
        
        if chat and chat.language: # type: ignore
            return chat.language # type: ignore
        return "ru"


from sqlalchemy import select
from database.models import Chat, async_session  # type: ignore

async def add_user(chat_id: int, username: str = "", lang: str = "ru"):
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
            print(f"✅ Новый пользователь зарегистрирован: {chat_id} ({lang})")
            return True
        
        return False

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
            print(f"❌ Ошибка при смене языка: {e}")
            await session.rollback()
            return False