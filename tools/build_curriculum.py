"""Builds curriculum.json: the ordered list of daily lessons.

Weekly rhythm (by position, starting Day 1):
  Architecture, Go, React, Architecture, Go, React, Review
Run: python3 tools/build_curriculum.py
"""
import json, re, pathlib

ARCH = [
    ("What software architecture is", "Which decisions in a system are expensive to change, and what quality attributes (latency, availability, cost, changeability) drive them?", "Does this change quietly make an expensive-to-change decision?"),
    ("Coupling and cohesion", "What makes two modules coupled, and why does high cohesion make change cheaper?", "One feature that touches many unrelated packages is a coupling smell."),
    ("Layered architecture", "What does each layer (transport, service, data) own, and what may it depend on?", "Handlers that call the database directly, skipping the service layer."),
    ("Hexagonal architecture (ports and adapters)", "Why does the domain sit in the middle with no dependencies on infrastructure?", "Domain packages importing SQL, HTTP or vendor SDK packages."),
    ("Domain-Driven Design essentials", "What are bounded contexts, entities, value objects and aggregates, and why do they matter for boundaries?", "Anemic models with all logic in services; one model shared across contexts."),
    ("Modular monolith vs microservices", "What do you gain and lose by splitting into services? What signals justify a split?", "A new service where a module inside an existing one would do."),
    ("API design and versioning", "What makes an API easy to evolve: resources, idempotency keys, pagination, versioning?", "Breaking response changes, non-idempotent POSTs that clients retry."),
    ("Synchronous vs asynchronous communication", "When should services call each other (REST/gRPC) and when should they publish events?", "Long synchronous call chains where one slow service takes all of them down."),
    ("Message brokers and delivery guarantees", "At-least-once vs exactly-once, partitions and ordering. Why must consumers be idempotent?", "Consumers that break or double-apply on redelivery."),
    ("Distributed data: outbox, sagas, eventual consistency", "How do you keep data consistent across services without distributed transactions?", "Writing to the DB and publishing an event as two separate steps with no outbox."),
    ("Data modeling and schema evolution", "How do expand/contract migrations allow zero-downtime changes?", "Migrations that lock large tables or break the previous app version."),
    ("Caching architecture", "Cache-aside, write-through, TTLs and stampedes. Where can a cache serve wrong data?", "A cache with no invalidation story or TTL reasoning."),
    ("Resilience patterns", "How do timeouts, retries with backoff, circuit breakers and bulkheads stop failures from spreading?", "Outbound calls with no timeout; retries with no backoff or limit."),
    ("Backpressure, queues and rate limiting", "Where should a system slow down or say no, and what happens when it doesn't?", "Unbounded queues, buffers or goroutine spawning per request."),
    ("Scalability and statelessness", "What must be true to scale a service horizontally? Where do pools and databases become the limit?", "In-memory state in a service that runs as several replicas."),
    ("Observability architecture", "What does each of logs, metrics and traces answer, and how are they correlated?", "New code paths with no logs, metrics or trace spans."),
    ("Security architecture", "Authentication vs authorization, trust boundaries, mTLS and zero trust.", "Authorization enforced only in the UI, or missing on one endpoint."),
    ("Multi-tenancy", "Shared tables vs schema-per-tenant vs database-per-tenant: isolation, cost and operations.", "Queries missing the tenant filter."),
    ("Configuration, secrets and feature flags", "Where should config and secrets live, how do they rotate, and how do flags get removed?", "Secrets in code or logs; flags with no removal plan."),
    ("Deployment architecture", "Containers, Kubernetes, and liveness vs readiness vs startup probes.", "Readiness and liveness probes that check the wrong thing."),
    ("Delivery: CI/CD, canary, blue-green, rollback", "How does code get to production safely, and how do you undo it?", "Changes that cannot be rolled back (data migrations, protocol changes)."),
    ("Frontend–backend architecture", "API contracts, Backend for Frontend, realtime channels between a React app and Go services.", "Chatty APIs that need many round trips for one screen."),
    ("IoT and edge architecture", "MQTT, device fleets, and staged OTA rollouts with rollback.", "Device updates with no cohort rollout or recovery path."),
    ("Documenting architecture: C4 and ADRs", "How do C4 diagrams and Architecture Decision Records make a system understandable?", "Significant decisions merged with no ADR or diagram update."),
]

GO = [
    ("How a Go program runs", "What do the compiler, the static binary and the runtime each do when a Go service starts?", "Heavy work in init() or package-level variables."),
    ("Goroutines and the G/M/P scheduler", "Why are goroutines cheap, and what happens when one blocks on I/O?", "Goroutines started with no owner or way to stop them."),
    ("Memory: stack, heap, escape analysis, GC", "When does a value escape to the heap, and what does the GC cost a service?", "Needless pointers and allocations in hot paths."),
    ("Interfaces", "Implicit satisfaction, consumer-defined interfaces, and the nil-interface trap.", "Big interfaces defined next to their implementation; returning a typed nil as error."),
    ("Error handling", "Wrapping with %w, errors.Is/As, sentinel vs typed errors, and how errors change shape across layers.", "Ignored errors, lost context, string-matching on error messages."),
    ("Packages and modules", "What makes a good package boundary? Why no import cycles? What is internal/ for?", "Packages named util/common; exported names that should be internal."),
    ("Channels and CSP", "When is a channel the right tool and when is a mutex simpler?", "Channels used as locks; who closes the channel is unclear."),
    ("sync primitives and the memory model", "Mutex, RWMutex, Once, atomic, and what a data race really is.", "Shared maps or slices written from several goroutines without a lock."),
    ("context", "How cancellation and deadlines flow through a request, and what context values are for.", "context.Background() deep in a call chain; context stored in structs."),
    ("Concurrency patterns", "Worker pools, fan-out/fan-in, pipelines and errgroup.", "Unbounded parallelism; errors from goroutines silently dropped."),
    ("Goroutine lifetimes and leaks", "How do goroutines leak, and how does every goroutine get a clear exit?", "Goroutines blocked forever on a channel nobody reads."),
    ("Generics", "What problems do type parameters solve, and when is an interface or plain code clearer?", "Generic abstractions with only one concrete use."),
    ("net/http server anatomy", "Listener, ServeMux routing patterns, handlers and middleware chains.", "Missing server timeouts; business logic in middleware."),
    ("HTTP clients", "Transport, connection pooling and timeouts. Why is http.DefaultClient risky?", "Clients with no timeout; response bodies not closed."),
    ("Service layout and wiring", "cmd/, internal/, and building dependencies in main() with constructor injection.", "Global state and hidden singletons instead of injected dependencies."),
    ("Data access in Go", "database/sql vs pgx, transactions, and sqlc vs ORM vs raw SQL.", "N+1 queries; transactions not rolled back on error; SQL built with string concat."),
    ("JSON and API boundaries", "Struct tags, validation, and why API DTOs differ from domain types.", "Domain structs exposed directly as API responses."),
    ("Structured logging with slog", "Why structured logs, what to log, and correlating logs with requests.", "Logging secrets or personal data; logs with no request context."),
    ("Testing philosophy in Go", "Table-driven tests, fakes vs mocks, and when integration tests beat unit tests.", "Tests that mock everything and assert implementation details."),
    ("Graceful shutdown and lifecycle", "What must stop, in what order, when the process gets SIGTERM?", "os.Exit or log.Fatal inside library code; no shutdown path for workers."),
    ("Reading performance data", "How to read a pprof flamegraph and a benchmark result.", "Performance claims with no benchmark or profile behind them."),
    ("gRPC and Protocol Buffers", "How protobuf contracts, streaming and deadlines work in Go services.", "Breaking proto field numbers; RPCs with no deadline."),
    ("Reading unusual Go: iterators, reflection, codegen", "How range-over-func iterators, reflect and go generate work, so you can review code that uses them.", "reflect or unsafe used where plain code would do."),
    ("Idiomatic Go checklist", "What does idiomatic Go look like across everything learned so far?", "Code that reads like Java or JavaScript written in Go syntax."),
]

REACT = [
    ("UI = f(state): render, reconcile, commit", "What happens between a state change and pixels on the screen?", "Code that mutates state or the DOM directly instead of re-rendering."),
    ("Component trees and one-way data flow", "Where does each piece of data come from, and how does it flow down?", "Props drilled through many layers that don't use them."),
    ("Kinds of state", "Local, lifted, global, server and URL state: which is which?", "Server data copied into local state; filters that should live in the URL."),
    ("Keys and identity", "How React uses keys to match elements, and how keys reset state.", "Index keys on lists that reorder or filter."),
    ("Effects", "Effects synchronize with the outside world. When don't you need one?", "useEffect for derived data or to respond to events."),
    ("Hooks and custom hooks", "Why the rules of hooks exist, and how custom hooks share logic.", "Hooks called conditionally; custom hooks that hide too much."),
    ("Composition patterns", "Children, slots, compound and headless components vs boolean props.", "Components with many boolean props controlling layout."),
    ("Context", "What context is for, and what it costs in re-renders.", "One giant context holding unrelated values."),
    ("Re-renders, memoization and the React Compiler", "Why components re-render and what memo/useMemo/useCallback and the Compiler change.", "Memoization everywhere with no measured problem."),
    ("Server state and data fetching", "Why server data is a cache (TanStack Query), with stale-while-revalidate and invalidation.", "Fetching in useEffect with no loading, error or race handling."),
    ("Suspense and error boundaries", "How loading and error states are designed as part of the layout.", "One spinner for the whole page; no error boundary at all."),
    ("Forms and Actions", "Controlled vs uncontrolled, useActionState, useFormStatus and useOptimistic.", "Validation only on the client; optimistic UI with no rollback."),
    ("Rendering strategies", "CSR, SSR, SSG, ISR and streaming: trade-offs for speed, SEO and cost.", "Client-side rendering for content that needs SEO or fast first paint."),
    ("React Server Components", "What runs on the server, what ships to the browser, and the 'use client' boundary.", "'use client' at the top of the tree making everything client-side."),
    ("Next.js App Router architecture", "Layouts, nested routes, loading and error files, server functions.", "Data fetched on the client that could be fetched on the server."),
    ("Routing and code splitting", "How routes map to bundles and what users download.", "Heavy libraries imported on every page."),
    ("State management landscape", "Context, Redux, Zustand, Jotai, signals: what each solves and when you need none.", "A global store for state used by one component."),
    ("Project structure", "Feature-based folders vs type-based folders, and colocation.", "Shared folders full of feature-specific code."),
    ("TypeScript in React", "Typing props, children, events, discriminated unions and generic components.", "any, broad optional props, and type assertions hiding bugs."),
    ("Styling and design systems", "Tailwind vs CSS modules vs CSS-in-JS, tokens and component layers.", "One-off styles and colors instead of tokens."),
    ("Accessibility", "Semantic HTML, focus management and ARIA patterns.", "Clickable divs; modals that trap no focus; missing labels."),
    ("Auth in the browser", "Cookies vs tokens, OAuth with PKCE, CSRF, and how React talks to a Go API securely.", "Tokens in localStorage; auth checks only in the frontend."),
    ("Testing strategy", "React Testing Library, MSW and Playwright: what to test at each level.", "Tests tied to implementation details or snapshot-only tests."),
    ("Performance and Core Web Vitals", "What LCP, INP and CLS measure and which architecture choices affect them.", "Layout shift from late-loading content; long tasks on input."),
]

REVIEWS = [
    ("Week 1 review: foundations", "Ask AI for a small Go service plus a React page. Review it for layering, goroutine lifetimes and where state lives."),
    ("Week 2 review: boundaries", "Review a real PR from your team. Comment only on boundaries, interfaces, errors and data flow."),
    ("Week 3 review: domain and concurrency", "Ask AI for one feature in layered and in hexagonal style. Which would you approve, and why?"),
    ("Week 4 review: service splits and context", "Review AI-written code that calls another service. Check timeouts, context use and whether a split is justified."),
    ("Week 5 review: messaging", "Review an AI-written event consumer. Is it idempotent? What happens on redelivery or a crash mid-way?"),
    ("Week 6 review: data", "Review AI-written repository and migration code. Check transactions, N+1 queries and unsafe migrations."),
    ("Week 7 review: resilience", "Review one real service of yours for missing timeouts, unbounded work and shutdown handling."),
    ("Week 8 review: scaling and rendering", "Review a React app plus API for state placement, statelessness and rendering strategy."),
    ("Week 9 review: observability and security", "Review a PR for telemetry and authorization. Could you debug an outage with it? Is every path authorized?"),
    ("Week 10 review: tenancy and config", "Review AI-generated multi-tenant code for tenant leaks, secret handling and flag hygiene."),
    ("Week 11 review: delivery", "Review a Dockerfile, CI pipeline and Kubernetes manifests: probes, secrets, rollback path."),
    ("Week 12 review: the whole picture", "Review a large AI-generated feature end to end with your own checklist. Draw its C4 context and container diagrams."),
]


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:60].rstrip("-")


def main():
    order = ["architecture", "go", "react", "architecture", "go", "react", "review"]
    src = {"architecture": ARCH, "go": GO, "react": REACT}
    idx = {"architecture": 0, "go": 0, "react": 0}
    lessons = []
    for week in range(12):
        for slot, track in enumerate(order):
            day = week * 7 + slot + 1
            if track == "review":
                title, task = REVIEWS[week]
                lessons.append({"day": day, "week": week + 1, "track": "review", "trackIndex": week + 1,
                                "title": title, "question": task, "reviewFocus": "",
                                "path": f"reviews/week-{week + 1:02d}.md"})
                continue
            title, q, rv = src[track][idx[track]]
            idx[track] += 1
            n = idx[track]
            lessons.append({"day": day, "week": week + 1, "track": track, "trackIndex": n,
                            "title": title, "question": q, "reviewFocus": rv,
                            "path": f"{track}/{n:02d}-{slug(title)}.md"})
    root = pathlib.Path(__file__).resolve().parent.parent
    (root / "curriculum.json").write_text(json.dumps({"startDate": "2026-12-30", "lessons": lessons}, indent=2) + "\n")
    print(len(lessons), "lessons")


if __name__ == "__main__":
    main()
