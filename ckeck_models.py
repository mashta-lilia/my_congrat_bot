import os
import asyncio
from google import genai
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("❌ Ключ не найден!")
    exit()

client = genai.Client(api_key=api_key)

async def debug_models():
    print(f"🔍 Запрашиваю ПОЛНЫЙ список моделей (без фильтров)...")
    
    try:
        response = await client.aio.models.list()
        
        count = 0
        for model in response:
            count += 1
            # Выводим имя модели как есть
            print(f"\n📦 Модель #{count}")
            print(f"   ID: {model.name}") 
            
            # Пытаемся показать методы, чтобы понять, почему фильтр не сработал
            methods = getattr(model, 'supported_generation_methods', None)
            if not methods:
                # Попробуем альтернативное название атрибута (иногда бывает camelCase)
                methods = getattr(model, 'supportedGenerationMethods', 'Не найдено')
            
            print(f"   Методы: {methods}")

        if count == 0:
            print("\n⚠️ API вернул пустой список. Возможно, ключ не имеет доступа к Generative Language API.")
            print("👉 Попробуйте создать новый ключ в Google AI Studio (aistudio.google.com).")

    except Exception as e:
        print(f"❌ Критическая ошибка: {e}")

if __name__ == "__main__":
    asyncio.run(debug_models())