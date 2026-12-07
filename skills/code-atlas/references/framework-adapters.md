# Framework adapters: what the scanner detects, and what the agent should check by hand

The scanner is regex-based and deterministic. It is fast and dependency-free, not a compiler. Treat edges as
strong hints and verify by reading the file when a decision depends on it.

| Stack | Detected automatically | Agent checks by reading code |
| --- | --- | --- |
| ABP / ASP.NET Core (`.cs`) | `framework=abp/aspnet/dotnet`; `ref` edges to types declared in other files; `PublishAsync(new XEto)` → `IDistributedEventHandler<XEto>` / `ILocalEventHandler<X>`; MediatR `INotificationHandler<X>`/`IRequestHandler<X>`; MassTransit `IConsumer<X>`; drift `layer-bypass` (AppService/Controller holds a `DbContext`) | Cross-module DbContext use, controllers injecting `IRepository` directly, permission attributes |
| Next.js (`.ts/.tsx`) | `framework=nextjs` (imports `next/*` or `'use client'/'use server'`); relative and `tsconfig` path-alias edges; drift `client-imports-server-only` (`fs`, `prisma`, `drizzle-orm`, `server-only`, …) | Server Actions exposed to clients, secrets in `NEXT_PUBLIC_*`, route handlers in `app/api/**/route.ts` |
| Angular (`.ts`) | `framework=angular` (imports `@angular/*`); drift `component-uses-httpclient` | Lazy routes, interceptors, Signals/NgRx stores |
| React / Node servers | `framework=react` / `node-server` (express, fastify, NestJS) | Route registration, middleware order |
| Python | Modules, relative imports, `src/` layout; `def`/`class` symbols | Dynamic imports, Django/FastAPI routing |
| Go | Package edges for imports under the `go.mod` module; `Topic: "x"` publishers | Interfaces satisfied implicitly |
| Protobuf | `message/service/enum/rpc` symbols; `import "x.proto"` edges | Generated stubs in other languages |
| Events (any language) | `emit/publish/produce/send('x')` → `.on/.subscribe/.consume('x')` | Topics built from variables |

## Adding a rule

Add the pattern to **both** `scripts/atlas.py` and `scripts/atlas.mjs`, add a fixture under `tests/fixtures/`, and
the parity test will fail until the two scanners agree.
