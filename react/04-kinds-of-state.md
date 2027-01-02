# Day 4 · React · Kinds of state

> Local, lifted, global, server and URL state.

## In one paragraph

"State" in a React app isn't one thing. A dropdown's open/closed flag, the currently selected device shared by a list and a detail panel, the logged-in user, the list of orders fetched from an API and the current page number in the address bar are all "state", but they have different **owners**, **lifetimes** and **sources of truth**. Most state-management pain comes from putting a piece of state in the wrong kind of place: server data copied into a global store, a filter kept in `useState` that should survive a page refresh, a modal flag in a global store that only one component reads. A good default is to classify each piece of state first (**local, lifted, global, server or URL**) and keep it as close as possible to where it's used, and to remember that a lot of what looks like state is really **derived** from other state.

## How it works

### First: is it state at all?

Before choosing where to put a value, ask whether it needs to be stored:

- Can it be **computed** from props or other state during render? (`fullName` from `first` and `last`, `visibleOrders` from `orders` and `filter`.) Then it's **derived**: compute it, don't store it. Storing it means keeping two copies in sync.
- Does it **never change**, or does changing it not need a re-render? Then it's a constant, or a ref (Day 8).

### Local state

Owned by one component, with `useState` or `useReducer` (Day 13). Examples: whether an accordion is open, the text in an uncontrolled search box, a hover index. It lives as long as that component is mounted at that position in the tree, and it is reset when the component unmounts or its `key` changes (Day 5). This should be the default.

### Lifted state

When two siblings need the same value, move it to their **closest common parent** and pass it down with props, with callbacks to change it. This is the one-way data flow from [Day 2](./02-component-trees-and-one-way-data-flow.md): for example a `DeviceList` and a `DeviceDetail` both needing `selectedId`. Lifting is still local state, just owned higher up. The cost is prop drilling if the common parent is far away.

### Global (shared client) state

State many distant components need, owned by the app rather than one component: the theme, the current user's preferences, a shopping basket before checkout, the layout of a dashboard being edited. Options:

- **Context** (Day 12) for values that change rarely, such as theme or locale. Every consumer re-renders when the value changes.
- An **external store** such as Zustand, Redux Toolkit or Jotai for frequently changing shared state; they let components subscribe to just the slice they need. React connects to them through `useSyncExternalStore`.

Global state should be small. If it keeps growing, it usually contains server or URL state in disguise.

### Server state

Data whose **source of truth is on a server**: orders, devices, users. You don't own it; you hold a **cached snapshot** that can go stale. It needs things client state doesn't: loading and error states, caching, deduplication of identical requests, refetching, invalidation after mutations, pagination. That's why dedicated tools exist:

- **Data-fetching libraries** such as TanStack Query or SWR manage a cache keyed by request (`["orders", { page: 2 }]`).
- **Frameworks with React Server Components** (such as Next.js) fetch on the server and send the rendered result; client components then only handle interactivity.
- React 19's `use` can read a promise during render together with Suspense, but caching the promise is still someone else's job.

Day 16 compares server and client state in depth.

### URL state

State that lives in the **address bar**: the route (`/devices/42`), search params (`?status=offline&page=3`) and sometimes the hash. It survives refresh, works with back/forward, and can be **shared** as a link. Filters, sort order, the selected tab on a detail page and pagination are usually URL state. Read it through your router (React Router's `useSearchParams`, Next.js's `useSearchParams`) and treat the URL as the source of truth instead of copying it into `useState`.

### Form state

Often treated as its own kind: in-progress input that isn't committed anywhere yet. It's local (or handled by a form library) until submitted, then it becomes a server mutation. React 19's `useActionState` and form actions cover the simple cases.

## Picture it

```mermaid
flowchart TD
    Q0{"Can it be computed from<br/>props or other state?"} -- yes --> DER["Derived: compute in render<br/>(not state)"]
    Q0 -- no --> Q1{"Is the source of truth<br/>on a server?"}
    Q1 -- yes --> SRV["Server state<br/>data-fetching cache / server components"]
    Q1 -- no --> Q2{"Should it survive refresh<br/>or be shareable as a link?"}
    Q2 -- yes --> URL["URL state<br/>route + search params"]
    Q2 -- no --> Q3{"Used by one component?"}
    Q3 -- yes --> LOC["Local state<br/>useState / useReducer"]
    Q3 -- no --> Q4{"Used by nearby components?"}
    Q4 -- yes --> LIFT["Lifted state<br/>closest common parent"]
    Q4 -- no --> GLB["Global state<br/>context or external store"]
```

## What good and bad look like

**Bad: storing derived state.**

```tsx
const [orders, setOrders] = useState<Order[]>([]);
const [openOrders, setOpenOrders] = useState<Order[]>([]);
useEffect(() => setOpenOrders(orders.filter(o => o.open)), [orders]); // extra render, can drift
```

**Good: derive it.**

```tsx
const openOrders = orders.filter(o => o.open); // useMemo only if profiling shows it's slow
```

**Bad: server data copied into a global store by hand.**

```tsx
useEffect(() => {
  fetch("/api/devices").then(r => r.json()).then(setDevicesInStore); // no cache, no races handled
}, []);
```

**Good: a server-state cache.**

```tsx
const { data: devices, isPending, error } = useQuery({
  queryKey: ["devices"],
  queryFn: fetchDevices,
});
```

**Bad: a filter that disappears on refresh.**

```tsx
const [status, setStatus] = useState("all");
```

**Good: the URL owns it.**

```tsx
const [params, setParams] = useSearchParams();
const status = params.get("status") ?? "all";
```

**Bad: a modal's `isOpen` in a global store** that only one component reads. **Good:** local `useState` in that component.

## Why it matters

- **Fewer sync bugs.** Each piece of data has one source of truth. Two copies (server data in a store, URL params in `useState`) eventually disagree.
- **Less code.** Server-state libraries replace hand-written loading flags, caching and refetch logic; derived values replace effects that "keep things in sync".
- **Better performance.** State kept low in the tree re-renders less of it. Global state changes can re-render large parts of the app.
- **Better UX.** URL state gives shareable links, working back buttons and refresh-safe screens for free.

## Review checklist

- Is any stored state actually derivable from props or other state?
- Is server data handled by a cache (data-fetching library or server components) rather than copied into `useState` or a global store?
- Do filters, sort order, pagination and selected tabs live in the URL where users expect them to survive refresh?
- Is each piece of state owned by the lowest component that needs it?
- Is global state small, and does context hold only values that change rarely?

## Check yourself

1. A table has a search box; the visible rows are `rows.filter(matches(query))`. Which parts are state and which are derived?
2. Why is a list of orders fetched from an API a poor fit for plain global client state?
3. A product list's sort order resets when users press back after opening a product. What kind of state should the sort order be?

<details>
<summary>Answers</summary>

1. `query` is state (local or URL). `rows` is server state. The visible rows are derived: compute them during render.
2. The server is the source of truth, so the copy can go stale. It needs loading and error states, caching, deduplication, refetching and invalidation after mutations, which data-fetching libraries provide and a plain store doesn't.
3. URL state (a search param such as `?sort=price`), so it survives navigation, refresh and sharing.

</details>

## Go deeper

- Managing State (react.dev): https://react.dev/learn/managing-state
- Choosing the State Structure (react.dev): https://react.dev/learn/choosing-the-state-structure
- Sharing State Between Components (react.dev): https://react.dev/learn/sharing-state-between-components
- You Might Not Need an Effect (react.dev): https://react.dev/learn/you-might-not-need-an-effect
- TanStack Query overview: https://tanstack.com/query/latest/docs/framework/react/overview
