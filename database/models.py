from sqlalchemy import Column, Integer, String, BigInteger, Boolean, DateTime, Text, UniqueConstraint, ForeignKey
from sqlalchemy.orm import declarative_base
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

Base  = declarative_base()


class Chat(Base):
    __tablename__ = "chats"
    chat_id = Column(BigInteger, primary_key=True)
    title = Column(String)
    is_active = Column(Boolean, default=True)
    language = Column(String, default="en")

class CanceledTask(Base):
    __tablename__ = "canceled_tasks"
    user_id = Column(BigInteger)
    task_id = Column(Integer, primary_key=True)
    chat_id = Column(BigInteger, ForeignKey("chats.chat_id"))
    target_name = Column(String)
    template_path = Column(String)
    send_datetime = Column(DateTime)
    generated_text = Column(Text)
    canceled_at = Column(DateTime)  

class Task(Base):
    __tablename__ = "tasks"
    user_id = Column(BigInteger)
    task_id = Column(Integer, primary_key=True)
    chat_id = Column(BigInteger, ForeignKey("chats.chat_id"))
    target_name = Column(String)
    template_path = Column(String)
    send_datetime = Column(DateTime)
    generated_text = Column(Text)
    status = Column(String, default="pending")
    __table_args__ = (
        UniqueConstraint('chat_id', 'send_datetime', name = 'unique_chat_date'), )

engine = create_async_engine(url = "sqlite+aiosqlite:///data/bot.db", echo=False)
async_session = async_sessionmaker(engine, expire_on_commit=False)

async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
