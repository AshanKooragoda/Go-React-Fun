# Day 2 · React · Component trees and one-way data flow

> Where data comes from and how it flows.

## In one paragraph

A React app is a **tree of components**. Data flows in one direction: **down** the tree, from parent to child, as **props**. A child can't change its parent's data directly; instead the parent passes down a **callback**, and the child calls it to say "this happened". The parent then updates its own state, React re-renders (as in [Day 1](./01-ui-f-state-render-reconcile-commit.md)), and new props flow down again. This "data down, events up" loop means that for any value on screen you can always answer *who owns it* by walking up the tree. Most structural decisions in React come down to choosing the right component to own each piece of state.

## How it works

### The tree

Every `<Component />` you render becomes a node in the tree. React keeps this tree between renders; it's what reconciliation compares. Each node can have:

- **props**: read-only inputs from its parent,
- **state**: values it owns and can change (`useState`, `useReducer`),
- **children**: the components it renders.

### Props go down, read-only

Props are like function arguments. A component must treat them as **immutable**: it reads them, it never assigns to them or mutates objects inside them. If a component needs a value to change, that value must be state somewhere, owned by exactly one component.

### Events go up, as callbacks

To let a child influence the parent, the parent passes a function:

```tsx
<SearchBox query={query} onQueryChange={setQuery} />
```

The child calls `onQueryChange("pump")`. It doesn't know or care what the parent does with it. The parent stays the **single source of truth**.

### Lifting state up

When two siblings need the same data, move the state to their **closest common parent** and pass it down to both. This is called *lifting state up*. The opposite also matters: if only one leaf uses a value, keep the state in that leaf. State placed too high makes large parts of the tree re-render and couples unrelated components; state placed too low gets duplicated and drifts out of sync.

### When the tree gets deep

Passing a prop through five layers that don't use it (**prop drilling**) is a smell, but not always a problem. Fixes, in order of preference:

1. **Composition:** pass already-built elements as `children` so intermediate layers don't need to know about the data.
2. **Context:** for values many distant components need (theme, current user, locale). Context is covered on Day 12.
3. **An external store or server-state library** for shared, frequently changing data (Days 16–17).

Data still flows one way in all three; they just change how far it can jump.

## Picture it

```mermaid
flowchart TD
    App["DevicePage<br/>state: devices, selectedId"]
    App -- "props: devices, selectedId, onSelect" --> List["DeviceList"]
    App -- "props: device" --> Detail["DeviceDetail"]
    List -- "props: device, selected, onSelect" --> Row["DeviceRow"]
    Row -. "onSelect(id) (event up)" .-> List
    List -. "onSelect(id)" .-> App
```

Solid arrows are data going down; dotted arrows are callbacks being called. Only `DevicePage` can change `selectedId`.

## What good and bad look like

**Bad: copying props into state, creating a second source of truth.**

```tsx
function DeviceDetail({ device }: { device: Device }) {
  const [name, setName] = useState(device.name); // stale when `device` changes
  return <h2>{name}</h2>;
}
```

If the parent selects a different device, `name` still shows the old one, because initial state is only read on the first render.

**Bad: a child reaching up and mutating shared data.**

```tsx
function DeviceRow({ device }: { device: Device }) {
  return <button onClick={() => { device.selected = true; }}>{device.name}</button>;
  // mutates the parent's object; React never learns about it, nothing re-renders
}
```

**Good: one owner, data down, events up.**

```tsx
function DevicePage({ devices }: { devices: Device[] }) {
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const selected = devices.find(d => d.id === selectedId) ?? null; // derived, not stored

  return (
    <>
      <DeviceList devices={devices} selectedId={selectedId} onSelect={setSelectedId} />
      {selected && <DeviceDetail device={selected} />}
    </>
  );
}

function DeviceList({ devices, selectedId, onSelect }: DeviceListProps) {
  return (
    <ul>
      {devices.map(d => (
        <li key={d.id}>
          <button aria-pressed={d.id === selectedId} onClick={() => onSelect(d.id)}>
            {d.name}
          </button>
        </li>
      ))}
    </ul>
  );
}
```

Storing `selectedId` instead of a copy of the selected object means it can never go stale.

**Good: composition instead of drilling.**

```tsx
<Layout sidebar={<UserMenu user={user} />}>
  <Dashboard />
</Layout>
// Layout renders {sidebar} without ever knowing about `user`
```

## Why it matters

- **Debugging is predictable.** When a value on screen is wrong, you walk up the tree to the one component that owns it. Two-way binding systems make this much harder.
- **State placement is architecture at small scale.** Where state lives decides what re-renders, which components are coupled, and how easy it is to move or reuse a component.
- **Read-only props enable React's optimisations.** Memoization and the React Compiler (Day 15) rely on props not being mutated; comparing references only works if nobody changes objects in place.
- **Components become reusable.** A component that receives data and reports events, and owns nothing it doesn't need, can be dropped into another page unchanged.

## Review checklist

- Does each piece of state have exactly one owner, and is it the lowest common parent of the components that use it?
- Is any prop copied into state (`useState(props.x)`) without a deliberate reason such as an "initial value"?
- Does any component mutate props or objects received through props?
- Is the selected or current item stored as an ID rather than a duplicated object?
- Are props threaded through several layers that don't use them, where `children` or context would be clearer?

## Check yourself

1. How does a child component cause a change to data owned by its parent?
2. Two sibling components need the same filter value. Where should the state live?
3. Why is `useState(props.device.name)` a common source of bugs?

<details>
<summary>Answers</summary>

1. The parent passes a callback as a prop; the child calls it, and the parent updates its own state, which flows back down as new props.
2. In their closest common parent, passed down to both as props (lifting state up).
3. Initial state is only used on the first render. When the prop changes later, the state keeps the old value, so the UI shows stale data. Use the prop directly or derive the value during render.

</details>

## Go deeper

- Sharing State Between Components (react.dev): https://react.dev/learn/sharing-state-between-components
- Passing Props to a Component (react.dev): https://react.dev/learn/passing-props-to-a-component
- Choosing the State Structure (react.dev): https://react.dev/learn/choosing-the-state-structure
- Passing Data Deeply with Context (react.dev): https://react.dev/learn/passing-data-deeply-with-context
