import asyncio
from aiogram import Bot
from database.methods import get_pending_tasks, mark_task_as_done
from services.ai_text import get_congratulation

async def start_scheduler(bot: Bot):
    while True:
        tasks = await get_pending_tasks()
        for task in tasks:
            chat_id = task['chat_id']
            user_name = task['target_name']
            reason = task['reason']
            send_datetime = task['send_datetime']
            task_id = task['task_id']
            style = task['style']

            try:
                ai_instruction = f"Повод: {reason}. Стиль: {style}."
            
                ai_text = await get_congratulation(name=user_name, description=ai_instruction)
                
                if "Не удалось" in ai_text or "Ошибка" in ai_text:
                    text_to_send = f"🎉 Поздравляю! Сегодня {reason}: {user_name}!"
                else:
                    text_to_send = ai_text

            except Exception as e:
                print(f"Ошибка планировщика AI: {e}")
                text_to_send = f"🎉 Поздравляю! Сегодня {reason}: {user_name}!"
        
            try:
                await bot.send_message(chat_id, text_to_send)
                print(f"✅ Successful congratulations to {user_name} in chat {chat_id}")
                await mark_task_as_done(task_id)
                
            except Exception as e:
                print(f"❌ Error failed send to chat {chat_id}): {e}")
                exit(1)
            try:
                await bot.send_message(chat_id, text_to_send)
                await mark_task_as_done(task_id)
            except Exception as e:
                print(f"Failed to send message to {chat_id}: {e}")
                exit(1)

        await asyncio.sleep(60)  