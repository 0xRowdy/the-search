# Blood notes

Things that cost us time in Blood 0.0.24. The compiler and `blood guide` win if they disagree.

**Finding things**

- `blood map --sig NAME` lists signatures in a namespace, `blood show NAME` prints one definition.
- `blood check` first: `blood test` can pass while an untested definition is refused. `blood build` can
  still refuse what `check` accepts, mostly about views, so build before you believe it.

**Writing**

- `let` bindings can be reassigned. There is no `let mut`. Parameters are changed only with `mut`, at the
  call too: `sort(mut v)`.
- Annotate empty lists and float literals: `let v: Vec<f64> = []`, `let sum: f64 = 0.0`, `[0.0f64, 1.0]`.
- Optional values are `Option<T>`, with `.Some(x)` and `.None`.
- A trailing closure in a `for` or `if` header needs parentheses, or bind the result with `let` first.
- `slice_mut(..)[0] = v` is refused. Bind the slice, then assign.
- An endless loop is `loop { }`. A function that ends in `while true` returns `()`.
- `requires` may only use simple expressions: no method calls such as `is_finite`, no loops, no closures.
- `/* */` comments are refused. Use `//`.
- `view_escapes` on a slice of text: pass `text[a..b].clone()`, for example to `std.text.split`.
- A trait cannot extend another. Ask for both, `<T: A + B>`, and then say which one a call means: `A.size<T>()`.
- A closure that uses local variables can only be passed straight to a call. Otherwise write a `priv fn`.
  Such a closure may use the caller's services, so tests can put a cheap function where the program does real work.
- A comprehension or `push` cannot collect views such as `[u8]`. `Vec.from_fn(n) { i => xs[i] }` can. The list
  that owns the data must be bound to a name of its own first, outside the loop that takes the views.
- `[a, b]` is a fixed-size array. For `.map`, `.contains` or `.push` write `let v: Vec<T> = [a, b]`.
- `let (a, b) = f()` works, `(a, b) = f()` does not.

**Errors and services**

- A broken `requires` stops the program. Anything that comes from a file needs an error instead.
- `f()?` passes an error on, `f() ?? x` replaces it, `try f()` gives a `Result` when there is one error type.
- A `catch` over several error types needs an arm for each, or `_ => ?` to pass the rest on.
- A generic closure parameter cannot say `fails { X }`. Let the closure return `std.Result<T, X>`.
- `provide { std.sys.Host }` belongs in `main` or in a `test`. Everything else says `needs { .. }`.
- `provide { std.sys.SystemFs }` gives a test the real disk and nothing else, so `test_caps: [.Fs]` is enough.
- A `catch` cannot take a closure's own error type apart. Pass `try f()`, a `Result`, instead.
- `test_caps` covers `test` blocks. Test helper functions say `needs { .. }`.
- A layer can keep state that tasks share: `let m: std.sync.Shared<std.sync.Mutex<T>> = std.sync.Shared.new_mutex<T>(..)`, and
  `std.sync.Shared.with_mutex<T, R>(m) { v => .. }` in its functions. A layer that wraps its own service needs no new signatures.
- A layer that wraps its own service, such as `layer NoRoom(..): std.sys.Fs needs { std.sys.Fs }`, can end with `..`. What it does
  not name goes on to the one below. That works for a layer of one service only.
- A capability that a package gains has to be granted in every `package.blood` that depends on it, those in `tools/check` too.
- `blood test --release` refuses a test that uses `Tasks.Deterministic` and nothing real, though the debug run takes it. Put it
  in a test that also reads a file (`std.sys.Host`) or uses `PoolTasks`.
- `priv fn Type.method` is visible in its own file only. Use a free `priv fn` to share it in the package.

**Speed**

- `std.simd.f32x8` has `load`, `load_slice`, `store_slice`, `select`. `a > b` compares lane by lane.
- `std.tasks.par_map_dynamic(items, 1) { x => .. }` spreads work over cores and keeps the order.
- `std.sys.Fs.mmap_ro_os` maps a large file without reading it.
