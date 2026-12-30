# How the daily articles are written

The reader is an experienced Go developer with some React whose goal is to become a **Software Architect**. Each day has **3 independent articles**:

1. **Architecture** (the main track): general software architecture. It is **not** about Go or React, and not tied to any language or framework. It teaches architecture styles, patterns, distributed systems, data, cloud, security and the architect's role, the way a general architecture book would.
2. **Go**: the Go language, runtime, standard library and ecosystem, on its own terms.
3. **React**: React and frontend development, on its own terms.

The three articles do not need to relate to each other, and must not force a connection. These are reading articles to build understanding, not coding drills.

## Daily routine

1. `git pull`
2. Find the next day: the first entry in `curriculum.json` → `days` where any of its 3 article files does not exist.
3. Write all 3 articles for that day at their `path`. Skip any that already exist.
4. `python3 tools/update_readme.py` (updates README.md and GOAL.md)
5. Commit as `Day <n>: <architecture title>` and push to `main`.

Write exactly one day (3 articles) per run, even if days were missed.

## Architecture article (the main one, 1,200–1,800 words)

Technology-neutral. Use examples from a variety of real-world systems (e-commerce, banking, ride-hailing, streaming, IoT, SaaS). Name technologies only as examples of a category (for example "a message broker such as Kafka or RabbitMQ"). Use pseudo-code or diagrams instead of code in a specific language.

```markdown
# Day <n> · Architecture · <Title>

> Step <s>: <step name> · <focus from curriculum>

## In one paragraph
## The problem it solves
## How it works            (step by step; define every term)
## Picture it              (one or two mermaid diagrams)
## A real-world example    (a concrete system and how it applies there)
## Trade-offs              (when to use, when to avoid, what it costs)
## Related patterns        (and how they differ)
## Architect's checklist   (4–6 questions to ask in a design review)
## Common mistakes
## Check yourself          (3 questions, answers in a <details> block)
## Go deeper               (2–4 primary sources: books, well-known authors, reference sites)
```

Link earlier architecture articles in this repo by relative path when they relate.

## Go and React articles (600–1,000 words each)

About the technology itself. Do not tie them to the architecture article.

```markdown
# Day <n> · Go|React · <Title>

> <focus from curriculum>

## In one paragraph
## How it works
## Picture it              (mermaid diagram, when it helps)
## What good and bad look like   (short snippets)
## Why it matters          (practical impact on real code)
## Review checklist        (3–5 items)
## Check yourself          (2–3 questions, answers in <details>)
## Go deeper               (official docs first: go.dev, react.dev)
```

Use current versions of Go and React. Link earlier articles in the same track by relative path when they relate.
