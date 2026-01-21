import asyncio
from aiogram import Bot
from database.methods import get_pending_tasks, delete_task, clean_old_canceled_tasks
from services.logger import save

async def start_scheduler(bot: Bot):
    save("🚀 Scheduler service started monitoring tasks.")
    
    while True:
        try:
            tasks = await get_pending_tasks()
            for task in tasks:
                chat_id = task['chat_id']
                text_to_send = task['generated_text']
                task_id = task['task_id']
                
                try:
                    await bot.send_message(chat_id, text_to_send)
                    save(f"📤 Notification sent to chat {chat_id} (Task {task_id}).")
                    await delete_task(task_id)
                    
                except Exception as e:
                    save(f"❌ Failed to send message to {chat_id} (Task {task_id}): {e}")
                    await delete_task(task_id)

            await clean_old_canceled_tasks()
            
        except Exception as e:
            save(f"🔥 Critical Scheduler Error: {e}")
        
        await asyncio.sleep(60)