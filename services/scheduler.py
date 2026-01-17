import asyncio
from aiogram import Bot
from database.methods import get_pending_tasks, delete_task, get_chat_language
from services.logger import save

async def start_scheduler(bot: Bot):
    while True:
        tasks = await get_pending_tasks()
        for task in tasks:
            chat_id = task['chat_id']
            text_to_send = task['generated_text']
            try:
                await bot.send_message(chat_id, text_to_send)
                await delete_task(task['task_id'])
            except Exception as e:
                save(f"Failed to send message to {chat_id}: {e}")

        await asyncio.sleep(60)  