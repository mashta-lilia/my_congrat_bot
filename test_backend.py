import asyncio
from datetime import datetime, timedelta
from database.models import async_session
from database.models import Task, CanceledTask, init_db

from database.methods import move_task_to_cancel, restore_task, clean_old_canceled_tasks
from services.logger import save, init_log_file

# 1. Вспомогательная функция для создания тестовой задачи
async def create_dummy_task(task_id_val):
    async with async_session() as session:
        # Проверяем, нет ли уже такого мусора
        existing = await session.get(Task, task_id_val)
        if existing:
            await session.delete(existing)
            await session.commit()
            
        new_task = Task(
            task_id=task_id_val,
            user_id=11111,
            chat_id=22222,  # Убедись, что такой chat_id есть в таблице chats, если у тебя там ForeignKey!
            target_name="Test Target",
            template_path="path/to/template",
            send_datetime=datetime.now() + timedelta(hours=1),
            generated_text="Hello, this is a test.",
            status="pending"
        )
        session.add(new_task)
        await session.commit()
        print(f"🆕 [TEST] Создана тестовая задача ID={task_id_val}")

# 2. Вспомогательная функция для создания СТАРОЙ отмененной задачи (для теста очистки)
async def create_old_canceled_task(task_id_val):
    async with async_session() as session:
        old_task = CanceledTask(
            task_id=task_id_val, # Если у тебя task_id в архиве Primary Key и не автоинкремент
            user_id=11111,
            chat_id=22222,
            target_name="Old Target",
            template_path="path",
            send_datetime=datetime.now(),
            generated_text="Old text",
            # Самое важное: делаем дату 15 дней назад
            canceled_at=datetime.now() - timedelta(days=15)
        )
        session.add(old_task)
        await session.commit()
        print(f"👴 [TEST] Создана 'древняя' задача ID={task_id_val} (15 дней назад)")

async def run_tests():
    await init_db()  # Инициализируем базу данных (создаем таблицы, если нужно)
    init_log_file()  # Инициализируем лог-файл
    TEST_ID = 77777 # Используем какой-то уникальный ID

    print("--- 🚀 НАЧАЛО ТЕСТОВ ---")

    # ТЕСТ 1: Отмена задачи
    await create_dummy_task(TEST_ID)
    print(f"👉 Пытаемся отменить задачу {TEST_ID}...")
    await move_task_to_cancel(TEST_ID)
    
    # ТЕСТ 2: Восстановление задачи
    print(f"👉 Пытаемся восстановить задачу {TEST_ID}...")
    await restore_task(TEST_ID)

    # ТЕСТ 3: Очистка старых задач
    OLD_ID = 88888
    await create_old_canceled_task(OLD_ID)
    print("👉 Запускаем очистку старых задач...")
    await clean_old_canceled_tasks()

    print("--- 🏁 КОНЕЦ ТЕСТОВ ---")

if __name__ == "__main__":
    asyncio.run(run_tests())