# Day 2 · Go · Goroutines and the G/M/P scheduler

> Why goroutines are cheap and what happens when one blocks.

## In one paragraph

A goroutine is a function running concurrently, managed by the **Go runtime** rather than the operating system. It starts with a tiny, growable stack (a few kilobytes), so a service can run hundreds of thousands of them. The runtime's scheduler maps many goroutines (**G**) onto a small number of OS threads (**M**, for machine), and only a thread holding a **P** (processor, a scheduling context) may run Go code. There are `GOMAXPROCS` Ps, so that's how many goroutines run truly in parallel. When a goroutine blocks on a channel, a lock, a timer or the network, the runtime parks it and runs another on the same thread. When it blocks in a system call, the runtime hands the P to another thread. This is why plain, blocking-style Go code scales so well.

## How it works

### The three letters

- **G (goroutine):** a function plus its stack, its instruction pointer and a status (runnable, running, waiting). Created by `go f()`. Costs roughly a few KB to start; the stack grows and shrinks as needed by copying.
- **M (machine):** an OS thread. The runtime creates them as needed; many may exist, most idle or blocked in system calls.
- **P (processor):** a token that lets an M run Go code, plus a **local run queue** of runnable Gs (up to 256) and per-P caches like the memory allocator's. The number of Ps equals `GOMAXPROCS`, which defaults to the number of CPUs available to the process, and since Go 1.25 also respects container CPU limits (see [Day 1](./01-how-a-go-program-runs.md)).

The rule: **an M must hold a P to run a G.**

### Picking the next goroutine

When an M with a P needs work, it looks in order:

1. the P's `runnext` slot (a just-woken goroutine, run next for locality),
2. the P's local run queue,
3. the **global run queue** (checked every so often too, for fairness),
4. the **network poller**, for goroutines whose sockets are now ready,
5. **work stealing**: take half of another P's local queue.

Work stealing keeps all CPUs busy without a central lock on every scheduling decision.

### What happens when a goroutine blocks

| Blocks on | What the runtime does | Cost |
|---|---|---|
| channel, mutex, `sync.WaitGroup`, `time.Sleep` | G is parked off the run queue; M picks another G | very cheap, no OS involvement |
| network I/O (`conn.Read`) | G parked; the socket is registered with the **netpoller** (epoll, kqueue, IOCP); G becomes runnable when data arrives | cheap, no thread blocked |
| blocking system call (file I/O, some cgo calls) | M blocks inside the kernel; its P is handed to another M (new or idle) so other Gs keep running | an extra OS thread while it lasts |
| long CPU loop | since Go 1.14 the runtime **preempts** it asynchronously (via a signal) after about 10 ms so others get a turn | small |

A background thread called **sysmon** watches for long system calls and long-running goroutines and triggers the handoff or preemption.

## Picture it

```mermaid
flowchart TB
    subgraph P1["P1 (local run queue)"]
        direction LR
        g2["G2"] --- g3["G3"] --- g4["G4"]
    end
    subgraph P2["P2 (local run queue)"]
        direction LR
        g6["G6"]
    end
    GQ["Global run queue<br/>G7, G8"]
    NP["Netpoller<br/>G9 waiting on socket"]
    M1["M1 (OS thread)<br/>running G1"] --- P1
    M2["M2 (OS thread)<br/>running G5"] --- P2
    M3["M3 blocked in syscall<br/>(P handed off)"]
    P2 -. steals half .-> P1
    NP -. ready .-> GQ
```

## What good and bad look like

**Bad: a goroutine nobody can stop or wait for.**

```go
func handle(w http.ResponseWriter, r *http.Request) {
    go sendAuditEvent(r) // fire and forget: may outlive the request,
                         // panics crash the process, shutdown loses it
    w.WriteHeader(http.StatusAccepted)
}
```

**Bad: one goroutine per item with no limit.**

```go
for _, id := range deviceIDs { // 500,000 IDs
    go poll(id) // goroutines are cheap; the database and sockets they open are not
}
```

**Good: bounded concurrency and a clear owner that waits.**

```go
g, ctx := errgroup.WithContext(ctx)
g.SetLimit(32) // at most 32 polls at once

for _, id := range deviceIDs {
    g.Go(func() error { return poll(ctx, id) }) // per-iteration id since Go 1.22
}
return g.Wait() // the caller owns the lifetime of every goroutine it started
```

**Good: blocking-style code is fine.**

```go
n, err := conn.Read(buf) // looks blocking; the netpoller parks only this goroutine
```

There's no need for callbacks or async/await. The runtime does the event loop for you.

## Why it matters

- **Simple code scales.** One goroutine per connection or request is a normal, efficient design in Go, unlike one OS thread per request in many other runtimes.
- **Cheap does not mean free.** Each goroutine holds its stack and whatever it references. Leaked goroutines (blocked forever on a channel nobody writes to) are a common cause of slowly rising memory (Day 19 covers leaks and lifetimes).
- **The real limit is downstream.** Goroutines make it trivial to open 10,000 database connections or HTTP calls at once. Concurrency limits protect your dependencies, not the scheduler.
- **Blocking syscalls and cgo cost threads.** Heavy file I/O or cgo calls can grow the number of OS threads; the default hard limit is 10,000 (`debug.SetMaxThreads`).
- **`GOMAXPROCS` matters in containers.** Too high a value against a small CPU quota causes throttling and latency spikes; current Go versions set it from the container limit automatically.

## Review checklist

- Does every `go` statement have an owner that waits for it or can cancel it (`context`, `errgroup`, `WaitGroup`)?
- Is concurrency bounded when the number of items comes from user input or data size?
- Can every goroutine exit: is there a path that unblocks it on shutdown or cancellation?
- Are panics in background goroutines handled, knowing a panic in any goroutine crashes the whole process?
- Is anything overriding `GOMAXPROCS` without a reason?

## Check yourself

1. What does a P represent, and why can't an M run Go code without one?
2. A goroutine calls `conn.Read` on a TCP socket and another makes a blocking file system call. How does the runtime treat each?
3. Why can launching one goroutine per item still overload a system?

<details>
<summary>Answers</summary>

1. A P is a scheduling context: permission to run Go code, plus a local run queue and per-P caches. Limiting Ps to `GOMAXPROCS` caps true parallelism and lets each P schedule without global locks.
2. The network read parks the goroutine and registers the socket with the netpoller, so the thread runs other goroutines. The file syscall blocks the OS thread, so the runtime hands its P to another thread to keep running Go code.
3. Goroutines themselves are cheap, but each one may hold memory and open connections, files or requests to downstream services, which have real limits.

</details>

## Go deeper

- Effective Go, Goroutines: https://go.dev/doc/effective_go#goroutines
- The scheduler design notes in the Go source: https://github.com/golang/go/blob/master/src/runtime/proc.go
- Dmitry Vyukov, *Scalable Go Scheduler Design Doc*: https://golang.org/s/go11sched
- Go blog, *Container-aware GOMAXPROCS*: https://go.dev/blog/container-aware-gomaxprocs
- `golang.org/x/sync/errgroup` documentation: https://pkg.go.dev/golang.org/x/sync/errgroup
