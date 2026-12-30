# Day 1 · Go · How a Go program runs

> Compiler, static binary and runtime: what happens when a Go service starts.

## In one paragraph

A Go service is compiled ahead of time into a single native binary that already contains everything it needs: your code, every dependency, and the **Go runtime** (scheduler, garbage collector, memory allocator, network poller). There is no VM to install and usually no shared libraries to load. When the binary starts, the runtime sets itself up, package-level variables and `init()` functions run in dependency order, and then `main()` runs. When `main()` returns, the process exits, even if other goroutines are still running. Those facts shape how Go services are deployed, started and shut down.

## How it works

### 1. Build time: from source to one binary

```mermaid
flowchart LR
    S["your .go files<br/>+ module dependencies<br/>(go.mod / go.sum)"] --> C["go build<br/>(compiler + linker)"]
    R["Go runtime<br/>scheduler, GC, allocator,<br/>netpoller"] --> C
    C --> B["one native binary<br/>linux/amd64, linux/arm64, ..."]
```

- `go build` compiles every package in the module graph and **links them statically**, together with the runtime.
- With `CGO_ENABLED=0` the binary has no dependency on the system C library, so it runs in a `scratch` or distroless container.
- Cross-compiling is just environment variables: `GOOS=linux GOARCH=arm64 go build`. This is why Go is popular for CLIs, edge devices and containers.
- Values can be stamped in at link time, for example the version: `-ldflags "-X main.version=1.4.2"`.

### 2. Start-up: the order things run in

1. The OS loads the binary and jumps into the **runtime's** entry point (not your `main`).
2. The runtime sets up the heap, the garbage collector, the scheduler and the first goroutine. It reads `GOMAXPROCS` (how many OS threads may run Go code at once; it respects container CPU limits in recent Go versions) and settings like `GOGC` and `GOMEMLIMIT`.
3. **Package initialisation**: for every imported package, in dependency order, package-level variables are initialised and then its `init()` functions run. Your `main` package is initialised last.
4. `main.main()` runs on the main goroutine.

### 3. Running: your code plus the runtime

While your code runs, the runtime is always working alongside it:

- the **scheduler** multiplexes many goroutines onto a few OS threads (Day 2),
- the **garbage collector** frees memory concurrently with your code (Day 3),
- the **network poller** parks goroutines waiting on sockets, so blocking-style code like `conn.Read` doesn't block an OS thread.

### 4. Exit: `main` returning ends everything

When `main()` returns or `os.Exit` is called, the process ends **immediately**. Other goroutines are not waited for, and `defer` statements in `main` do not run on `os.Exit` (or `log.Fatal`, which calls it). That's why services need an explicit graceful-shutdown path (Day 43).

## Picture it

```mermaid
sequenceDiagram
    participant OS
    participant RT as Go runtime
    participant Pkgs as Imported packages
    participant Main as main()
    OS->>RT: start process
    RT->>RT: set up heap, GC, scheduler, GOMAXPROCS
    RT->>Pkgs: init package vars and init() in dependency order
    Pkgs-->>RT: done
    RT->>Main: run main.main()
    Main->>Main: wire dependencies, start servers and goroutines
    Main-->>OS: return or os.Exit → process ends (other goroutines stop)
```

## What good and bad look like

**Bad: hidden work at start-up.** Package-level side effects run before `main`, with no context, no config and no way to handle errors.

```go
// db/db.go
var Pool = mustConnect(os.Getenv("DATABASE_URL")) // runs at import time!

func init() {
    http.DefaultServeMux.HandleFunc("/debug", debugHandler) // global side effect
}
```

Problems for a reviewer: any package that imports `db` now needs a database to even start (tests included), failures panic before logging is set up, and nothing in `main` shows that this dependency exists.

**Good: `main` does the wiring, explicitly.**

```go
func main() {
    if err := run(context.Background()); err != nil {
        slog.Error("startup failed", "err", err)
        os.Exit(1)
    }
}

func run(ctx context.Context) error {
    cfg, err := config.Load()
    if err != nil {
        return err
    }
    pool, err := pgxpool.New(ctx, cfg.DatabaseURL)
    if err != nil {
        return err
    }
    defer pool.Close()

    svc := devices.NewService(devices.NewRepo(pool))
    srv := &http.Server{Addr: cfg.Addr, Handler: api.NewRouter(svc)}
    return srv.ListenAndServe()
}
```

Everything the service depends on is visible in one place, errors are handled, and `defer` runs because only the outer `main` calls `os.Exit`.

## Why it matters for architecture

- **Deployment model:** one static binary means tiny container images, fast start-up and easy rollouts. That makes Go a good fit for microservices, sidecars and edge or IoT devices (see today's architecture article on expensive-to-change decisions; the runtime platform is one of them).
- **Composition root:** `main` is where the architecture becomes concrete. Reading a service's `main.go` is the fastest way to see its real components and dependencies.
- **Lifecycle:** because `main` returning kills everything, start-up and shutdown order is a design concern, not a detail.

## Review checklist

- Does any package do real work (connect, read files, register globals) in `init()` or package-level variables?
- Is `main` (or a `run` function) the single place where dependencies are created and wired?
- Are `log.Fatal` / `os.Exit` used only in `main`, never in library code?
- Are build-time values (version, commit) injected with `-ldflags` rather than hard-coded?
- Is there a shutdown path, or does the service rely on being killed?

## Check yourself

1. Why can a Go binary run in a `scratch` container while a Python app can't?
2. In what order do package variables, `init()` and `main()` run?
3. What happens to running goroutines when `main` returns?

<details>
<summary>Answers</summary>

1. It's statically linked with the runtime and (with `CGO_ENABLED=0`) has no dependency on system libraries or an interpreter.
2. Package variables, then `init()`, for each package in dependency order; the `main` package last; then `main()`.
3. They're stopped immediately with the process. Nothing waits for them unless you build that in.

</details>

## Go deeper

- How to Write Go Code: https://go.dev/doc/code
- The Go spec, Program initialization and execution: https://go.dev/ref/spec#Program_initialization_and_execution
- Container-aware GOMAXPROCS (Go blog): https://go.dev/blog/container-aware-gomaxprocs
- Mat Ryer, *How I write HTTP services in Go after 13 years*: https://grafana.com/blog/2024/02/09/how-i-write-http-services-in-go-after-13-years/
