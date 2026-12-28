<!-- SPDX-FileCopyrightText: 2026 Andrii Co. -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Loops, recursion and control flow

A proof follows the code's shape: each function, loop and branch is a place where facts are gathered or lost. A loop
keeps only what its invariant says, and a call gives only what its contract says. The rules here choose, among ways to
write the same thing, the one whose facts are easiest to state. They also bound every loop and every recursion, since
a proof that code ends is part of what a total crate claims.

## Functions

<a id="flow-function-is-a-proof-unit"></a>
### FLOW-FUNCTION-IS-A-PROOF-UNIT: Cut a function where a contract is short

**should** · check: review · standing: practice

Split code where a short contract can be stated for the part, and give each helper the `ensures` that its callers
need. A caller's proof sees only that contract, never the helper's body.

**Why.** In Rust you extract a helper for the reader. Here you also choose what the caller still knows after the
call. A helper with no `ensures` loses everything that it worked out. A very large function can also exceed AnTT's
step limit, which can't be raised. House functions have a median of 9 lines, and 99% are under 93.

**Do**

```rattle
/// Where the spaces that start at `at` end.
fn skip_spaces(line: &[u8], at: usize) -> usize
    requires { at ≤ length line.now }
    ensures { (at ≤ result) × (result ≤ length line.now) }
```

**Don't**

```rattle
// Too little: the caller can't show that its next index is in bounds.
fn skip_spaces(line: &[u8], at: usize) -> usize
```

**Sources.** Rattle skill [[4]](../SOURCES.md#ref-4); Rattle guide [[1]](../SOURCES.md#ref-1); [s2n, High level
function design](https://github.com/aws/s2n-tls/blob/main/docs/DEVELOPMENT-GUIDE.md#high-level-function-design)
[[20]](../SOURCES.md#ref-20); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: [Kani blog, Introduction to
function
contracts](https://model-checking.github.io/kani-verifier-blog/2024/01/29/function-contracts.html#introduction)
[[28]](../SOURCES.md#ref-28); Google style guides ([C++: Write Short
Functions](https://google.github.io/styleguide/cppguide.html#Write_Short_Functions), [Python: Function
length](https://google.github.io/styleguide/pyguide.html#s3.18-function-length)) [[41]](../SOURCES.md#ref-41).

<a id="flow-early-exit"></a>
### FLOW-EARLY-EXIT: Leave early

**may** · check: review · standing: practice

Leave with `?`, `let .. else { return ..; }` or `return` as soon as the answer is known. A search loop returns when it
finds.

**Why.** After an early exit every later goal knows the good case, so nothing has to be split on again. A search that
runs on with a flag needs an invariant about the flag. TigerStyle asks to consider an `else` for each `if`, and s2n
to return early. Facts of a proof favor the second.

**Do**

```rattle
let Some(end) = line_end(bytes) else {
    return None;
};
```

**Sources.** [s2n, Control flow and the state
machine](https://github.com/aws/s2n-tls/blob/main/docs/DEVELOPMENT-GUIDE.md#control-flow-and-the-state-machine)
[[20]](../SOURCES.md#ref-20); Rattle skill [[4]](../SOURCES.md#ref-4); segments-rs practice
[[8]](../SOURCES.md#ref-8). Also in: [Google style guides, Go: Indent error
flow](https://google.github.io/styleguide/go/decisions#indent-error-flow) [[41]](../SOURCES.md#ref-41); [Ruby Style
Guide, Nested Conditionals](https://rubystyle.guide/#no-nested-conditionals) [[40]](../SOURCES.md#ref-40); [Effective
Go, If](https://go.dev/doc/effective_go#if) [[43]](../SOURCES.md#ref-43).

<a id="flow-nest-little"></a>
### FLOW-NEST-LITTLE: Nest at most three blocks deep

**may** · check: review · standing: decision

Nest at most three blocks (`if`, `match`, `for`, `while`) inside each other in one function. Beyond that leave early, or
cut out a helper with a contract.

**Why.** The number is the Ruby Style Guide's, and it is a habit and not a measurement. The reason carries over: a
reader has to keep every open condition in mind, and so does a proof, which may have to split on each `if` and `match`
that it passes. Cutting out the inner loop with a short `ensures` ends that. In house code about 95% of the functions
stay within three (6,214 of 6,537, by a pattern count).

**Exceptions.** A table of cases in a `match` whose arms are short, and loops over several dimensions.

**Sources.** [Ruby Style Guide, Three is the Number Thou Shalt
Count](https://rubystyle.guide/#three-is-the-number-thou-shalt-count) [[40]](../SOURCES.md#ref-40); segments-rs
practice [[8]](../SOURCES.md#ref-8). Also in: [s2n, Control flow and the state
machine](https://github.com/aws/s2n-tls/blob/main/docs/DEVELOPMENT-GUIDE.md#control-flow-and-the-state-machine)
[[20]](../SOURCES.md#ref-20).

<a id="flow-small-steps"></a>
### FLOW-SMALL-STEPS: Name the values in between

**may** · check: review · standing: practice

Give an intermediate value a name with `let` where a proof or a reader needs it.

**Why.** Each name is a fact that a proof can cite: `let half = n / 2;` gives `known.half.is`. In one long expression
the same facts have names that the compiler makes up.

**Do**

```rattle
let left = end - start;
let step = if left < SHORT { left } else { SHORT };
```

**Sources.** Rattle skill [[4]](../SOURCES.md#ref-4); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: Google
style guides ([C++: Function Argument
Comments](https://google.github.io/styleguide/cppguide.html#Function_Argument_Comments), [Go: Conditionals and
loops](https://google.github.io/styleguide/go/decisions#conditional-formatting)) [[41]](../SOURCES.md#ref-41);
[Effective Dart, Style: CONSIDER changing your code to make it more
formatter-friendly](https://dart.dev/effective-dart/style#consider-changing-your-code-to-make-it-more-formatter-friendly)
[[42]](../SOURCES.md#ref-42).

<a id="flow-declare-late"></a>
### FLOW-DECLARE-LATE: Declare a variable where its value is known

**should** · check: review · standing: decision

Declare a variable with its value, in the smallest block that needs it. Don't declare it at the top of the function and
fill it in later.

**Why.** Google's C++ guide asks for it so that a reader sees the type and the first value beside the use. In Rattle it
also keeps invariants short. A variable that a loop changes is part of what the invariant has to describe, and one that
is declared inside the loop's body isn't.

**Do**

```rattle
for &x in items {
    let half = x / 2;
    if half < limit {
        kept.push(half);
    }
}
```

**Don't**

```rattle
// Unwise: `half` now lives across the loop, though no turn needs the last one's.
let mut half = 0;
for &x in items {
    half = x / 2;
```

**Exceptions.** A buffer that would cost time to make on every turn.

**Sources.** [Google style guides, C++: Local
Variables](https://google.github.io/styleguide/cppguide.html#Local_Variables) [[41]](../SOURCES.md#ref-41); Rattle
skill [[4]](../SOURCES.md#ref-4). Also in: [TigerStyle, Cache
Invalidation](https://github.com/tigerbeetle/tigerbeetle/blob/main/docs/TIGER_STYLE.md#cache-invalidation)
[[15]](../SOURCES.md#ref-15).

<a id="flow-value-of-if"></a>
### FLOW-VALUE-OF-IF: Bind the value of an `if` or a `match`

**should** · check: review · standing: decision

Write `let n = if .. { .. } else { .. };`, and don't assign to a `mut` in each arm. Let the last expression of a
function be its result, without `return`.

**Why.** The Ruby Style Guide and Rust's own both use the value that the expression already has. With one binding the
compiler asks every arm for a value, and nothing later can change it. With a `mut`, an arm that forgets to assign
leaves the first value there, and the build says so only if a contract depends on it.

**Do**

```rattle
let step = if left < SHORT { left } else { SHORT };
```

**Don't**

```rattle
let mut step = 0;
if left < SHORT {
    step = left;
} else {
    step = SHORT;
}
```

**Exceptions.** `return` in the middle of a function, to leave early: see [FLOW-EARLY-EXIT](#flow-early-exit).

**Sources.** Ruby Style Guide ([Returning Result from if/case](https://rubystyle.guide/#use-if-case-returns),
[Explicit return](https://rubystyle.guide/#no-explicit-return)) [[40]](../SOURCES.md#ref-40); [Rust Style Guide,
Expressions](https://doc.rust-lang.org/nightly/style-guide/advice.html#expressions) [[9]](../SOURCES.md#ref-9).

<a id="flow-no-shadow"></a>
### FLOW-NO-SHADOW: Don't reuse a parameter's name in a function with clauses

**should** · check: review · standing: decision

In a function that has clauses, don't give an inner variable the name of a parameter. Name the copy that changes for
what it is: `let mut place = at;`.

**Why.** A clause speaks of the parameter. If the body has a second `at`, a reader takes the clause to be about that
one, and an invariant has both: `now.at` is the variable and `now.args.at` the argument. Google's Go guide and the Ruby
Style Guide warn of the same mistake for ordinary code. Rust's habit is the other one, to shadow freely, and it does
no harm where there is no clause. In house code 57 of 2,289 functions with clauses reuse a parameter's name (by a
pattern count), 18 of them by `let mut at = at;`.

**Do**

```rattle
/// The place after the spaces that start at `at`.
fn skip_spaces(line: &[u8], at: usize) -> usize
    requires { at ≤ length line.now }
    ensures { (at ≤ result) × (result ≤ length line.now) }
{
    let mut place = at;
    while place < line.len() && line[place] == b' ' {
        place += 1;
    }
    place
}
```

**Don't**

```rattle
// Unwise: from here on, `at` in the code isn't the `at` of the clauses.
let mut at = at;
```

**Sources.** [Google style guides, Go: Shadowing](https://google.github.io/styleguide/go/best-practices#shadowing)
[[41]](../SOURCES.md#ref-41); [Ruby Style Guide, Shadowing Methods](https://rubystyle.guide/#no-shadowing)
[[40]](../SOURCES.md#ref-40); segments-rs practice [[8]](../SOURCES.md#ref-8). See also
[CON-TRAP-ELIM-NAMES](12-contracts.md#con-trap-elim-names).

<a id="flow-prove-once"></a>
### FLOW-PROVE-ONCE: State a shared fact with `prove!`

**may** · check: review · standing: practice

If several goals need one fact, state it once in the body with `prove!`, below the code that makes it true.

**Why.** The fact becomes one goal, `prove`, and every later goal can use it as `known.prove`. It never runs and it is
no part of the contract, so callers don't see it.

**Do**

```rattle
let (left, right) = (a / 2, b / 2);
prove! { left + right < 256 };
left + right
```

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle reference [[2]](../SOURCES.md#ref-2); Rattle skill
[[4]](../SOURCES.md#ref-4).

## Loops

<a id="flow-for-items"></a>
### FLOW-FOR-ITEMS: Loop over the items when you need only the items

**should** · check: review · standing: decision

Write `for &x in items` when the body needs only the items, and `for i in a..b` when it needs the place.

**Why.** The invariant of the first speaks of `now.x-iterator`, the list that is left, and a spec that recurs on the
list fits it step by step. The second has `now.i` and `now.i-end`, and each `items[i]` is a goal and an equation about
`get_elem?`. The Rattle skill calls the first kind the easiest to prove. House code mostly does the other: 4,933
loops over a range against 315 over items.

**Do**

```rattle
#[total]
fn count_above(readings: &[u32], limit: u32) -> usize
    ensures { result ≡ specs.above limit readings.now }
{
    let mut count = 0;
    for &x in readings {
        if x > limit {
            count += 1;
        }
    }
    count
}
```

**Don't**

```rattle
// Harder to prove, and the place isn't used for anything else.
for i in 0..readings.len() {
    if readings[i] > limit {
```

**Exceptions.** Loops over two slices at once, or ones that write to the slice that they read.

**Sources.** Rattle skill [[4]](../SOURCES.md#ref-4); Rattle reference [[2]](../SOURCES.md#ref-2); segments-rs
practice [[8]](../SOURCES.md#ref-8). Also in: [Google style guides, Python: Default Iterators and
Operators](https://google.github.io/styleguide/pyguide.html#s2.8-default-iterators-and-operators)
[[41]](../SOURCES.md#ref-41). See also [SPEC-SHAPE-FITS-LOOP](13-specs.md#spec-shape-fits-loop).

<a id="flow-while-measure"></a>
### FLOW-WHILE-MEASURE: Write a `while` whose measure is plain

**must** · check: build · standing: practice

In total code give each `while` and `loop` a measure, a natural number that falls on each turn. Write the loop so that
it is plain, mostly `length now.items - now.i`. A `for` usually needs none.

**Why.** The build refuses a total function whose loop has no measure. If the counter moves in only some branches, or
two counters move by turns, the measure becomes a puzzle. A loop that moves one place forward on every turn has the
obvious one.

**Do**

```rattle
let mut i = 0;
while i < items.len() {
    if items[i] == key {
        return Some(i);
    }
    i += 1;
}
None
```

```antt
abbrev pub find {𝓁} : find-given {𝓁, _}
find = record {
  loop-i = λ now. (j : ℕ) → j < now.i → get_elem? now.items.now j ≢ Some now.key;
  loop-i-measure = λ now. length now.items - now.i;
}
```

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle reference [[2]](../SOURCES.md#ref-2); Rattle skill
[[4]](../SOURCES.md#ref-4). See also [PROOF-MEASURE](14-proofs.md#proof-measure).

<a id="flow-bounded"></a>
### FLOW-BOUNDED: Run an open-ended loop under a counter

**should** · check: review · standing: practice

Run a loop with no obvious end, such as a retry, a search for a fixed point or a state machine, under a counter with a
named limit: `for _ in 0..TURNS_MOST`. Running out of turns is a result of its own, an error, and never a silent fall
through. The limit is a real bound, not `usize::MAX`.

**Why.** The loop then ends without a measure, and it also ends soon, which no proof of termination says. House code
has 1,047 such loops. Some of them use a round number or `usize::MAX`, and seldom say what happens when it runs out.
Those are the ones to avoid: the function then returns something that looks like an answer.

**Do**

```rattle
/// Follows the links from `start` to one that leads to itself.
fn follow(next: &[u8], start: u8) -> Result<u8, Fault> {
    let mut at = start;
    for _ in 0..TURNS_MOST {
        let Some(to) = next.get(at as usize) else {
            return Err(Fault::Outside);
        };
        if *to == at {
            return Ok(at);
        }
        at = *to;
    }
    Err(Fault::TooManyLinks)
}
```

**Don't**

```rattle
// Unwise: with a cycle of links this runs for centuries, and then gives a wrong answer.
for _ in 0..usize::MAX {
    at = next[at as usize];
}
Ok(at)
```

**Exceptions.** A server's main loop, which is meant to run forever, in a function that isn't total.

**Sources.** [TigerStyle, Safety](https://github.com/tigerbeetle/tigerbeetle/blob/main/docs/TIGER_STYLE.md#safety)
[[15]](../SOURCES.md#ref-15); Clippy
([`infinite_loop`](https://rust-lang.github.io/rust-clippy/master/index.html#infinite_loop))
[[13]](../SOURCES.md#ref-13); segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="flow-label"></a>
### FLOW-LABEL: Label a loop that something has to name

**should** · check: review · standing: practice

Label a loop that an inner `break` or `continue` leaves, or that a proof has to tell from another one.

**Why.** Without a label a loop is named after its `for` variable or the first variable in its condition, so turning
`i < n` into `n > i` renames `loop-i` and breaks its invariant. A label stays: `'scan` gives the fields `scan` and
`scan-measure`. About one house loop in ten has one.

**Do**

```rattle
'scan: while at < bytes.len() {
```

```antt
  scan = λ now. now.at ≤ length now.bytes.now;
  scan-measure = λ now. length now.bytes - now.at;
```

**Sources.** Rattle skill [[4]](../SOURCES.md#ref-4); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in:
[Google style guides, Go: switch and break](https://google.github.io/styleguide/go/decisions#switch-break)
[[41]](../SOURCES.md#ref-41). See also [NAME-LOOP-LABEL](04-names.md#name-loop-label).

<a id="flow-linear-items"></a>
### FLOW-LINEAR-ITEMS: Take linear items with `while let`

**must** · check: build · standing: practice

Take linear items out of a collection with `while let`, not with `for`. In a `match` on a linear enum, let each arm
take the linear fields.

**Why.** A `for` loop drops its iterator, and an iterator that may still hold linear items can't be dropped. A `match`
uses up a linear enum only if every arm takes its linear fields, also one that panics. The build refuses both.

**Do**

```rattle
struct Ticket(u8);

fn sum(mut tickets: Vec<Ticket>) -> u8 {
    let mut sum: u8 = 0;
    while let Some(Ticket(number)) = tickets.pop() {
        sum = sum.wrapping_add(number);
    }
    tickets.destroy_empty();
    sum
}
```

**Don't**

```rattle
// Refused: the loop would drop what is left of the iterator.
for Ticket(number) in tickets {
```

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2). See also [TYPE-DROP](10-types.md#type-drop).

## Recursion

<a id="flow-no-input-recursion"></a>
### FLOW-NO-INPUT-RECURSION: Don't recurse to a depth that input chooses

**must** · check: review · standing: practice

Don't let input choose how deep a function calls itself. Follow nesting with a loop, an explicit stack or a counter,
and a named depth limit. A recursive function in total code also needs its size, `f-size`, in
`proofs/Invariants.antt`.

**Why.** No contract rules out running out of stack. A stack overflow kills a proved program by `SIGTRAP` without a
word, so a few thousand brackets in a file can stop a parser that is "proved never to panic". The measure `f-size`
proves that the recursion ends, and not that the stack holds it.

**Do**

```rattle
/// Whether each `(` has its `)`, and no more than `DEPTH_MOST` are open at once.
pub fn is_balanced(text: &[u8]) -> bool {
    let mut depth = 0;
    for &byte in text {
        if byte == b'(' {
            if depth == DEPTH_MOST {
                return false;
            }
            depth += 1;
        } else if byte == b')' {
            if depth == 0 {
                return false;
            }
            depth -= 1;
        }
    }
    depth == 0
}
```

Its invariant says that `depth` is at most `DEPTH_MOST`, so neither step can overflow.

**Exceptions.** Recursion whose depth is a small number that the code fixes, such as one level for each digit of a
`u64`. Structures that the program itself built and bounds.

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle threat model [[3]](../SOURCES.md#ref-3); Rattle skill
[[4]](../SOURCES.md#ref-4); [TigerStyle,
Safety](https://github.com/tigerbeetle/tigerbeetle/blob/main/docs/TIGER_STYLE.md#safety) [[15]](../SOURCES.md#ref-15);
segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: SEI CERT
([MEM05-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/memory-management-mem/mem05-c))
[[23]](../SOURCES.md#ref-23). See also [SEC-NO-RECURSION-ON-INPUT](17-security.md#sec-no-recursion-on-input).

## Forms to prefer

<a id="flow-plain"></a>
### FLOW-PLAIN: Prefer plain loops and arms

**should** · check: review · standing: practice

In code that has something to prove, use `for` loops, generics, `&mut` and plain `match` arms. Avoid iterator chains,
closures that capture a `&mut`, `dyn`, `Cell` and match guards.

**Why.** Nothing says yet what some iterators yield, so a claim about their result can't be proved. A closure for
`map` has to hold at any argument, and a `&mut` that it captures is lost to the proof. A clause sees nothing inside a
`Cell`. Rust's idiom, and several of Clippy's lints, prefer the chain. House code has almost no iterator chains and
about 62 closures. It does have about 260 match guards in 61 crates, mostly ones with few contracts. The Ruby Style
Guide ([for Loops](https://rubystyle.guide/#no-for-loops)) prefers iterators to `for` as well. That serves a reader of
Ruby, and nothing there has to be proved.

**Do**

```rattle
if let Some(x) = next {
    kept.push(*x);
}
```

**Don't**

```rattle
// Hard to prove: the captured `kept` is lost to the caller's proof.
next.map(|x| kept.push(*x));
```

**Exceptions.** A crate that claims only safety, or the Rust dialect, where `word.chars().filter(..).collect()` needs
no proof by hand.

**Sources.** Rattle skill [[4]](../SOURCES.md#ref-4); Rattle guide [[1]](../SOURCES.md#ref-1); segments-rs practice
[[8]](../SOURCES.md#ref-8). Also in: Google style guides ([Rust: Iterator combinator
chains](https://google.github.io/styleguide/rustguide.html#combinator-chains), [Go: Least
mechanism](https://google.github.io/styleguide/go/guide#least-mechanism)) [[41]](../SOURCES.md#ref-41); [Effective
Dart, Usage: AVOID using Iterable.forEach() with a function
literal](https://dart.dev/effective-dart/usage#avoid-using-iterable-foreach-with-a-function-literal)
[[42]](../SOURCES.md#ref-42).

<a id="flow-match-all"></a>
### FLOW-MATCH-ALL: Match your own enums arm by arm

**should** · check: review · standing: decision

Name each variant when you `match` on an enum of your own project. Don't end with `_`.

**Why.** A new variant is then a build error at each place that has to decide about it. The Rust sources disagree:
Cargo's SemVer chapter advises `#[non_exhaustive]`, which makes other crates write the wildcard, and the compiler's
own guide prefers exhaustive matches. The first serves growth and the second serves noticing it. In a language where
the build proves what each case does, noticing is worth more. Google's Rust guide is on both sides: it wants public
enums marked ([non_exhaustive](https://google.github.io/styleguide/rustguide.html#non-exhaustive-enums)), and all
variants listed in a `match` all the same.

**Do**

```rattle
match fault {
    Fault::Empty => STATUS_EMPTY,
    Fault::TooLong | Fault::NoMemory => STATUS_TOO_MUCH,
}
```

**Don't**

```rattle
// Unwise: a variant that is added next year gets the status for too much, and nobody decided
// that.
match fault {
    Fault::Empty => STATUS_EMPTY,
    _ => STATUS_TOO_MUCH,
}
```

**Exceptions.** Numbers and bytes, whose other cases can't all be named. A question about one variant, where
`if let` or `matches!` says it better.

**Sources.** [Rust documentation, the compiler's guide on
conventions](https://rustc-dev-guide.rust-lang.org/conventions.html) [[11]](../SOURCES.md#ref-11); [Cargo SemVer
chapter, adding an enum variant](https://doc.rust-lang.org/nightly/cargo/reference/semver.html#enum-variant-new)
[[12]](../SOURCES.md#ref-12); Clippy
([`wildcard_enum_match_arm`](https://rust-lang.github.io/rust-clippy/master/index.html#wildcard_enum_match_arm))
[[13]](../SOURCES.md#ref-13). Also in: Google style guides ([Rust: Matching non-exhaustive
enums](https://google.github.io/styleguide/rustguide.html#non-exhaustive-enum-matching), [C++: Switch
Statements](https://google.github.io/styleguide/cppguide.html#Switch_Statements)) [[41]](../SOURCES.md#ref-41); SEI
CERT
([MSC01-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/miscellaneous-msc/msc01-c))
[[23]](../SOURCES.md#ref-23).

<a id="flow-bare-bool"></a>
### FLOW-BARE-BOOL: Write `if done` in code and `≡ true` in clauses

**should** · check: review · standing: decision

In code use a `bool` as it is: `if done`, `if !done`. Don't compare it with `true` or `false`. In a clause keep the
`≡ true`.

**Why.** Effective Dart and Google's Python guide drop the comparison because it adds nothing to a value that is a
condition already. In a clause it isn't idle: a `Bool` isn't a proposition there, so `done` alone says nothing, and
`done ≡ true` is the claim. The two languages differ, and so does the form. House code already does this: a search
finds no `== true` or `== false` in it.

**Do**

```rattle
fn is_done(done: bool) -> bool
    ensures { done ≡ true → result ≡ true }
{
    if done {
        return true;
    }
    !done
}
```

**Don't**

```rattle
if done == true {
```

**Sources.** [Effective Dart, Usage: DON'T use true or false in equality
operations](https://dart.dev/effective-dart/usage#dont-use-true-or-false-in-equality-operations)
[[42]](../SOURCES.md#ref-42); [Google style guides, Python: True/False
Evaluations](https://google.github.io/styleguide/pyguide.html#s2.14-truefalse-evaluations)
[[41]](../SOURCES.md#ref-41); Rattle skill [[4]](../SOURCES.md#ref-4). See also
[CON-TRAP-BOOL](12-contracts.md#con-trap-bool).
