# Go-React-Fun

Daily reading on the way to becoming a **Software Architect**. Every day has **3 articles**: one general software architecture article (the main track, not tied to any language), one Go article and one React article. The three are independent of each other.

➡️ **My goal and progress in simple steps: [GOAL.md](GOAL.md)**

## Progress

`█░░░░░░░░░░░░░░░░░░░` **4 / 60 days**

**Current step:** 1. Think like an architect  
**Next day:** Day 5: Modularity and boundaries · Small, consumer-defined interfaces · Keys and identity

## Today's reading (Day 4)

1. **Architecture:** [Coupling and cohesion at system level](architecture/04-coupling-and-cohesion-at-system-level.md)
1. **Go:** [Interfaces: implicit satisfaction](go/04-interfaces-implicit-satisfaction.md)
1. **React:** [Kinds of state](react/04-kinds-of-state.md)

## All days in order


### Step 1: Think like an architect

| Day | Architecture | Go | React | |
|---|---|---|---|---|
| 1 | [What software architecture is](architecture/01-what-software-architecture-is.md) | [How a Go program runs](go/01-how-a-go-program-runs.md) | [UI = f(state): render, reconcile, commit](react/01-ui-f-state-render-reconcile-commit.md) | ✅ |
| 2 | [Architecture characteristics (quality attributes)](architecture/02-architecture-characteristics-quality-attributes.md) | [Goroutines and the G/M/P scheduler](go/02-goroutines-and-the-g-m-p-scheduler.md) | [Component trees and one-way data flow](react/02-component-trees-and-one-way-data-flow.md) | ✅ |
| 3 | [Trade-off analysis](architecture/03-trade-off-analysis.md) | [Memory: stack, heap, escape analysis, GC](go/03-memory-stack-heap-escape-analysis-gc.md) | [What JSX really is](react/03-what-jsx-really-is.md) | ✅ |
| 4 | [Coupling and cohesion at system level](architecture/04-coupling-and-cohesion-at-system-level.md) | [Interfaces: implicit satisfaction](go/04-interfaces-implicit-satisfaction.md) | [Kinds of state](react/04-kinds-of-state.md) | ✅ |
| 5 | Modularity and boundaries | Small, consumer-defined interfaces | Keys and identity |  |
| 6 | SOLID at architecture scale | Composition and embedding | Effects: synchronizing with the outside world |  |
| 7 | C4 model: describing architecture | Error handling and wrapping | Rules of hooks and custom hooks |  |
| 8 | Architecture Decision Records | Error design across layers | Refs and escape hatches |  |

### Step 2: Know the architecture styles

| Day | Architecture | Go | React | |
|---|---|---|---|---|
| 9 | Layered architecture | Packages: boundaries and naming | Composition over configuration |  |
| 10 | Modular monolith | Modules, versioning and internal/ | Compound components |  |
| 11 | Hexagonal architecture (ports and adapters) | Project layout | Headless components |  |
| 12 | Clean and Onion architecture | Dependency injection and wiring in main | Context |  |
| 13 | Microkernel (plug-in) architecture | Functional options and configuration | Reducers and state machines |  |
| 14 | Pipeline (pipes and filters) architecture | Channels and CSP | Re-renders and memoization |  |
| 15 | Service-based architecture | Mutexes, atomics and the memory model | The React Compiler |  |
| 16 | Microservices architecture | context | Server state vs client state |  |
| 17 | Event-driven architecture | Worker pools and pipelines | TanStack Query caching model |  |
| 18 | Space-based and serverless architectures | errgroup and structured concurrency | Suspense |  |

### Step 3: Model the domain

| Day | Architecture | Go | React | |
|---|---|---|---|---|
| 19 | Domain-Driven Design: why it exists | Goroutine leaks and lifetimes | Error boundaries |  |
| 20 | Bounded contexts | Generics: when they help | Forms: controlled vs uncontrolled |  |
| 21 | Context mapping | net/http server anatomy | Actions and useActionState |  |
| 22 | Anti-corruption layer | The middleware pattern | Optimistic UI with useOptimistic |  |
| 23 | Entities, value objects and aggregates | HTTP clients and timeouts | Transitions and concurrent rendering |  |
| 24 | Domain events | REST API design in Go | Rendering strategies: CSR, SSR, SSG, streaming |  |
| 25 | Event storming | JSON, DTOs and domain types | React Server Components |  |
| 26 | CQRS | Validation at the boundaries | The 'use client' boundary |  |

### Step 4: Connect systems

| Day | Architecture | Go | React | |
|---|---|---|---|---|
| 27 | Synchronous vs asynchronous communication | database/sql and pgx | Next.js App Router architecture |  |
| 28 | API design and versioning | Repository pattern in Go | Server functions and caching |  |
| 29 | API gateway pattern | Transactions across layers | Routing and nested layouts |  |
| 30 | Backend for Frontend (BFF) | sqlc vs ORM vs raw SQL | Code splitting and lazy loading |  |
| 31 | Messaging: queues and publish/subscribe | Database migrations in Go | State management landscape |  |
| 32 | Idempotent consumers | io.Reader and io.Writer composition | URL as state |  |
| 33 | Transactional outbox | Iterators: range-over-func | Frontend project structure |  |
| 34 | Saga pattern | Reflection and struct tags | Portals, modals and focus |  |
| 35 | Event sourcing | Code generation with go generate | Typed API clients from OpenAPI |  |
| 36 | Service mesh and sidecar | gRPC and Protocol Buffers | useSyncExternalStore |  |

### Step 5: Own the data

| Day | Architecture | Go | React | |
|---|---|---|---|---|
| 37 | Database per service vs shared database | Messaging clients in Go: NATS and Kafka | TypeScript patterns in React |  |
| 38 | CAP and PACELC | Time in Go: timers, tickers and monotonic clocks | Discriminated unions for UI states |  |
| 39 | Consistency models | embed and static assets | Design systems |  |
| 40 | Replication and read replicas | Caching in Go: in-process, Redis, singleflight | Styling architecture |  |
| 41 | Partitioning and sharding | Retries with backoff and jitter in Go | Accessibility as architecture |  |
| 42 | Caching patterns | Circuit breakers and rate limiting in Go | Auth in the browser |  |
| 43 | Schema evolution and zero-downtime migrations | Graceful shutdown | Frontend security: XSS and CSP |  |
| 44 | Read models and materialized views | Health checks and readiness in Go | Realtime UIs: WebSockets and SSE |  |

### Step 6: Design for failure and scale

| Day | Architecture | Go | React | |
|---|---|---|---|---|
| 45 | Timeouts, retries and backoff | Structured logging with slog | Offline-first and local-first |  |
| 46 | Circuit breaker | Metrics and tracing with OpenTelemetry | Error handling and monitoring |  |
| 47 | Bulkhead | Configuration and secrets in Go | Feature flags in the frontend |  |
| 48 | Rate limiting and backpressure | Testing philosophy: table-driven tests | Frontend testing strategy |  |
| 49 | Load balancing and horizontal scaling | Fakes vs mocks | React Testing Library |  |
| 50 | Observability as architecture | Integration tests with testcontainers | Mock Service Worker |  |
| 51 | Health checks and self-healing | Testing concurrent code with synctest | End-to-end tests with Playwright |  |
| 52 | Chaos engineering and resilience testing | Reading pprof profiles | Core Web Vitals |  |

### Step 7: Secure, deploy and evolve

| Day | Architecture | Go | React | |
|---|---|---|---|---|
| 53 | Security architecture and zero trust | Benchmarks and performance claims | Bundle analysis |  |
| 54 | Identity: OAuth 2 and OpenID Connect | Security in Go services | Large lists and virtualization |  |
| 55 | Multi-tenancy patterns | Authentication middleware in Go | Micro-frontends |  |
| 56 | Deployment patterns: blue-green and canary | Multi-tenancy in Go services | Monorepos for frontend and backend |  |
| 57 | Feature flags as architecture | Building and containerizing Go | Build tooling: what Vite does |  |
| 58 | Strangler fig pattern | Static analysis: go vet, staticcheck and custom analyzers | Internationalization and theming |  |

### Step 8: Lead as an architect

| Day | Architecture | Go | React | |
|---|---|---|---|---|
| 59 | Fitness functions and evolutionary architecture | Reading a large Go codebase | Reading a large React codebase |  |
| 60 | Architecture reviews and leading decisions | Idiomatic Go review checklist | React review checklist |  |

---
How articles are written: [LESSON_GUIDE.md](LESSON_GUIDE.md)

