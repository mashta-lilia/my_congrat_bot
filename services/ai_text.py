import os
import asyncio
from services.logger import save
from google import genai
from google.genai import types

from dotenv import load_dotenv 

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

generation_lock = asyncio.Lock()

async def get_congratulation(name: str, reason: str = "", description: str = "", language: str = "") -> str:
    save(f"🤖 AI Request: Generating message for '{name}'...")

    prompt = (
        f"TASK: Write a heartwarming and detailed congratulation message in language code '{language}'.\n"
        f"CONTEXT (translate and adapt to {language}):\n"
        f"- Occasion: {reason}\n"
        f"- Recipient: {name}\n"
        f"- Details: {description}\n\n"
        f"INSTRUCTIONS:\n"
        f"1. Write a BEAUTIFUL, DETAILED message (at least 6-7 sentences).\n"  
        f"2. Be emotional, creative, and sincere. Avoid generic phrases.\n"    
        f"3. Use plenty of appropriate emojis to make it festive.\n"           
        f"4. OUTPUT MUST BE ONLY IN '{language}'.\n"
    )

    config = types.GenerateContentConfig(
        safety_settings=[
            types.SafetySetting(category="HARM_CATEGORY_HATE_SPEECH", threshold="BLOCK_NONE"),
            types.SafetySetting(category="HARM_CATEGORY_DANGEROUS_CONTENT", threshold="BLOCK_NONE"),
            types.SafetySetting(category="HARM_CATEGORY_SEXUALLY_EXPLICIT", threshold="BLOCK_NONE"),
            types.SafetySetting(category="HARM_CATEGORY_HARASSMENT", threshold="BLOCK_NONE"),
        ]
    )
    models_to_try = [
        # 1. "Умная" ссылка на последнюю доступную лайт-версию
        'gemini-flash-lite-latest',   # (Ваша модель №22)
        
        # 2. "Умная" ссылка на обычную флэш
        'gemini-flash-latest',        # (Ваша модель №21)
        
        # 3. Экспериментальная (они обычно открыты для всех)
        'gemini-2.0-flash-exp',       # (Ваша модель №4)
        
        # 4. Если ничего не помогло - экспериментальная 1206
        'gemini-exp-1206'             # (Ваша модель №12)
    ]
    
    max_retries = 3
    base_delay = 5 

    async with generation_lock:
        await asyncio.sleep(4) 

        for attempt in range(max_retries):
            current_model = models_to_try[0] if attempt == 0 else models_to_try[-1]
            
            try:
                response = await client.aio.models.generate_content(
                    model=current_model, 
                    contents=prompt,
                    config=config,
                )
                
                if response.text:
                    return response.text.strip()

            except Exception as e:
                error_str = str(e)
                is_quota_error = "429" in error_str or "RESOURCE_EXHAUSTED" in error_str
                
                if is_quota_error:
                    wait_time = base_delay * (2 ** attempt) # 5s, 10s, 20s
                    save(f"⚠️ Quota hit on {current_model}. Retrying in {wait_time}s... (Attempt {attempt+1}/{max_retries})")
                    await asyncio.sleep(wait_time)
                else:
                    save(f"❌ API Error ({current_model}): {e}")
                    if attempt < max_retries - 1:
                        await asyncio.sleep(1)
                        continue
                    else:
                        break
        
        save(f"❌ AI Failed after {max_retries} attempts.")
        return f"Вітаю, {name}! (AI зараз перевантажений, але вітання щирі!)"

if __name__ == "__main__":
    async def main():
        save(await get_congratulation("Makyta", "Birthday", "Friend", "uk"))
    asyncio.run(main())