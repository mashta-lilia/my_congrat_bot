import asyncio
from database.models import init_db

async def main():
    print("Create new DataBase")
    await init_db()
    print("Successful!")

if __name__ == "__main__":
    asyncio.run(main())

