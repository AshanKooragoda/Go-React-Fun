# Day 2 · Architecture · Architecture characteristics (quality attributes)

> Step 1: Think like an architect · How to identify, define and prioritise -ilities like availability, scalability and changeability.

## In one paragraph

**Architecture characteristics** (also called **quality attributes**, **non-functional requirements** or simply "-ilities") describe *how well* a system must do its job: how fast, how available, how secure, how easy to change, how cheap to run. In [Day 1](./01-what-software-architecture-is.md) we saw that they drive the expensive decisions. Today is about working with them in practice: **finding** them (most are never written down), **defining** them so they can be measured, and **prioritising** them, because you can't have all of them and trying to will produce a system that is good at nothing. The core skill is turning vague words like "it must be fast and scalable" into a short, ranked list of testable statements the whole team agrees on.

## The problem it solves

Requirements documents are full of features and almost empty of qualities. When qualities do appear, they look like this: "the system shall be highly available, performant, secure and user-friendly." That sentence is useless to an architect because:

- **It can't be tested.** What is "highly available"? 99%? 99.999%? The difference is roughly 3.6 days of downtime a year versus 5 minutes, and a ten-fold difference in cost.
- **It has no priority.** If availability and consistency conflict (they will), which one wins?
- **It's incomplete.** Nobody wrote "we must be able to onboard a new payment provider in two weeks," but the business assumes it.

Teams that skip this work design for imagined qualities. They build a globally distributed, multi-region system for an internal tool used by 40 people, or a single-server app for a product that is about to be featured on national TV.

## How it works

### 1. A characteristic must meet three criteria

Richards & Ford give a useful test. Something is an architecture characteristic when it:

1. **is not a feature** (it's about *how well*, not *what*),
2. **influences the structure** of the system (it needs special design attention), and
3. **is critical or important** to the system's success.

"Users can export reports to PDF" fails test 1. "Response time under 200 ms" for a nightly batch job fails test 3. "Log messages are readable" usually fails test 2.

### 2. Know the main families

| Family | Examples | Typical question |
|---|---|---|
| **Operational** | availability, performance, scalability, elasticity, reliability, recoverability | How does it behave while running? |
| **Structural** | maintainability, changeability, extensibility, testability, deployability, portability | How easy is it to work on and evolve? |
| **Cross-cutting** | security, privacy, compliance (GDPR, PCI DSS), accessibility, observability, cost | What applies everywhere? |

Two pairs are often confused:

- **Scalability** handles *growing* load over time by adding resources (more users each month). **Elasticity** handles *sudden spikes* by adding and removing resources quickly (a concert ticket sale opens at 10:00).
- **Availability** is the share of time the system answers. **Reliability** is whether it answers *correctly* (a system that returns wrong balances 100% of the time is available but not reliable).

### 3. Find them: explicit and implicit

- **Explicit** characteristics are stated in requirements, contracts or regulations: "must comply with PCI DSS", "uptime SLA of 99.95%".
- **Implicit** characteristics are never stated but everyone assumes them: a banking app must not lose money; a medical device must not silently fail. You find them by **translating business concerns** into characteristics:

| Business says | Likely characteristics |
|---|---|
| "We're entering three new countries next year" | scalability, localisation, data residency, deployability |
| "Our competitor ships features weekly, we ship quarterly" | changeability, testability, deployability |
| "Black Friday is 40% of annual revenue" | elasticity, availability, performance |
| "We got fined last year for a data breach" | security, auditability, privacy |
| "Budget is tight and the team is five people" | simplicity, low operational cost |

Good sources: stakeholder interviews, incident post-mortems, support tickets, the company's strategy deck and the business model (how does the system make money?).

### 4. Define them so they can be measured

A characteristic is only useful when it's **measurable**. Bass, Clements & Kazman describe the **quality attribute scenario**, a six-part template:

| Part | Meaning | Example (payment API) |
|---|---|---|
| **Source** | who or what causes it | a peak-hour burst of card payments |
| **Stimulus** | what happens | 2,000 payment requests per second |
| **Environment** | under which conditions | normal operation, one availability zone down |
| **Artifact** | which part of the system | payment authorisation service |
| **Response** | what the system does | authorises or declines each request |
| **Response measure** | how we know it worked | p99 latency under 300 ms, zero lost requests |

"The payment API must be fast" becomes: *"At 2,000 requests per second, with one availability zone down, the payment service responds in under 300 ms at the 99th percentile and loses no requests."* Now it can be designed for, tested, and argued about.

Useful measures by family:

- **Performance:** latency at a percentile (p95, p99), not the average, because averages hide the slow users.
- **Availability:** a percentage over a period, plus **RTO** (recovery time objective: how long until service is back) and **RPO** (recovery point objective: how much data you may lose).
- **Scalability:** "handles N× today's load with a linear increase in cost."
- **Changeability:** lead time from commit to production, or "add a new payment provider in under 10 working days."

### 5. Prioritise: pick the top three

Every characteristic you support adds complexity and cost. Richards & Ford recommend asking stakeholders to pick the **top three** from a candidate list, not to rank all of them (people can't agree on a full ranking, and the bottom half doesn't matter much).

A more formal tool is the **utility tree** from the ATAM method (Architecture Tradeoff Analysis Method): characteristics at the top, concrete scenarios as leaves, each leaf rated **High/Medium/Low** for *business importance* and *technical difficulty*. Scenarios rated (High, High) are where the architect spends most effort.

### 6. Protect them over time

Characteristics drift. A system that met its latency target at launch slowly gets slower as features pile up. **Fitness functions** (covered in Step 8) are automated checks that fail the build or alert when a characteristic is violated: a load test in the pipeline, a dependency rule that forbids a module from importing another, an alert on error budget burn.

## Picture it

```mermaid
flowchart LR
    BC["Business concerns<br/>strategy, regulations,<br/>incidents, revenue model"] --> C["Candidate characteristics<br/>(explicit + implicit)"]
    C --> S["Scenarios with<br/>response measures"]
    S --> P{"Prioritise<br/>top 3 / utility tree"}
    P --> D["Architecture<br/>decisions"]
    D --> F["Fitness functions<br/>keep them true"]
    F -. drift detected .-> D
```

```mermaid
flowchart TD
    U["Utility"] --> A["Availability"]
    U --> E["Elasticity"]
    U --> CH["Changeability"]
    A --> A1["Rider can request a trip<br/>with one region down<br/>(H, H)"]
    E --> E1["10× requests in 5 min<br/>after a stadium event, p99 < 1 s<br/>(H, M)"]
    CH --> C1["New city pricing rules<br/>live in < 1 week<br/>(M, L)"]
```

## A real-world example

Consider a **ride-hailing platform** expanding to a new region.

**Business concerns gathered from interviews:**

- Riders leave within seconds if they can't book a trip.
- Demand spikes hard after concerts, football matches and sudden rain.
- Each city has its own pricing and licensing rules, and regulators can change them with a few weeks' notice.
- Drivers' location data is personal data under local privacy law.

**Translated into characteristics and scenarios:**

1. **Availability:** "Trip requests succeed 99.95% of the time per month, including during the loss of a single data centre."
2. **Elasticity:** "Trip matching handles 10× normal requests within 5 minutes of a stadium event ending, with p99 matching time under 2 seconds."
3. **Changeability (configurability):** "A new city's pricing rules can be deployed in under one week without changing the matching engine."
4. **Privacy** (cross-cutting, non-negotiable): "Driver location history is stored only in-region and deleted after 30 days."

**What got deliberately deprioritised:** strong consistency of the driver earnings dashboard (a few minutes of delay is fine), and the performance of monthly reports (they run overnight).

**How the characteristics shape the architecture:**

- Availability and elasticity push the matching flow towards stateless, horizontally scaled components, with location updates flowing through a high-throughput message stream rather than direct database writes.
- Changeability pushes city-specific pricing into a rules or configuration component separate from matching, so legal changes don't touch the most critical path.
- Privacy forces data residency per region, which constrains where storage can live and how analytics data is copied.

Notice that none of these were in the feature list ("rider books a trip", "driver accepts a trip"). They came from the business concerns.

## Trade-offs

- **Supporting a characteristic costs something.** Five nines of availability needs multi-region redundancy, automated failover and on-call people. Ask what the business loses per hour of downtime before paying for it.
- **Characteristics conflict.** Security vs performance (encryption, auth checks on every call), availability vs consistency during network partitions, changeability (more abstraction) vs simplicity.
- **Too many priorities is the same as none.** If ten characteristics are "critical", the team can't make trade-offs.
- **Over-precise numbers too early** are also a trap: 99.99% chosen at random becomes a contract nobody can meet. Start with ranges, refine with real data.

## Related patterns

- **Functional requirements and user stories** describe behaviour. Characteristics describe the qualities that behaviour must have. You need both.
- **SLIs, SLOs and SLAs** (from Site Reliability Engineering): a *service level indicator* is the metric (p99 latency), an *objective* is the internal target (under 300 ms), an *agreement* is the external contract with penalties. They are the operational form of quality attribute scenarios.
- **Trade-off analysis** (Day 3) is what you do once the characteristics conflict.
- **Fitness functions** (Step 8) are how characteristics stay true over time.

## Architect's checklist

- What are the top three characteristics for this system, and do stakeholders agree with that order?
- Is each one written as a measurable scenario, with a number and the conditions it applies under?
- Which implicit characteristics (security, privacy, auditability, data correctness) have nobody named yet?
- Which characteristics did we explicitly decide *not* to optimise, and is that written down?
- How will we notice if a characteristic degrades six months after launch?
- Do the RTO and RPO match what the business would actually lose in an outage?

## Common mistakes

- **Copying a generic list.** Every system ends up "scalable, secure, highly available," which means none of them were chosen.
- **Averages instead of percentiles.** An average response time of 100 ms can hide 5% of users waiting 4 seconds.
- **Confusing scalability with elasticity**, then building auto-scaling for a system whose load grows slowly and predictably.
- **Ignoring structural characteristics.** Teams obsess over runtime performance while the real pain is a three-week release cycle.
- **Deciding characteristics alone.** The architect proposes and translates; the business must confirm what matters, because it pays for it.

## Check yourself

1. What three criteria make something an architecture characteristic rather than a feature or detail?
2. Rewrite "the search must be fast" as a quality attribute scenario.
3. Why do Richards & Ford suggest choosing a top three instead of ranking every characteristic?

<details>
<summary>Answers</summary>

1. It's not a feature (it describes *how well*, not *what*), it influences the structure of the system, and it's critical or important to the system's success.
2. For example: "When a shopper submits a product search (stimulus) during peak sale traffic of 5,000 searches per second (environment), the search service (artifact) returns ranked results (response) in under 250 ms at p95 (response measure)."
3. Every supported characteristic adds cost and complexity, and they conflict. A full ranking is hard to agree on and the lower half rarely changes decisions. A short top three gives clear guidance when trade-offs come up.

</details>

## Go deeper

- Mark Richards & Neal Ford, *Fundamentals of Software Architecture* (O'Reilly, 2nd ed.), chapters 4–6 on characteristics.
- Len Bass, Paul Clements & Rick Kazman, *Software Architecture in Practice* (4th ed.), Part II on quality attributes and scenarios.
- ISO/IEC 25010, the standard quality model for software products: https://iso25000.com/index.php/en/iso-25000-standards/iso-25010
- Google, *Site Reliability Engineering*, chapter "Service Level Objectives": https://sre.google/sre-book/service-level-objectives/
