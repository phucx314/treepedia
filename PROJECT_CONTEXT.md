# Treepedia Project Context

Use this file as a handoff note for another AI coding tool or model. The detailed MVP plan is in `plans/mvp-plan.md`.

## Current Status

- **FastAPI backend implemented** in `apps/api/`.
- Directory structure created: `app/`, `alembic/`, `tests/`.
- All ORM models created (Session, Node, Message, AIRun) with async SQLAlchemy 2.x.
- All Pydantic v2 schemas created.
- AI provider abstraction implemented with OpenAI, Anthropic, Gemini, and Mock providers.
- All repositories implemented with async SQLAlchemy queries.
- Branch service enforces context isolation rule — only passes node-local messages to AI.
- All FastAPI routes implemented: health, sessions, root-question, branches, messages.
- Alembic initial migration created (`alembic/versions/001_initial_schema.py`).
- Unit tests for context isolation created in `tests/test_context_isolation.py`).
- Dockerfile created for API.
- **Next.js frontend implemented** in `apps/web/`:
  - App Router with TypeScript, Tailwind CSS, React Flow, TanStack Query, Zustand.
  - Full-screen React Flow graph with tree layout (click a node → slide-in chat panel).
  - Text selection on assistant answers triggers branch creation popover.
  - ChatPanel renders markdown answers via `react-markdown`.
  - All API hooks connected to FastAPI backend.
  - Builds successfully with 0 TypeScript errors.
  - Dev server runs on http://localhost:3000.
- `docker-compose.yml` created with PostgreSQL + API + Web services.
- `README.md` created with setup instructions.
- **Current next steps**:
  - Run `docker-compose up -d` to start PostgreSQL.
  - Run `alembic upgrade head` inside `apps/api/` to create DB tables.
  - Set real API key in `apps/api/.env` (AI_PROVIDER=openai/anthropic/gemini).
  - Install Python deps: `cd apps/api && pip install -r requirements.txt`.
  - Start API: `uvicorn app.main:app --reload --port 8000`.
  - Frontend is already running at http://localhost:3000.

## Product Idea

Treepedia is an AI Q&A learning app with branching explanations.

The user asks a main question and receives an AI answer. If the answer contains a term or concept the user wants to understand, the user highlights that text and creates a separate branch for a focused explanation. This prevents normal linear chat from polluting the learning flow and keeps each follow-up path isolated.

## Core MVP Requirement

The MVP must prove this interaction:

1. Ask a root learning question.
2. Receive an AI answer.
3. Highlight text inside the answer.
4. Create a child branch from that selected text.
5. Ask follow-up questions inside that branch only.
6. Navigate the result as a tree, mind map, or simple knowledge graph.

## Chosen Stack

- Frontend: Next.js App Router, TypeScript, React, Tailwind CSS.
- Backend: Python, FastAPI, Pydantic, SQLAlchemy, Alembic.
- Database: PostgreSQL.
- Graph UI: React Flow is the preferred MVP option.
- API data fetching: TanStack Query is preferred.
- Local dev: Docker Compose.
- AI integration: provider abstraction, not hardcoded to one vendor.

## Important Product Decision

The MVP should model the structure as a tree first, not a full graph.

Reason:

- Each branch has one clear parent.
- This matches the initial highlight-to-explain flow.
- It is easier to implement, test, and reason about.
- A true many-to-many graph can be added later if needed.

## Context Isolation Rule

This is the most important technical rule.

Do not send the full conversation tree to the AI by default.

For a branch answer, only include:

- original root question
- exact selected text
- small excerpt from the parent answer around the selected text
- user's branch question
- previous messages from the same branch only

Do not include:

- sibling branch messages
- unrelated follow-up threads
- full session history

This rule is central to the product value and should be covered by backend tests.

## AI Cost Strategy

Cost optimization should be built into the architecture.

Use:

- strict max input tokens
- strict max output tokens
- parent answer excerpting instead of full parent answers
- branch-local history only
- model routing by task
- caching by prompt hash
- persisted AI responses so page reloads never regenerate answers
- mock AI provider for development and tests
- optional BYOK mode later
- optional local model provider later

Do not build around automating ChatGPT Web or Gemini Web as a hidden backend. It is fragile, risky, hard to scale, and likely outside intended product usage. Use official APIs, legitimate gateways, user-provided API keys, or local models instead.

## Proposed Repository Structure

```text
treepedia/
  apps/
    web/
    api/
  packages/
    shared/
  plans/
    mvp-plan.md
  AGENT.md
  PROJECT_CONTEXT.md
  docker-compose.yml
  README.md
```

Detailed suggested structure is in `plans/mvp-plan.md`.

## Suggested First Implementation Steps

1. Scaffold monorepo directories.
2. Create Next.js TypeScript app in `apps/web`.
3. Create FastAPI app in `apps/api`.
4. Add PostgreSQL to `docker-compose.yml`.
5. Add backend health check and database connectivity check.
6. Add SQLAlchemy models and Alembic migrations for sessions, nodes, messages, and AI runs.
7. Implement root question flow.
8. Implement text selection and branch creation.
9. Implement tree navigation.
10. Add tests for context isolation.

## Data Model Summary

Use these core tables:

- `sessions`: learning session metadata.
- `nodes`: root or branch nodes in the learning tree.
- `messages`: chat messages scoped to one node.
- `ai_runs`: optional LLM call audit/debug records.

Each branch node should store:

- parent node ID
- source assistant message ID
- selected text
- selected start/end offsets
- branch title

## API Summary

Expected MVP endpoints:

- `POST /sessions`
- `GET /sessions`
- `GET /sessions/{session_id}`
- `POST /sessions/{session_id}/root-question`
- `POST /sessions/{session_id}/branches`
- `POST /sessions/{session_id}/nodes/{node_id}/messages`

Exact request/response shapes can be refined during implementation.

## Current Files

- `plans/mvp-plan.md`: full MVP plan and technical direction.
- `PROJECT_CONTEXT.md`: this handoff/context file.
- `AGENT.md`: instructions for AI coding agents.

## Open Questions

- Which AI vendor should be used first for the real provider?
- Should the MVP support streaming responses immediately or defer it?
- Should local-only anonymous sessions be enough for the first version?
- Should the UI prioritize a graph canvas first or a simpler split-pane tree first?

Default recommendation:

- Start with non-streaming responses.
- Use anonymous local sessions.
- Use a simple split-pane layout plus React Flow graph.
- Implement one official AI provider plus one mock provider.
