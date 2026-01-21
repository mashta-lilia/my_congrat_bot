import os
import asyncio
from google import genai
from services.logger import save
from google.genai import types

client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

generation_lock = asyncio.Lock()

async def get_congratulation(name: str, reason: str = "", description: str = "", language: str = "") -> str:
    save(f"🤖 AI Request: Generating message for '{name}'...")
    
    prompt = (
        f"TASK: Write a message in language code '{language}'.\n"
        f"CONTEXT (translate and adapt to {language}):\n"
        f"- Occasion: {reason}\n"
        f"- Recipient: {name}\n"
        f"- Details: {description}\n\n"
        f"INSTRUCTIONS:\n"
        f"1. Write a short, heartfelt message (max 500 chars).\n"
        f"2. Use smileys.\n"
        f"3. OUTPUT MUST BE ONLY IN '{language}'.\n"
    )

    async with generation_lock:
        try:
            config = types.GenerateContentConfig(
                safety_settings=[
                    types.SafetySetting(category="HARM_CATEGORY_HATE_SPEECH", threshold="BLOCK_NONE"),
                    types.SafetySetting(category="HARM_CATEGORY_DANGEROUS_CONTENT", threshold="BLOCK_NONE"),
                    types.SafetySetting(category="HARM_CATEGORY_SEXUALLY_EXPLICIT", threshold="BLOCK_NONE"),
                    types.SafetySetting(category="HARM_CATEGORY_HARASSMENT", threshold="BLOCK_NONE"),
                ]
            )

            response = await client.aio.models.generate_content(
                model='gemini-2.0-flash-lite', 
                contents=prompt,
                config=config,
            )
            

            await asyncio.sleep(4)

            if response.text:
                return response.text.strip()

        except Exception as e:
            error_str = str(e)
            
            if "429" in error_str or "RESOURCE_EXHAUSTED" in error_str:
                save("⚠️ Quota exceeded (Daily or Minute). Sleeping 40s before retry...")
                await asyncio.sleep(40)
                
                try:
                    retry_response = await client.aio.models.generate_content(
                        model='gemini-1.5-flash', 
                        contents=prompt,
                        config=config,
                    )
                    return retry_response.text.strip()
                except Exception as retry_e:
                    save(f"❌ AI Dead (Daily Limit likely hit): {retry_e}")
                    return f"Вітаю, {name}! (AI тимчасово відпочиває, але вітання щирі!)"

            save(f"❌ AI Error: {e}")
    
    return f"Вітаю, {name}! Бажаю всього найкращого!"