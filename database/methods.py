from ast import stmt
from datetime import datetime, timedelta
import aiosqlite
from sqlalchemy import select, and_
from database.models import async_session, Task, Chat

DB_NAME = "bot.db"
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
        async with aiosqlite.connect(DB_NAME) as db:
            db.row_factory = aiosqlite.Row
            
            check_time = datetime.now() + timedelta(minutes=1) 


            query = """
                    SELECT * FROM tasks 
                    WHERE status = 'pending' 
                    AND send_datetime <= ?
                    """


            async with db.execute(query, (check_time,)) as cursor:
                tasks = await cursor.fetchall()
                return [dict(task) for task in tasks]
                            
    except Exception as e:
        print(f"Error when receiving tasks: {e}")
        return []

async def mark_task_as_done(task_id: int):
    try:
        async with aiosqlite.connect(DB_NAME) as db:
            await db.execute(
                "UPDATE tasks SET status = 'done' WHERE task_id = ?", 
                (task_id,)
            )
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