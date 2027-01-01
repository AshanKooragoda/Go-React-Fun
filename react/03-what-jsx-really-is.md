# Day 3 · React · What JSX really is

> Elements, components and what JSX compiles to.

## In one paragraph

JSX is **syntax sugar**, not HTML and not a template language. A compiler (TypeScript, Babel, SWC or esbuild) turns every JSX tag into a **function call** that returns a **React element**: a small, plain, immutable JavaScript object that *describes* what should be on screen (`{ type: "button", props: { children: "Save" } }`). Nothing is rendered when that object is created. React later walks the tree of elements, calls your **components** (functions that return elements) and reconciles the result with what is on screen, as in [Day 1](./01-ui-f-state-render-reconcile-commit.md). Once you see JSX as "a nicer way to write nested object literals", most of its rules (one root, expressions in braces, `className`, capitalised component names, keys) stop being arbitrary.

## How it works

### The compiler step

Since React 17 the default is the **automatic JSX runtime**. This JSX:

```tsx
<Button variant="primary" onClick={save}>Save</Button>
```

compiles to roughly:

```js
import { jsx as _jsx } from "react/jsx-runtime";

_jsx(Button, { variant: "primary", onClick: save, children: "Save" });
```

The compiler inserts the import itself, which is why you no longer need `import React from "react"` in every file. Other details:

- Several children become an array, compiled with `jsxs` (the "s" marks a static list, so React won't warn about missing keys).
- `key` is passed as a separate argument, not inside props: `_jsx("li", { children: name }, id)`.
- In development, `jsxDEV` is used instead, adding source locations for better warnings.
- In TypeScript this is `"jsx": "react-jsx"` in `tsconfig.json`; `"preserve"` leaves JSX for another tool (such as a bundler) to transform.
- The older classic runtime compiled to `React.createElement(type, props, ...children)`. You'll still see it in old code and articles; the idea is the same.

### What an element is

An element is an object like this (React 19):

```js
{
  $$typeof: Symbol.for("react.transitional.element"), // marks it as a real element
  type: Button,            // a string for host elements ("div"), or a component function
  key: null,
  props: { variant: "primary", onClick: save, children: "Save" },
}
```

- It's **immutable**: you never change an element, you create a new one on the next render.
- It's **cheap**: creating thousands per render is normal.
- `$$typeof` is a Symbol so that JSON coming from a server can't pretend to be an element (a guard against injection).
- In React 19, `ref` is a normal prop for function components, so it lives in `props` too.

### Element, component, instance

- A **component** is a function (`function Button(props) { ... }`) that returns elements.
- An **element** is the description returned by JSX: "a `Button` with these props".
- The **instance** is what React keeps internally for an element at a position in the tree: its state, effects and refs (a "fiber").

You write components, you create elements, React manages instances.

### Why capitalisation matters

The compiler looks at the first letter: `<div>` becomes the **string** `"div"` (a host element React hands to the DOM), while `<Div>` becomes a **reference** to the variable `Div`. A lowercase component name (`<myCard />`) silently renders an unknown DOM tag instead of your component.

### Braces hold expressions

Inside `{}` you can put any JavaScript **expression** (a value), but not **statements** (`if`, `for`), because the contents end up as an argument to a function call. So conditions use `&&`, `? :` or an early `return` before the JSX, and lists use `.map()`. Attribute names follow the DOM properties: `className`, `htmlFor`, `tabIndex`. A JSX expression must have **one root** for the same reason a function can only return one value; a fragment `<>...</>` groups children without adding a DOM node.

## Picture it

```mermaid
flowchart LR
    J["JSX in .tsx<br/>&lt;Button variant='primary'&gt;Save&lt;/Button&gt;"] --> C["Compiler<br/>(TS / Babel / SWC / esbuild)"]
    C --> F["jsx(Button, { variant, children })"]
    F --> E["Element object<br/>{ type: Button, props }"]
    E --> R["React render<br/>calls Button(props)"]
    R --> E2["More elements<br/>{ type: 'button', ... }"]
    E2 --> D["Reconcile + commit<br/>to the DOM"]
```

## What good and bad look like

**Bad: calling a component as a function.**

```tsx
return <div>{DeviceCard({ device })}</div>;
```

This runs `DeviceCard` as part of the parent. Its hooks become the **parent's** hooks, it has no instance of its own, and rendering it conditionally breaks the rules of hooks (Day 7).

**Good: render it as an element and let React call it.**

```tsx
return <div><DeviceCard device={device} /></div>;
```

**Bad: `&&` with a number.**

```tsx
{alerts.length && <AlertBadge count={alerts.length} />} // renders "0" when empty
```

**Good: make the condition a boolean.**

```tsx
{alerts.length > 0 && <AlertBadge count={alerts.length} />}
```

**Bad: defining a component inside another component.**

```tsx
function Page() {
  function Row(props: RowProps) { /* ... */ } // a new function every render
  return <Row {...row} />;                    // new `type` → React remounts it, state is lost
}
```

**Good: define components at module level** so the element's `type` stays the same between renders.

## Why it matters

- **Reconciliation compares `type` and `key`.** Because elements are just objects, React decides "same component, update it" or "different, remount it" by comparing those fields. Knowing this explains lost input state, remounting bugs and why keys matter (Day 5).
- **Elements are values.** You can store them in variables, pass them as props (`sidebar={<UserMenu />}`) or return them from functions. Composition patterns later in this track build on that.
- **Rendering is not DOM work.** Creating elements is cheap; React decides what actually touches the DOM. Premature "avoid JSX in loops" advice is usually wrong.
- **Tooling depends on the transform.** Build errors like "React is not defined" or wrong `jsx` settings in `tsconfig.json` make sense once you know a compiler is rewriting your files.

## Review checklist

- Are all components defined at module level, not inside other components?
- Are components rendered as `<Component />`, never called as functions?
- Do `&&` conditions use real booleans, so `0` or `""` can't leak into the UI?
- Do component names start with a capital letter?
- Is the project using the automatic runtime (`"jsx": "react-jsx"` or the bundler's equivalent)?

## Check yourself

1. What does `<Card title="Pump 7" />` compile to with the automatic runtime, and what does that call return?
2. Why does `<card />` not render your `card` component?
3. What goes wrong if you write `{Card({ title })}` instead of `<Card title={title} />`?

<details>
<summary>Answers</summary>

1. Roughly `jsx(Card, { title: "Pump 7" })` from `react/jsx-runtime`. It returns a React element: a plain object with `type: Card` and `props: { title: "Pump 7" }`. Nothing is rendered until React processes it.
2. Lowercase tags compile to strings, so it becomes the host element `"card"` (an unknown DOM tag), not a reference to your function.
3. `Card` runs immediately inside the parent's render. It gets no instance of its own, its hooks are attached to the parent, and rendering it conditionally changes the parent's hook order.

</details>

## Go deeper

- Writing Markup with JSX (react.dev): https://react.dev/learn/writing-markup-with-jsx
- JavaScript in JSX with Curly Braces (react.dev): https://react.dev/learn/javascript-in-jsx-with-curly-braces
- Introducing the New JSX Transform (React blog): https://legacy.reactjs.org/blog/2020/09/22/introducing-the-new-jsx-transform.html
- `createElement` reference (react.dev): https://react.dev/reference/react/createElement
- TypeScript `jsx` compiler option: https://www.typescriptlang.org/tsconfig/#jsx
