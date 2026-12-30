# Day 1 · Architecture · What software architecture is

> Step 1: Think like an architect · Which decisions are expensive to change, and which quality attributes drive them?

## In one paragraph

Software architecture is the set of decisions about a system that are **expensive to change later**. Variable names, the shape of a single function or the choice of a small library are cheap to change. Where data lives, how parts of the system talk to each other, where the boundaries between components sit, and what contracts the system offers to the outside world are expensive. An architect's job is to make those expensive decisions deliberately, based on the **quality attributes** the system needs (how fast, how available, how secure, how cheap to run, how easy to change), and to make sure everyone understands why.

## The problem it solves

Every system has an architecture, whether anyone designed it or not. Without deliberate decisions, the architecture is whatever accumulated from hundreds of small, local choices. That usually works until the system has to grow, scale, or change direction. Then teams discover that:

- a feature that should take a week takes a quarter, because everything depends on everything,
- one slow component takes the whole product down,
- the database has become a shared contract that nobody can change,
- nobody remembers why things were built this way.

Architecture exists to prevent this by making the expensive choices visible, intentional and documented.

## How it works

### 1. Architecture is about cost of change

A widely used definition (from Ralph Johnson, popularised by Martin Fowler): architecture is *"the decisions you wish you could get right early in a project"* and *"the important stuff, whatever that is"*. "Important" mostly means **hard to reverse**.

| Cheap to change (design level) | Expensive to change (architecture level) |
|---|---|
| Names, code structure inside a module | Boundaries between modules or services, and who owns which data |
| Choice of a utility library | Choice of datastore and data model |
| Internal algorithms | Communication style: synchronous calls vs asynchronous messages |
| UI layout details | Public contracts: APIs, event formats, file formats |
| Log message wording | Deployment model: one deployable vs many, cloud vs on-premises vs edge |
| | Security model: how identity and trust work across the system |

Amazon calls these **one-way doors** (hard to walk back through) and **two-way doors** (easy to reverse). Two-way doors should be decided quickly by the team. One-way doors deserve real analysis.

### 2. Quality attributes drive the decisions

You don't pick an architecture by taste. You pick it to achieve the qualities the business needs. These are called **quality attributes**, **architecture characteristics** or informally the "-ilities":

- **Performance**: how fast does a request complete (typical and worst case)?
- **Availability**: how much downtime is acceptable? 99.9% allows about 8.8 hours a year; 99.99% about 53 minutes.
- **Scalability**: what happens at 10× the users or data?
- **Elasticity**: can it handle sudden spikes, like a ticket sale opening?
- **Maintainability / changeability**: how cheaply can features be added?
- **Security**: what is the impact if one part is compromised?
- **Observability**: can you tell what is wrong in production?
- **Cost**: of infrastructure, and of the team needed to run it.

Functional requirements say *what* the system does. Quality attributes say *how well* it must do it, and they are what shape the architecture. Two systems with identical features (say, a small internal booking tool and a national train ticketing site) can need completely different architectures.

### 3. Everything is a trade-off

Quality attributes conflict:

- More **availability** needs redundancy, which adds **cost** and complexity.
- More **scalability** through distribution adds network failures and weakens **consistency**.
- More **flexibility** (plug-ins, abstraction layers) can cost **performance** and **simplicity**.
- Strong **security** controls can slow **time to market** and hurt **usability**.

The "first law of software architecture" from *Fundamentals of Software Architecture* (Richards & Ford): **everything in software architecture is a trade-off.** If you think you've found a design with no downside, you haven't found the downside yet. The second law: **why is more important than how.** Anyone can read how a system was built; only documentation or memory tells you why.

### 4. What architects actually do

- Identify which quality attributes matter most, and agree on them with the business.
- Choose the architecture style and key structures to support them.
- Make, document and communicate the expensive decisions (Day 8 covers Architecture Decision Records).
- Keep the architecture healthy as the system evolves, and keep it understandable for the teams who build it.

## Picture it

```mermaid
flowchart LR
    B["Business goals<br/>and constraints"] --> Q["Quality attributes<br/>(availability, performance,<br/>scalability, cost, security...)"]
    Q --> D{"Decision"}
    D -->|"two-way door<br/>(cheap to reverse)"| T["Team decides quickly<br/>in normal design work"]
    D -->|"one-way door<br/>(expensive to reverse)"| A["Architecture decision<br/>analyse options, accept trade-offs,<br/>write it down"]
```

## A real-world example

Imagine an online food-delivery platform.

- **Business goal:** win a new city in time for a big sporting event, when order volume spikes 20×.
- **Quality attributes that matter most:** elasticity (spikes), availability (lost orders cost money and trust), and time to market.
- **An expensive decision:** should order placement synchronously call the restaurant, payment and courier systems in one request, or accept the order, store it, and process the rest asynchronously with messages?
  - Synchronous is simpler to build and reason about, but if the courier system is slow, customers can't place orders at all. Availability of the whole flow becomes the *product* of each system's availability.
  - Asynchronous keeps order placement up when downstream systems struggle, but introduces eventual consistency ("your order is confirmed, a courier will be assigned shortly"), more moving parts, and harder debugging.
- **Cheap decisions in the same project:** the order confirmation email template, how prices are rounded in the UI, the internal structure of the menu service.

The architect spends most of their effort on the first kind, and lets the team move fast on the second.

## Trade-offs

- **Too little up-front architecture** leads to accidental structure that becomes expensive later.
- **Too much up-front architecture** (big design up front) wastes effort on guesses and adds complexity the system may never need.
- A good balance: decide one-way doors early and deliberately, defer everything else until you have real information, and design so that more decisions become two-way doors (for example, by hiding a datastore behind a clear interface).

## Related ideas

- **Architecture vs design:** design is the many local decisions inside the structure; architecture is the structure itself. The line is blurry and based on cost of change.
- **Architecture styles** (Step 2): layered, microservices, event-driven and others are named, reusable answers to "what overall structure fits these quality attributes?"
- **Evolutionary architecture** (Day 59): treating the architecture as something that keeps changing, guarded by automated checks.

## Architect's checklist

Ask these in any design review:

- Which decisions here are one-way doors, and have we treated them as such?
- Which 3 quality attributes matter most for this system, and does the design serve them?
- Which quality attribute does this design make worse, and is that acceptable?
- What would it cost to undo this decision in a year?
- Is the "why" written down somewhere other than someone's head?

## Common mistakes

- **Choosing a style first** ("let's do microservices") before knowing which quality attributes matter.
- **Treating every decision as architecture,** which slows the team, or **no decision as architecture,** which lets one-way doors slip through in ordinary code changes.
- **Optimising for everything:** trying to maximise every quality attribute leads to an expensive, complex system that is great at nothing.
- **No record of why:** the next architect has to guess, and often reverses good decisions.

## Check yourself

1. In your own words, what makes a decision "architectural"?
2. Why can two systems with the same features need different architectures?
3. Give one pair of quality attributes that conflict, and explain why.

<details>
<summary>Answers</summary>

1. It's expensive or slow to reverse, and usually affects how the system is structured, how its parts communicate, how data is owned, or what contracts it exposes.
2. Because architecture is driven by quality attributes (scale, availability, cost, security), not by features. The same features at 100 users and at 10 million users need different structures.
3. For example availability vs cost: higher availability needs redundant components, regions and on-call people, all of which cost more. Or scalability vs consistency: spreading data across machines makes it harder to keep every copy in sync.

</details>

## Go deeper

- Martin Fowler, *Software Architecture Guide*: https://martinfowler.com/architecture/
- Mark Richards & Neal Ford, *Fundamentals of Software Architecture* (O'Reilly), chapters 1–4.
- Len Bass, Paul Clements & Rick Kazman, *Software Architecture in Practice*, the chapters on quality attributes.
- Gregor Hohpe, *The Software Architect Elevator* (O'Reilly), on the architect's role.
