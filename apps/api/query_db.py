import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import sessionmaker
from app.models.message import Message
from app.models.node import Node
from app.core.config import settings

engine = create_async_engine(settings.DATABASE_URL)
AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

async def main():
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Message))
        messages = result.scalars().all()
        print(f"Total messages in DB: {len(messages)}")
        for m in messages:
            print(f"Msg {m.id} for node {m.node_id}")

asyncio.run(main())
