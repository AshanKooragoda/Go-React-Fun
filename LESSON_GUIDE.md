# How the daily articles are written

The reader is an experienced Go developer with some React whose goal is to become a **Software Architect**. They read to understand concepts and patterns well enough to make design decisions and review code (including AI-written code). These are reading articles, not coding drills. Keep code snippets short and only there to make an idea recognisable.

## Daily routine

1. `git pull`
2. Find the next day: the first entry in `curriculum.json` → `days` where any of its 3 article files does not exist.
3. Write all 3 articles for that day (Architecture, Go, React) at their `path`. Skip any that already exist.
4. `python3 tools/update_readme.py` (updates README.md and GOAL.md)
5. Commit as `Day <n>: <architecture title>` and push to `main`.

Write exactly one day (3 articles) per run, even if days were missed.

## Architecture article (the main one, 1,200–1,800 words)

```markdown
# Day <n> · Architecture · <Title>

> Step <s>: <step name> · <focus from curriculum>

## In one paragraph
## The problem it solves
## How it works            (step by step; define every term)
## Picture it              (mermaid diagram)
## In a Go + React system  (where it shows up in a backend and a frontend; short snippets)
## Trade-offs              (when to use, when to avoid, what it costs)
## Related patterns        (and how they differ)
## Architect's review checklist   (4–6 things to check in a design or PR)
## Common mistakes         (including what AI-generated code tends to get wrong)
## Check yourself          (3 questions, answers in a <details> block)
## Go deeper               (2–4 primary sources)
```

## Go and React articles (600–1,000 words each)

```markdown
# Day <n> · Go|React · <Title>

> <focus from curriculum>

## In one paragraph
## How it works
## Picture it              (mermaid diagram, when it helps)
## What good and bad look like   (short snippets)
## Why it matters for architecture   (link to the same day's architecture article when there is a connection)
## Review checklist        (3–5 items)
## Check yourself          (2–3 questions, answers in <details>)
## Go deeper               (official docs first: go.dev, react.dev)
```

Use current versions of Go and React. Link earlier articles in this repo by relative path when they relate.
