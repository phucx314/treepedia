# Agent Instructions

Any AI coding agent working in this repository must read this file before making changes.

## Required Reading Order

1. Read `PROJECT_CONTEXT.md`.
2. Read `plans/mvp-plan.md`.
3. Inspect the current repository state before editing files.

Do not assume implementation has started unless files in the repository prove it.

## Project Summary

Treepedia is an AI Q&A learning app with branching explanations. A user asks a root question, receives an AI answer, highlights a term or passage, and creates a separate explanation branch. Branches must preserve learning flow by isolating context from unrelated branches.

## Non-Negotiable Product Rule

Branch context must stay isolated.

When generating an answer inside a branch, include only:

- original root question
- exact selected text
- small excerpt around the selected text from the parent answer
- user's branch question
- previous messages from the same branch

Do not include sibling branches, unrelated follow-up threads, or full session history by default.

## Implementation Principles

- Keep the MVP small and focused on validating the branching learning interaction.
- Build a tree first, not a full knowledge graph.
- Prefer clean separation between frontend, backend, database, and AI provider concerns.
- Use an AI provider abstraction instead of hardcoding one vendor throughout the app.
- Persist AI outputs and never regenerate answers just because the page reloads.
- Add tests for context isolation as soon as backend prompt building exists.

## Planned Stack

- Frontend: Next.js App Router, TypeScript, React, Tailwind CSS.
- Backend: Python, FastAPI, Pydantic, SQLAlchemy, Alembic.
- Database: PostgreSQL.
- Graph UI: React Flow.
- API fetching: TanStack Query.
- Local development: Docker Compose.

## Cost Control Requirements

- Do not send the full session tree to the model.
- Use bounded excerpts instead of full parent answers when possible.
- Set max input and output tokens per request type.
- Use model routing for cheap tasks like branch titles.
- Support a mock AI provider for development and tests.
- Avoid any design that depends on automating ChatGPT Web or Gemini Web.

## File Organization Guidance

Expected future structure:

```text
treepedia/
  apps/
    web/
    api/
  packages/
    shared/
  plans/
  AGENT.md
  PROJECT_CONTEXT.md
  docker-compose.yml
  README.md
```

## Before Completing Work

- Update `PROJECT_CONTEXT.md` if the project state, decisions, or next steps changed.
- Update `plans/mvp-plan.md` only if the agreed MVP plan changes.
- Mention any commands that could not be run.
- Do not overwrite unrelated user changes.
