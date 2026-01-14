import os
from google.generativeai import GenerativeModel
from dotenv import load_dotenv

load_dotenv()
import google.generativeai as genai
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

model = GenerativeModel('gemini-1.5-flash')

async def generate_congratulation(user_name: str, reason: str, style: str) -> str:
    prompt = (
        f"Напиши короткое поздравление (2-3 предложения) для {user_name}. "
        f"Повод: {reason}. "
        f"Стиль: {style}. "
        f"Без вводных слов, только текст поздравления."
    )
    try:
        response = await model.generate_content_async(prompt)
        return response.text
    except Exception as e:
        print(f"Ошибка Gemini: {e}")
        return f"Поздравляю, {user_name}! С праздником {reason}!"