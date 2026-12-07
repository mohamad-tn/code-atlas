# Framework Adapters & Drift Detection Rules

Use these adapter rules during Step 2 of `SKILL.md` to extract explicit and implicit ("invisible") edges and detect architectural drift.

## 1. ABP Framework & ASP.NET Core (`.cs`)

- **Layer Chain:** `Controller` / `Dynamic API` -> `I*AppService` -> `*AppService` -> `*Manager` (`DomainService`) -> `IRepository<T>` -> `DbContext`.
- **Invisible Edges:**
  - `IDistributedEventBus.PublishAsync(new *Eto(...))` -> link producer node to every class implementing `IDistributedEventHandler<*Eto>`.
  - `ILocalEventBus.PublishAsync(...)` -> link to `ILocalEventHandler<T>`.
  - `IMediator.Send(...)` / `Publish(...)` -> link to `IRequestHandler<,>` / `INotificationHandler<>`.
- **Architectural Drift Rules:**
  - Flag if an `*AppService` or `Controller` in Module A injects `*DbContext` from Module B (must use Module B's `I*AppService` contract or EventBus).
  - Flag if a `Controller` directly injects `IRepository` or `DbContext` bypassing `AppService`.

## 2. Next.js App Router (`.ts`, `.tsx`)

- **Boundaries:** Tag `'use client'` files as Client Components; tag `app/**/page.tsx` and `layout.tsx` without `'use client'` as React Server Components (RSC).
- **Entry Points & Data:** Map `'use server'` functions (`Server Actions`), `app/api/**/route.ts`, `middleware.ts`, and `prisma.*` / `db.*` calls.
- **Architectural Drift Rules:**
  - Flag if a `'use client'` component imports server-only DB clients (`prisma`, `drizzle`, `fs`) or secret environment variables.

## 3. Angular (`.ts`)

- **DI & State:** Map `@Injectable()` services, `inject(...)` calls, `loadChildren` / `loadComponent` lazy routes, `HttpInterceptor`, and `Signals` / `NgRx` stores.
- **Architectural Drift Rules:**
  - Flag if a `*.component.ts` injects `HttpClient` directly instead of delegating to a `*Service` or `*Store`.

## 4. Microservices & Monorepos (Go, Python, Protobuf, Kafka)

- **Contracts:** Parse `.proto` (`message`, `service`, `rpc`) and `openapi.yaml` / `swagger.json` schemas as first-class `contract` nodes; link every producer and consumer.
- **Message Brokers:** Match topic/event names across `kafka`, `rabbitmq`, `MassTransit`, and `CAP` publishers/subscribers.
