# Treepedia

An AI Q&A learning app with branching explanations. Ask a question, get an AI answer, highlight any term, and create a focused child branch to explore it deeper — without polluting your main learning thread.

## Concept

Traditional AI chat is linear. Treepedia turns your learning session into a **tree**: each highlighted concept spawns a branch with its own focused context, keeping your knowledge exploration organized and clear.

## Features

- 🌱 **Branching Q&A** — Highlight text in any AI answer to create a focused sub-branch
- 🌳 **Tree Navigation** — Visual graph (React Flow) showing your learning path
- 🔒 **Context Isolation** — Each branch only gets relevant context, not the full history
- 💾 **Persistent Sessions** — Answers are stored; page reload never re-generates content
- 🤖 **Multi-Provider AI** — Supports OpenAI, Anthropic (Claude), and Google Gemini
- 💸 **Cost-Aware** — Bounded context, model routing, and response caching built-in

## Stack

- **Frontend**: Next.js 14 App Router, TypeScript, React, Tailwind CSS, React Flow, TanStack Query
- **Backend**: Python 3.12, FastAPI, SQLAlchemy 2.x, Alembic, Pydantic v2
- **Database**: PostgreSQL 16
- **Local Dev**: Docker Compose

## Quick Start

### Prerequisites

- Docker & Docker Compose
- Node.js 20+
- Python 3.12+

### 1. Clone and configure

```bash
git clone <repo>
cd treepedia
```

### 2. Configure backend

```bash
cp apps/api/.env.example apps/api/.env
# Edit apps/api/.env and add your API keys
```

### 3. Configure frontend

```bash
cp apps/web/.env.local.example apps/web/.env.local
# Edit if needed (NEXT_PUBLIC_API_URL defaults to http://localhost:8000)
```

### 4. Start with Docker Compose

```bash
docker-compose up -d
```

### 5. Run database migrations

```bash
docker-compose exec api alembic upgrade head
```

### 6. Access

- **Web App**: http://localhost:3000
- **API Docs**: http://localhost:8000/docs
- **API Health**: http://localhost:8000/health

## Development (without Docker)

### Backend

```bash
cd apps/api
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Set up PostgreSQL locally and set DATABASE_URL in .env
alembic upgrade head

uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd apps/web
npm install
npm run dev
```

## AI Provider Configuration

Set the provider and keys in `apps/api/.env`:

```env
AI_PROVIDER=openai          # openai | anthropic | gemini | mock

# OpenAI
OPENAI_API_KEY=sk-...

# Anthropic
ANTHROPIC_API_KEY=sk-ant-...

# Google Gemini
GEMINI_API_KEY=AIza...
```

## Project Structure

```
treepedia/
  apps/
    web/          # Next.js frontend
    api/          # FastAPI backend
  packages/
    shared/       # Shared TypeScript types
  plans/          # Planning documents
  docker-compose.yml
  README.md
```

## Context Isolation Rule

The most important technical rule: **branch context must be isolated**.

For a branch answer, the AI only receives:
1. Original root question
2. Exact selected text
3. Small excerpt from the parent answer around the selected text
4. User's branch question
5. Previous messages from the **same branch only**

Sibling branches and full session history are **never** sent to the model by default.
