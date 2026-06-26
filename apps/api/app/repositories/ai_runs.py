import uuid
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.ai_run import AIRun


async def create_ai_run(
    db: AsyncSession,
    *,
    session_id: uuid.UUID,
    node_id: uuid.UUID,
    provider: str,
    model: str,
    status: str = "running",
) -> AIRun:
    run = AIRun(
        id=uuid.uuid4(),
        session_id=session_id,
        node_id=node_id,
        provider=provider,
        model=model,
        status=status,
    )
    db.add(run)
    await db.flush()
    await db.refresh(run)
    return run


async def update_ai_run(
    db: AsyncSession,
    run_id: uuid.UUID,
    *,
    status: str,
    prompt_tokens: int | None = None,
    completion_tokens: int | None = None,
    error_message: str | None = None,
) -> AIRun | None:
    result = await db.execute(select(AIRun).where(AIRun.id == run_id))
    run = result.scalar_one_or_none()
    if run is None:
        return None
    run.status = status
    run.completed_at = datetime.now(timezone.utc)
    if prompt_tokens is not None:
        run.prompt_tokens = prompt_tokens
    if completion_tokens is not None:
        run.completion_tokens = completion_tokens
    if error_message is not None:
        run.error_message = error_message
    db.add(run)
    await db.flush()
    await db.refresh(run)
    return run
