# Day 3 · Go · Memory: stack, heap, escape analysis, GC

> Where values live and what the GC costs a service.

## In one paragraph

Every Go value lives either on a **goroutine's stack** or on the **heap**. Stack memory is nearly free: it's reclaimed automatically when the function returns. Heap memory must be found and freed by the **garbage collector** (GC). You don't choose where a value goes; the compiler decides with **escape analysis**: if it can prove a value isn't used after the function returns, it stays on the stack, otherwise it "escapes" to the heap. Go's GC is **concurrent** and **non-moving**, with pauses usually well under a millisecond, but it still costs CPU in proportion to how much you allocate and how much live memory you hold. Two knobs, `GOGC` and `GOMEMLIMIT`, let you trade CPU for memory. For most services, the cheapest GC work is the allocation you never make.

## How it works

### Stacks

Each goroutine starts with a small stack (a few KB; since Go 1.19 the runtime picks the starting size from the average stack use it has observed). When a function needs more, the runtime allocates a bigger stack and **copies** the old one over, fixing up pointers. That's why pointers into the stack are only allowed when the compiler can prove they never outlive it. Stack allocation is just moving the stack pointer, and freeing is returning.

### Escape analysis

At compile time the compiler tracks where each value's address flows. A value **escapes** to the heap when, for example:

- a pointer to it is **returned** or stored somewhere that outlives the call (a global, a struct on the heap, a channel),
- it's **captured by a closure** that outlives the function (such as a goroutine),
- it's converted to an **interface** and the compiler can't see what the callee does with it (common with `fmt.Println`, `any` parameters, and calls through interfaces),
- its size is **unknown or too large** at compile time (`make([]byte, n)` with a large or variable `n`; recent releases keep the backing array of small variable-size slices on the stack in more cases).

You can see the decisions with:

```
go build -gcflags='-m' ./...
# ./order.go:12:9: &Order{...} escapes to heap
# ./order.go:20:14: buf does not escape
```

### The garbage collector

Go's GC is a **concurrent mark-and-sweep** collector:

1. **Mark setup:** a very short stop-the-world pause turns on the **write barrier**, which records pointer writes made while marking runs.
2. **Concurrent mark:** starting from **roots** (stacks, globals), the GC marks everything reachable, using about 25% of `GOMAXPROCS` worth of CPU plus **mark assists**: goroutines that allocate quickly are made to do some marking themselves, which shows up as latency in your request handlers.
3. **Mark termination:** another short pause.
4. **Sweep:** unmarked memory is reclaimed lazily, as new allocations need space.

It doesn't move objects and isn't generational. In Go 1.26 the **Green Tea** collector (an experiment in 1.25) became the default; it scans memory page by page instead of chasing individual objects, which improves CPU cache use and cuts GC CPU cost noticeably for many programs without changing the model above.

### When does a cycle start?

The **pacer** starts a cycle based on heap growth:

- **`GOGC`** (default 100): start the next cycle when the heap reaches live heap × (1 + GOGC/100). With 200 MB live, the target is about 400 MB. Higher means fewer cycles and more memory; `off` disables it.
- **`GOMEMLIMIT`** (since Go 1.19): a **soft memory limit** for the whole runtime. As memory approaches it, the GC runs more often, whatever `GOGC` says. Set it a bit below a container's memory limit to avoid out-of-memory kills.

## Picture it

```mermaid
flowchart TD
    V["new value in a function"] --> Q{"Does its address<br/>outlive the call<br/>or is its size unknown?"}
    Q -- no --> S["Stack<br/>freed on return, no GC cost"]
    Q -- yes --> H["Heap<br/>allocated by the runtime"]
    H --> G["GC cycle when heap hits target<br/>live × (1 + GOGC/100) or GOMEMLIMIT"]
    G --> M["Mark reachable (concurrent)<br/>+ mark assists from allocating goroutines"]
    M --> W["Sweep unreachable<br/>(lazily)"]
```

## What good and bad look like

**Bad: a pointer for no reason.**

```go
func newPoint(x, y int) *Point { return &Point{x, y} } // escapes: returned pointer
```

**Good: return small values by value.**

```go
func newPoint(x, y int) Point { return Point{x, y} } // stays with the caller, often on the stack
```

**Bad: growing a slice in a hot loop.**

```go
var out []Reading
for _, r := range raw {
    out = append(out, parse(r)) // repeated reallocation and copying
}
```

**Good: allocate once when the size is known.**

```go
out := make([]Reading, 0, len(raw))
```

**Good: measure before and after.**

```go
func BenchmarkParse(b *testing.B) {
    b.ReportAllocs()
    for b.Loop() { // Go 1.24+
        parse(sample)
    }
}
// BenchmarkParse-8   3120 ns/op   480 B/op   6 allocs/op
```

**Good: a container-aware limit.**

```
GOMEMLIMIT=900MiB   # container limit 1 GiB, leave headroom for non-Go memory
```

## Why it matters

- **GC cost follows allocation rate.** A service allocating 1 GB/s runs the GC far more often than one allocating 50 MB/s with the same live heap. Cutting allocations on the hot path usually beats tuning knobs.
- **Tail latency.** Pauses are tiny, but mark assists and the CPU used by background marking add latency to requests during a cycle. It shows up at p99, not in averages.
- **Memory vs CPU is a dial.** Raising `GOGC` uses more memory to spend less CPU on GC; `GOMEMLIMIT` puts a ceiling on that memory. Pick based on which resource is scarcer for the service.
- **Pointers cost the GC.** The GC has to scan every pointer in live memory. Huge in-memory caches of pointer-rich structs (maps of `*Item`, `[]string`) make every cycle slower; pointer-free layouts scan faster.
- **Don't guess.** `go test -bench -benchmem`, heap and allocation profiles from `pprof`, `GODEBUG=gctrace=1` and the `runtime/metrics` package tell you what's actually happening.

## Review checklist

- Is this optimisation backed by a benchmark or profile, or is it a guess?
- On the hot path, are slices and maps pre-sized when the size is known?
- Are small structs returned by value rather than by pointer without a reason?
- Is `GOMEMLIMIT` set for services running under a container memory limit?
- Is `sync.Pool` used only for genuinely hot, short-lived buffers, and are pooled objects reset before reuse?

## Check yourself

1. Name two reasons a value might escape to the heap.
2. A service has a live heap of 300 MB and `GOGC=100`. Roughly when will the next GC cycle start, and what changes if you set `GOMEMLIMIT=500MiB`?
3. Why can a fast-allocating goroutine see higher latency during a GC cycle?

<details>
<summary>Answers</summary>

1. Any two of: a pointer to it is returned or stored somewhere that outlives the call; it's captured by a closure that outlives the function; it's passed as an interface the compiler can't analyse; its size is too large or unknown at compile time.
2. At about 600 MB of heap (300 × 2). With a 500 MiB soft limit, the GC starts cycles earlier to stay under the limit, trading more GC CPU for less memory.
3. Because of mark assists: while marking is running, goroutines that allocate are made to do some of the marking work themselves, proportional to how much they allocate.

</details>

## Go deeper

- A Guide to the Go Garbage Collector: https://go.dev/doc/gc-guide
- Go 1.26 release notes (Green Tea GC): https://go.dev/doc/go1.26
- Go blog, *The Green Tea Garbage Collector*: https://go.dev/blog/greenteagc
- Go FAQ, *How do I know whether a variable is allocated on the heap or the stack?*: https://go.dev/doc/faq#stack_or_heap
- `runtime/metrics` package documentation: https://pkg.go.dev/runtime/metrics
