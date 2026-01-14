import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

genai.configure(api_key=os.getenv("GEMINI_API_KEY")) # pyright: ignore[reportPrivateImportUsage]
model = genai.GenerativeModel('gemini-1.5-flash') # pyright: ignore[reportPrivateImportUsage]

STYLES_MAPPING = {
    "official": "Стиль: строго официальный. Используй обращения 'Уважаемый', 'Коллега'. Без эмодзи и сленга.",
    "friendly": "Стиль: максимально дружеский, теплый. Как будто поздравляет лучший друг. Можно использовать эмодзи.",
    "fun": "Стиль: шутливый, саркастичный, с добрым подколом. Используй интернет-сленг.",
    "pirate": "Стиль: как старый пират. Используй слова 'тысяча чертей', 'сухопутная крыса', 'йо-хо-хо'.",
    "cyber": "Стиль: как искусственный интеллект из киберпанка. Используй термины 'аптайм', 'левел-ап', 'системное обновление'."
}

async def generate_congratulation(name: str, reason: str, style_key: str) -> str:
    style_prompt = STYLES_MAPPING.get(style_key, "Стиль: просто душевное поздравление.")

    full_prompt = (
        f"Напиши короткое поздравление (2-4 предложения) для человека по имени {name}. "
        f"Повод: {reason}. "
        f"{style_prompt} "
        f"Не пиши никаких вступлений типа 'Вот поздравление', сразу текст."
    )

    try:
        response = await model.generate_content_async(full_prompt)
        return response.text
    except Exception as e:
        print(f"Gemini Error: {e}")
        return f"С праздником, {name}! ({reason})"