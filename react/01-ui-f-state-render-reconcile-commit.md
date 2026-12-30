# Day 1 · React · UI = f(state): render, reconcile, commit

> What happens between a state change and the screen.

## In one paragraph

React's core idea is that **the UI is a function of state**: you describe what the screen should look like for the current data, and React works out how to change the real page to match. You never write "add this row, then change that label". Instead, a state change makes React call your components again (**render**), compare the new result with the previous one (**reconcile**), and apply only the differences to the DOM (**commit**). Almost every React rule (pure components, keys, the rules of hooks, effects) follows from this model, so it's the first thing to understand before reviewing React code.

## How it works

### Declarative vs imperative

Imperative UI code (classic jQuery or DOM code) describes **steps**:

```js
// imperative: you manage every change yourself
list.appendChild(row);
badge.textContent = count + 1;
if (count + 1 > 0) badge.classList.remove("hidden");
```

React code describes the **result** for a given state:

```tsx
// declarative: describe the screen for this state
function Inbox({ messages }: { messages: Message[] }) {
  return (
    <>
      {messages.length > 0 && <Badge count={messages.length} />}
      <ul>{messages.map(m => <Row key={m.id} message={m} />)}</ul>
    </>
  );
}
```

There's no "add" or "remove" step. If `messages` changes, React figures out the steps.

### The three phases

1. **Trigger.** Something changes state: `setState`, a parent re-rendering, a context value changing.
2. **Render.** React calls your component functions. They return a description of the UI (React elements). This phase must be **pure**: no network calls, no DOM changes, no mutating shared data, because React may call it more than once, pause it, or throw the result away.
3. **Reconcile.** React compares the new element tree with the previous one. Same type at the same position means "update it"; a different type means "replace it"; keys identify items in lists (Day 5).
4. **Commit.** React applies the minimal set of DOM changes, then runs effects (Day 6). Only now does the user see anything.

"Re-render" therefore does **not** mean "redraw the page". It means "call the function again and compare". Often nothing reaches the DOM at all.

## Picture it

```mermaid
flowchart LR
    T["Trigger<br/>setState / props / context"] --> R["Render<br/>call components<br/>(pure, no side effects)"]
    R --> C["Reconcile<br/>diff new tree vs old tree"]
    C --> M["Commit<br/>apply minimal DOM changes"]
    M --> E["Effects run<br/>(sync with outside world)"]
    E -. may set state .-> T
```

## What good and bad look like

**Bad: side effects and mutation during render.**

```tsx
function DeviceList({ devices }: { devices: Device[] }) {
  devices.sort((a, b) => a.name.localeCompare(b.name)); // mutates the parent's data!
  fetch("/api/track-view");                              // runs on every render
  document.title = `${devices.length} devices`;          // DOM change outside commit
  return <ul>{devices.map(d => <li key={d.id}>{d.name}</li>)}</ul>;
}
```

**Good: render only computes; side effects live elsewhere.**

```tsx
function DeviceList({ devices }: { devices: Device[] }) {
  const sorted = devices.toSorted((a, b) => a.name.localeCompare(b.name)); // new array
  useEffect(() => { document.title = `${devices.length} devices`; }, [devices.length]);
  return <ul>{sorted.map(d => <li key={d.id}>{d.name}</li>)}</ul>;
}
```

Better still, the analytics call belongs in an event handler or a data layer, not in the component at all.

## Why it matters for architecture

- **State is the architecture.** If the UI is a function of state, the important design question in a React app is *where each piece of state lives and who owns it* (Day 4). Most React bugs and performance problems trace back to state in the wrong place.
- **Purity enables the advanced features.** Concurrent rendering, Suspense, Server Components and the React Compiler all depend on render being pure. Code that breaks purity breaks them.
- **It mirrors backend thinking.** Today's architecture article says to make expensive decisions deliberately. In React, the expensive decisions are state ownership and data flow; component markup is cheap to change.

## Review checklist

- Does any component mutate props, shared objects or arrays during render (`sort`, `push`, `splice` on props)?
- Are there network calls, timers, logging or DOM writes in the render body?
- Is anything stored in state that could be computed from props or other state during render?
- Is the code written as steps (imperative DOM handling) where it could describe the result?

## Check yourself

1. What is the difference between a re-render and a DOM update?
2. Why must the render phase be pure?
3. In which phase does the user actually see changes?

<details>
<summary>Answers</summary>

1. A re-render calls the component and compares results; a DOM update only happens in commit if something actually changed.
2. React may call render multiple times, pause it, or discard it (Strict Mode, concurrent rendering), so side effects would run unpredictably.
3. Commit.

</details>

## Go deeper

- Render and Commit (react.dev): https://react.dev/learn/render-and-commit
- Keeping Components Pure (react.dev): https://react.dev/learn/keeping-components-pure
- Thinking in React (react.dev): https://react.dev/learn/thinking-in-react
- Dan Abramov, *React as a UI Runtime*: https://overreacted.io/react-as-a-ui-runtime/
