# Code Atlas (`code-atlas`)

[English](README.md) | [العربية](README.ar.md)

**Living, Incremental, Token-Efficient Codebase Intelligence for AI-Assisted Engineering Teams.**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.9+ | Node 18+](https://img.shields.io/badge/Runtime-Python%203.9%2B%20%7C%20Node%2018%2B-3776AB.svg)](scripts/scan_delta.py)
[![Languages: EN / AR](https://img.shields.io/badge/Languages-EN%20%7C%20AR-10B981.svg)](#language-support)

In the era of AI coding agents, code is written faster than humans can review it. Developers lose track of hidden dependencies, QA engineers don't know what actually needs regression testing, and Project Managers can't see how business features map to code.

**Code Atlas** solves this by maintaining an incremental, self-updating knowledge graph (`.code-atlas/graph.json`) that maps features, functions, microservices, invisible event links, test coverage, and architectural drift—while reducing AI context token usage by **90% to 97%**.

---

## How It Works (3-Layer Hybrid Engine)

1. **Zero-Token Local Scanner (`scripts/scan_delta.py` or `scripts/scan_delta.mjs`):** Computes `SHA-256` file hashes, detects added/modified/deleted files, extracts function signatures, line numbers, imports, and event-bus links locally without burning LLM tokens. Works with **Python 3**, **Node.js**, or **Git-native fallback** if neither runtime is installed.
2. **Incremental Graph Store (`.code-atlas/graph.json`):** Merges only the delta into the persistent graph and prunes deleted symbols.
3. **Multi-Role Deliverables:** Generates a portable `CODE_ATLAS.md` (with Mermaid diagrams), an interactive zero-server `.code-atlas/atlas.html` dashboard, and a ~500-token `.code-atlas/context-slice.json` for your AI coding agent.

---

## Repository Structure

```text
code-atlas/
├── SKILL.md                           # AI Agent Skill definition & workflow
├── README.md                          # English documentation (GitHub default)
├── README.ar.md                       # Arabic documentation
├── LICENSE                            # MIT License
├── .gitignore
├── scripts/
│   ├── scan_delta.py                  # Incremental delta scanner (Python 3, zero deps)
│   ├── scan_delta.mjs                 # Incremental delta scanner (Node.js 18+, zero deps)
│   └── install_hooks.sh               # Installs Git post-commit auto-update hook
├── references/
│   ├── framework-adapters.md          # Rules for ABP/.NET, Next.js, Angular, Go, Kafka
│   ├── output-schemas.md              # JSON schemas for graph.json & context-slice.json
│   └── ci-pr-workflow.yml             # GitHub Actions workflow for automated PR comments
└── assets/
    ├── atlas-template.html            # Interactive C4/Role/Drift dashboard template
    └── code-atlas-template.md         # Portable CODE_ATLAS.md template
```

---

## Supported Stacks & Invisible Edge Detection

- **ABP Framework & ASP.NET Core:** `Controller` -> `AppService` -> `DomainService` -> `IRepository` -> `DbContext`, plus `DistributedEventBus` (`*Eto`) and `MediatR`. Detects cross-module `DbContext` drift.
- **Next.js (App Router):** Server vs `'use client'` boundaries, `Server Actions`, `app/api/`, `Middleware`, and `Prisma` / `Drizzle`.
- **Angular:** `@Injectable()` / `inject()` DI trees, lazy routes, `Signals` / `NgRx` stores, and `HttpClient` drift.
- **Monorepos & Microservices (Go, Python, Protobuf, Kafka):** Links `.proto` / OpenAPI contracts and message topics across services.

---

## Quick Start

### 1. Install into Your AI Agent

Copy `code-atlas/` into your agent's skills directory:

```bash
cp -r code-atlas ~/.claude/skills/code-atlas
# or inside a project:
cp -r code-atlas .cursor/skills/code-atlas
```

### 2. Run the Local Delta Scanner (Python or Node.js)

```bash
# Using Python 3:
python3 scripts/scan_delta.py --root /path/to/your/project

# Or using Node.js 18+ (if Python is not installed):
node scripts/scan_delta.mjs --root /path/to/your/project
```

### 3. Enable Zero-Friction Git & PR Automation (Optional)

```bash
# Auto-update .code-atlas/ after every local commit:
bash scripts/install_hooks.sh

# Or copy references/ci-pr-workflow.yml to .github/workflows/code-atlas-pr.yml
```

### 4. Language Support (`en` / `ar`)

Trigger the skill in English or Arabic (or pass `lang: en` / `lang: ar`):

- *"Update Code Atlas and show me what changed, its blast radius, and QA checklist (`lang: en`)."*
- *"حدّث خريطة الكود واعرض لي ما تغيّر في هذه الجلسة ونطاق التأثير وقائمة الاختبار (`lang: ar`)."*

---

## License

MIT License — see [LICENSE](LICENSE).
