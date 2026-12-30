# Day 1 · Architecture 1 · What software architecture is

> **Question for today:** Which decisions in a system are expensive to change, and what quality attributes (latency, availability, cost, changeability) drive them?

## In one paragraph

Software architecture is the set of decisions about a system that are **expensive to change later**. Function names, loop styles and most library choices are cheap to change. Where data lives, how services talk to each other, where the boundaries between modules sit, and what the API contract with clients looks like are expensive. Architecture exists to make those expensive decisions deliberately, based on the **quality attributes** the system needs (how fast, how available, how secure, how cheap, how easy to change), instead of letting them happen by accident in a pull request.

## The concept

### Architecture is about cost of change, not about diagrams

A useful working definition (popularised by Martin Fowler and Ralph Johnson): architecture is *"the decisions you wish you could get right early"*, because reversing them later costs a lot. Diagrams are just a way to communicate those decisions.

You can sort any decision by how hard it is to undo:

| Cheap to change (code level) | Expensive to change (architecture level) |
|---|---|
| Variable and function names | Database choice and schema shape |
| A loop vs a `slices` helper | Sync HTTP calls vs async events between services |
| Which logging call to use | Module/service boundaries and who owns which data |
| Internal struct layout | Public API contracts (REST, gRPC, protobuf field numbers) |
| React component internals | Rendering strategy (client-side vs server-side) |
| | Auth model, tenancy model, deployment model |

The right-hand column is what a reviewer must notice, because a single PR can quietly lock it in.

### Quality attributes drive the decisions

You don't choose architecture by taste. You choose it by asking which qualities matter most for *this* system:

- **Performance / latency**: how fast must a request complete? (p50, p99)
- **Availability**: how much downtime is acceptable? (99.9% ≈ 8.8 h/year; 99.99% ≈ 53 min/year)
- **Scalability**: how does it behave at 10× load?
- **Changeability / maintainability**: how cheaply can the team add features?
- **Security**: what happens if a component is compromised?
- **Operability / observability**: can you tell what is going wrong in production?
- **Cost**: infrastructure and team cost.

These qualities **conflict**. Higher availability usually means more replicas, more coordination, more cost. More flexibility usually means more indirection and less raw performance. Architecture is the practice of choosing which trade-offs to make, and writing down why.

### Two laws worth remembering

1. **Everything is a trade-off.** If a design seems to have no downside, you have not found it yet. (From *Fundamentals of Software Architecture*, Richards & Ford.)
2. **"Why" matters more than "how".** The code shows *how*. Only the people (or an ADR, see Day 24 of the Architecture track) can tell you *why*. That's why reviewers should ask "why this approach?" on any expensive-to-change decision.

### Where architecture shows up in a Go + React system

- **Go backend:** package and service boundaries, how handlers reach the database, sync vs async communication, timeouts and retries, how the service starts and stops.
- **React frontend:** where state lives, how data is fetched and cached, client vs server rendering, the contract with the backend.
- **Between them:** API shape, auth flow, realtime channels, deployment and rollout.

## Picture it

```mermaid
flowchart LR
    Q["Quality attributes<br/>(latency, availability,<br/>cost, changeability, security)"] --> D{"Decision"}
    D -->|cheap to reverse| C["Code-level choice<br/>Let the developer decide"]
    D -->|expensive to reverse| A["Architecture decision<br/>Discuss, document (ADR),<br/>review carefully"]
    A --> T["Trade-offs accepted<br/>e.g. more cost for<br/>more availability"]
```

## How it looks in real code

The same small PR can contain both kinds of decision. A reviewer should spend effort in proportion to the cost of change.

```go
// Cheap: an internal helper. Fine to accept and refactor later.
func formatDeviceID(id string) string { return strings.ToUpper(id) }

// Expensive: this PR makes the device service call the billing service
// synchronously on every heartbeat. It quietly couples the availability of
// device ingestion to billing, and adds latency to a hot path.
func (s *Service) HandleHeartbeat(ctx context.Context, hb Heartbeat) error {
    if err := s.billing.RecordUsage(ctx, hb.DeviceID); err != nil { // <-- architecture decision
        return err
    }
    return s.repo.SaveHeartbeat(ctx, hb)
}
```

The second function compiles and works in a demo. In review, the right question is not "is this code correct?" but "do we want device ingestion to fail when billing is down?" That's an architecture question hidden in three lines.

On the React side, the same pattern:

```tsx
// Expensive-to-change: choosing to keep server data in a global store
// shapes every screen that follows.
const useStore = create(set => ({ devices: [], setDevices: (d) => set({ devices: d }) }));
```

## Trade-offs

- **Spending time on architecture up front** reduces costly rewrites, but over-designing a system whose needs are unknown wastes time and adds complexity. Aim to defer decisions you can, and make the ones you can't defer explicitly.
- **Reversible decisions** (two-way doors) should be made fast. **Irreversible ones** (one-way doors) deserve a design discussion.

## Code review checklist

- Does this change quietly make an expensive-to-change decision (new dependency between services, new datastore, public API change, new shared state)?
- If yes, is the "why" written down in the PR description or an ADR?
- Which quality attribute does it improve, and which does it make worse?
- Does it add a synchronous dependency on a hot path?
- Does it change a public contract (API, protobuf, DB schema) in a way old clients or old code can't handle?
- Is the reviewer effort proportional: light on cheap choices, careful on expensive ones?

## Common mistakes in AI-generated code

- **Silent coupling:** AI often "just calls" another service or package to make a feature work, without considering availability or ownership of that data.
- **Inventing infrastructure:** introducing a cache, queue or new table because it seems tidy, without a quality attribute that needs it.
- **Ignoring existing boundaries:** reaching across layers (handler → database) because it is the shortest path in the prompt's context.
- **No "why":** generated code never explains trade-offs. The reviewer must ask.

## Check yourself

1. Name three decisions in one of your current services that would be expensive to change.
2. Why do quality attributes conflict? Give one example pair.
3. In a PR, how do you tell an architecture decision from a code-level one?

<details>
<summary>Answers</summary>

1. Examples: the database and schema, the protocol between services (e.g. MQTT vs HTTP), the public API contract, service boundaries, auth model.
2. Availability vs cost (more replicas cost more); flexibility vs performance (more indirection adds overhead); consistency vs availability in distributed systems.
3. Ask: "How much would it cost to undo this in six months?" If it touches contracts, data ownership, communication between components, or deployment, it's architectural.

</details>

## Connects to

- Next in this track: **Day 4 · Coupling and cohesion**, the main tool for judging boundaries.
- Later: **Architecture 24 · Documenting architecture: C4 and ADRs**, how to write down the "why".

## Go deeper

- Martin Fowler, *Software Architecture Guide*: https://martinfowler.com/architecture/
- Mark Richards & Neal Ford, *Fundamentals of Software Architecture* (O'Reilly), chapters 1–4.
- Simon Brown, *The C4 model*: https://c4model.com
- Michael Nygard, *Documenting Architecture Decisions*: https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions
