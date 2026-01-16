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
    f"TASK: Write a message in language code '{language}'.\n"
    f"CONTEXT (translate and adapt to {language}):\n"
    f"- Occasion: {reason}\n"
    f"- Recipient: {name}\n"
    f"- Details: {description}\n\n"
    f"INSTRUCTIONS:\n"
    f"1.Write a short, heartfelt message of up to 2000 characters, based on the above context.\n"
    f"2. Use smileys.\n"
    f"3. OUTPUT MUST BE ONLY IN '{language}'. Do not include any other language.\n\n"
    )
    print(f"🤖 Генерирую поздравление in {language}...")
    
    try:
        response = await model.generate_content_async(prompt)
        return response.text
    except Exception as e:
        logging.error(f"Ошибка AI: {e}")
        return "Не удалось сгенерировать поздравление. Попробуйте позже."
