# Treepedia MVP Plan

## 1. Product Goal

Treepedia is an AI Q&A learning app where a user can ask a main question, read the AI answer, highlight any term or passage inside that answer, and ask a follow-up explanation as a separate branch instead of polluting the main conversation flow.

The MVP should validate one core idea: branching follow-up questions improve learning clarity compared with a single linear chat thread.

## 2. MVP Scope

### Must Have

- User can create a learning session.
- User can ask a root question.
- AI returns a structured answer.
- User can highlight text inside an AI answer.
- User can create a branch from the highlighted text.
- Each branch has its own mini Q&A thread.
- UI shows the root answer and its branches as a tree or mind-map-like structure.
- User can switch between root thread and branch threads without mixing context.
- PostgreSQL persists sessions, messages, branches, and selected source text.

### Should Have

- Branch title generated from selected text.
- AI receives focused context for branch answers:
  - selected text
  - parent answer excerpt
  - original root question
  - branch-local conversation history
- Basic markdown rendering for AI answers.
- Loading, error, empty-state handling.
- Simple local development with Docker Compose.

### Not In MVP

- Authentication and multi-user accounts.
- Payment, subscriptions, usage quotas.
- Full knowledge graph database.
- Vector search or RAG.
- Real-time collaboration.
- Public sharing.
- Advanced graph layout editing.
- File uploads.
- Mobile-native app.

## 3. Tech Stack

### Frontend

- Next.js App Router
- TypeScript
- React
- Tailwind CSS
- Zustand or React Context for lightweight client state
- React Flow for tree/graph visualization
- TanStack Query for API fetching and caching

### Backend

- Python
- FastAPI
- Pydantic
- SQLAlchemy 2.x
- Alembic migrations
- PostgreSQL
- OpenAI-compatible LLM provider abstraction

### Infrastructure

- Docker Compose for local PostgreSQL and backend.
- `.env` files for API keys and database URL.
- Monorepo structure with separate `apps/web` and `apps/api`.

## 4. Proposed Repository Structure

```text
treepedia/
  apps/
    web/
      app/
      components/
      features/
        chat/
        graph/
        session/
      lib/
      styles/
      types/
    api/
      app/
        api/
          routes/
        core/
        db/
        models/
        schemas/
        services/
          ai/
          sessions/
          branches/
        repositories/
        main.py
      alembic/
      tests/
  packages/
    shared/
      types/
  plans/
  docker-compose.yml
  README.md
```

## 5. Core UX Flow

1. User opens the app and starts a new session.
2. User asks a root question, for example: `Explain transformer architecture`.
3. Backend creates a root node and calls the LLM.
4. Frontend renders the AI answer in the main reading panel.
5. User highlights `self-attention` inside the answer.
6. A small action button appears: `Explain this`.
7. User clicks it and optionally adds a question, for example: `Explain simply`.
8. Backend creates a branch node linked to the parent AI message and selected text.
9. AI answers inside the branch using focused context only.
10. Frontend updates the graph with a child node from the parent answer.
11. User can click any node to view that branch thread.

## 6. Context Strategy

The most important MVP rule: branch context must be isolated from unrelated branches.

### Root Question Context

Root answer prompt should include:

- user question
- optional system learning style instruction

### Branch Question Context

Branch answer prompt should include:

- original root question
- parent AI answer excerpt
- exact selected text
- user's branch question
- branch-local previous messages, if any

Branch prompt should not include:

- messages from sibling branches
- unrelated follow-up threads
- the full session history by default

This keeps the learning path clean and avoids the context pollution problem the product is trying to solve.

## 7. Data Model

### `sessions`

- `id`
- `title`
- `created_at`
- `updated_at`

### `nodes`

Represents a root topic or a branch.

- `id`
- `session_id`
- `parent_node_id`
- `source_message_id`
- `type`: `root` or `branch`
- `title`
- `selected_text`
- `selected_start_offset`
- `selected_end_offset`
- `created_at`
- `updated_at`

### `messages`

Stores chat messages per node.

- `id`
- `session_id`
- `node_id`
- `role`: `user`, `assistant`, or `system`
- `content`
- `metadata`
- `created_at`

### `ai_runs`

Optional but useful for debugging LLM calls.

- `id`
- `session_id`
- `node_id`
- `status`
- `provider`
- `model`
- `prompt_tokens`
- `completion_tokens`
- `error_message`
- `created_at`
- `completed_at`

## 8. API Design

### Sessions

- `POST /sessions`
  - Creates a new session.
- `GET /sessions/{session_id}`
  - Returns session metadata, nodes, and messages.
- `GET /sessions`
  - Lists recent sessions.

### Root Question

- `POST /sessions/{session_id}/root-question`
  - Body:

```json
{
  "question": "Explain transformer architecture"
}
```

  - Creates root node, stores user message, generates assistant answer.

### Branches

- `POST /sessions/{session_id}/branches`
  - Body:

```json
{
  "parentNodeId": "uuid",
  "sourceMessageId": "uuid",
  "selectedText": "self-attention",
  "selectedStartOffset": 120,
  "selectedEndOffset": 134,
  "question": "Explain this simply"
}
```

  - Creates branch node and first branch answer.

### Node Chat

- `POST /sessions/{session_id}/nodes/{node_id}/messages`
  - Adds follow-up message inside one node only.

## 9. Frontend Screens

### Home

- New session button.
- Recent sessions list.

### Learning Session

- Left panel: tree or graph navigation.
- Center panel: active node Q&A thread.
- Right panel: selected branch details or context inspector.

### Main Interaction Components

- `AnswerRenderer`
  - Renders markdown answer.
  - Supports text selection.
  - Opens branch action popover.

- `BranchGraph`
  - Displays nodes and parent-child links.
  - Uses React Flow.

- `NodeThread`
  - Shows messages for active node.
  - Sends follow-up messages to that node only.

- `CreateBranchPopover`
  - Shows selected text.
  - Lets user ask an optional focused question.

## 10. Backend Clean Architecture

Use a simple layered structure.

### Routes

FastAPI endpoints only handle HTTP concerns:

- parse request
- call service
- return response

### Services

Application logic:

- create session
- create root node
- create branch
- build prompt
- call AI provider
- persist messages

### Repositories

Database access only:

- sessions repository
- nodes repository
- messages repository
- ai runs repository

### AI Provider

Provider abstraction:

```python
class AIProvider(Protocol):
    async def generate(self, messages: list[AIMessage]) -> AIResponse:
        ...
```

This keeps the app portable across OpenAI, Anthropic, local models, or mocks for tests.

## 11. MVP Milestones

### Milestone 1: Project Foundation

- Initialize monorepo.
- Create Next.js TypeScript app.
- Create FastAPI app.
- Add PostgreSQL Docker Compose.
- Add basic linting and formatting.
- Add health check endpoints.

Exit criteria:

- Web app loads.
- API health endpoint works.
- API connects to PostgreSQL.

### Milestone 2: Database and Core API

- Add SQLAlchemy models.
- Add Alembic migrations.
- Implement sessions, nodes, and messages tables.
- Implement session create/get endpoints.

Exit criteria:

- Can create a session.
- Can fetch session tree data from database.

### Milestone 3: Root AI Q&A

- Add AI provider abstraction.
- Add root question endpoint.
- Store user and assistant messages.
- Render root answer in web UI.

Exit criteria:

- User asks one question and receives a persisted AI answer.

### Milestone 4: Text Selection to Branch

- Implement text selection in `AnswerRenderer`.
- Add branch creation endpoint.
- Build branch-specific prompt context.
- Store selected text and branch messages.
- Display branch in graph.

Exit criteria:

- User highlights text in an answer and creates a child branch with its own AI explanation.

### Milestone 5: Branch Navigation and Follow-Up

- Allow clicking graph nodes.
- Show node-local message thread.
- Add follow-up messages inside a selected node.
- Ensure sibling branches do not affect each other's context.

Exit criteria:

- User can move between root and branch threads and continue asking inside either one.

### Milestone 6: Polish and Validation

- Improve loading states.
- Add error states.
- Add simple empty states.
- Add basic tests for prompt context isolation.
- Add README setup instructions.

Exit criteria:

- MVP can be run locally by another developer using documented commands.

## 12. Testing Strategy

### Backend Tests

- Session creation.
- Root question message persistence.
- Branch creation with selected text.
- Prompt builder excludes sibling branch messages.
- Node follow-up only includes node-local history.

### Frontend Tests

- Session page renders root answer.
- Selecting text shows branch action.
- Creating branch updates graph.
- Clicking a graph node changes active thread.

### Manual QA

- Ask root question.
- Create two branches from different parts of the same answer.
- Ask follow-up inside branch A.
- Verify branch B context does not include branch A.
- Reload page and verify graph/session persists.

## 13. Key Product Decisions

### Store Tree, Not Full Graph First

The MVP should use a tree model where each branch has one parent. This is simpler and matches the initial learning flow. A true graph with many-to-many links can come later.

### Keep Highlight Selection Simple

For MVP, store selected text and offsets against the rendered assistant message. Do not attempt robust semantic anchoring yet. If answer text changes, old selections can be considered immutable because messages are stored as generated.

### Avoid RAG Initially

The first product risk is interaction model, not retrieval quality. RAG can be added after the branching UX proves useful.

### No Auth Initially

Local MVP can use anonymous sessions. Auth adds complexity without proving the core branch-learning concept.

## 14. AI Cost Optimization Strategy

The MVP should be designed so AI cost is controlled by architecture, not only by choosing a cheaper model.

### Context Minimization

- Never send the full session tree to the model by default.
- Root questions only need the root user question and a short system instruction.
- Branch questions only need:
  - original root question
  - selected text
  - small parent answer excerpt around the selected text
  - branch-local message history
- Sibling branch messages must be excluded.
- Long parent answers should be clipped to a bounded excerpt, for example 500-1,500 tokens around the selected text.

### Model Routing

Use different models for different tasks:

- cheap/fast model for branch title generation
- cheap/fast model for short explanations and summaries
- stronger model only for root answers or difficult follow-up questions
- mock provider in development and tests

The backend should expose an internal `AIProvider` interface so model choice can change without rewriting business logic.

### Response Length Control

- Set explicit max output tokens per request type.
- Ask the model for concise explanations by default.
- Let the user request `deeper explanation` only when needed.
- Prefer structured answers with short sections over long essays.

### Caching

- Cache exact repeated requests by hashing:
  - model
  - prompt template version
  - selected text
  - parent excerpt
  - user question
- Cache generated branch titles.
- Cache summaries of long parent answers.
- Store AI responses permanently in PostgreSQL and never regenerate them on page reload.

### Prompt Template Versioning

Add a `prompt_template_version` field to AI runs or metadata. This makes cached responses safe to reuse until the prompt changes.

### Summarized Memory

For longer branch threads, keep:

- last N messages verbatim
- one compact branch summary

Do not keep sending every old message forever.

### Usage Budget Guardrails

Add backend-level limits:

- max input tokens per request
- max output tokens per request
- max branches per session for MVP
- max follow-up depth per branch
- optional daily request limit when auth exists

The API should reject or ask the user to narrow context when a request exceeds limits.

### Bring Your Own Key Option

For an early prototype, support `BYOK` as an optional mode:

- user provides their own API key locally
- key is stored only in local environment or encrypted storage later
- app still uses official APIs

This is a practical way to avoid paying for all prototype usage while keeping the integration legitimate.

### Local or Open-Weight Model Option

For development and low-quality draft explanations, support a local provider later:

- Ollama
- llama.cpp-compatible server
- any OpenAI-compatible local endpoint

This is useful for testing flow and reducing development cost, but the MVP should not depend on local model quality.

## 15. Do Not Depend on ChatGPT/Gemini Web Automation

Using ChatGPT Web or Gemini Web as a hidden backend instead of official APIs is not a good foundation for this app.

Main reasons:

- It is likely against product terms or at least outside intended usage.
- It is fragile because web UI, selectors, login flows, rate limits, and anti-bot systems can change anytime.
- It creates security risk because the app may need to handle personal browser sessions, cookies, or account credentials.
- It is hard to scale and hard to debug.
- It cannot provide reliable usage accounting, retries, structured outputs, or service-level behavior.

Acceptable alternatives:

- official OpenAI/Gemini/Anthropic APIs
- OpenRouter or another legitimate model gateway
- user-provided API keys
- local open-weight models for development
- manual copy-paste export/import as a temporary personal workflow, not as app infrastructure

For MVP, the recommended approach is: official API abstraction first, mock provider for development, optional BYOK, and strict context minimization.

## 16. Risks

- Text selection offsets can break if markdown rendering transforms text heavily.
- Graph UI can become cluttered if too many branches are created.
- LLM responses may be too verbose for learning flow.
- Branch prompts may still leak too much parent context if not carefully bounded.
- Streaming responses add UX quality but can complicate MVP implementation.
- AI cost can grow quickly if context isolation and output limits are not enforced from the beginning.

## 17. Suggested First Implementation Order

1. Scaffold `apps/web` and `apps/api`.
2. Add Docker Compose with PostgreSQL.
3. Implement database models and migrations.
4. Implement session and root question flow.
5. Build basic session UI with answer rendering.
6. Add text selection and branch creation.
7. Add graph navigation.
8. Add node-local follow-up chat.
9. Add tests for context isolation.
10. Polish setup docs and UI states.

## 18. MVP Success Criteria

The MVP is successful if a user can:

- ask one broad learning question
- highlight at least two terms from the answer
- create separate explanation branches
- continue asking inside one branch
- return to the root answer without losing the original learning flow

The technical implementation is successful if:

- branch context is isolated by design
- AI usage is bounded by max input/output tokens and branch-local context
- data model can evolve from tree to graph later
- frontend and backend are separated cleanly
- local setup is reproducible with documented commands
