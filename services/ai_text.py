import os
import google.generativeai as genai
import logging


API_KEY = os.getenv("GEMINI_API_KEY")


if API_KEY:
    genai.configure(api_key=API_KEY) # type: ignore
    model = genai.GenerativeModel('gemini-2.5-flash') # type: ignore
else:
    model = None
    logging.warning("⚠️ GEMINI_API_KEY не найден! Генерация работать не будет.")

async def get_congratulation(name: str, reason: str = "", description: str = "", language: str = "") -> str:
    if not model:
        return "Ошибка: Нет ключа API."

    prompt = (
        f"Напиши короткое, душевное поздравление c {reason} для {name}. "
        f"Учти детали: {description}. "
        "Используй смайлики. Пиши на {language} языке."
    )

    try:
        response = await model.generate_content_async(prompt)
        return response.text
    except Exception as e:
        logging.error(f"Ошибка AI: {e}")
        return "Не удалось сгенерировать поздравление. Попробуйте позже."

if __name__ == "__main__":
    import asyncio
    from dotenv import load_dotenv
    load_dotenv() 
    
    async def test():
        print("🤖 Думаю...")
        text = await get_congratulation("Виталик", "любит пиво и доту")
        print(text)
    
    asyncio.run(test())