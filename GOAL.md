# My goal: become a Software Architect

Eight steps on the architecture track. Each step has general software architecture articles to read and one practice task to do on a real system. Tick the practice task yourself by changing `[ ]` to `[x]`.

## Step 1: Think like an architect  ·  👉 Now

Architects make expensive-to-change decisions on purpose, based on trade-offs.

`█████░░░░░` 4 / 8 days · Days 1–8

- [x] Day 1: [What software architecture is](architecture/01-what-software-architecture-is.md)
- [x] Day 2: [Architecture characteristics (quality attributes)](architecture/02-architecture-characteristics-quality-attributes.md)
- [x] Day 3: [Trade-off analysis](architecture/03-trade-off-analysis.md)
- [x] Day 4: [Coupling and cohesion at system level](architecture/04-coupling-and-cohesion-at-system-level.md)
- [ ] Day 5: Modularity and boundaries
- [ ] Day 6: SOLID at architecture scale
- [ ] Day 7: C4 model: describing architecture
- [ ] Day 8: Architecture Decision Records
- [ ] **Practice:** Draw a C4 context and container diagram of one system you work on, and write one ADR for a decision it already made.

## Step 2: Know the architecture styles  ·  Not started

Every system has a style; knowing them lets you name what you see and pick on purpose.

`░░░░░░░░░░` 0 / 10 days · Days 9–18

- [ ] Day 9: Layered architecture
- [ ] Day 10: Modular monolith
- [ ] Day 11: Hexagonal architecture (ports and adapters)
- [ ] Day 12: Clean and Onion architecture
- [ ] Day 13: Microkernel (plug-in) architecture
- [ ] Day 14: Pipeline (pipes and filters) architecture
- [ ] Day 15: Service-based architecture
- [ ] Day 16: Microservices architecture
- [ ] Day 17: Event-driven architecture
- [ ] Day 18: Space-based and serverless architectures
- [ ] **Practice:** For two systems you know, name their architecture style and list 3 strengths and 3 pains each.

## Step 3: Model the domain  ·  Not started

Good boundaries come from the business domain, not from technical layers.

`░░░░░░░░░░` 0 / 8 days · Days 19–26

- [ ] Day 19: Domain-Driven Design: why it exists
- [ ] Day 20: Bounded contexts
- [ ] Day 21: Context mapping
- [ ] Day 22: Anti-corruption layer
- [ ] Day 23: Entities, value objects and aggregates
- [ ] Day 24: Domain events
- [ ] Day 25: Event storming
- [ ] Day 26: CQRS
- [ ] **Practice:** Run a mini event-storming on paper for one feature you own and mark the bounded contexts.

## Step 4: Connect systems  ·  Not started

Most production pain lives between services, not inside them.

`░░░░░░░░░░` 0 / 10 days · Days 27–36

- [ ] Day 27: Synchronous vs asynchronous communication
- [ ] Day 28: API design and versioning
- [ ] Day 29: API gateway pattern
- [ ] Day 30: Backend for Frontend (BFF)
- [ ] Day 31: Messaging: queues and publish/subscribe
- [ ] Day 32: Idempotent consumers
- [ ] Day 33: Transactional outbox
- [ ] Day 34: Saga pattern
- [ ] Day 35: Event sourcing
- [ ] Day 36: Service mesh and sidecar
- [ ] **Practice:** Diagram every integration of one of your systems and label each sync or async, and what happens when it fails.

## Step 5: Own the data  ·  Not started

Data outlives code. Data decisions are the most expensive to undo.

`░░░░░░░░░░` 0 / 8 days · Days 37–44

- [ ] Day 37: Database per service vs shared database
- [ ] Day 38: CAP and PACELC
- [ ] Day 39: Consistency models
- [ ] Day 40: Replication and read replicas
- [ ] Day 41: Partitioning and sharding
- [ ] Day 42: Caching patterns
- [ ] Day 43: Schema evolution and zero-downtime migrations
- [ ] Day 44: Read models and materialized views
- [ ] **Practice:** List which service owns each important table in one system; find one place where ownership is unclear.

## Step 6: Design for failure and scale  ·  Not started

Everything fails; architects decide how it fails.

`░░░░░░░░░░` 0 / 8 days · Days 45–52

- [ ] Day 45: Timeouts, retries and backoff
- [ ] Day 46: Circuit breaker
- [ ] Day 47: Bulkhead
- [ ] Day 48: Rate limiting and backpressure
- [ ] Day 49: Load balancing and horizontal scaling
- [ ] Day 50: Observability as architecture
- [ ] Day 51: Health checks and self-healing
- [ ] Day 52: Chaos engineering and resilience testing
- [ ] **Practice:** Write the failure modes of one real request path and how each is handled today.

## Step 7: Secure, deploy and evolve  ·  Not started

Architecture keeps changing; safe change is a design goal.

`░░░░░░░░░░` 0 / 6 days · Days 53–58

- [ ] Day 53: Security architecture and zero trust
- [ ] Day 54: Identity: OAuth 2 and OpenID Connect
- [ ] Day 55: Multi-tenancy patterns
- [ ] Day 56: Deployment patterns: blue-green and canary
- [ ] Day 57: Feature flags as architecture
- [ ] Day 58: Strangler fig pattern
- [ ] **Practice:** Sketch a strangler-fig plan for the part of your system you would most like to replace.

## Step 8: Lead as an architect  ·  Not started

An architect's output is good decisions made by the whole team.

`░░░░░░░░░░` 0 / 2 days · Days 59–60

- [ ] Day 59: Fitness functions and evolutionary architecture
- [ ] Day 60: Architecture reviews and leading decisions
- [ ] **Practice:** Run (or shadow) one design review using fitness functions and an ADR.

## After the 60 days

- Keep writing ADRs for real decisions at work.
- Volunteer to lead one design review a month.
- Do architecture katas (practice designing a system from a short brief) with colleagues.
- Read *Fundamentals of Software Architecture* and *Software Architecture: The Hard Parts* (Richards & Ford) cover to cover.

