# Day 4 · Architecture · Coupling and cohesion at system level

> Step 1: Think like an architect · Afferent/efferent coupling, connascence, and why boundaries matter more than code style.

## In one paragraph

**Coupling** is how much one part of a system has to know about, or change with, another part. **Cohesion** is how strongly the things inside one part belong together. The old rule "low coupling, high cohesion" is usually taught about classes, but it matters far more at the level of **modules, services, teams and databases**, because that's where a bad boundary costs weeks of coordinated releases instead of a quick refactor. An architect's job isn't to remove coupling (a system with no coupling does nothing); it's to make coupling **deliberate**: strong where parts genuinely belong together, weak and explicit across boundaries, and never hidden. This article gives you the vocabulary to measure it: **afferent and efferent coupling**, **instability**, and **connascence**, a way to name *what kind* of dependency two parts share and how dangerous it is.

## The problem it solves

Most "we can't change anything without breaking something" stories aren't about messy code inside a module. They're about boundaries:

- A payments team can't rename a column because four other services read that table directly.
- A "simple" change to a pricing rule needs coordinated deploys of the catalogue, cart and checkout services, in a specific order.
- A shared "common" library is imported by thirty services; every release of it is a company-wide event.
- Two teams each own half of a business concept, so every feature request needs both of them in the room.

Clean code inside each part doesn't help here. On [Day 1](./01-what-software-architecture-is.md) we called architecture "the decisions that are expensive to change"; boundaries, and the coupling across them, are the clearest example. On [Day 2](./02-architecture-characteristics-quality-attributes.md) we met **changeability** and **deployability** as characteristics; coupling is the main thing that decides whether you get them.

## How it works

### Cohesion: do these things belong together?

A part (module, service, component) is **cohesive** when its contents change for the same reasons and are used together. Classic cohesion levels, from best to worst:

- **Functional:** everything contributes to one well-defined job ("price a basket").
- **Sequential / communicational:** parts share data or feed each other's output (parse → validate → store an order).
- **Temporal:** grouped because they run at the same time ("startup tasks").
- **Logical:** grouped because they are the same *kind* of thing ("all the validators", "utils").
- **Coincidental:** no relationship at all (the `common` or `shared` module).

At system level, a quick test: *when the business asks for a typical change, how many parts have to change?* If the answer is usually "one", the parts are cohesive. If it's "three services and a shared library", cohesion is low, and coupling is high as a consequence. The two are faces of the same coin: **putting things that change together in one place is what makes the coupling between places weak.**

### Afferent and efferent coupling

Two simple counts for any component:

- **Afferent coupling (Ca, "fan-in"):** how many other components depend **on** it. High Ca means many people get hurt when it changes.
- **Efferent coupling (Ce, "fan-out"):** how many components it depends **on**. High Ce means it gets hurt by many other people's changes.

Robert C. Martin combined them into **instability**: `I = Ce / (Ca + Ce)`, from 0 (everyone depends on me, I depend on nobody: stable, hard to change) to 1 (nobody depends on me, I depend on many: unstable, easy to change). The **Stable Dependencies Principle** says dependencies should point towards stability: volatile things should depend on stable things, not the other way round. A component with high Ca that also changes often (a shared "customer model" that every service imports and that the CRM team tweaks weekly) is the classic hotspot.

Martin pairs this with **abstractness** (A, how much of a component is interfaces or contracts rather than implementation). Stable components should be abstract (a published contract), unstable ones concrete. A component that is both very stable and very concrete sits in the "zone of pain": everyone depends on its details.

### Connascence: naming the kind of coupling

Counting dependencies tells you *how many*, not *how bad*. **Connascence**, introduced by Meilir Page-Jones, says two parts are connascent if **a change in one requires a change in the other** to keep the system correct. It comes in kinds, from weakest to strongest.

**Static** (visible in the source or the contract):

- **Name:** both sides agree on a name (an endpoint path, a field name, an event type).
- **Type:** both agree on a type (a field is an integer number of cents).
- **Meaning (convention):** both agree on what a value *means* (status `3` means "shipped"; an empty string means "unknown").
- **Position:** both agree on order (the third column in a CSV file is the price).
- **Algorithm:** both must use the same algorithm (both sides compute the same checksum or hashing scheme for a signature).

**Dynamic** (only visible at run time):

- **Execution (order):** things must happen in a certain order (create the account before sending the welcome event).
- **Timing:** things must happen within a time window (the reply must arrive before a 2-second timeout).
- **Value:** several values must change together (the stock count in two systems must stay consistent).
- **Identity:** both must refer to the *same instance* (two services must update the same database row).

Three properties tell you how worried to be:

- **Strength:** the further down the list, the harder it is to discover and refactor.
- **Locality:** strong connascence inside one module is fine; the same connascence across services or teams is expensive.
- **Degree:** how many parts share it. Two is manageable; forty is a migration project.

The rule of thumb: **weaken connascence as distance grows.** Inside a module, anything goes. Across a service boundary, aim for connascence of name and type (a versioned, explicit contract), and convert stronger forms into weaker ones: replace magic numbers (meaning) with named enums in the contract (name), replace positional CSV with named fields, replace shared database rows (identity) with messages that each side stores in its own data (name and type).

### Static vs dynamic coupling at system level

Ford, Richards, Sadalage and Dehghani (*The Hard Parts*) split coupling between distributed parts into:

- **Static coupling:** what a part needs to *exist and start*: shared libraries, shared databases, contracts, frameworks, infrastructure.
- **Dynamic coupling:** how parts interact *while running*: synchronous or asynchronous calls, and how consistency is coordinated.

A set of parts that must be deployed together because of high static coupling plus synchronous dynamic coupling forms one **architecture quantum**: an independently deployable unit. Ten "microservices" sharing one database are, by this definition, one quantum: one system with ten deployment pipelines.

### Hidden coupling

The most dangerous coupling is the kind nobody drew: two services reading the same table, a report that scrapes another system's log format, a mobile app that depends on the *order* of items in an API response, a batch job that assumes another job has finished by 2 a.m. (timing). Part of an architect's work is making hidden coupling **explicit**, then deciding whether to keep it.

## Picture it

```mermaid
flowchart LR
    subgraph Weak["Weaker: easier to change across boundaries"]
        N["Name"] --> T["Type"] --> M["Meaning"] --> P["Position"] --> A["Algorithm"]
    end
    subgraph Strong["Stronger: keep inside one module"]
        E["Execution order"] --> Ti["Timing"] --> V["Value"] --> I["Identity"]
    end
    A --> E
```

```mermaid
flowchart TB
    subgraph Before["Before: one quantum in disguise"]
        O1["Orders"] --> DB[("Shared DB<br/>customers table")]
        B1["Billing"] --> DB
        S1["Shipping"] --> DB
        C1["CRM"] --> DB
    end
    subgraph After["After: explicit, weaker coupling"]
        C2["CRM<br/>owns customer data"] -- "CustomerChanged event<br/>(name + type)" --> BR{{"Message broker"}}
        BR --> O2["Orders<br/>local copy"]
        BR --> B2["Billing<br/>local copy"]
        BR --> S2["Shipping<br/>local copy"]
    end
```

## A real-world example

A **ride-hailing company** started with a single "trips" service and a shared database. Over time, pricing, driver payouts, rider receipts and fraud checks each became their own service, but all of them kept reading the `trips` table directly.

Symptoms after two years:

- The `trips` table had **afferent coupling of 7** (seven services read it) and changed almost every sprint: high Ca plus high change rate, the hotspot the Stable Dependencies Principle warns about.
- `status = 4` meant "completed" to payouts but "completed or cancelled with fee" to receipts: **connascence of meaning** across teams, discovered when drivers were paid for cancelled trips.
- Fraud checks assumed the pricing service had written the fare before they ran: **connascence of execution order**, enforced by nothing except luck.
- Any schema change needed a meeting with six teams: in quantum terms, the whole platform was still **one deployable unit**.

What the architects did:

1. **Named the owner.** The trips service became the only writer and reader of the trips data.
2. **Published facts as events** (`TripCompleted`, `TripCancelled`) with explicit, versioned fields: the status codes became named event types (meaning → name).
3. **Removed the ordering assumption.** Fraud checks now subscribe to `FareCalculated` instead of hoping the fare is already there (execution → name).
4. **Accepted new costs:** each consumer keeps its own copy of the data it needs, with eventual consistency, and the team had to learn to handle duplicate and late events.

Cohesion improved too: everything about a trip's lifecycle lived in one service, so a new trip state changed one codebase and one event schema instead of seven services.

## Trade-offs

- **Decoupling has a price.** Replacing a shared table with events adds a broker, duplicated data, eventual consistency, and new failure modes. For two modules owned by one team in one deployable, a direct call is often the right amount of coupling.
- **Too much decoupling hurts cohesion.** Splitting a cohesive concept across services to make each one "small" creates chatty, tightly ordered calls between them: strong dynamic connascence across the network, the worst place for it.
- **Weak coupling can hide coupling.** An event-driven system looks decoupled on a diagram, yet consumers may still depend on the *meaning* and *order* of events. The coupling moved; it didn't disappear.
- **Metrics are guides, not verdicts.** Ca, Ce and instability are cheap to compute from dependency graphs, but a stable, high-Ca component is fine if it rarely changes (a well-designed money type). Pair the numbers with change history.

## Related patterns

- **Modularity and boundaries** (Day 5) builds on this: how to draw the lines in the first place.
- **Bounded contexts** from domain-driven design (Step 3) give a business-driven way to find cohesive boundaries.
- **Database per service** and **events** (Steps 4 and 5) are common ways to turn identity and value connascence into name and type connascence.
- **Fitness functions** (Step 8) can enforce coupling rules automatically, for example "no service reads another service's schema" or "the domain module doesn't depend on infrastructure".
- **Conway's law**: systems mirror the communication structure of the organisations that build them. Coupling between components often reflects coupling between teams, and fixing one without the other rarely sticks.

## Architect's checklist

- When a typical business change arrives, how many components, teams and deployments does it touch?
- Which components have high afferent coupling *and* change often?
- What is the strongest form of connascence that crosses a team or service boundary, and can we weaken it?
- Is there any shared database, shared library or ordering assumption that isn't on the diagram?
- Which parts must be deployed together? Is that the quantum we intended?
- Does the coupling between components match how the owning teams communicate?

## Common mistakes

- **Optimising coupling inside code while ignoring it between systems.** Beautiful interfaces on top of a shared database.
- **The `common` library.** Coincidental cohesion plus huge afferent coupling; every change ripples everywhere.
- **Splitting by technical layer.** A "validation service" and a "persistence service" have to change together for every feature.
- **Assuming async means decoupled.** Consumers that rely on event order, timing or undocumented field meaning are still tightly coupled.
- **Chasing zero coupling.** Parts must talk to be useful; the goal is the *right* coupling in the *right* place.

## Check yourself

1. A shared "customer" library is used by 25 services and its owners release a breaking change every month. Explain the problem using afferent coupling and instability.
2. Two services exchange a CSV file where the fourth column is the currency and `"X"` means "not yet known". Which forms of connascence are present, and how would you weaken them?
3. Why might ten microservices that share one database be considered a single architecture quantum?

<details>
<summary>Answers</summary>

1. The library has very high afferent coupling (25 dependants) and almost no efferent coupling, so its instability is near 0: it should be stable. Changing it monthly breaks the Stable Dependencies Principle, because a component that many depend on is volatile. Fix it by making it smaller and more abstract (a versioned contract), splitting out the parts that change, or letting each service own its own model.
2. Connascence of **position** (the fourth column) and **meaning** (`"X"` means unknown). Weaken them by switching to named fields (name) in a schema with an explicit type, and representing "unknown" as an explicit null or a named value in the contract.
3. Because the shared database is static coupling they all need to run, and a schema change forces them to change and deploy together. An architecture quantum is an independently deployable unit; these services can't be deployed independently in practice.

</details>

## Go deeper

- Meilir Page-Jones, *What Every Programmer Should Know About Object-Oriented Design* (Dorset House), where connascence was introduced; summary and examples at https://connascence.io
- Robert C. Martin, *Clean Architecture* (Prentice Hall), chapters 13–14 on component cohesion, coupling, stability and abstractness.
- Neal Ford, Mark Richards, Pramod Sadalage & Zhamak Dehghani, *Software Architecture: The Hard Parts* (O'Reilly), chapter 2 on static and dynamic coupling and architecture quanta.
- Vlad Khononov, *Balancing Coupling in Software Design* (Addison-Wesley), a modern model combining integration strength, distance and volatility.
