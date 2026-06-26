from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import health, sessions, root_question, branches, messages
from app.db.database import create_all_tables


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create DB tables on startup (dev convenience — use Alembic in production)."""
    await create_all_tables()
    yield


def create_app() -> FastAPI:
    app = FastAPI(
        title="Treepedia API",
        version="0.1.0",
        description=(
            "AI-powered branching Q&A learning backend. "
            "Ask a root question and create isolated explanation branches from highlighted text."
        ),
        lifespan=lifespan,
    )

    # CORS — allow local Next.js dev server
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Register routers
    app.include_router(health.router)
    app.include_router(sessions.router)
    app.include_router(root_question.router)
    app.include_router(branches.router)
    app.include_router(messages.router)

    return app


app = create_app()
