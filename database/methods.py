from datetime import datetime, timedelta
from sqlalchemy import select, and_
from database.models import async_session, Task, Chat

async def add_congratulation_task(chat_id, target_name, send_dt, reason="Birthday"):
    async with async_session() as session:
        now = datetime.now()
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
        
        chat_stmt = select(Chat).where(Chat.chat_id == chat_id)
        chat_res = await session.execute(chat_stmt)
        if not chat_res.scalar_one_or_none():
            session.add(Chat(chat_id=chat_id, title="New Chat"))
        new_task = Task(
            chat_id=chat_id,
            target_name=target_name,
            reason=reason,
            send_datetime=send_dt,
            status="pending"
        )
        session.add(new_task)
        await session.commit()
        return True, f"Successful: Task for {target_name} is added at {send_dt}!"

