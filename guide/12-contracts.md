<!-- SPDX-FileCopyrightText: 2026 Andrii Co. -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Contracts

A contract says what a function asks of its caller and what it promises in return. The build proves that the code
meets it. Nothing proves that the contract says enough, or that it says what its reader thinks it says. So the rules
here are about three things: promising all that a caller needs, saying it so that a person can check it by reading,
and not saying less than it seems. The definitions that clauses use are the subject of [the next
chapter](13-specs.md).

## What to promise

<a id="con-promise-result"></a>
### CON-PROMISE-RESULT: Say what the result is

**should** · check: review · standing: decision

Give each `pub` function an `ensures` that ties its result to its inputs, mostly through a definition in `specs/`.
Where a crate promises only that its calls end, don't panic and stay in bounds, its `//!` text says so, and says what
the tests cover.

**Why.** A caller's proof knows only what the `ensures` says, and never sees the body. A function with no `ensures`
that is proved total may still return anything of its type. The other side has a case: a bound costs little to prove,
and tests against another implementation catch most wrong results. The segments-rs code is split on this. 34% of its
5,142 public functions have an `ensures`: 99% of those in its algorithms, 81% in its codecs, 21% in its cryptography
and 2% in its certificate code. About 100 of its crates say openly that their contracts are bounds and that tests
check the rest. The Kani blog specifies [a greatest common
divisor](https://model-checking.github.io/kani-verifier-blog/2024/01/29/function-contracts.html#introducing-a-function-contract-with-postconditions)
only as a common divisor, which is enough where the callers need no more. That is fair for a private helper, whose
callers are all in view. Nobody knows the callers of a `pub` function. The guide asks for the full promise, and where
it is missing, for the sentence in the `//!` text.

**Do**

```rattle
#[total]
pub fn small(items: &[u32], limit: u32) -> Vec<u32>
    ensures { result ≡ specs.below limit items.now }
```

**Don't**

```rattle
// True, and an empty vector meets it for every input.
#[total]
pub fn small(items: &[u32], limit: u32) -> Vec<u32>
    ensures { length result ≤ length items.now }
```

**Exceptions.** A function whose value can't be stated yet, for example because it rests on a library function that
has no contract. Say so in its `///` text.

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle skill [[4]](../SOURCES.md#ref-4); segments skill
[[7]](../SOURCES.md#ref-7); [Verus, "Postconditions (ensures
clauses)"](https://verus-lang.github.io/verus/guide/requires_ensures.html#postconditions-ensures-clauses)
[[26]](../SOURCES.md#ref-26); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: [ACSL, 2.3.5 Default
contracts](https://github.com/acsl-language/acsl/blob/1.25/speclang_modern.tex#L1425-L1444)
[[33]](../SOURCES.md#ref-33); [Kani blog, "What is
checked"](https://model-checking.github.io/kani-verifier-blog/2026/12/10/what-can-kani-verify-in-your-rust-crate.html#what-is-checked)
[[28]](../SOURCES.md#ref-28).

<a id="con-all-outcomes"></a>
### CON-ALL-OUTCOMES: Say what holds for every outcome

**should** · check: review · standing: decision

State what each outcome means: each arm of an `Option` or a `Result`, and each variant of an error. An arm that is
left as `⊤` is a decision, so put a comment beside it that says why, such as `-- the reason for refusing is only
tested`.

**Why.** If only `Some` is specified, a body that always returns `None` meets the contract. The code goes both ways:
of the 797 public functions in segments-rs that give an `Option` or a `Result` and have an `ensures`, 473 leave an arm
as `⊤`, nearly always the one for failure, and nothing marks it as meant. Others give each error a meaning, and about
70 equate the whole result with a spec. A reader can't tell a gap that was chosen from one that was overlooked, so the
guide asks for the comment. In ACSL [a contract may leave cases
out](https://github.com/acsl-language/acsl/blob/1.25/compjml_modern.tex#L195-L208), and an extra clause asks for the
proof that none is missing. Here the gap is marked where it is.

**Do**

```rattle
// The pattern `Error.Invalid` needs this import.
ghost { from Rattle.CRATE.types use Error };

pub fn decompress(stream: &[u8], out: &mut [u8]) -> Result<usize, Error>
    ensures {
        elim result [
          | Ok n ↦ (n ≤ length out.new) × (twin.decode stream.now ≡ Some (take n out.new))
          | Err Error.Invalid ↦ twin.decode stream.now ≡ None
          | Err Error.TooSmall ↦ (all : List ℕ) → twin.decode stream.now ≡ Some all
              → length out.new < length all
        ]
    }
```

**Don't**

```rattle
// A body that is just `None` meets this.
pub fn exact_half(n: u32) -> Option<u32>
    ensures { elim result [ Some half ↦ half * 2 ≡ n | None ↦ ⊤ ] }
```

**Exceptions.** Running out of memory depends on nothing that a clause can name, so its arm may be `⊤`. Name the
variant, so that only that error is left open.

**Sources.** [Verus, "What Verus
guarantees"](https://verus-lang.github.io/verus/guide/verus-guarantees.html#what-verus-guarantees)
[[26]](../SOURCES.md#ref-26); Rattle skill [[4]](../SOURCES.md#ref-4); segments-rs practice
[[8]](../SOURCES.md#ref-8). Also in: [ACSL, Appendix, Error handling without
exceptions](https://github.com/acsl-language/acsl/blob/1.25/compjml_modern.tex#L51-L94) [[33]](../SOURCES.md#ref-33);
SEI CERT
([MSC01-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/miscellaneous-msc/msc01-c))
[[23]](../SOURCES.md#ref-23).

<a id="con-both-ways"></a>
### CON-BOTH-WAYS: Promise both directions of a search or a test

**should** · check: review · standing: practice

For a search, say what a hit means and what a miss means. For a function that returns a `bool`, say what `true` means
and what `false` means, by `result ≡ true ↔ ..`, by an equation with a `Bool`, or by two clauses.

**Why.** "If it returns `true`, the list is sorted" is met by a function that always returns `false`. A caller that
branches on the answer needs a fact in each branch.

**Do**

```rattle
ghost { from native.List use get_elem? as item_at };

#[total]
pub fn find(items: &[u32], key: u32) -> Option<usize>
    ensures hit { (i : ℕ) → result ≡ Some i → item_at items.now i ≡ Some key }
    ensures miss { result ≡ None → (i : ℕ) → item_at items.now i ≢ Some key }
```

```rattle
pub fn is_small(n: u32) -> bool
    ensures { result ≡ ltb n 10 }
```

**Don't**

```rattle
// Always returning `false` meets this.
pub fn is_small(n: u32) -> bool
    ensures { result ≡ true → n < 10 }
```

**Exceptions.** A test that may answer "don't know", such as a quick check before a slow one. Its name and its `///`
text say which answer is certain.

**Sources.** Rattle skill [[4]](../SOURCES.md#ref-4); [Verus, "What Verus
guarantees"](https://verus-lang.github.io/verus/guide/verus-guarantees.html#what-verus-guarantees)
[[26]](../SOURCES.md#ref-26). Also in: [ACSL, 2.3.3, the binary search
example](https://github.com/acsl-language/acsl/blob/1.25/speclang_modern.tex#L1207-L1226)
[[33]](../SOURCES.md#ref-33).

<a id="con-cases-cover"></a>
### CON-CASES-COVER: Prove that clauses split by a condition cover every input

**should** · check: review · standing: decision

Where several clauses each start with a condition on the inputs, prove a lemma that the conditions, together with the
`requires`, cover every input. If two of them may hold at once, say so in a comment.

**Why.** Each clause is true by itself, and an input that meets no condition is promised nothing. No error shows it:
the second function below gives 77 for 10, and is proved. ACSL doesn't ask for full coverage either, but has a clause
that demands the proof, and another for cases that don't overlap. Rattle has neither, and a lemma says the same. For
the cases of a result, `elim` shows a gap by itself: see [CON-ELIM-RESULT](#con-elim-result).

**Do**

```rattle
pub fn band(n: u32) -> u8
    ensures low { n < 10 → result ≡ 0 }
    ensures middle { (10 ≤ n) × (n < 100) → result ≡ 1 }
    ensures high { 100 ≤ n → result ≡ 2 }
```

```antt
-- In proofs/: the clauses of `band` leave no number out.
pub band_covers : (n : ℕ) → (n < 10) ⊎ ((10 ≤ n) × (n < 100)) ⊎ (100 ≤ n)
band_covers n = omega
```

**Don't**

```rattle
// Accepted and proved, with 77 as the answer for 10.
pub fn band(n: u32) -> u8
    ensures low { n < 10 → result ≡ 0 }
    ensures high { 10 < n → result ≡ 2 }
{
    if n < 10 { 0 } else if n == 10 { 77 } else { 2 }
}
```

**Exceptions.** Two clauses that are plainly opposite, such as `speed ≤ limit` and `limit < speed`.

**Sources.** [ACSL, 2.3.3 Completeness of
behaviors](https://github.com/acsl-language/acsl/blob/1.25/speclang_modern.tex#L1240-L1301)
[[33]](../SOURCES.md#ref-33).

<a id="con-round-by-product"></a>
### CON-ROUND-BY-PRODUCT: Pin a rounded result by two products

**should** · check: review · standing: decision

State a rounded result by two bounds that multiply and don't divide: `result * d ≤ n` and `n < (result + 1) * d`. Say
in the `///` text which side gains from the rounding.

**Why.** A formula that divides twice looks exact and isn't, and a reader can't see which way it errs. The two
products leave one whole number, and each says in plain terms what it forbids: giving too much, and giving too little.
The Kani blog tells of a rate limiter whose division was rounded twice. A proof by hand had missed the fault, and it
came out when the property was checked with the division multiplied out. The ACSL manual pins an integer square root
in the same way, from both sides.

**Do**

```rattle
/// The tokens earned in `elapsed`. What is left over is less than one token, and isn't given.
#[total]
pub fn tokens(elapsed: u32, per_token: u32) -> u32
    requires { 0 < per_token }
    ensures earned { result * per_token ≤ elapsed }
    ensures all { elapsed < (result + 1) * per_token }
{
    elapsed / per_token
}
```

**Exceptions.** A single division of natural numbers, where `result ≡ n / d` is as exact and shorter.

**Sources.** [Kani blog, "Verifying our Noisy-Neighbor
Mitigation"](https://model-checking.github.io/kani-verifier-blog/2023/08/31/using-kani-to-validate-security-boundaries-in-aws-firecracker.html#verifying-our-noisy-neighbor-mitigation)
[[28]](../SOURCES.md#ref-28); [ACSL, 2.3.2, the integer square
root](https://github.com/acsl-language/acsl/blob/1.25/speclang_modern.tex#L1079-L1096) [[33]](../SOURCES.md#ref-33).

<a id="con-loose-on-purpose"></a>
### CON-LOOSE-ON-PURPOSE: Leave a choice open on purpose, and say so

**should** · check: review · standing: decision

Where several answers are right, promise the relation that all of them meet, and not the answer that today's code
gives. Say in the `///` text that the choice is open.

**Why.** An exact promise binds every later version, and a caller's proof may come to rest on a detail that nobody
meant. The ACSL manual's example is a generator of fresh numbers: it promises a number that wasn't used before, and
leaves open which one. But a loose clause looks like a forgotten one, and [CON-READ-AS-CALLER](#con-read-as-caller)
asks whether two answers can both meet it. The sentence in the `///` text tells the reader that this was meant.

**Do**

```rattle
/// A place to cut the range from `low` to `high`. Which one is open: don't rely on the middle.
#[total]
pub fn between(low: u32, high: u32) -> u32
    requires { low < high }
    ensures { (low ≤ result) × (result < high) }
{
    low + (high - low) / 2
}
```

**Don't**

```rattle
// Now a better choice of the place would break the callers' proofs.
    ensures { result ≡ low + (high - low) / 2 }
```

**Sources.** [ACSL, 2.12.2, the fresh number
example](https://github.com/acsl-language/acsl/blob/1.25/speclang_modern.tex#L3626-L3647)
[[33]](../SOURCES.md#ref-33); [Kani blog, "Introducing a Function Contract with
Postconditions"](https://model-checking.github.io/kani-verifier-blog/2024/01/29/function-contracts.html#introducing-a-function-contract-with-postconditions)
[[28]](../SOURCES.md#ref-28).

<a id="con-depends-on"></a>
### CON-DEPENDS-ON: Show by the clause what a result depends on

**may** · check: review · standing: decision

If a result may depend only on some of the arguments, or on one property of an argument, equate it with a spec
function that takes just that.

**Why.** What the spec function isn't given can't change its value, so the equation proves the independence with no
further claim. Below, the padding depends on the length of the message and not on its bytes. ACSL has a clause that
lists what a new value may depend on, without giving the value. Rattle has no such clause, and an equation says more.
It speaks only of the value: how long the function takes may still depend on everything
([TRUST-NOT-COVERED](19-trust.md#trust-not-covered)).

**Do**

```antt
abbrev pub padding_for : ℕ → ℕ
padding_for size = 16 - size % 16
```

```rattle
#[total]
pub fn padding(message: &[u8]) -> usize
    ensures { result ≡ specs.padding_for (length message.now) }
{
    16 - message.len() % 16
}
```

**Sources.** [ACSL, 2.11 Dependencies
information](https://github.com/acsl-language/acsl/blob/1.25/speclang_modern.tex#L3424-L3452)
[[33]](../SOURCES.md#ref-33).

## How to write a clause

<a id="con-elim-result"></a>
### CON-ELIM-RESULT: Write the cases of a result with `elim`

**should** · check: review · standing: decision

Write what holds of an `Option`, a `Result` or an enum as `elim result [ Some n ↦ .. | None ↦ .. ]`, which has an arm
for each case. Don't write one case as `(n : ℕ) → result ≡ Some n → ..` and leave the other out.

**Why.** Both forms are true and useful, but the second leaves a case out with no sign of it, while `elim` makes the
writer put something there, if only `⊤`. In segments-rs, 1,233 clauses have the first form and 509 the second. The
second form's advantage is that each clause has a name of its own that a caller can cite.

**Do**

```rattle
pub fn exact_half(n: u32) -> Option<u32>
    ensures { elim result [ Some half ↦ half * 2 ≡ n | None ↦ n % 2 ≡ 1 ] }
```

**Don't**

```rattle
// Nothing here tells a reader that `None` was forgotten.
pub fn exact_half(n: u32) -> Option<u32>
    ensures { (half : ℕ) → result ≡ Some half → half * 2 ≡ n }
```

**Exceptions.** Two or more named clauses that together cover every case, such as `hit` and `miss` in
[CON-BOTH-WAYS](#con-both-ways). For how to lay out a long `elim`, see [FMT-ELIM](03-format.md#fmt-elim).

**Sources.** Rattle skill [[4]](../SOURCES.md#ref-4); segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="con-result-left"></a>
### CON-RESULT-LEFT: Put the code's value on the left and the spec on the right

**should** · check: review · standing: practice

In an equation, write what the code produces first and what the spec says second: `result ≡ specs.f x`,
`self.new ≡ self.old ++ [ value ]`.

**Why.** `≡` means the same both ways, but a reader and a rewriting tactic go from left to right. With one direction
everywhere, the left side is always the thing being described. Nearly all contracts do this already; one crate of
segments-rs writes it the other way round.

**Do**

```rattle
    ensures { result ≡ specs.below limit items.now }
```

**Don't**

```rattle
    ensures { specs.below limit items.now ≡ result }
```

**Exceptions.** A clause that computes the argument from the result, as in `self.now ≡ elim result [ Some value ↦ Some
value.now | None ↦ None ]` for a function that returns a reference.

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle skill [[4]](../SOURCES.md#ref-4); segments-rs practice
[[8]](../SOURCES.md#ref-8).

<a id="con-spec-words"></a>
### CON-SPEC-WORDS: Keep a clause short and let `specs/` hold the meaning

**should** · check: review · standing: practice

Write a clause in the crate's own spec words, as `specs.name`, and define those words in `specs/`. A clause that needs
more than three lines, apart from the arms of an `elim`, wants a definition with a name.

**Why.** A clause can't call a Rattle function, so its vocabulary has to come from somewhere, and `specs/` is where
readers look. A named definition is written once, has a comment, and can have lemmas. A formula inside a clause is
read again at each function that repeats it, and two copies can drift apart.

**Do**

```rattle
fn copy() -> Result<(), Errno>
    requires io { specs.Behind io.old [] }
    always io { specs.Own specs.Copying io.log }
    ensures io { elim result [ Ok _ ↦ specs.IsDone io.new | Err _ ↦ specs.HasFailed io.new ] }
```

**Don't**

```rattle
// Refused: `larger` is a function of the crate, and a clause can't call it.
pub fn max(x: u8, y: u8) -> u8
    ensures { result ≡ larger(x, y) }
```

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle reference [[2]](../SOURCES.md#ref-2). Also in: ACSL ([2.6
Logic specifications](https://github.com/acsl-language/acsl/blob/1.25/speclang_modern.tex#L2210-L2234), [Appendix,
Axiomatized functions in
specifications](https://github.com/acsl-language/acsl/blob/1.25/compjml_modern.tex#L337-L355))
[[33]](../SOURCES.md#ref-33).

<a id="con-one-fact"></a>
### CON-ONE-FACT: Give each fact a clause of its own

**should** · check: review · standing: decision

Write independent facts as separate clauses, each with a name, rather than as one clause with a long `×`.

**Why.** A caller's proof then cites just the fact that it needs, and a goal that fails names the fact that failed.
The other side: one clause is shorter to write, and its parts are still reachable by `.0` and `.1`. Both forms are
common in segments-rs, up to eight facts in one clause. ACSL says that [splitting clauses only helps the
reader](https://github.com/acsl-language/acsl/blob/1.25/speclang_modern.tex#L1037-L1046). Here it does more, since
callers cite a clause by its name. Positions change when a fact is added in the middle, and names don't. Mathlib gives
the same advice for theorems.

**Do**

```rattle
pub fn split(n: u8) -> (u8, u8)
    ensures sum { result.0 + result.1 ≡ n }
    ensures ordered { result.0 ≤ result.1 }
```

**Don't**

```rattle
pub fn split(n: u8) -> (u8, u8)
    ensures { (result.0 + result.1 ≡ n) × (result.0 ≤ result.1) }
```

**Exceptions.** Facts about one arm of a result stay together in that arm. So do facts that mean something only
together: give their product a name in `specs/`.

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2); [Mathlib, "Conjunctions,
disjunctions"](https://mathlib.org/contribute/style.html#conjunctions-disjunctions) [[37]](../SOURCES.md#ref-37);
segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: [Kani blog, "Introducing a Function Contract with
Postconditions"](https://model-checking.github.io/kani-verifier-blog/2024/01/29/function-contracts.html#introducing-a-function-contract-with-postconditions)
[[28]](../SOURCES.md#ref-28).

<a id="con-names"></a>
### CON-NAMES: Treat a clause's name as part of the interface

**should** · check: review · standing: decision

Name clauses as [NAME-CLAUSE](04-names.md#name-clause) and [NAME-CLAUSE-WORDS](04-names.md#name-clause-words) say, and
don't rename one that callers may cite.

**Why.** The name shows up in two places. The function's own goal is `returns-clause-NAME`. A caller has the fact as
`known.CALL.ensures.NAME`, and the first unnamed clause as `.ensures.value`. So renaming a clause breaks the proofs of
callers, though no promise changed. Some code names every clause and some leaves the first one unnamed, since a clause
that is added later then renames nothing. NAME-CLAUSE says when each is right.

**Do**

```antt
-- `halves` has the clauses `sum` and `ordered`, and its caller cites them by name.
small-below-requires known = omega (known.halves-low.ensures.sum, known.halves-low.ensures.ordered)
```

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2); segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="con-types-written"></a>
### CON-TYPES-WRITTEN: Write the type of a bound variable

**should** · check: review · standing: decision

In a clause, write `(i : ℕ) →` and `(cause : types.Problem) →`, not `(i : _) →`.

**Why.** AnTT can often infer the type, so `_` is accepted and shorter: upstream's library writes it in places, and so
do 313 clauses of segments-rs. But the reader of a contract then has to infer it too. A written type also stops a
clause from changing its meaning in silence when the result's type changes.

**Do**

```rattle
    ensures fails { (cause : types.Problem) → result ≡ Err cause → cause ≡ types.Memory }
```

**Don't**

```rattle
    ensures fails { (cause : _) → result ≡ Err cause → cause ≡ types.Memory }
```

**Exceptions.** A type that a clause can't name, such as one of another crate that isn't exported.

**Sources.** [Mathlib, "Structuring definitions and
theorems"](https://mathlib.org/contribute/style.html#structuring-definitions-and-theorems)
[[37]](../SOURCES.md#ref-37); [agda-unimath, "Coding practices we tend to
avoid"](https://unimath.github.io/agda-unimath/CODINGSTYLE.html#coding-practices-we-tend-to-avoid)
[[36]](../SOURCES.md#ref-36); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: [ACSL, 2.2.4 Quantification on
C integral types](https://github.com/acsl-language/acsl/blob/1.25/speclang_modern.tex#L461-L477)
[[33]](../SOURCES.md#ref-33).

## Preconditions

<a id="con-requires-little"></a>
### CON-REQUIRES-LITTLE: Ask for the least that the function needs

**must** · check: review · standing: practice

Put in `requires` only what the body can't do without. Never add or strengthen a `requires` to make a proof pass. If a
goal doesn't follow, the fix is a loop invariant, a callee's `ensures` or a lemma.

**Why.** Each verified caller has to prove the `requires`, so a stronger one moves the work to every caller, and some
of them can't do it. It can also hide a bug: the inputs that fail are then outside the contract, and the build says
nothing of them. A post on the Kani blog does use [a precondition to keep a documented panic out of a
proof](https://model-checking.github.io/kani-verifier-blog/2026/12/10/what-can-kani-verify-in-your-rust-crate.html#documented-preconditions),
and says that the panic itself isn't verified that way. In Rattle, `panics_only_if` states it.

**Do**

```rattle
#[total]
fn count_above(readings: &[u32], limit: u32) -> usize
    ensures { result ≡ specs.above limit readings.now }
```

```antt
-- That `count` can't overflow is the second half of the loop's invariant.
count_above = record {
  loop-x = λ now. (now.count + above now.limit now.x-iterator ≡ above now.limit now.readings.now)
    × (now.count + length now.x-iterator ≤ length now.readings.now);
}
```

**Don't**

```rattle
// Added because the goal for `count += 1` stayed open. Now no caller may pass a long slice.
#[total]
fn count_above(readings: &[u32], limit: u32) -> usize
    requires { length readings.now < 1000 }
    ensures { result ≡ specs.above limit readings.now }
```

**Exceptions.** The owner of the crate asked for exactly that change. See
[TRUST-NEVER-WEAKEN](19-trust.md#trust-never-weaken).

**Sources.** Rattle skill [[4]](../SOURCES.md#ref-4); [Kani, RFC
16](https://model-checking.github.io/kani/rfc/rfcs/0016-panics-only-if.html#user-impact) [[27]](../SOURCES.md#ref-27);
[Verus, "Defensive
programming"](https://verus-lang.github.io/verus/guide/call-from-unverified-code.html#defensive-programming)
[[26]](../SOURCES.md#ref-26). Also in: [Kani blog, "Determining the Necessity of Pointer Alignment in Function
Contracts"](https://model-checking.github.io/kani-verifier-blog/2024/12/10/verifying-raw-pointer-arithmetic-operations.html#2-determining-the-necessity-of-pointer-alignment-in-function-contracts)
[[28]](../SOURCES.md#ref-28); [verify-rust-std, "Committee
Applications"](https://model-checking.github.io/verify-rust-std/general-rules.html#committee-applications)
[[29]](../SOURCES.md#ref-29).

<a id="con-requires-kinds"></a>
### CON-REQUIRES-KINDS: Require only what a caller can know by proof

**should** · check: review · standing: practice

A `requires` states a bound, a length, or an invariant that the caller has kept, such as `at + 4 ≤ length bytes.now`.
It doesn't state that data from outside is well formed: a function that reads such data returns `None` or an error.

**Why.** Nothing checks a `requires` at run time, and an unproved caller can break it. A caller that got its bytes
from a file or a network can't prove anything about them without parsing them first, which is what it was calling the
function for. SEI CERT asks [each function to check its own
arguments](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/application-programming-interfaces-api/api00-c),
whoever calls it. Between proved functions the caller's proof is that check. For a function that unproved code may
call, CERT is right. In segments-rs, 6% of public functions have a `requires`, and those that were read state bounds,
lengths, room for a result, sortedness or a type's own state. See
[API-NO-REQUIRES-ON-INPUT](06-api.md#api-no-requires-on-input).

**Do**

```rattle
/// The four bytes at `at`, as a number.
fn read_u32(bytes: &[u8], at: usize) -> u32
    requires inside { at + 4 ≤ length bytes.now }
```

**Don't**

```rattle
/// The length that a packet from the network says it has.
pub fn packet_length(packet: &[u8]) -> usize
    requires { specs.IsWellFormed packet.now }
```

**Sources.** [Verus, "Defensive
programming"](https://verus-lang.github.io/verus/guide/call-from-unverified-code.html#defensive-programming)
[[26]](../SOURCES.md#ref-26); Rattle guide [[1]](../SOURCES.md#ref-1); segments-rs practice
[[8]](../SOURCES.md#ref-8). Also in: [Kani blog, "Step 2: state the
precondition"](https://model-checking.github.io/kani-verifier-blog/2026/12/10/what-can-kani-verify-in-your-rust-crate.html#step-2-state-the-precondition)
[[28]](../SOURCES.md#ref-28).

<a id="con-requires-can-hold"></a>
### CON-REQUIRES-CAN-HOLD: Prove one caller of each function with a `requires`

**must** · check: review · standing: practice

Each `pub` function with a `requires` has at least one proved caller in its crate or its example, or a test that calls
it. If nobody can write that caller, the `requires` is wrong.

**Why.** From a `requires` that nothing can meet, everything follows, so any body is proved. The build says nothing of
it. A proved call shows that at least one input meets the `requires`, and tests are proved like any other code.
Dafny's libraries demand examples partly for this reason, and Kani refuses a proof whose precondition no input meets.

**Do**

```rattle
pub fn below(value: u8) -> u8
    ghost limit: { ℕ }
    requires { value < limit }
    ensures { result < limit }
{
    value
}

pub fn small() -> u8
    ensures { result < 5 }
{
    let (low, _) = halves(6);
    below(low)
}
```

**Don't**

```rattle
// No number is both, so this is proved whatever the body does.
pub fn checked_rate(n: u8) -> u8
    requires { (n < 10) × (20 < n) }
    ensures { result ≡ specs.rate n }
```

**Sources.** Rattle threat model [[3]](../SOURCES.md#ref-3); [Dafny, library guidelines: "Examples and
tests"](https://github.com/dafny-lang/dafny/blob/master/Source/DafnyStandardLibraries/CONTRIBUTING.md#examples-and-tests)
[[25]](../SOURCES.md#ref-25); [Verus, "Using the TreeMap as a
client"](https://verus-lang.github.io/verus/guide/container_bst_first_draft.html#using-the-treemap-as-a-client)
[[26]](../SOURCES.md#ref-26); [Kani,
"Contracts"](https://model-checking.github.io/kani/reference/experimental/contracts.html#recursive-functions)
[[27]](../SOURCES.md#ref-27). Also in: [Kani blog, "What if a filter rejects every
input?"](https://model-checking.github.io/kani-verifier-blog/2026/12/10/what-can-kani-verify-in-your-rust-crate.html#percent-example)
[[28]](../SOURCES.md#ref-28).

<a id="con-requires-corners"></a>
### CON-REQUIRES-CORNERS: Prove a call at each corner that a `requires` should allow

**should** · check: review · standing: decision

For each `requires` on a bound, write a proved call at every corner that ought to be allowed: the empty slice, the
whole slice, two equal values, the largest number.

**Why.** One caller in the middle shows only that the `requires` can be met
([CON-REQUIRES-CAN-HOLD](#con-requires-can-hold)). The usual mistake is off by one, and shows only at an edge. A post
on the Kani blog tells of an assumption that ruled out the slice that spans the whole array. Mending it ruled out the
empty one, and each was found by asking for that very case. In Rattle, a corner that is shut out by mistake is an open
goal, `width-requires-clause-inside` for the clause below.

**Do**

```rattle
#[total]
pub fn width(bytes: &[u8], from: usize, to: usize) -> usize
    requires ordered { from ≤ to }
    requires inside { to ≤ length bytes.now }
    ensures { result ≡ to - from }
{
    to - from
}

#[total]
pub fn corners() {
    let bytes = [1u8, 2, 3];
    let _ = width(&bytes, 0, 3); // the whole slice
    let _ = width(&bytes, 0, 0); // empty, at the front
    let _ = width(&bytes, 3, 3); // empty, at the end
}
```

**Don't**

```rattle
// `width(&bytes, 1, 2)` is proved with this too. `width(&bytes, 0, 3)` is refused.
    requires inside { to < length bytes.now }
```

**Sources.** [Kani blog, "Using kani::cover to sanity check proof
harnesses"](https://model-checking.github.io/kani-verifier-blog/2023/01/30/reachability-and-sanity-checking-with-kani-cover.html#application-2-using-kanicover-to-sanity-check-proof-harnesses)
[[28]](../SOURCES.md#ref-28).

## Change and state

<a id="con-old-new"></a>
### CON-OLD-NEW: Speak of `.now` for a `&`, and of `.old` and `.new` for a `&mut`

**must** · check: build · standing: practice

What a `&` points to is `x.now`. For a `&mut`, `x.old` is the value at the call and `x.new` is the value when the
borrow ends. A value that is passed by itself has just its name.

**Why.** Clauses speak of mathematical values, and a `&mut` has two of them. A clause that names the wrong one, such
as `place.old` for a `&`, is an error.

| In the code | In a clause |
|---|---|
| `x: &T` | `x.now` |
| `x: &mut T` | `x.old`, `x.new` |
| `u8` to `u64`, `usize` | `ℕ`, where `-` stops at 0 |
| `i32` | `ℤ`, with its own operators: `x <ℤ pos 100` |
| `bool` | `Bool`, which isn't a proposition: `b ≡ true` |
| `Vec<T>`, `[T; N]` | `List T` |
| `&str`, `String` | The list of its bytes |
| `(A, B)` | `.0` and `.1` |
| `Box<T>` | Just `T` |
| `enum E`, a constant `K` | `types.Variant`, `types.K` |

**Do**

```rattle
pub fn put_in(place: &mut u32, value: u32) -> u32
    ensures gives { result ≡ place.old }
    ensures keeps { place.new ≡ value }
```

**Don't**

```rattle
// Refused: a `&` has no `.old`.
pub fn read(place: &u32) -> u32
    ensures { result ≡ place.old }
```

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle reference [[2]](../SOURCES.md#ref-2); Rattle skill
[[4]](../SOURCES.md#ref-4). Also in: ACSL ([2.3.1 Pre- and Post-
state](https://github.com/acsl-language/acsl/blob/1.25/speclang_modern.tex#L982-L1006), [2.4.3 Built-in construct
\at](https://github.com/acsl-language/acsl/blob/1.25/speclang_modern.tex#L1869-L1884)) [[33]](../SOURCES.md#ref-33).

<a id="con-frame"></a>
### CON-FRAME: Say what doesn't change

**should** · check: review · standing: practice

For each `&mut` argument, say what is kept as well as what is new: the part of a buffer that wasn't written, and, when
the function fails, whether the value is untouched. Where what changes depends on the input or on the outcome, give
the frame case by case.

**Why.** Whatever a clause doesn't mention may be anything afterwards. A caller that wrote a header and then calls a
function to append the body has lost its header, as far as its proof knows, unless the contract says that the bytes
before `at` stay. One frame for all cases says that everything in it may have changed each time, so `puts` and `keeps`
below each have their own.

**Do**

```rattle
ghost { from native.List use set };

/// Writes `value` at `at`. Returns whether there is such a place.
pub fn put(bytes: &mut [u8], at: usize, value: u8) -> bool
    ensures puts { result ≡ true → bytes.new ≡ set bytes.old at value }
    ensures keeps { result ≡ false → (length bytes.old ≤ at) × (bytes.new ≡ bytes.old) }
```

**Don't**

```rattle
ghost { from native.List use get_elem? };

// A body that clears all the other bytes meets this.
pub fn put(bytes: &mut [u8], at: usize, value: u8) -> bool
    ensures { result ≡ true → get_elem? bytes.new at ≡ Some value }
```

**Exceptions.** Scratch space, whose content nobody may rely on afterwards. Say so in the `///` text.

**Sources.** [Kani, RFC 9: "Write sets and
havocking"](https://model-checking.github.io/kani/rfc/rfcs/0009-function-contracts.html#write-sets-and-havocking)
[[27]](../SOURCES.md#ref-27); ACSL ([2.3.2 Semantics of frame
conditions](https://github.com/acsl-language/acsl/blob/1.25/speclang_modern.tex#L1055-L1065), [2.3.3, a frame for each
behavior](https://github.com/acsl-language/acsl/blob/1.25/speclang_modern.tex#L1228-L1237))
[[33]](../SOURCES.md#ref-33); Rattle reference [[2]](../SOURCES.md#ref-2); segments-rs practice
[[8]](../SOURCES.md#ref-8). Also in: [Kani blog,
"Vec::swap_remove"](https://model-checking.github.io/kani-verifier-blog/2024/12/10/verifying-raw-pointer-arithmetic-operations.html#vecswap_remove)
[[28]](../SOURCES.md#ref-28); [Google style guides, C++: Function
Comments](https://google.github.io/styleguide/cppguide.html#Function_Comments) [[41]](../SOURCES.md#ref-41).

<a id="con-model"></a>
### CON-MODEL: Speak of a type's model, not of its fields

**should** · check: review · standing: practice

Where a type has a `Model`, write contracts about that value: a stack is a list, a set is a set, a counter is a
number.

**Why.** The caller thinks of the list and not of the array and the length that hold it. A contract about the model
stays the same when the fields change. With an `impl Model`, clauses see only the model anyway, so a field that a
clause wants is a sign that the model forgets too much. See [API-MODEL](06-api.md#api-model).

**Do**

```rattle
pub fn pop(&mut self) -> T
    requires { 0 < length self.old }
    ensures { self.old ≡ self.new ++ [ result ] }
```

**Don't**

```rattle
// Of a type with no model: this ties each caller to the field `len`, and says nothing of the items.
pub fn pop(&mut self) -> T
    requires { 0 < self.old.len }
    ensures { self.new.len + 1 ≡ self.old.len }
```

**Exceptions.** Plain data with public fields, such as `Span { start, end }`, needs no model: its fields are what it
means.

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle reference [[2]](../SOURCES.md#ref-2); [Verus, "The
abstract view"](https://verus-lang.github.io/verus/guide/container_bst_first_draft.html#the-abstract-view)
[[26]](../SOURCES.md#ref-26). Also in: [ACSL, 2.12.2 Model variables and model
fields](https://github.com/acsl-language/acsl/blob/1.25/speclang_modern.tex#L3567-L3657) [[33]](../SOURCES.md#ref-33).

## Effects

<a id="con-total"></a>
### CON-TOTAL: Say when a function may panic or not end

**should** · check: review · standing: practice

Count "it ends and doesn't panic" as part of the contract. Under a crate's `#![total]`, a function that may do
otherwise says so itself, by `#[partial]`, `total_if { .. }` or `panics_only_if { .. }`, with the condition as tight
as it is in fact.

**Why.** An `ensures` holds if the function returns. So for a function that may run forever or panic, it says nothing
of those runs, and an endless loop meets any `ensures`. ACSL has the opposite default: [with no clause, a function is
taken to end](https://github.com/acsl-language/acsl/blob/1.25/speclang_modern.tex#L2087-L2096). If you come from
there, note that silence promises nothing here.

| Written | Means |
|---|---|
| Nothing | No undefined behavior and no IO of its own. It may panic, or never return. |
| `#[never_panics]` | It doesn't panic. |
| `#[total]` | It doesn't panic, and it ends if no thread is starved. Total code does no IO. |
| `#[partial]` | Cancels the crate's `#![total]` for this function. |
| `total_if { P }` | It ends if `P` holds. |
| `panics_only_if { P }` | If it panics, `P` holds. With `⊥`, it never does. |
| `#[unconfined]` | It may exit and do any IO. |

No contract rules out running out of stack. Only a special limit rules out running out of heap.

**Do**

```rattle
pub fn share(part: u32, whole: u32) -> u32
    panics_only_if { whole ≡ 0 }
{
    assert!(whole != 0);
    part / whole
}
```

**Don't**

```rattle
// Says less than is true: a caller that knows `whole` isn't 0 still can't rule out a panic.
#[partial]
pub fn share(part: u32, whole: u32) -> u32
```

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle reference [[2]](../SOURCES.md#ref-2); [Kani, "Partial
correctness vs. total
correctness"](https://model-checking.github.io/kani/reference/experimental/loop-contracts.html#partial-correctness-vs-total-correctness)
[[27]](../SOURCES.md#ref-27). Also in: ACSL ([2.3.2, the footnote on
`ensures`](https://github.com/acsl-language/acsl/blob/1.25/speclang_modern.tex#L1019-L1025), [2.5.5 Non-terminating
functions](https://github.com/acsl-language/acsl/blob/1.25/speclang_modern.tex#L2072-L2102))
[[33]](../SOURCES.md#ref-33).

<a id="con-must-panic"></a>
### CON-MUST-PANIC: Promise by an `ensures` that bad input gets no answer

**should** · check: review · standing: decision

`panics_only_if { P }` doesn't say that `P` causes a panic. To promise that a bad input is never answered, add the
opposite as an `ensures`, such as `ensures refuses { whole ≢ 0 }`.

**Why.** `panics_only_if` limits when a panic may come. A function that never panics meets it, so the second one below
is proved, though it answers 0 where its text says that it panics. With the `ensures`, a return for `whole ≡ 0` is
refused, and a caller learns from any return that `whole` wasn't 0. It isn't quite the promise of a panic: a body that
loops forever for 0 meets both clauses. The Kani blog makes the first point about preconditions, which keep a
documented panic out of a proof and don't verify it. The ACSL manual gives the clause: a postcondition that is false
in a case says that there the function doesn't return.

**Do**

```rattle
/// Panics if `whole` is 0.
pub fn share(part: u32, whole: u32) -> u32
    panics_only_if { whole ≡ 0 }
    ensures refuses { whole ≢ 0 }
{
    assert!(whole != 0);
    part / whole
}
```

**Don't**

```rattle
/// Panics if `whole` is 0.
pub fn share(part: u32, whole: u32) -> u32
    panics_only_if { whole ≡ 0 }
{
    if whole == 0 { return 0; } // accepted
    part / whole
}
```

**Sources.** [Kani blog, "A rule that only the documentation
states"](https://model-checking.github.io/kani-verifier-blog/2026/12/10/what-can-kani-verify-in-your-rust-crate.html#documented-preconditions)
[[28]](../SOURCES.md#ref-28); [ACSL, 2.10, a function that may
exit](https://github.com/acsl-language/acsl/blob/1.25/speclang_modern.tex#L3390-L3401) [[33]](../SOURCES.md#ref-33).

<a id="con-never-returns"></a>
### CON-NEVER-RETURNS: Say it if a function never returns

**should** · check: review · standing: decision

Give a function that never returns the result type `!`, or `ensures { ⊥ }` where its type has to be another one. Say
in the `///` text what it does in place of returning.

**Why.** `#[partial]` means only that the function may not end, so a body that returns 5 meets it. The ACSL manual
draws the same line: not promising an end isn't a promise to run forever, which takes a postcondition that is false.
After a call of either form below, a caller's proof knows that the code that follows is never reached. Neither form
says whether the function loops, panics or exits, so the text has to. Upstream's library writes both on
`out_of_memory`.

**Do**

```rattle
/// Never returns: it waits forever.
pub fn spin() -> ! {
    loop {}
}

/// Never returns either, but a table of handlers wants a number.
pub fn spin_number() -> u32
    ensures { ⊥ }
{
    loop {}
}
```

**Don't**

```rattle
/// Never returns.
#[partial]
pub fn spin_number() -> u32 {
    5 // accepted
}
```

**Sources.** [ACSL, 2.5.5 Non-terminating
functions](https://github.com/acsl-language/acsl/blob/1.25/speclang_modern.tex#L2098-L2110)
[[33]](../SOURCES.md#ref-33); Rattle reference [[2]](../SOURCES.md#ref-2).

<a id="con-io-clauses"></a>
### CON-IO-CLAUSES: Make an `io` clause a claim, or don't call it one

**should** · check: review · standing: practice

Use `requires io` for the system calls that the caller made so far, `always io` for what holds after each call that
this function makes, and `ensures io` for what holds once it returns. `always io { ⊤ }` permits IO and promises
nothing about it, so don't present it as a claim. A real claim names a rule over the log.

**Why.** `always io` is what makes IO allowed at all, so code that calls the system often has it with `⊤`: 498 of the
771 `always io` clauses in segments-rs are that. That is a fair use. But a reader who sees an `io` clause may take it
for a promise.

**Do**

```rattle
pub fn greet() -> Result<usize, Errno>
    requires io { io.old ≡ [] }
    always io { specs.Own (λ calls. length calls ≤ 1) io.log }
    ensures io { length io.new ≡ 1 }
{
    io::write(STDOUT, b"hello\n")
}
```

**Don't**

```rattle
/// Its contract shows that it writes the greeting once.
pub fn greet() -> Result<usize, Errno>
    always io { ⊤ }
```

**Exceptions.** A small wrapper around one system call may keep `always io { ⊤ }` if a limit on its program says which
calls there are. See [the chapter on effects](15-effects.md).

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2); Rattle guide [[1]](../SOURCES.md#ref-1); segments-rs
practice [[8]](../SOURCES.md#ref-8).

<a id="con-limit"></a>
### CON-LIMIT: Give `main` a limit on its system calls

**should** · check: review · standing: practice

A program's `main` carries `spec { λ run. limited_to (λ _. specs.allowed) this-clauses run }`, where `allowed` in
`specs/Lib.antt` lists the system calls that the program may make.

**Why.** The limit is part of the verdict on the whole program, and a reader can take it in at a glance: this program
writes to two descriptors and does nothing else. The build then refuses a dependency's call that isn't on the list.
For what belongs in the list, see [EFF-LIMIT-ON-MAIN](15-effects.md#eff-limit-on-main).

**Do**

```antt
abbrev pub allowed {𝓁} : Effects {𝓁}
allowed = call_on "write" 1 ∪ call_on "write" 2
```

```rattle
fn main() -> u8
    always io { ⊤ }
    spec { λ run. limited_to (λ _. specs.allowed) this-clauses run }
```

**Sources.** segments skill [[7]](../SOURCES.md#ref-7); Rattle reference [[2]](../SOURCES.md#ref-2).

<a id="con-ghost-parameters"></a>
### CON-GHOST-PARAMETERS: Use a ghost parameter for a value that only the proof needs

**may** · check: review · standing: practice

Where a contract speaks of a value that the code doesn't take, declare it as `ghost limit: { ℕ }`. The caller gives it
in its `proofs/Invariants.antt`.

**Why.** The function can then promise "still below the limit" for any limit, without an argument that it never uses
at run time. The cost falls on callers: each one has to give the value, and it can depend only on the caller's own
parameters, not on its local variables.

**Do**

```rattle
pub fn lower(value: u32, by: u32) -> u32
    ghost most: { ℕ }
    requires { value ≤ most }
    ensures { result ≤ most }

pub fn at_most_ten() -> u32
    ensures { result ≤ 10 }
{
    lower(10, 3)
}
```

```antt
abbrev pub at_most_ten {𝓁} : at_most_ten-given {𝓁}
at_most_ten = record { lower-ghosts = record { most = 10 } }
```

**Exceptions.** If a quantifier in the `ensures` says the same, prefer it, since the caller then gives nothing.

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2); Rattle skill [[4]](../SOURCES.md#ref-4). Also in: [ACSL,
2.13 Ghost variables and statements](https://github.com/acsl-language/acsl/blob/1.25/speclang_modern.tex#L3693-L3697)
[[33]](../SOURCES.md#ref-33).

<a id="con-closures"></a>
### CON-CLOSURES: Give a closure clauses where its caller needs them

**may** · check: review · standing: practice

A closure may have clauses after its result's type, and its body is then a block. A function that calls an `F: Fn(u8)`
has to prove the closure's `requires`, unless the bound says `F: Unconditional`.

**Why.** Closures have contracts like functions do. Add `Unconditional` where the function has nothing to say about
when it may call the closure: it then takes only closures that ask for nothing, and has no such goal.

**Do**

```rattle
let next = |n: u8| -> u8
    requires { n < 9 }
    ensures { result ≡ n + 1 }
{ n + 1 };
```

**Exceptions.** Closures that capture a `&mut` are hard to prove things about. Prefer a `for` loop or a named
function.

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2); Rattle guide [[1]](../SOURCES.md#ref-1); Rattle skill
[[4]](../SOURCES.md#ref-4).

## Contracts that say less than they seem

The compiler accepts most of what follows with no warning, and a proof of it passes. Upstream's threat model lists
these cases, and says that its list isn't complete. The commonest come first.

<a id="con-trap-pattern"></a>
### CON-TRAP-PATTERN: Don't put a constant or a parameter in a pattern

**must** · check: review · standing: practice

A name in a pattern that isn't a constructor in scope binds a new variable, and matches anything. Compare with a
constant by `≡`, outside the pattern.

**Why.** `Some LIMIT ↦ ..` matches every `Some`, and calls what is inside `LIMIT`. The build refuses some slips of this
kind: a name that is near a constructor's, such as `Nome`, and a variant's name without its type, such as `Some Red`. It
says nothing of a constant's name, a parameter's, or one that is like no constructor. So read each name in each
pattern, and see [PROOF-WARNINGS](14-proofs.md#proof-warnings).

**Do**

```rattle
    ensures { result ≡ Some types.LIMIT }
```

**Don't**

```rattle
// Accepted, and true of any `Some`: `LIMIT` is a new variable here.
    ensures { elim result [ Some LIMIT ↦ ⊤ | None ↦ ⊥ ] }
```

**Sources.** Rattle threat model [[3]](../SOURCES.md#ref-3); Rattle skill [[4]](../SOURCES.md#ref-4); AnTT skill
[[5]](../SOURCES.md#ref-5).

<a id="con-trap-variant"></a>
### CON-TRAP-VARIANT: Match a variant only on a value of that enum itself

**must** · check: review · standing: practice

Don't match a variant's name on a reference, a cell, a wrapper or a type parameter. Reach the enum first, or compare
by `≡`.

**Why.** Where the value isn't the enum itself, the variant's name binds a variable, alone or with its type in front.
So `Some Color::Red` matches any `Some` of an `Option<&Color>`. Of an `Option<Color>`, the build refuses that pattern,
and asks for `types.Color.Red`.

**Do**

```rattle
pub fn first_red(colors: &[Color]) -> Option<&Color>
    ensures {
        elim result [ Some color ↦ color.now ≡ types.Red | None ↦ specs.HasNoRed colors.now ]
    }
```

**Don't**

```rattle
// Accepted, and says nothing of the color.
pub fn first_red(colors: &[Color]) -> Option<&Color>
    ensures { elim result [ Some Color::Red ↦ ⊤ | None ↦ specs.HasNoRed colors.now ] }
```

**Sources.** Rattle threat model [[3]](../SOURCES.md#ref-3).

<a id="con-trap-literal"></a>
### CON-TRAP-LITERAL: Don't write a Rust literal in a pattern

**must** · check: review · standing: practice

Don't use `1u8`, `-1` or `'a'` in a pattern of a clause, and don't test a value by a `let` pattern. State the
equation.

**Why.** A literal with a suffix, a sign or quotes binds a variable, so `Some 1u8` matches any `Some`. In a `let`, a
variant or a literal does too: `let Warm = result` tests nothing.

**Do**

```rattle
    ensures { result ≡ Some 1 }
```

**Don't**

```rattle
// Accepted, and true of any `Some`.
    ensures { elim result [ Some 1u8 ↦ ⊤ | None ↦ ⊥ ] }
```

**Sources.** Rattle threat model [[3]](../SOURCES.md#ref-3).

<a id="con-trap-spaces"></a>
### CON-TRAP-SPACES: Put spaces around every operator

**must** · check: review · standing: practice

Write `x ∷ []` and `n + 1`. Without the spaces, AnTT reads one name.

**Why.** In an expression, a name such as `n+1` is unknown and gives an error. In a pattern it is a new variable, so
`x∷[]` matches every list.

**Do**

```antt
-- Exactly one item.
elim items [ [] ↦ ⊥ | x ∷ [] ↦ ⊤ | x ∷ y ∷ rest ↦ ⊥ ]
```

**Don't**

```antt
-- Accepted, and true of any list but an empty one: `x∷[]` is one variable.
elim items [ [] ↦ ⊥ | x∷[] ↦ ⊤ ]
```

**Sources.** Rattle threat model [[3]](../SOURCES.md#ref-3); AnTT skill [[5]](../SOURCES.md#ref-5).

<a id="con-trap-bool"></a>
### CON-TRAP-BOOL: Compare a `Bool` with something

**must** · check: build · standing: practice

A `Bool` isn't a proposition. Write `b ≡ true`, `result ≡ ltb n 10` or `result ≡ true ↔ n < 10`.

**Why.** `ltb a b` is a test that computes to `true` or `false`, and `a < b` is a claim. A clause needs a claim. This
one isn't silent: the compiler says that it expected a type. In ACSL [a comparison may stand as
either](https://github.com/acsl-language/acsl/blob/1.25/speclang_modern.tex#L367-L379).

**Do**

```rattle
pub fn is_small(n: u32) -> bool
    ensures { result ≡ ltb n 10 }
```

**Don't**

```rattle
// Refused.
pub fn is_small(n: u32) -> bool
    ensures { result }
```

**Sources.** Rattle skill [[4]](../SOURCES.md#ref-4); Rattle reference [[2]](../SOURCES.md#ref-2).

<a id="con-trap-minus"></a>
### CON-TRAP-MINUS: Remember that `-` stops at 0

**must** · check: review · standing: practice

In a clause about unsigned numbers, `3 - 5` is 0 and `n / 0` is 0. Where a subtraction matters, state the bound beside
it, or write the claim as an addition.

**Why.** `result ≡ a - b` reads as if `b ≤ a`, but for a smaller `a` it says that the result is 0. See
[NUM-NAT-IN-CLAUSES](08-numbers.md#num-nat-in-clauses).

**Do**

```rattle
pub fn left(size: u32, used: u32) -> Option<u32>
    ensures { elim result [ Some rest ↦ rest + used ≡ size | None ↦ size < used ] }
```

**Don't**

```rattle
// Also promises `Some 0` where `used` is larger than `size`.
pub fn left(size: u32, used: u32) -> Option<u32>
    ensures { result ≡ Some (size - used) }
```

**Sources.** Rattle threat model [[3]](../SOURCES.md#ref-3); Rattle skill [[4]](../SOURCES.md#ref-4); [Aeneas, "Nat
Subtraction
Pitfall"](https://github.com/AeneasVerif/aeneas/blob/main/documentation/proof-strategies.md#nat-subtraction-pitfall)
[[31]](../SOURCES.md#ref-31). Also in: [ACSL, 2.2.2
Semantics](https://github.com/acsl-language/acsl/blob/1.25/speclang_modern.tex#L310-L341)
[[33]](../SOURCES.md#ref-33).

<a id="con-trap-signed-division"></a>
### CON-TRAP-SIGNED-DIVISION: Know how a division of signed numbers rounds

**should** · check: review · standing: decision

In a clause, `/` and `%` are for natural numbers. For signed ones import `/ℤ` and `%ℤ`, which round toward zero as
Rust's operators do, and pin what you mean by an example with a negative number.

**Why.** There is more than one division of negative numbers, and they differ only there. `/ℤ` gives −3 for −7 / 2
with the rest −1, while `floor_div`, from the same module, rounds down to −4. A clause with the wrong one may agree
with every test on positive numbers. The build refuses `n / 2` for an `i32`, since `/` wants a `ℕ`. The names below
aren't in the prelude. The ACSL manual spells out the same rounding, and warns that it isn't the Euclidean one. For
harder goals, the lemmas are in the rule set `signed` of `Rattle.core.specs.Lemmas.Numbers.Integers.Signed`.

**Do**

```rattle
ghost { from RattleIntegers.Integer use ◌/ℤ◌ };

#[total]
pub fn half(n: i32) -> i32
    ensures { result ≡ n /ℤ pos 2 }
{
    n / 2
}
```

```antt
from RattleIntegers.Integer use floor_div, negsuc, ◌/ℤ◌

-- `negsuc n` is -(n + 1), so these are about -7 / 2.
toward_zero : negsuc 6 /ℤ pos 2 ≡ negsuc 2
toward_zero = refl

down : floor_div (negsuc 6) 2 ≡ negsuc 3
down = refl
```

**Don't**

```rattle
// Refused: the body gives -3 for -7, and this asks for -4.
    ensures { result ≡ floor_div n 2 }
```

**Sources.** [ACSL, 2.2.4 Integer arithmetic and machine
integers](https://github.com/acsl-language/acsl/blob/1.25/speclang_modern.tex#L403-L430) [[33]](../SOURCES.md#ref-33);
Rattle skill [[4]](../SOURCES.md#ref-4).

<a id="con-trap-float-equal"></a>
### CON-TRAP-FLOAT-EQUAL: Don't take `≡` for the `==` of floats

**should** · check: review · standing: decision

In a clause about an `f32` or an `f64`, say which equality you mean: `≡` for the same value, or `eq` of
`RattleIeee.Compare` for what `==` computes. Say what holds for a NaN and for the two zeros.

**Why.** The two differ in both directions. `x ≡ x` holds of every value, and `x == x` is false for a NaN. The zeros
0.0 and −0.0 are two values for `≡`, and equal for `==`. So `result ≡ true ↔ a ≡ b` is false of a function that
returns `a == b`, and its goal stays open. The ACSL manual warns of the same split between the logic's equality and
the machine's.

**Do**

```rattle
ghost { from RattleIeee.Compare use eq as float_eq };

/// As `==` has it: false if either is a NaN, and true of 0.0 and -0.0.
#[total]
pub fn same(a: f64, b: f64) -> bool
    ensures { result ≡ float_eq a b }
{
    a == b
}
```

**Don't**

```rattle
// Refused, for a NaN and for the two zeros.
    ensures { result ≡ true ↔ a ≡ b }
```

**Sources.** [ACSL, 2.2.5 Casts, infinity and
NaNs](https://github.com/acsl-language/acsl/blob/1.25/speclang_modern.tex#L612-L642) [[33]](../SOURCES.md#ref-33);
Rattle skill [[4]](../SOURCES.md#ref-4).

<a id="con-trap-operators"></a>
### CON-TRAP-OPERATORS: Read a clause as AnTT, not as Rust

**must** · check: review · standing: practice

In a clause `^` is a power and `--` starts a comment. Write `bit_xor a b` for Rust's `a ^ b`, and `bit_and` and
`bit_or` for `&` and `|`.

**Why.** `result ≡ a ^ b` is a sound clause with another meaning, and the open goal that it leaves looks like a proof
that needs more work. Text after `--` isn't part of the clause at all.

**Do**

```rattle
pub fn mix(a: u32, b: u32) -> u32
    ensures { result ≡ bit_xor a b }
{
    a ^ b
}
```

**Don't**

```rattle
// Speaks of `a` to the power of `b`.
pub fn mix(a: u32, b: u32) -> u32
    ensures { result ≡ a ^ b }
```

**Sources.** Rattle threat model [[3]](../SOURCES.md#ref-3); Rattle skill [[4]](../SOURCES.md#ref-4). Also in: [ACSL,
2.2.4 Integer arithmetic and machine
integers](https://github.com/acsl-language/acsl/blob/1.25/speclang_modern.tex#L395-L401) [[33]](../SOURCES.md#ref-33).

<a id="con-trap-precedence"></a>
### CON-TRAP-PRECEDENCE: Put parentheses where `→`, `×` and `↔` meet

**should** · check: review · standing: practice

Put parentheses around each part when a clause mixes `→`, `×`, `⊎` and `↔`, even where you know how AnTT groups them.

**Why.** `→` is the loosest of them, which differs from Lean. `A → B ↔ C` is `A → (B ↔ C)`, `A ↔ B → C` is
`(A ↔ B) → C`, and `(x : A) × P x → Q` is `((x : A) × P x) → Q`. A reader who groups one of these otherwise reads
another promise. See [FMT-PARENS-PRODUCT](03-format.md#fmt-parens-product).

**Do**

```rattle
    ensures { (result ≡ true) ↔ ((0 < n) → (n < limit)) }
```

**Don't**

```rattle
// Means `((result ≡ true) ↔ (0 < n)) → (n < limit)`.
    ensures { result ≡ true ↔ 0 < n → n < limit }
```

**Sources.** AnTT primer [[6]](../SOURCES.md#ref-6); AnTT skill [[5]](../SOURCES.md#ref-5); [agda-unimath,
"Formatting"](https://unimath.github.io/agda-unimath/CODINGSTYLE.html#formatting) [[36]](../SOURCES.md#ref-36). Also
in: [ACSL, 2.2.1, Labels and parsing](https://github.com/acsl-language/acsl/blob/1.25/speclang_modern.tex#L299-L308)
[[33]](../SOURCES.md#ref-33); SEI CERT
([EXP00-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/expressions-exp/exp00-c))
[[23]](../SOURCES.md#ref-23); [Google style guides, C++: Boolean
Expressions](https://google.github.io/styleguide/cppguide.html#Boolean_Expressions) [[41]](../SOURCES.md#ref-41).

<a id="con-trap-hash"></a>
### CON-TRAP-HASH: Name the two inputs that might collide

**must** · check: review · standing: practice

A claim that rests on a hash says which two inputs would have to share it: `result ≡ file ⊎ Collide result file`,
where `Collide a b` says that `a` and `b` differ and have the same hash.

**Why.** There are more inputs than hashes, so some two inputs always share one. `⊎ Collision`, where that says only
that such a pair exists, is always true, and so is the whole clause.

**Do**

```rattle
    ensures { result ≡ file ⊎ specs.Collide result file }
```

**Don't**

```rattle
// Always true, whatever `result` is.
    ensures { result ≡ file ⊎ specs.Collision }
```

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2).

<a id="con-trap-vacuous"></a>
### CON-TRAP-VACUOUS: Check that the left side of each `→` can hold

**must** · check: review · standing: practice

For each `→` in a clause, name an input and a result for which its left side is true. If there are none, the clause
says nothing.

**Why.** An implication whose left side is false is true. This is the same hole as a `requires` that can't be met
([CON-REQUIRES-CAN-HOLD](#con-requires-can-hold)), one level down, and a proof of it passes without looking at the
code. It mostly comes from a wrong bound or from two conditions that were each right alone.

**Do**

```rattle
pub fn judge(speed: u32) -> Speed
    ensures slow { speed ≤ types.LIMIT → result ≡ types.Slow }
    ensures fast { types.LIMIT < speed → result ≡ types.Fast speed }
```

**Don't**

```rattle
// `speed` is a natural number and never below 0, so this holds of any body.
pub fn judge(speed: u32) -> Speed
    ensures slow { speed < 0 → result ≡ types.Slow }
```

**Sources.** Rattle threat model [[3]](../SOURCES.md#ref-3); [Dafny, "Analyzing proof
dependencies"](https://dafny.org/latest/DafnyRef/DafnyRef#sec-proof-dependencies) [[25]](../SOURCES.md#ref-25); [Kani,
"Contracts"](https://model-checking.github.io/kani/reference/experimental/contracts.html#recursive-functions)
[[27]](../SOURCES.md#ref-27). Also in: [Kani blog, "Using kani::cover to sanity check proof
harnesses"](https://model-checking.github.io/kani-verifier-blog/2023/01/30/reachability-and-sanity-checking-with-kani-cover.html#application-2-using-kanicover-to-sanity-check-proof-harnesses)
[[28]](../SOURCES.md#ref-28).

<a id="con-trap-new-before"></a>
### CON-TRAP-NEW-BEFORE: Never speak of `.new` in a `requires` or an invariant

**must** · check: review · standing: practice

A `requires` and a type's invariant speak of the value at the call. Write `x.old`, or `x.now` for a `&`.

**Why.** `x.new` is what the value will be when the borrow ends. Asking for something of it in advance can contradict
what the function does, and then the contract is empty. The compiler refuses the plain form, but it checks only the
text: it misses `( x ).new`, a `let`, a model that renames the field, and others.

**Do**

```rattle
pub fn raise(x: &mut u8)
    requires { x.old < 255 }
    ensures { x.new ≡ x.old + 1 }
```

**Don't**

```rattle
// Together with the `ensures`, this can never be met.
pub fn raise(x: &mut u8)
    requires { ( x ).new ≡ x.old }
    ensures { x.new ≡ x.old + 1 }
```

**Sources.** Rattle threat model [[3]](../SOURCES.md#ref-3).

<a id="con-trap-type-values"></a>
### CON-TRAP-TYPE-VALUES: State a type's bounds and invariant when you quantify over it

**must** · check: review · standing: practice

If a clause says "there is a value of this type" or "for each value of this type", write the type's invariant and the
bounds of its fields beside it.

**Why.** A type has more values in a clause than in a program. A field of type `u8` may be any natural number there,
and a struct's values ignore its invariant. So a proof of `(it : types.Tally) × ..` can make up a value that no
program could hold, and a premise such as "each `types.Size` is below 256" is false and makes its clause empty.

**Do**

```rattle
    ensures { (it : types.Tally) × (it.count ≤ 100) × (result ≡ it.count) }
```

**Don't**

```rattle
// `Tally` has the invariant `count ≤ 100`, and this doesn't use it: any result will do.
    ensures { (it : types.Tally) × (result ≡ it.count) }
```

**Sources.** Rattle threat model [[3]](../SOURCES.md#ref-3). Also in: [Kani blog, "Failure: a question, not a
verdict"](https://model-checking.github.io/kani-verifier-blog/2026/12/10/what-can-kani-verify-in-your-rust-crate.html#failure-a-question-not-a-verdict)
[[28]](../SOURCES.md#ref-28); [ACSL, 2.12.1, the note on
enums](https://github.com/acsl-language/acsl/blob/1.25/speclang_modern.tex#L3557-L3563) [[33]](../SOURCES.md#ref-33).

<a id="con-trap-elim-names"></a>
### CON-TRAP-ELIM-NAMES: Give each bound variable a name of its own

**should** · check: review · standing: practice

In nested `elim`s, name each arm's variables anew. Don't let a `λ`, a `let` or a quantifier reuse a parameter's name.

**Why.** The inner name hides the outer one, and the clause then compares a value with itself. AnTT accepts it.

**Do**

```antt
elim result [
  | Some n ↦ elim (specs.size_of text.now) [ Some size ↦ n ≡ size | None ↦ ⊥ ]
  | None ↦ specs.size_of text.now ≡ None
]
```

**Don't**

```antt
-- `n ≡ n`: the inner `n` hides the result.
elim result [
  | Some n ↦ elim (specs.size_of text.now) [ Some n ↦ n ≡ n | None ↦ ⊥ ]
  | None ↦ specs.size_of text.now ≡ None
]
```

**Sources.** Rattle threat model [[3]](../SOURCES.md#ref-3); AnTT skill [[5]](../SOURCES.md#ref-5). Also in: [ACSL,
2.4.3, redeclared variables](https://github.com/acsl-language/acsl/blob/1.25/speclang_modern.tex#L1722-L1736)
[[33]](../SOURCES.md#ref-33).

<a id="con-trap-names"></a>
### CON-TRAP-NAMES: Know what each name in a clause refers to

**must** · check: review · standing: practice

A clause's `max`, `min` and `Option` are the prelude's, never the crate's own. `types.LIMIT` is the constant at the
crate's root, also inside a module: that module's own is `types.window-LIMIT`. An imported name means what the crate
that defines it says.

**Why.** A clause can't name the crate's functions or types, so a crate that defines its own `max` gets the prelude's
in its contracts, with no error. No command prints what a clause's names resolve to. And `types.LIMIT` follows the
code: editing the constant changes every claim that cites it, though no contract was edited.

**Do**

```rattle
mod window {
    pub const LIMIT: u32 = 10;

    pub fn width() -> u32
        ensures { result ≡ types.window-LIMIT }
    {
        LIMIT
    }
}
```

**Don't**

```rattle
// Inside `mod window`, this speaks of the root's `LIMIT`.
        ensures { result ≡ types.LIMIT }
```

**Sources.** Rattle threat model [[3]](../SOURCES.md#ref-3); Rattle reference [[2]](../SOURCES.md#ref-2). Also in:
[ACSL, Appendix, Accessing a C variable that is
masked](https://github.com/acsl-language/acsl/blob/1.25/template_modern.tex#L8-L25) [[33]](../SOURCES.md#ref-33);
[Kani blog, "Second
Try"](https://model-checking.github.io/kani-verifier-blog/2024/12/02/safety-of-methods-for-numeric-primitive-types.html#second-try)
[[28]](../SOURCES.md#ref-28).

<a id="con-trap-cell"></a>
### CON-TRAP-CELL: Don't rely on `≡` for a value with a cell inside

**must** · check: review · standing: practice

A clause sees nothing inside a `Cell`, `RefCell`, `OnceCell`, `Mutex`, `RwLock`, atomic or `Weak`, even as a field.
Don't state a result about such a value as an equation and take it for a claim about its content.

**Why.** All that differs is invisible, so any two of them count as equal. The function below returns the wrong cell
and is proved.

**Don't**

```rattle
// Accepted and proved.
pub fn other_cell(a: Cell<u8>, b: Cell<u8>) -> Cell<u8>
    ensures { result ≡ a }
{
    b
}
```

**Exceptions.** The content can be described through ghost state or an invariant that the lock keeps, as upstream's
example with counters under a lock does.

**Sources.** Rattle threat model [[3]](../SOURCES.md#ref-3); Rattle skill [[4]](../SOURCES.md#ref-4).

<a id="con-trap-io-alone"></a>
### CON-TRAP-IO-ALONE: Put an `always io` beside each `ensures io`

**must** · check: review · standing: practice

Outside `main`, a function with `requires io` or `ensures io` needs an `always io` with a real rule too, or a limit.

**Why.** `always io` may be left out there, and `ensures io { result ≡ 1 }` alone then allows any IO. Even `always io`
has edges: it says nothing of a `File` that the function was given, nor of a call that never returns. And `bytes_in`
and `bytes_out` miss calls such as `pwrite64`, so a claim about bytes has to rule out every other call.

**Do**

```rattle
pub fn say_once() -> Result<usize, Errno>
    requires io { io.old ≡ [] }
    always io { specs.Own (λ calls. length calls ≤ 1) io.log }
    spec { λ run. limited_to (λ _. call_on "write" 1) this-clauses run }
```

**Don't**

```rattle
// Accepted, and allows any IO before it returns 1.
pub fn say_once() -> u8
    ensures io { result ≡ 1 }
```

**Sources.** Rattle threat model [[3]](../SOURCES.md#ref-3).

<a id="con-trap-status"></a>
### CON-TRAP-STATUS: Read `main`'s result as a status modulo 256

**should** · check: review · standing: practice

In `main`'s clauses, `result` is the exit status, a number from 0 to 255, whatever type `main` returns. Return a `u8`,
so that the code and the clause speak of the same number.

**Why.** Linux keeps only the low 8 bits of a status, and `main`'s `ensures` sees the same. An exit with 256 counts as
0 there, which is success.

**Do**

```rattle
fn main() -> u8
    always io { specs.Own specs.Copying io.log }
    ensures io { specs.Exits result (specs.all_calls io.log) }
```

**Sources.** Rattle threat model [[3]](../SOURCES.md#ref-3); Rattle reference [[2]](../SOURCES.md#ref-2).

<a id="con-trap-allows"></a>
### CON-TRAP-ALLOWS: Don't count on `specs/Allows.antt` for `main`

**must** · check: review · standing: practice

Give `main` a `limited_to` of its own. An entry in `specs/Allows.antt` doesn't limit `main`, an `async` function or
block, or a function with an IO contract, even if it names one.

**Why.** The file limits a crate's ordinary functions, so that callers with a limit owe nothing for calling them. The
table passes over the others without a word, so `("", no_more)` in a program's crate reads like a promise about the
program and isn't one. An entry is also for every item of its name: a line for `run` covers a module `run` too.

**Do**

```rattle
fn main() -> u8
    always io { ⊤ }
    spec { λ run. limited_to (λ _. specs.allowed) this-clauses run }
```

**Sources.** Rattle threat model [[3]](../SOURCES.md#ref-3); Rattle reference [[2]](../SOURCES.md#ref-2).

<a id="con-trap-spec-mark"></a>
### CON-TRAP-SPEC-MARK: Look for a `spec` that cancels the crate's mark

**must** · check: review · standing: practice

A `spec` that ends in `requires run ensures` replaces the crate's `#![total]` or `#![never_panics]`. Write a mark or a
clause instead where one says the same, and otherwise put a comment above the `spec` that says what it gives up.

**Why.** A reader who saw `#![total]` at the root looks for `#[partial]` to find the exceptions, and this function has
none. `limited_to .. this-clauses run` is safe in this respect, since it only adds a limit to the other clauses.

**Do**

```rattle
pub fn double(n: u8) -> u8
    requires { n < 128 }
    ensures { result ≡ n * 2 }
    spec { λ run. limited_to (λ _ _. no_effects) this-clauses run }
```

**Don't**

```rattle
// Under `#![total]`, this may panic or run forever.
pub fn double(n: u8) -> u8
    requires { n < 128 }
    ensures { result ≡ n * 2 }
    spec { λ run. partial (λ _ _. any_effects) requires run ensures }
```

**Sources.** Rattle threat model [[3]](../SOURCES.md#ref-3); Rattle reference [[2]](../SOURCES.md#ref-2).

<a id="con-trap-generic-mark"></a>
### CON-TRAP-GENERIC-MARK: Read a generic function's mark as conditional

**must** · check: review · standing: practice

`#[total]` and `#[never_panics]` on a generic function hold only if the methods of its bounds have the same mark. If
the function calls none of those methods, write `total_if { ⊤ }` and `panics_only_if { ⊥ }` in place of the mark.

**Why.** The mark assumes the same of every method of every bound, also of those that the function never calls. So a
total function may still loop at a type whose impl isn't total, and a caller has to show more than is needed. In the
same way, a mark on a trait's default body doesn't bind an impl that writes its own.

**Do**

```rattle
/// Calls no method of `T`, so its callers needn't show anything of them.
pub fn count_of<T: Score>(items: &[T]) -> usize
    ensures { result ≡ length items.now }
    total_if { ⊤ }
    panics_only_if { ⊥ }
```

**Sources.** Rattle threat model [[3]](../SOURCES.md#ref-3); Rattle reference [[2]](../SOURCES.md#ref-2).

<a id="con-trap-position"></a>
### CON-TRAP-POSITION: Reread the specs after you reorder anything

**must** · check: review · standing: practice

After you reorder a function's parameters, a struct's fields or a spec's arguments, reread every clause and spec that
takes them by position. Name the arguments in the spec's type, so that a wrong order can be seen.

**Why.** Files of `specs/`, closures' clauses and an `impl Owns` take parameters and fields by position. Two arguments
of type `ℕ` can change places and everything still has the right type. A trait's clauses can mislead in a similar way:
they use the trait's names for the parameters, even if an impl swaps them.

**Do**

```antt
-- Only the numbers from `start` to `end` have moved.
abbrev pub Within : (old new : List ℕ) (start end : ℕ) → Type 0
```

**Don't**

```antt
abbrev pub Within : List ℕ → List ℕ → ℕ → ℕ → Type 0
```

**Sources.** Rattle threat model [[3]](../SOURCES.md#ref-3).

The threat model's section "Contracts that mislead" goes on with rarer cases: equality of function pointers and
`dyn`s, statics that a library's `proofs/` describes, names that a compiler or a macro makes, and text that looks like
a comment but isn't. Read it in full before you rely on a contract whose author you don't trust.

## Does the contract say enough?

<a id="con-break-the-body"></a>
### CON-BREAK-THE-BODY: Break the body and see the build refuse it

**must** · check: review · standing: practice

Before you call a function specified, break its body in two or three small ways, one at a time, and see the build
refuse each. Where a broken body still passes, a clause is missing, or the difference is left to a test on purpose.
Then put the code back.

**Why.** This is the only check here that tests the contract against the code, and it takes minutes. Look at why each
body was refused. An open `returns` goal speaks for the contract. An overflow or a bad index says only that this
code broke, and nothing about the result. In a loop, the goal that stays open is mostly the invariant's, as
`loop-x-preserved` is for the first two changes below. That speaks for the contract only where the invariant is the
`ensures` made general. A tool can make such changes by machine, but a gap that no small change reaches stays hidden
from both, so also do [CON-READ-AS-CALLER](#con-read-as-caller).

**Do**

```rattle
// `small` promises `result ≡ specs.below limit items.now`. Each of these has to fail:
if x <= limit { kept.push(x); }              // the wrong comparison
if x < limit { kept.push(x); kept.push(x); } // one item twice
return Vec::new();                           // no items at all
```

**Sources.** segments skill [[7]](../SOURCES.md#ref-7); Rattle skill [[4]](../SOURCES.md#ref-4); Dafny
[[25]](../SOURCES.md#ref-25). Also in: Kani blog (["Using kani::cover to sanity check proof
harnesses"](https://model-checking.github.io/kani-verifier-blog/2023/01/30/reachability-and-sanity-checking-with-kani-cover.html#application-2-using-kanicover-to-sanity-check-proof-harnesses),
["Using the Kani Rust Verifier on a Firecracker
Example"](https://model-checking.github.io/kani-verifier-blog/2022/07/13/using-the-kani-rust-verifier-on-a-firecracker-example.html))
[[28]](../SOURCES.md#ref-28).

<a id="con-review-alone"></a>
### CON-REVIEW-ALONE: Review a change to a contract by itself

**should** · check: review · standing: practice

Review changes to clauses and to `specs/` apart from the code and the proofs, and first. List each promise that got
weaker or went away, each new `requires`, and each spec definition whose meaning changed, and put that list in the
change's description.

**Why.** A proof can't tell you that a promise is gone: with less to prove, the build passes more easily. A changed
definition is the hardest to see, since the contracts that cite it keep their text. In a large change, both drown
among proofs that nobody needs to read. See [TRUST-DIFF](19-trust.md#trust-diff).

**Do**

```sh
git diff main -- '*/specs/*.antt' '*/lemmas/*.antt'    # definitions, and what they import
git diff main -- '*.rt' |
    grep -E '^[-+] *(requires|ensures|always io|total_if|panics_only_if|ghost|spec|#)'
```

The second command finds a clause's first line only. Read the whole clause in the diff.

**Sources.** [Verus, "Use a cheat
checker"](https://verus-lang.github.io/verus/guide/llmforverusproof.html#use-a-cheat-checker)
[[26]](../SOURCES.md#ref-26); Rattle guide [[1]](../SOURCES.md#ref-1); segments skill [[7]](../SOURCES.md#ref-7);
segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: [Kani blog, "About
specifications"](https://model-checking.github.io/kani-verifier-blog/2022/08/17/using-the-kani-rust-verifier-on-tokio-bytes.html#about-specifications)
[[28]](../SOURCES.md#ref-28); [verify-rust-std, "Committee
Applications"](https://model-checking.github.io/verify-rust-std/general-rules.html#committee-applications)
[[29]](../SOURCES.md#ref-29).

<a id="con-read-as-caller"></a>
### CON-READ-AS-CALLER: Read the contract as a caller who can't see the body

**should** · check: review · standing: practice

When the contract is finished, read only the signature, the clauses and the specs that they name, and ask two things.
Could a wrong implementation meet this? Could two different answers both meet it?

**Why.** A caller's proof is in just this position. The laziest body is the quickest test: `None`, 0, an empty list,
the input unchanged, an error every time. A contract that such a body meets isn't wrong, but it says little.

**Do**

```rattle
// Read as a caller: is there a lazy body that meets this?
pub fn encode(data: &[u8], out: &mut [u8]) -> Option<usize>
    ensures { elim result [ Some n ↦ n ≤ length out.new | None ↦ ⊤ ] }
// Yes: `None`, and also `Some(0)`. It bounds the length, and says nothing of the text.
```

**Sources.** Rattle skill [[4]](../SOURCES.md#ref-4); [Verus, "What Verus
guarantees"](https://verus-lang.github.io/verus/guide/verus-guarantees.html#what-verus-guarantees)
[[26]](../SOURCES.md#ref-26); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: Kani blog (["About
specifications"](https://model-checking.github.io/kani-verifier-blog/2022/08/17/using-the-kani-rust-verifier-on-tokio-bytes.html#about-specifications),
["Using
Contracts"](https://model-checking.github.io/kani-verifier-blog/2024/01/29/function-contracts.html#using-contracts))
[[28]](../SOURCES.md#ref-28).
