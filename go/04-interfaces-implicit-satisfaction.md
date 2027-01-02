# Day 4 · Go · Interfaces: implicit satisfaction

> How Go interfaces work and the nil-interface trap.

## In one paragraph

A Go **interface** is a set of method signatures. Any type that has those methods **satisfies** the interface automatically: there is no `implements` keyword, and the type doesn't need to know the interface exists. This is **implicit (structural) satisfaction**, and it's what lets you define an interface long after, and far away from, the types that satisfy it. At run time an interface value is a **pair**: a pointer to type information and a pointer to the data. That pair explains almost every surprise interfaces cause, including the famous **nil-interface trap**, where a function returns a "nil" error that is not `== nil`.

## How it works

### Satisfaction is checked by the compiler, by shape

```go
type Writer interface {
    Write(p []byte) (n int, err error)
}
```

Any type with a `Write([]byte) (int, error)` method is a `Writer`: `*os.File`, `*bytes.Buffer`, `*gzip.Writer`, or your own type. The check happens at compile time wherever you *use* a value as a `Writer` (assign it, pass it, return it). If a method is missing, you get an error at that point, not at the type declaration.

If you want the error at the declaration, add a compile-time assertion:

```go
var _ io.Writer = (*AuditLog)(nil) // fails to compile if *AuditLog stops satisfying io.Writer
```

### Method sets decide who satisfies what

- The method set of a value type `T` contains methods declared with a **value receiver** `(t T)`.
- The method set of `*T` contains methods with **both** value and pointer receivers.

So if `Write` has a pointer receiver `func (l *AuditLog) Write(...)`, then `*AuditLog` is a `Writer` but `AuditLog` is not. The reason: a value stored in an interface isn't addressable, so Go can't take its address to call a pointer method on it.

### What an interface value looks like at run time

An interface value is two machine words:

- **Non-empty interfaces** (`io.Writer`) are an `iface`: a pointer to an **itab** (the concrete type plus a table of method pointers for this interface/type pair) and a **data** pointer.
- The **empty interface** `any` (`interface{}`) is an `eface`: a pointer to the **type** and a **data** pointer. No method table is needed.

Calling `w.Write(p)` loads the function pointer from the itab and calls it with the data pointer: one indirect call. Itabs are cached by the runtime, so the lookup happens once per type pair. Storing a non-pointer value in an interface usually means copying it to the heap (see [Day 3](./03-memory-stack-heap-escape-analysis-gc.md)), although small values and constants are often optimised.

### The nil-interface trap

An interface value is `nil` only when **both** words are nil: no type and no data. Put a nil *pointer* in it and the type word is set, so the interface is not nil:

```go
func validate(o Order) error {
    var err *ValidationError // nil pointer
    if o.Qty <= 0 {
        err = &ValidationError{Field: "qty"}
    }
    return err // always non-nil interface: type=*ValidationError, data=nil
}

if err := validate(o); err != nil { // true even for valid orders!
    log.Fatal(err)
}
```

The fix is to return the untyped `nil` explicitly, and to declare results as the interface type (`error`), not a concrete pointer type.

### Getting the concrete type back

- **Type assertion:** `f, ok := w.(*os.File)` checks the dynamic type. Without `ok`, a failed assertion panics.
- **Interface assertion:** `sw, ok := w.(io.StringWriter)` asks "does the value *also* have this method?". The standard library uses this to find optional fast paths (`io.Copy` checks for `WriterTo` and `ReaderFrom`).
- **Type switch:** `switch v := x.(type) { case int: ...; case string: ... }`.
- For errors, use `errors.As` and `errors.Is`, which also look through wrapped errors (Day 7).

### Comparing interfaces

Two interface values are equal if their dynamic types are identical and their values are equal. If the dynamic type isn't comparable (a slice, map or function), `==` **panics** at run time. This can surprise you when interface values are used as map keys.

## Picture it

```mermaid
flowchart LR
    subgraph NilIface["var err error  (nil)"]
        T1["type/itab: nil"]
        D1["data: nil"]
    end
    subgraph TypedNil["err = (*ValidationError)(nil)  (NOT nil)"]
        T2["itab: *ValidationError / error"]
        D2["data: nil"]
    end
    subgraph Real["err = &ValidationError{...}"]
        T3["itab: *ValidationError / error"]
        D3["data: 0xc000..."] --> V["ValidationError{Field: qty}"]
    end
```

## What good and bad look like

**Bad: returning a concrete pointer type as `error`.**

```go
func find(id string) *NotFoundError { ... }

var err error = find(id) // typed nil when found → err != nil
```

**Good: return `error` and a literal `nil`.**

```go
func find(id string) error {
    if !exists(id) {
        return &NotFoundError{ID: id}
    }
    return nil
}
```

**Bad: a huge interface that mirrors one struct.**

```go
type OrderStore interface { // 14 methods, one implementation, exists "for mocking"
    Create(...) error
    Get(...) (Order, error)
    // ...
}
```

**Good: small interfaces with one job** (the standard library's `io.Reader`, `io.Writer`, `fmt.Stringer`). Where to declare them is tomorrow's topic.

**Good: a compile-time check for an important contract.**

```go
var _ http.Handler = (*WebhookHandler)(nil)
```

**Bad: an unchecked assertion on untrusted input.**

```go
n := payload["count"].(float64) // panics if the JSON had a string
```

**Good:** `n, ok := payload["count"].(float64); if !ok { return errBadPayload }`.

## Why it matters

- **Decoupling without ceremony.** Because satisfaction is implicit, a package can accept an `io.Reader` and work with files, network connections, gzip streams and test buffers it has never heard of.
- **Production bugs.** The typed-nil error is a classic: health checks failing, retries firing, or error logs full of `<nil>` messages, all from a function that "returned nil".
- **Performance.** Interface calls are indirect and can force values to the heap. That's irrelevant in most code, but it matters in hot loops; the compiler can sometimes devirtualise calls when it knows the concrete type, and profile-guided optimisation (PGO) helps with common call sites.
- **Optional behaviour.** Interface assertions let you add capabilities (`Flush`, `Close`, `WriteString`) without widening the main interface.

## Review checklist

- Do functions that can fail return the `error` interface and a literal `nil`, never a typed nil pointer?
- Are interfaces small and focused, rather than copies of a struct's full method list?
- Are type assertions on values from outside the program using the `, ok` form?
- Do important types have a `var _ Iface = (*T)(nil)` check where breaking the contract would be costly?
- Are receiver kinds (value vs pointer) consistent, so the intended type satisfies the interface?

## Check yourself

1. `func (c *Cache) Get(k string) ([]byte, bool)` is the only method. Does `Cache` (not `*Cache`) satisfy `interface{ Get(string) ([]byte, bool) }`? Why?
2. Why does returning a nil `*MyErr` through an `error` result make `err != nil` true?
3. What happens when you compare two `any` values that both hold `[]int{1}`?

<details>
<summary>Answers</summary>

1. No. `Get` has a pointer receiver, so it's in the method set of `*Cache` only. A `Cache` value stored in an interface isn't addressable, so Go can't call a pointer method on it.
2. The interface value holds two words: type `*MyErr` and data `nil`. It's nil only when both are nil, and here the type word is set.
3. It panics at run time: the dynamic types match, but slices aren't comparable.

</details>

## Go deeper

- The Go Programming Language Specification, *Interface types* and *Method sets*: https://go.dev/ref/spec#Interface_types
- Effective Go, *Interfaces and other types*: https://go.dev/doc/effective_go#interfaces_and_types
- Go FAQ, *Why is my nil error value not equal to nil?*: https://go.dev/doc/faq#nil_error
- Russ Cox, *Go Data Structures: Interfaces*: https://research.swtch.com/interfaces
- Go blog, *The Laws of Reflection* (how interface values hold type and value): https://go.dev/blog/laws-of-reflection
