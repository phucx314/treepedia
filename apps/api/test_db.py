import asyncio
import uuid
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from app.core.config import settings
from app.repositories.messages import get_messages_for_node
from app.repositories.nodes import get_nodes_for_session

engine = create_async_engine(settings.DATABASE_URL)
AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

async def main():
    async with AsyncSessionLocal() as db:
        # Get the first session
        from sqlalchemy import select
        from app.models.session import Session
        result = await db.execute(select(Session).limit(1))
        session = result.scalar_one_or_none()
        if not session:
            return
        
        nodes = await get_nodes_for_session(db, session.id)
        print(f"Nodes: {len(nodes)}")
        for node in nodes:
            print(f"Node {node.id}")
            messages = await get_messages_for_node(db, node.id)
            print(f"  Messages: {len(messages)}")

asyncio.run(main())
