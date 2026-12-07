---
name: code-atlas
description: Incremental, token-efficient codebase intelligence and interactive architecture mapper for AI coding agents. Use whenever the user asks to map, explain, or visualize how features, files, functions, and microservices connect, asks for blast radius or impact analysis before or after changes, asks what the AI agent changed in a session, or wants to maintain a living feature-to-code map, drift radar, and QA checklist across languages and frameworks (ABP, ASP.NET Core, Next.js, Angular, Go, Python, Monorepos). Supports en and ar output languages.
---

# Code Atlas

Maintain a persistent, incremental knowledge graph of the codebase inside `.code-atlas/` so developers, project managers, QA engineers, and the AI agent itself always know what each feature does, how modules intersect, and what breaks when code changes, while cutting token usage by 90% to 97%.

## Language Selection

Determine the output language from the user prompt (`lang: en` or `lang: ar`, defaulting to the user's prompt language). Keep code symbols, file paths, function signatures, and framework identifiers in their original ASCII form, and render all summaries, diagrams, role views, and `CODE_ATLAS.md` prose in the chosen language.

## When to Use

- After an AI coding session to summarize what was added, modified, or deleted and how it affects existing features.
- Before modifying a shared contract, DTO, database schema, or core service to inspect its blast radius and test coverage.
- When onboarding a developer, PM, or QA tester to a complex monorepo, microservices architecture, or modular monolith.
- Automatically via `scripts/install_hooks.sh` or `references/ci-pr-workflow.yml` to keep `CODE_ATLAS.md` and `.code-atlas/atlas.html` synchronized.

## Workflow

### Step 1: Run Deterministic Local Delta Scan (0 LLM Tokens)

Never read the entire repository into the LLM context. Run the local delta scanner from the repository root using whichever runtime is available:

- **If `python3` is installed:**
  ```bash
  python3 scripts/scan_delta.py --root .
  ```
- **If `python3` is NOT installed, use Node.js (18+):**
  ```bash
  node scripts/scan_delta.mjs --root .
  ```
- **If neither `python3` nor `node` is installed (Agent-Native Fallback):**
  Run `git diff --name-status HEAD~1..HEAD` (or `git status --short`), compare changed file paths against `.code-atlas/graph.json`, and read only those changed files.

If `last_delta_files` is `0`, skip Step 3 and answer directly from `.code-atlas/graph.json`.

### Step 2: Apply Framework Adapters & Drift Rules

Consult `references/framework-adapters.md` for framework-specific tracing:

- **ABP / ASP.NET Core:** Trace `Controller` -> `AppService` -> `DomainService` -> `IRepository` -> `DbContext` plus `LocalEventBus` / `DistributedEventBus` (`*Eto`) and `MediatR`.
- **Next.js:** Trace `'use client'` vs Server Components, `Server Actions`, `app/api/`, and `Prisma/Drizzle`.
- **Angular:** Trace `@Injectable()` / `inject()`, lazy routes, `Signals`/`NgRx`, and `HttpClient` drift.
- **Monorepos & Microservices (Go, Python, Protobuf, Kafka):** Link `.proto` / OpenAPI contracts and message topics across services.

### Step 3: Delta-Only Semantic Summarization

Read only `.code-atlas/delta-pending.json` (and changed function bodies if needed) to populate:

- Plain-language **PM Summary** (business purpose).
- **QA Focus & Smart Checklist** (edge cases, concurrency, and `0%` coverage impacted paths).
- **Developer Notes** (exact signatures, line numbers, `vscode://file/<abs_path>:<line>` links).

### Step 4: Update Store and Materialize Deliverables

Consult `references/output-schemas.md` and update `.code-atlas/graph.json`, then generate:

1. `.code-atlas/context-slice.json` - Compact ~500-token neighborhood slice for the AI agent's next session.
2. `CODE_ATLAS.md` - Using `assets/code-atlas-template.md`, write the portable Markdown report with Mermaid diagrams.
3. `.code-atlas/atlas.html` - Using `assets/atlas-template.html`, materialize the interactive visual dashboard with `en`/`ar` toggle, C4 Semantic Zoom, Role Lenses (PM/QA/Dev), Drift Radar, and Blast Radius simulator.

## Instant Impact Q&A Mode

When the user asks a targeted question (e.g., "What breaks if I change `TotalAmount`?"), query `.code-atlas/graph.json` directly without re-scanning files, traverse upstream/downstream edges, and return affected features, invisible event links, and untested nodes in under 400 tokens.

## Gotchas

- Never load the full codebase into the prompt when `.code-atlas/graph.json` exists; always operate on `.code-atlas/delta-pending.json` or `.code-atlas/context-slice.json`.
- Always prune deleted files and functions from `graph.json` so stale nodes never pollute blast-radius calculations.
- Never show 500+ raw file nodes in a single flat diagram; default to Bounded Contexts (C4 Level 1) and reveal file/function details on drill-down.
