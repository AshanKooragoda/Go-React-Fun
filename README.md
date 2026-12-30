# Go-React-Fun

Daily concept notes for understanding **software architecture**, **Go** and **React** well enough to review code with confidence, including code written by AI.

One lesson a day, in order. The weekly rhythm is Architecture → Go → React → Architecture → Go → React → Review. Each note explains the concept, shows a diagram, and ends with what to look for in code review.

## Progress

| Track | Done | |
|---|---|---|
| Architecture | 1 / 24 | `█░░░░░░░░░░░░░░░░░░░` |
| Go | 0 / 24 | `░░░░░░░░░░░░░░░░░░░░` |
| React | 0 / 24 | `░░░░░░░░░░░░░░░░░░░░` |
| Review | 0 / 12 | `░░░░░░░░░░░░░░░░░░░░` |
| **All** | **1 / 84** | `░░░░░░░░░░░░░░░░░░░░` |

**Next up:** Day 2 · Go · How a Go program runs

## Review checklist

Everything learned so far, as things to check in a code review. It grows by one line per lesson.

- [ ] **What software architecture is** (Architecture): Does this change quietly make an expensive-to-change decision?

## All lessons in order


### Week 1

| Day | Track | Lesson | |
|---|---|---|---|
| 1 | Architecture | [What software architecture is](architecture/01-what-software-architecture-is.md) | ✅ |
| 2 | Go | How a Go program runs |  |
| 3 | React | UI = f(state): render, reconcile, commit |  |
| 4 | Architecture | Coupling and cohesion |  |
| 5 | Go | Goroutines and the G/M/P scheduler |  |
| 6 | React | Component trees and one-way data flow |  |
| 7 | Review | Week 1 review: foundations |  |

### Week 2

| Day | Track | Lesson | |
|---|---|---|---|
| 8 | Architecture | Layered architecture |  |
| 9 | Go | Memory: stack, heap, escape analysis, GC |  |
| 10 | React | Kinds of state |  |
| 11 | Architecture | Hexagonal architecture (ports and adapters) |  |
| 12 | Go | Interfaces |  |
| 13 | React | Keys and identity |  |
| 14 | Review | Week 2 review: boundaries |  |

### Week 3

| Day | Track | Lesson | |
|---|---|---|---|
| 15 | Architecture | Domain-Driven Design essentials |  |
| 16 | Go | Error handling |  |
| 17 | React | Effects |  |
| 18 | Architecture | Modular monolith vs microservices |  |
| 19 | Go | Packages and modules |  |
| 20 | React | Hooks and custom hooks |  |
| 21 | Review | Week 3 review: domain and concurrency |  |

### Week 4

| Day | Track | Lesson | |
|---|---|---|---|
| 22 | Architecture | API design and versioning |  |
| 23 | Go | Channels and CSP |  |
| 24 | React | Composition patterns |  |
| 25 | Architecture | Synchronous vs asynchronous communication |  |
| 26 | Go | sync primitives and the memory model |  |
| 27 | React | Context |  |
| 28 | Review | Week 4 review: service splits and context |  |

### Week 5

| Day | Track | Lesson | |
|---|---|---|---|
| 29 | Architecture | Message brokers and delivery guarantees |  |
| 30 | Go | context |  |
| 31 | React | Re-renders, memoization and the React Compiler |  |
| 32 | Architecture | Distributed data: outbox, sagas, eventual consistency |  |
| 33 | Go | Concurrency patterns |  |
| 34 | React | Server state and data fetching |  |
| 35 | Review | Week 5 review: messaging |  |

### Week 6

| Day | Track | Lesson | |
|---|---|---|---|
| 36 | Architecture | Data modeling and schema evolution |  |
| 37 | Go | Goroutine lifetimes and leaks |  |
| 38 | React | Suspense and error boundaries |  |
| 39 | Architecture | Caching architecture |  |
| 40 | Go | Generics |  |
| 41 | React | Forms and Actions |  |
| 42 | Review | Week 6 review: data |  |

### Week 7

| Day | Track | Lesson | |
|---|---|---|---|
| 43 | Architecture | Resilience patterns |  |
| 44 | Go | net/http server anatomy |  |
| 45 | React | Rendering strategies |  |
| 46 | Architecture | Backpressure, queues and rate limiting |  |
| 47 | Go | HTTP clients |  |
| 48 | React | React Server Components |  |
| 49 | Review | Week 7 review: resilience |  |

### Week 8

| Day | Track | Lesson | |
|---|---|---|---|
| 50 | Architecture | Scalability and statelessness |  |
| 51 | Go | Service layout and wiring |  |
| 52 | React | Next.js App Router architecture |  |
| 53 | Architecture | Observability architecture |  |
| 54 | Go | Data access in Go |  |
| 55 | React | Routing and code splitting |  |
| 56 | Review | Week 8 review: scaling and rendering |  |

### Week 9

| Day | Track | Lesson | |
|---|---|---|---|
| 57 | Architecture | Security architecture |  |
| 58 | Go | JSON and API boundaries |  |
| 59 | React | State management landscape |  |
| 60 | Architecture | Multi-tenancy |  |
| 61 | Go | Structured logging with slog |  |
| 62 | React | Project structure |  |
| 63 | Review | Week 9 review: observability and security |  |

### Week 10

| Day | Track | Lesson | |
|---|---|---|---|
| 64 | Architecture | Configuration, secrets and feature flags |  |
| 65 | Go | Testing philosophy in Go |  |
| 66 | React | TypeScript in React |  |
| 67 | Architecture | Deployment architecture |  |
| 68 | Go | Graceful shutdown and lifecycle |  |
| 69 | React | Styling and design systems |  |
| 70 | Review | Week 10 review: tenancy and config |  |

### Week 11

| Day | Track | Lesson | |
|---|---|---|---|
| 71 | Architecture | Delivery: CI/CD, canary, blue-green, rollback |  |
| 72 | Go | Reading performance data |  |
| 73 | React | Accessibility |  |
| 74 | Architecture | Frontend–backend architecture |  |
| 75 | Go | gRPC and Protocol Buffers |  |
| 76 | React | Auth in the browser |  |
| 77 | Review | Week 11 review: delivery |  |

### Week 12

| Day | Track | Lesson | |
|---|---|---|---|
| 78 | Architecture | IoT and edge architecture |  |
| 79 | Go | Reading unusual Go: iterators, reflection, codegen |  |
| 80 | React | Testing strategy |  |
| 81 | Architecture | Documenting architecture: C4 and ADRs |  |
| 82 | Go | Idiomatic Go checklist |  |
| 83 | React | Performance and Core Web Vitals |  |
| 84 | Review | Week 12 review: the whole picture |  |

