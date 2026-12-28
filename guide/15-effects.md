<!-- SPDX-FileCopyrightText: 2026 Andrii Co. -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Effects: IO, limits and programs

Total code does no IO, since a system call may block. So a Rattle project falls into two parts: libraries that can do
nothing but compute, and a thin program that talks to the system. What the program promises about the outside world is
a limit on its system calls, stated on `main`, and everything under `main` has to fit in it. Design effects from the
top: decide first what the program may do, and keep the rest in libraries that do no IO.

The forms for limits, `limited_to` and `specs/Allows.antt`, are provisional in upstream's own words. This chapter
shows them as they are at commit `3237c149`.

## Libraries

<a id="eff-libraries-do-nothing"></a>
### EFF-LIBRARIES-DO-NOTHING: Keep IO out of libraries

**should** · check: review · standing: practice

A library is `#![total]`, takes its input as slices or sources, and gives its output as values or into a buffer. It
says what its code may do in `specs/Allows.antt`: `no_more` for nothing at all, `fallible_allocations` if it allocates
by the `try_` methods, `allocations` if running out of heap may abort it.

**Why.** In a program with a system-call limit, each call has a goal that the callee does no more than the limit, and
the allowance is what the default tactic answers it from. A library that does no IO is also easy to test and to prove,
since its result depends on its arguments alone. Of 289 house libraries, 195 list `no_more` for the whole crate, 92
`fallible_allocations` and 2 `allocations`.

**Do**

```antt
from Prim.Native.String use String
from RattleDescriptions.Mode use Allowance, no_more
from std.List use List, [], ◌∷◌

abbrev pub allowances {𝓁} : List (String × Allowance {𝓁})
allowances = [
  ("", no_more),
]
```

The empty path stands for the whole crate. `specs/Lib.antt` needs the line `pub mod Allows`: see
[CRATE-ALLOWS](02-crates.md#crate-allows).

**Exceptions.** A library whose purpose is IO, such as a client that several programs share. It has `#![never_panics]`
in place of `#![total]`, and limits each function that makes system calls.

**Sources.** segments skill [[7]](../SOURCES.md#ref-7); Rattle reference [[2]](../SOURCES.md#ref-2); [Wuffs,
Hermeticity](https://github.com/google/wuffs/blob/main/doc/note/hermeticity.md) [[18]](../SOURCES.md#ref-18);
Microsoft Rust Guidelines
([M-IMPL-IO](https://github.com/microsoft/rust-guidelines/blob/main/src/guidelines/libs/interop/M-IMPL-IO.md))
[[14]](../SOURCES.md#ref-14); segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="eff-time-and-random-are-arguments"></a>
### EFF-TIME-AND-RANDOM-ARE-ARGUMENTS: Take the time and random bytes as arguments

**must** · check: review · standing: practice

A library never reads the clock or asks for random bytes. The program gets them and passes them in, the time as a
number whose unit the text names, and random bytes as an array of the size that is needed.

**Why.** Both are system calls, so a library that makes them can't be total. As arguments they also make tests
repeatable, and a contract can speak of them. House libraries take the time as `now` in 235 functions of 41 crates.

**Do**

```rattle
/// Whether a call at the time `now` may go through. If it may, it counts as one that did.
pub fn allow(&mut self, now: u64) -> bool
```

**Don't**

```rattle
// Unwise: it reads the clock itself, so it can't be total, and a test can't choose the time.
pub fn allow(&mut self) -> bool
```

**Sources.** [Wuffs, Hermeticity: Timing and Other
Attacks](https://github.com/google/wuffs/blob/main/doc/note/hermeticity.md#timing-and-other-attacks)
[[18]](../SOURCES.md#ref-18); Microsoft Rust Guidelines
([M-MOCKABLE-SYSCALLS](https://github.com/microsoft/rust-guidelines/blob/main/src/guidelines/libs/resilience/M-MOCKABLE-SYSCALLS.md))
[[14]](../SOURCES.md#ref-14); segments-rs practice [[8]](../SOURCES.md#ref-8). See also
[SEC-RANDOM](17-security.md#sec-random).

## The program's limit

<a id="eff-limit-on-main"></a>
### EFF-LIMIT-ON-MAIN: State the system calls of a program on `main`

**should** · check: review · standing: practice

Give `main` a limit on its system calls. Define the limit as `allowed` in `specs/Lib.antt`, a union of the calls that
are needed, and write a comment above it that says in words what the program may do.

**Why.** `main`'s limit is part of the program's verdict: apart from the runtime's own, the program makes no other
system call. List what is allowed and never what is banned, because a ban on `write` leaves `writev` and `pwrite64`.
Of 52 house programs outside the tools, 48 have a limit.

**Do**

```antt
from RattleDescriptions.Mode use Effects, ◌∪◌
from RattleGenerated.Prelude.Allowed use call_on

-- It writes to standard output and standard error, and does nothing else.
abbrev pub allowed {𝓁} : Effects {𝓁}
allowed = call_on "write" 1 ∪ call_on "write" 2
```

```rattle
fn main() -> u8
    always io { ⊤ }
    spec { λ run. limited_to (λ _. specs.allowed) this-clauses run }
```

`always io { ⊤ }` lets `main` call functions that have clauses about IO, and claims nothing. The limit is the claim.

**Exceptions.** Tools that never leave the developer's machine.

**Sources.** segments skill [[7]](../SOURCES.md#ref-7); Rattle reference [[2]](../SOURCES.md#ref-2); Rattle threat
model [[3]](../SOURCES.md#ref-3); segments-rs practice [[8]](../SOURCES.md#ref-8). See also
[CON-LIMIT](12-contracts.md#con-limit).

<a id="eff-narrow-calls"></a>
### EFF-NARROW-CALLS: Name the descriptor where you can

**should** · check: review · standing: decision

Write `call_on "write" 1`, a call on one descriptor, rather than `call_named "write"`, the same call on anything. Use
`call_named` where the descriptor isn't known before the program runs, such as that of a file that it opens.

**Why.** `call_named "write"` lets the program write to any file or socket that it holds. `call_on` compares the
call's first operand with a number, so the promise is smaller and says more. The code disagrees: most house programs
use `call_named "write"`, and mainly the services name the descriptor. The guide picks what the segments skill
advises.

**Do**

```antt
allowed = call_on "write" 1 ∪ call_on "write" 2
```

**Don't**

```antt
-- Accepted, but it also allows writing to every file that the program opens.
allowed = call_named "write"
```

**Sources.** segments skill [[7]](../SOURCES.md#ref-7); Rattle threat model [[3]](../SOURCES.md#ref-3); segments-rs
practice [[8]](../SOURCES.md#ref-8).

<a id="eff-pin-the-guarantee"></a>
### EFF-PIN-THE-GUARANTEE: Pin what `main` promises

**should** · check: review · standing: decision

Write down in `proofs/Guarantee.antt` what the verdict of `main` claims, and prove by `refl` that `main-guarantee`
equals it. Name the file in `proofs/Lib.antt` with `mod Guarantee`. Never delete either to get a build through.

**Why.** Without it, a mark or a clause that is lost from `main` makes the program promise less, and the build still
passes. With it, the build fails. Practice is mixed: 22 of the 63 house programs that have a limit pin it. The guide
asks for it, because the file is short and nothing else notices the loss.

**Do**

```antt
-- What the verdict claims. This fails if `main` loses its limit.
from RattleGenerated.Prelude use ThisTarget
mod Guarantee ⦃this_target : ThisTarget⦄ where

from Rattle.logs.contracts use main-guarantee
from RattleGenerated.Prelude.Allowed use call_on
from RattleGuarantees.Guarantee use AnyIo
from std.Bool use true
from std.Option use none, some
from std.Path use refl, ◌≡◌

its_claim {𝓁} : main-guarantee {𝓁} ≡ λ _. record {
  always = AnyIo;
  ensures = λ _ _. Unit {0};
  may_panic = true;
  total = none;
  detaches = true;
  limit = some (call_on {0} "write" 2);
}
its_claim = refl
```

The crate here is `logs`, from upstream's tests. In a crate that never panics, `may_panic` is `false`.

**Sources.** Rattle threat model [[3]](../SOURCES.md#ref-3); segments skill [[7]](../SOURCES.md#ref-7); segments-rs
practice [[8]](../SOURCES.md#ref-8).

<a id="eff-wider-is-weaker"></a>
### EFF-WIDER-IS-WEAKER: Leave a wider limit to the owner

**must** · check: review · standing: practice

Don't add a call to a program's limit to make a goal go away. Say which call is missing and why the program needs it,
and let the program's owner decide. Then widen the limit by that call alone.

**Why.** Each call in the limit is something that the program may now do, so a wider limit is a weaker promise. Every
call that `main` makes, `!=` and a library's functions included, has a goal that ends in `-allowed`. One that stays
open is a call outside the limit, or one that needs an answer by hand, so find out which first.

**Do**

```text
`main-getrandom-allowed` is open: the new salt needs `getrandom`, which the limit doesn't have.
Adding it lets the program ask the system for random bytes and nothing more. May I?
```

**Don't**

```antt
-- Accepted, and it gives up the claim for one open goal.
allowed = system_calls
```

**Sources.** segments skill [[7]](../SOURCES.md#ref-7); Rattle reference [[2]](../SOURCES.md#ref-2); segments-rs
practice [[8]](../SOURCES.md#ref-8). See also [TRUST-LIMIT-IS-A-PROMISE](19-trust.md#trust-limit-is-a-promise).

## The shape of a program

<a id="eff-main-returns-status"></a>
### EFF-MAIN-RETURNS-STATUS: Return the exit status from `main`

**should** · check: review · standing: practice

Let `main` return its exit status as a `u8`, and don't call `exit`. Mark the crate `#![never_panics]`.

**Why.** In `main`'s clauses `result` is the exit status, so an `ensures` can say what each status means. An exit is a
system call too, and one in the middle of the code is a second way out that a reader has to find. A panic would end
the process by `SIGILL`, with no status of your choosing.

**Do**

```rattle
#[never_panics]
fn main() -> u8
    always io { specs.Own specs.Copying io.log }
    ensures io { specs.Exits result (specs.all_calls io.log) }
{
    match copy() {
        Ok(()) => 0,
        Err(_) => 1,
    }
}
```

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2); Rattle guide [[1]](../SOURCES.md#ref-1); segments-rs
practice [[8]](../SOURCES.md#ref-8). Also in: [Clippy,
exit](https://rust-lang.github.io/rust-clippy/master/index.html#exit) [[13]](../SOURCES.md#ref-13); [Comprehensive
Rust, Drop can be
skipped](https://google.github.io/comprehensive-rust/idiomatic/leveraging-the-type-system/raii/drop_skipped.html)
[[16]](../SOURCES.md#ref-16); [Google style guides, Go Best Practices: Program
initialization](https://google.github.io/styleguide/go/best-practices#program-init) [[41]](../SOURCES.md#ref-41).

<a id="eff-no-unconfined"></a>
### EFF-NO-UNCONFINED: Don't mark a function `#[unconfined]` to print

**should** · check: review · standing: practice

Write to descriptors with the library's `write` under a limit. For claims about standard input and output, start from
upstream's `cat` (`rattle/tests/programs/cat`). Keep `println!`, which needs `#[unconfined]`, for throwaway tools.

**Why.** An unconfined function may exit and do any IO. An unconfined `main` can't be total, and can have no `ensures`
and no claim about its calls except a `limited_to`. The mark also spreads: confined code can't call an unconfined
function that has no clauses about IO.

**Do**

```rattle
fn main() -> u8
    always io { ⊤ }
    spec { λ run. limited_to (λ _. call_on "write" 1) this-clauses run }
{
    // A write may take only some of the bytes. A longer text needs a loop, as in `cat`.
    match io::write(STDOUT, b"ok\n") {
        Ok(_) => EXIT_SUCCESS,
        Err(_) => EXIT_FAILURE,
    }
}
```

**Don't**

```rattle
// Accepted, but the verdict says nothing of what it prints or does.
#[unconfined]
fn main() {
    println!("ok");
}
```

**Exceptions.** A program with threads: see [EFF-THREADS](#eff-threads). A tiny program whose only promise is its
limit may be `#[unconfined]` with a `limited_to`, as upstream's `allowing/logs` is.

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2); Rattle guide [[1]](../SOURCES.md#ref-1); Rattle skill
[[4]](../SOURCES.md#ref-4).

<a id="eff-decide-then-act"></a>
### EFF-DECIDE-THEN-ACT: Decide in a total function, then act in `main`

**should** · check: review · standing: decision

Split a program in two. A pure, total function in a library decides what to print and with which status, and returns
that as a value. `main` reads the input, calls the function, and does what the value says.

**Why.** The decision can then have a real contract and tests, and `main`'s own proof stays a few lines. A program has
no unit tests of its own, so logic that is left in `main` is tested only from outside. Many programs are written the
other way, with the work and the writes mixed, which is shorter at first. The guide picks the split, which is also how
Wuffs keeps IO out of its codecs.

**Do**

```rattle
// In the library, which is total.
/// What to print, and where.
#[derive(Drop)]
pub enum Reply {
    /// The answer, for standard output.
    Line(Vec<u8>),
    /// What is wrong, for standard error.
    Problem(Vec<u8>),
}
```

```rattle
// In `main`. `print` writes the whole text and returns the status, or 1 if a write fails.
match greeting::reply(given.as_slice()) {
    Reply::Line(text) => print(1, text.as_slice(), 0),
    Reply::Problem(text) => print(2, text.as_slice(), 2),
}
```

**Sources.** segments skill [[7]](../SOURCES.md#ref-7); [Wuffs, Hermeticity: In-Process
Sandboxing](https://github.com/google/wuffs/blob/main/doc/note/hermeticity.md#in-process-sandboxing)
[[18]](../SOURCES.md#ref-18); Microsoft Rust Guidelines
([M-IMPL-IO](https://github.com/microsoft/rust-guidelines/blob/main/src/guidelines/libs/interop/M-IMPL-IO.md))
[[14]](../SOURCES.md#ref-14); [TigerStyle,
Safety](https://github.com/tigerbeetle/tigerbeetle/blob/main/docs/TIGER_STYLE.md#safety) [[15]](../SOURCES.md#ref-15);
segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: SEI CERT
([ERR05-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/error-handling-err/err05-c))
[[23]](../SOURCES.md#ref-23). See also [CRATE-THIN-MAIN](02-crates.md#crate-thin-main).

## Stronger claims

<a id="eff-trace-claims"></a>
### EFF-TRACE-CLAIMS: Claim something of the trace where a limit isn't enough

**may** · check: review · standing: practice

A limit names calls. To speak of their order, their bytes or their results, state a rule over the log of calls.

There are two patterns:

- **A rule that always holds:** `always io { specs.Own specs.Keeps io.log }`. After each call that the function makes,
  its own calls so far meet `Keeps`.
- **That and the end:** `always io` for what may happen on the way, and `ensures io` for what each exit status means.

**Why.** `always io` holds even of a run that fails or is killed halfway, and `ensures io` only of one that returns,
so they answer different questions. A claim about IO is about system calls, not about what ends up on disk. `bytes_in`
and `bytes_out` miss calls such as `pwrite64`, so keep a limit beside them or rule out every other call in the rule
itself, as `cat` does with `is_copying`.

**Do**

```rattle
fn copy() -> Result<(), Errno>
    requires io { specs.Behind io.old [] }
    always io { specs.Own specs.Copying io.log }
    ensures io { elim result [ Ok _ ↦ specs.IsDone io.new | Err _ ↦ specs.HasFailed io.new ] }
```

```antt
-- The output is a prefix of the input, and at most one buffer behind.
abbrev pub Copying : List Exchange → Type 0
Copying calls = (waiting : List ℕ) × Lags calls waiting × (length waiting ≤ 4096)
```

**Don't**

```rattle
// Accepted, but outside `main` a missing `always io` allows any IO on the way.
fn copy() -> Result<(), Errno>
    ensures io { elim result [ Ok _ ↦ specs.IsDone io.new | Err _ ↦ specs.HasFailed io.new ] }
```

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2); Rattle threat model [[3]](../SOURCES.md#ref-3); segments-rs
practice [[8]](../SOURCES.md#ref-8). Also in: [ACSL, 2.10 Abrupt
termination](https://github.com/acsl-language/acsl/blob/1.25/speclang_modern.tex#L3407-L3412)
[[33]](../SOURCES.md#ref-33). The examples are from upstream's `cat`. See also
[CON-IO-CLAUSES](12-contracts.md#con-io-clauses).

<a id="eff-tests-with-io"></a>
### EFF-TESTS-WITH-IO: Let a test do IO by `always io { ⊤ }`

**may** · check: build · standing: practice

To call a function that has clauses about IO, give the test `always io { ⊤ }`. Add `requires io { [] ≡ io.old }` where
the function asks something of the calls before it.

**Why.** Only a function with `io` clauses can call one whose only contract is about IO, so a plain test is refused.
The test still has to prove its callee's `requires io`. It can't call unconfined code such as `println!`.

**Do**

```rattle
#[test]
fn writes_it_all()
    requires io { [] ≡ io.old }
    always io { ⊤ }
{
    assert!(matches!(write_header(2, b"P6\n"), Ok(3)));
}
```

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2). The example is from upstream's
`rattle/tests/runner/README.md`.

## Threads and load

<a id="eff-threads"></a>
### EFF-THREADS: Know what threads cost a program's promise

**should** · check: review · standing: practice

A confined function's clauses about IO describe one thread. Before you start threads, decide which promise matters.
For freedom from deadlock, use `Mutex<T, Leveled>` and a `#[total]` `main`, which can't read or write. For a limit on
system calls, prefer one process for each piece of work over threads.

**Why.** A plain `Mutex` needs no proof and may deadlock. Levels show that locks are taken from the highest to the
lowest and that every guard is released, but only a program whose `main` is `#[total]` is proved free of deadlock, and
its only output is its exit status. The house servers with threads are `#[unconfined]` and carry no limit today. The
ones that serve a single connection in each process have a limit on `main`.

**Do**

```antt
-- In `proofs/Invariants.antt`: the level of the lock that `count_on_two_threads` makes.
abbrev pub count_on_two_threads {𝓁} : (generics : _) → count_on_two_threads-given {𝓁} generics
count_on_two_threads _ = record { with_level-locked-ghosts = record { level = some 0 } }
```

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle reference [[2]](../SOURCES.md#ref-2); segments-rs
practice [[8]](../SOURCES.md#ref-8). The example is from upstream's `rattle/tests/programs/counter`. See also
[TYPE-THREADS](10-types.md#type-threads).

<a id="eff-short-locks"></a>
### EFF-SHORT-LOCKS: Don't wait for the outside while you hold a lock

**should** · check: review · standing: decision

Make no system call that can wait while a lock is held: no read, no write, no sleep. Copy or take what you need, let
the guard go, and then do the slow part.

**Why.** A thread that waits for a disk or a remote host with a lock in hand makes every thread that wants the lock
wait for that host too. One slow client can then stop a server. A lock's level proves the order in which locks are
taken, and no verdict says how long one is held, so only a reader finds this.

**Do**

```rattle
/// Takes the lines that are waiting. The lock is free again when this returns, and the caller
/// writes them out.
fn take_lines(log: &Mutex<Vec<u8>>) -> Vec<u8> {
    let mut waiting = log.lock();
    std::mem::take(&mut *waiting)
}
```

**Exceptions.** A lock whose only purpose is to keep two writes to one descriptor apart. Nothing else is guarded by
it.

**Sources.** SEI CERT
([CON05-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/concurrency-con/con05-c),
[POS52-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/rules/posix-pos/pos52-c),
[LCK09-J](https://cmu-sei.github.io/secure-coding-standards/sei-cert-oracle-coding-standard-for-java/rules/locking-lck/lck09-j))
[[23]](../SOURCES.md#ref-23). See also [EFF-THREADS](#eff-threads).

<a id="eff-one-step-under-lock"></a>
### EFF-ONE-STEP-UNDER-LOCK: Decide and change under one guard

**should** · check: review · standing: decision

Where a change follows from what was read, do both under one guard, or in one compare-and-swap. Don't look under one
lock, let it go, and act under the next.

**Why.** Two steps that are each safe aren't safe together: another thread can change the value in between. The proof
helps only in part. Once the guard is gone, nothing is known of the value, so an operator that relied on the check has
an open goal. A method such as `wrapping_sub`, or a decision that has no goal, passes and is wrong.

**Do**

```rattle
/// Takes one of the seats that are left, if there is one.
fn take_seat(left: &Mutex<u32>) -> bool {
    let mut left = left.lock();
    if *left == 0 {
        return false;
    }
    *left -= 1;
    true
}
```

**Don't**

```rattle
// Refused: `is_free` has let its lock go, so nothing shows that a seat is still left at the `-=`.
fn take_seat(left: &Mutex<u32>) -> bool {
    if !is_free(left) {
        return false;
    }
    *left.lock() -= 1;
    true
}
```

**Sources.** SEI CERT
([CON08-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/concurrency-con/con08-c),
[CON07-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/concurrency-con/con07-c),
[VNA03-J](https://cmu-sei.github.io/secure-coding-standards/sei-cert-oracle-coding-standard-for-java/rules/visibility-and-atomicity-vna/vna03-j))
[[23]](../SOURCES.md#ref-23).

<a id="eff-most-at-once"></a>
### EFF-MOST-AT-ONCE: Limit how much a server does at once

**should** · check: review · standing: decision

Give a server a named limit on the connections, threads or processes that it has at one time, and say in the
constant's text what happens to the next one: it waits, or it is turned away.

**Why.** A server that starts a thread for each request has no limit of its own, so a burst of requests takes all the
memory or threads of the machine, and then every client is lost. With a fixed number of workers it gets slower and
goes on. [SEC-LIMIT-EVERYTHING](17-security.md#sec-limit-everything) limits what one message can ask for, and this
rule limits how many are served. No verdict covers it: running out of memory or threads may abort any program.

**Do**

```rattle
/// The most connections that are open at once. The next one waits in the system's queue.
const CONNECTIONS_MOST: usize = 256;
```

**Exceptions.** A server that is started anew for each connection. Its limit belongs to what starts it.

**Sources.** SEI CERT
([TPS00-J](https://cmu-sei.github.io/secure-coding-standards/sei-cert-oracle-coding-standard-for-java/rules/thread-pools-tps/tps00-j))
[[23]](../SOURCES.md#ref-23).

## Descriptors

<a id="eff-std-descriptors"></a>
### EFF-STD-DESCRIPTORS: Rely on open standard descriptors, and open no special file

**may** · check: review · standing: practice

A program may take it that descriptors 0, 1 and 2 are open when it starts. In return it opens no special file, such as
its own memory in `/proc`, not even through a link.

**Why.** The machine model assumes both, and nothing checks either. If a standard descriptor is closed, the next file
that the program opens can take its number, and then a print or a panic's message lands in that file. If the program
opens its own memory, the verdict no longer describes what runs.

**Do**

```text
//! It assumes that descriptors 0, 1 and 2 are open. A service manager has to start it so.
```

**Exceptions.** A program that runs with more rights than its caller, such as a setuid one, can't rely on this, since
the caller chooses which descriptors are open.

**Sources.** Rattle threat model [[3]](../SOURCES.md#ref-3).

<a id="eff-whole-read"></a>
### EFF-WHOLE-READ: Go by the count that a read returns

**should** · check: review · standing: decision

Read in a loop until the buffer is full or the input ends, and add up the counts that `read` returns. Use only that
many bytes, and never take the rest of the buffer for input.

**Why.** A read may bring fewer bytes than there is room for, from a pipe or a socket nearly always. Code that takes
one read for the whole input works in a test with a small file and fails on a slow connection. The rest of the buffer
holds what was there before, which may be another client's data. The contract of `read` says that the count can be
anything up to the length, so a proof doesn't let you assume more, but nothing complains if you forget to ask.

**Do**

```rattle
/// Fills `buffer` from the descriptor as far as the input goes. The count is what there is.
fn read_all(fd: u32, buffer: &mut [u8]) -> Option<usize>
    ensures { elim result [ Some n ↦ n ≤ length buffer.new | None ↦ ⊤ ] }
    always io { ⊤ }
{
    let mut filled = 0;
    while filled < buffer.len() {
        let got = sys::read(fd, &mut buffer[filled..]);
        if got < 0 {
            return None;
        }
        if got == 0 {
            break;
        }
        filled += got as usize;
    }
    Some(filled)
}
```

The loop's invariant says that `filled` stays within the buffer and that the buffer keeps its length. Here `sys` is
`std::os::linux`.

**Exceptions.** A program that passes on what it gets as it comes, such as `cat`. It still goes by the count.

**Sources.** SEI CERT
([FIO10-J](https://cmu-sei.github.io/secure-coding-standards/sei-cert-oracle-coding-standard-for-java/rules/input-output-fio/fio10-j))
[[23]](../SOURCES.md#ref-23).
