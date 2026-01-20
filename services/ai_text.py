import os
from google import genai
from services.logger import save
import logging
from google.genai import types

client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

async def get_congratulation(name: str, reason: str = "", description: str = "", language: str = "") -> str:
    save(f"🤖 AI Request: Generating message for '{name}' (Reason: {reason}, Lang: {language})...")
    
    prompt = (
    f"TASK: Write a message in language code '{language}'.\n"
    f"CONTEXT (translate and adapt to {language}):\n"
    f"- Occasion: {reason}\n"
    f"- Recipient: {name}\n"
    f"- Details: {description}\n\n"
    f"INSTRUCTIONS:\n"
    f"1.Write a short, heartfelt message of 2000 characters, based on the above context.\n"
    f"2. Use smileys.\n"
    f"3. OUTPUT MUST BE ONLY IN '{language}'. Do not include any other language.\n\n"
    )
    try:
        config = types.GenerateContentConfig(
            safety_settings=[
                types.SafetySetting(
                    category="HARM_CATEGORY_HATE_SPEECH",
                    threshold="BLOCK_NONE"
                ),
                types.SafetySetting(
                    category="HARM_CATEGORY_DANGEROUS_CONTENT",
                    threshold="BLOCK_NONE"
                ),
                types.SafetySetting(
                    category="HARM_CATEGORY_SEXUALLY_EXPLICIT",
                    threshold="BLOCK_NONE"
                ),
                types.SafetySetting(
                    category="HARM_CATEGORY_HARASSMENT",
                    threshold="BLOCK_NONE"
                ),
            ]
        )

        response = await client.aio.models.generate_content(
            model='gemini-2.0-flash-lite', 
            contents=prompt,
            config=config,
        )
        
        if not response.text:
            save(f"⚠️ Empty AI response! Reason: {response.candidates[0].finish_reason}")
            return "Не удалось сгенерировать текст (фильтры)."

        result_text = response.text.strip()
        save(f"✨ AI Generation successful: {len(result_text)} chars generated for '{name}'.")
        return result_text

    except Exception as e:
        save(f"❌ AI Generation Error: {e}")
        return "Ошибка API."