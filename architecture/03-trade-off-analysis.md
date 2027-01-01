# Day 3 · Architecture · Trade-off analysis

> Step 1: Think like an architect · How architects compare options when every choice has a downside.

## In one paragraph

Richards & Ford's "first law of software architecture" is that **everything in software architecture is a trade-off**. If you think you've found an option with no downside, you haven't found the downside yet. **Trade-off analysis** is the disciplined way of comparing options against the characteristics that matter for *this* system (the ones you prioritised in [Day 2](./02-architecture-characteristics-quality-attributes.md)), making the costs of each option visible, and choosing the one whose downsides you can best live with. The goal is rarely the "best" architecture; it's the **least worst** one for the context, chosen on purpose, with the reasoning written down so it can be revisited when the context changes.

## The problem it solves

Without an explicit method, technical decisions get made by:

- **Fashion:** "everyone is moving to microservices / event streaming / serverless."
- **Familiarity:** the team picks what it used last time, whether or not the problem is the same.
- **The loudest voice:** the most senior or most confident person wins the meeting.
- **One-sided evidence:** a blog post listing the benefits of an option, written by a vendor who sells it.

All of these look only at the upside. The result is systems that are excellent at something nobody needed and poor at what the business actually cares about. A second problem is **invisible reasoning**: even a good decision becomes a mystery two years later ("why on earth is this a queue?"), and the team either fears changing it or changes it without understanding what it was protecting.

## How it works

### 1. Frame the decision

Write one sentence: *what are we deciding, and why now?* For example, "How should the order service learn about stock levels, given that checkout traffic will triple for the holiday season?" A decision that can't be framed in a sentence is usually several decisions tangled together; split them.

### 2. Name the drivers

**Drivers** are the forces the decision must satisfy: the top architecture characteristics, hard **constraints** (budget, regulation, team skills, deadlines, existing contracts) and relevant **assumptions**. Keep them to a handful. If everything is a driver, nothing is.

### 3. Generate at least three options

Two options become a debate ("yes or no"). Three or more force people to think about the space. Always include:

- the **status quo** (doing nothing is an option with its own costs),
- a **simple** option, and
- the option someone is already excited about.

### 4. Analyse each option against each driver

For every pair, ask: *does this option help, hurt, or not affect this driver, and by roughly how much?* Useful terms from ATAM (the Architecture Tradeoff Analysis Method from the Software Engineering Institute):

- **Sensitivity point:** a design choice that strongly affects *one* characteristic. ("The cache TTL drives how stale prices can be.")
- **Trade-off point:** a design choice that affects *several* characteristics in *opposite* directions. ("Synchronous replication improves durability but hurts write latency.") These are where decisions really get made.
- **Risk:** a choice that may cause a characteristic to miss its target. **Non-risk:** a choice you've checked and believe is safe.

### 5. Make it comparable

Two common tools:

- **Qualitative comparison table:** +, 0 or − per driver per option. Fast, honest about uncertainty, good for most decisions.
- **Weighted decision matrix:** give each driver a weight (say 1–5) and each option a score per driver, then multiply and sum. Useful for showing stakeholders the shape of the decision, but be wary: the numbers are opinions in disguise, and a small change in a weight can flip the winner. Use it to structure discussion, not to replace judgement.

When the analysis is still uncertain, **reduce uncertainty cheaply**: a spike, a prototype, a load test, a conversation with a team that already runs the technology.

### 6. Consider reversibility

Some decisions are **one-way doors** (hard or impossible to undo: choosing a primary data store, a public API contract, a data model shared across teams). Others are **two-way doors** (easy to reverse: a library, a cache setting, an internal interface). Amazon's leadership letters popularised this distinction. Spend analysis effort in proportion: one-way doors deserve a proper study; two-way doors deserve a quick decision and a way back. A useful move is to **make a one-way door two-way**, for example by hiding a vendor behind an interface or running a new path behind a feature flag.

### 7. Decide, record, revisit

Pick an option, state which downsides you are **accepting** and why, and record it in an **Architecture Decision Record** (covered on Day 8). Richards & Ford's second law applies here: *why is more important than how*. Write down the triggers that should make you revisit it ("if order volume exceeds 5,000 per minute" or "if the inventory team changes its data model").

## Picture it

```mermaid
flowchart LR
    F["Frame the decision<br/>(one sentence)"] --> D["Drivers<br/>top characteristics,<br/>constraints, assumptions"]
    D --> O["Options<br/>status quo, simple,<br/>the exciting one"]
    O --> A["Analyse<br/>sensitivity points,<br/>trade-off points, risks"]
    A --> U{"Still uncertain?"}
    U -- yes --> S["Spike / prototype /<br/>load test"] --> A
    U -- no --> R["Decide + record ADR<br/>accepted downsides,<br/>revisit triggers"]
    R -. context changes .-> F
```

```mermaid
quadrantChart
    title Where to spend analysis effort
    x-axis Easy to reverse --> Hard to reverse
    y-axis Low impact --> High impact
    quadrant-1 Deep analysis, ADR, prototype
    quadrant-2 Decide quickly, monitor
    quadrant-3 Let the team decide
    quadrant-4 Find a way to make it reversible
    Primary data store: [0.9, 0.9]
    Public API contract: [0.8, 0.7]
    Cache TTL: [0.15, 0.6]
    Logging library: [0.2, 0.2]
    Internal message format: [0.65, 0.35]
```

## A real-world example

An **online retailer** is preparing for a holiday season with three times normal checkout traffic. Today, when a customer places an order, the order service **synchronously calls** the inventory service to reserve stock. During last year's peak, inventory slowed down and checkout went down with it.

**Drivers** (agreed with the business):

1. **Availability of checkout** (top priority: a failed checkout is lost revenue).
2. **Correctness of stock**: overselling a few items is tolerable and can be handled with an apology and a voucher; overselling hundreds is not.
3. **Time to deliver**: eight weeks until the peak.
4. **Team skills**: the team has run a message broker before, but never event sourcing.

**Options:**

- **A. Status quo plus scaling:** keep the synchronous call, scale inventory up, add a timeout and a circuit breaker.
- **B. Asynchronous reservation:** accept the order immediately, publish an "order placed" event through a message broker, let inventory reserve stock and emit "reserved" or "rejected"; customers are emailed if their order can't be fulfilled.
- **C. Local stock cache:** inventory publishes stock levels; the order service keeps a local, slightly stale copy and checks it synchronously before accepting the order, with the authoritative reservation done asynchronously.

| Driver | A. Sync + scale | B. Async reservation | C. Local stock cache |
|---|---|---|---|
| Checkout availability | − still coupled to inventory | + independent of inventory | + independent of inventory |
| Stock correctness | + exact at order time | − oversell possible during bursts | 0 oversell limited to cache staleness |
| Time to deliver | + weeks | − new flows, new failure handling | 0 moderate |
| Team skills | + familiar | 0 broker known, compensations new | 0 broker known |
| Customer experience | + instant, accurate answer | − "order accepted" may later become "sorry" | + mostly accurate answer |

**Trade-off point:** the synchronous call is where availability and correctness pull in opposite directions. **Sensitivity point:** in option C, the staleness of the cache drives how much overselling is possible.

**Decision:** option C for the holiday season, because it removes inventory from the checkout's critical path (the top driver) while keeping overselling bounded. The team **accepts** a small oversell risk and the cost of building compensation emails. The ADR names a **revisit trigger**: after the peak, measure oversell incidents; if they stay under a threshold, consider moving further towards option B.

Notice what didn't happen: nobody argued "async is better" in the abstract. Option B is a fine architecture, just not for these drivers on this timeline.

## Trade-offs

Trade-off analysis itself has costs:

- **Time.** A full ATAM-style evaluation can take days with many stakeholders. That's right for a core platform decision and absurd for choosing a JSON library.
- **False precision.** Weighted matrices look objective. Their inputs are guesses; presenting "7.42 vs 7.38" as a result hides that.
- **Analysis paralysis.** Some uncertainty can only be removed by building something. Past a point, a reversible decision plus measurement beats more meetings.
- **It depends on the drivers being right.** A perfect analysis against the wrong characteristics gives a confident wrong answer.

Use a lightweight version (framing, three options, a +/0/− table, an ADR) for most decisions, and reserve heavier methods for one-way doors.

## Related patterns

- **Architecture characteristics** ([Day 2](./02-architecture-characteristics-quality-attributes.md)) are the input: you compare options against them.
- **ATAM** is a full, facilitated evaluation method built around utility trees, scenarios, sensitivity and trade-off points. **CBAM** (Cost Benefit Analysis Method) extends it by attaching cost and expected benefit to each option.
- **Architecture Decision Records** (Day 8) are the output: the decision, the options considered and the consequences accepted.
- **Fitness functions** (Step 8) check over time that the accepted downsides stay within the limits you assumed.

## Architect's checklist

- Can the decision be stated in one sentence, and is it really one decision?
- Which drivers is this decision judged against, and does the business agree with them?
- Were at least three options considered, including doing nothing?
- What are the trade-off points, and which downside are we explicitly accepting?
- Is this a one-way or two-way door, and can we make it more reversible?
- What would make us revisit this decision, and who will notice?

## Common mistakes

- **Comparing only upsides.** Every option is listed with its benefits; the costs of the favoured one are never written.
- **Out-of-context comparisons.** "Kafka vs RabbitMQ" or "SQL vs NoSQL" without naming the drivers. The answer depends entirely on them.
- **Treating the matrix as the decision.** Letting a spreadsheet pick the winner instead of using it to surface disagreement.
- **Spending equal effort on every decision.** Weeks on a reversible library choice, an afternoon on the data model.
- **Forgetting the status quo**, which often turns out to be the best option once its problems are fixed cheaply.
- **Not recording the "why".** The decision survives; the reasoning doesn't, and the next team reverses it by accident.

## Check yourself

1. What is the difference between a sensitivity point and a trade-off point?
2. Why should you usually consider at least three options, including the status quo?
3. A team is choosing a logging library and a primary database in the same week. How should their analysis effort differ?

<details>
<summary>Answers</summary>

1. A sensitivity point is a design choice that strongly affects one characteristic (cache TTL affects staleness). A trade-off point affects several characteristics in opposite directions (synchronous replication improves durability but hurts latency).
2. Two options turn into a yes/no debate; three or more make people explore the design space. The status quo is a real option with known costs, and sometimes fixing it cheaply is the least worst choice.
3. The logging library is a low-impact two-way door: decide quickly, possibly let the team pick. The primary database is a high-impact one-way door: frame it carefully, compare options against the drivers, prototype or load test if uncertain, and record an ADR.

</details>

## Go deeper

- Mark Richards & Neal Ford, *Fundamentals of Software Architecture* (O'Reilly, 2nd ed.), chapter 1 on the laws of architecture and chapter 2 on architectural thinking.
- Neal Ford, Mark Richards, Pramod Sadalage & Zhamak Dehghani, *Software Architecture: The Hard Parts* (O'Reilly), built entirely around trade-off analysis in distributed systems.
- Software Engineering Institute, *ATAM: Method for Architecture Evaluation*: https://insights.sei.cmu.edu/library/atam-method-for-architecture-evaluation/
- Michael Keeling, *Design It! From Programmer to Software Architect* (Pragmatic Bookshelf), practical activities for comparing options with a team.
