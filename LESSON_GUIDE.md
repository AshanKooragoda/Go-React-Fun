# How each lesson is written

The reader is an experienced Go developer with some React. The goal is understanding concepts and architecture well enough to **review code**, not to practise typing code. Keep code snippets short and only there to make a concept recognisable in a review.

## Daily routine

1. `git pull`
2. Find the next lesson: the first entry in `curriculum.json` whose `path` file does not exist yet.
3. Write that file using the structure below.
4. `python3 tools/update_readme.py`
5. Commit as `Day <n>: <title>` and push to `main`.

Write exactly one lesson per day, even if days were missed.

## Lesson structure

```markdown
# Day <n> · <Track> <trackIndex> · <Title>

> **Question for today:** <question from curriculum.json>

## In one paragraph
Plain-language summary a teammate would understand.

## The concept
The explanation, built up step by step. Use concrete examples from Go backends
and React frontends. Define every term the first time it appears.

## Picture it
A mermaid diagram (flowchart, sequence or C4-style) of the idea.

## How it looks in real code
One or two short snippets: what the good version looks like and what the bad
version looks like, so it is recognisable in a PR.

## Trade-offs
When this is the right choice, when it is not, and what it costs.

## Code review checklist
- 4 to 6 concrete things to check in a PR, starting with the curriculum's reviewFocus.

## Common mistakes in AI-generated code
2 to 4 patterns AI assistants often produce for this topic, and why they are wrong.

## Check yourself
3 questions to answer without looking back. Put the answers in a collapsed
<details> block.

## Connects to
Links to earlier lessons in this repo that relate, and what comes next.

## Go deeper
2 to 4 links to primary sources (go.dev, react.dev, well-known books or authors).
```

Review days (`reviews/week-NN.md`) instead list the week's lessons, give the review exercise from the curriculum, a step-by-step way to do it using the week's checklists, and a blank "My findings" section.
