<!-- SPDX-FileCopyrightText: 2026 Andrii Co. -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Proofs

This chapter covers `proofs/`: loop invariants, answers to goals, lemmas and tactics. In AnTT a proof is a term, and
`rw`, `simp`, `omega` and `grind` are terms that stand where a proof is expected. Nobody has to read a proof to trust a
crate, so these rules aren't about beauty. They are about proofs that still check after a change somewhere else, that
fail with a message that helps, and that the next person or agent can repair.

## The working loop

<a id="proof-loop"></a>
### PROOF-LOOP: Work in short rounds with `.dev`

**should** · check: review · standing: practice

Write the spec, the code and its contracts, and put the default tactic's line in `proofs/Lib.antt`. Run
`bazel run //PACKAGE:NAME.dev` after each edit, give every loop its invariant, then close what is left one goal at a
time. Finish with `bazel build`, since `.dev` gives no verdict.

**Why.** `.dev` rechecks only what changed, and prints each open goal with the facts that it may use and the text to
paste. A build proves the whole crate afresh after any edit. Open goals are normal, and a crate can take twenty rounds
or more.

**Do**

```sh
bazel run //PACKAGE:NAME.dev                     # open goals, no verdict
bazel run //PACKAGE:NAME.dev -- --only PREFIX    # only the functions whose names start so
bazel run //PACKAGE:NAME.tests.dev               # the same for the tests
bazel build //PACKAGE:NAME                       # the proofs, with a verdict by its exit status
```

**Sources.** Rattle skill [[4]](../SOURCES.md#ref-4); Rattle guide [[1]](../SOURCES.md#ref-1); Rattle reference
[[2]](../SOURCES.md#ref-2).

<a id="proof-true-first"></a>
### PROOF-TRUE-FIRST: Ask whether a goal is true before you prove it

**should** · check: review · standing: practice

For each goal that is left, ask first whether it follows from the facts printed above it. If it doesn't, strengthen an
invariant or a callee's `ensures`. If it does, add a lemma or answer the goal.

**Why.** A false goal usually means that the code is wrong, or that an invariant or a contract says too little. No proof
effort helps then. A caller never sees a callee's body, so what the callee's `ensures` leaves out is missing from the
facts, however plain it is in the code. When `grind_qf` or `omega` prints values that break the goal, read them: values
that can occur point to a bug or a weak invariant, and values that can't occur show which fact is missing.

**Exceptions.** Never strengthen a `requires` or weaken an `ensures` to make a goal true: see
[TRUST-NEVER-WEAKEN](19-trust.md#trust-never-weaken).

**Sources.** Rattle skill [[4]](../SOURCES.md#ref-4); [Rattle reference, on goals and
answers](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/compiler/proving/derivation/README.md)
[[2]](../SOURCES.md#ref-2). Also in: [Kani blog, "Failure: a question, not a
verdict"](https://model-checking.github.io/kani-verifier-blog/2026/12/10/what-can-kani-verify-in-your-rust-crate.html#failure-a-question-not-a-verdict)
[[28]](../SOURCES.md#ref-28).

<a id="proof-no-holes"></a>
### PROOF-NO-HOLES: Commit no hole and no open goal

**must** · check: build · standing: practice

Nothing that is committed has a `?`, a `{! .. !}` or an unanswered goal. Don't leave one for later behind
`proved = False`.

**Why.** The build refuses a hole and an open goal, so the only way to commit one is to switch the proofs off. Then
nothing is guaranteed, even of safe code, and no proved crate can depend on the result. ACSL has [a word for a clause
or a lemma that is assumed unproved](https://github.com/acsl-language/acsl/blob/1.25/speclang_modern.tex#L1067-L1077),
as a normal tool. Rattle has none, and this guide wants none: what is assumed there is easily forgotten. If you can't
close a goal, say which one is open and why.

**Don't**

```antt
-- Refused by a build. While you work, `.dev` shows here what the goal needs.
pub find-returns-clause-miss {𝓁} : find-returns-clause-miss-goal {𝓁}
find-returns-clause-miss known _ i found = ?
```

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle reference [[2]](../SOURCES.md#ref-2); Rattle threat model
[[3]](../SOURCES.md#ref-3); segments-rs practice [[8]](../SOURCES.md#ref-8).

## Invariants

<a id="proof-invariant-first"></a>
### PROOF-INVARIANT-FIRST: Give every loop its invariant before you read the goals

**should** · check: review · standing: practice

Write each loop's invariant in `proofs/Invariants.antt` before you look at the open goals.

**Why.** After a loop, a proof knows only what the invariant says. Without one, the goals after the loop can't be
proved, and most of them close by the default tactic once it is there. Work on such a goal before that is wasted.

**Do**

```antt
abbrev pub small {𝓁} : small-given {𝓁, _}
small = record {
  loop-x = λ now. now.kept ++ below now.limit now.x-iterator ≡ below now.limit now.items.now;
}
```

**Sources.** Rattle skill [[4]](../SOURCES.md#ref-4). Also in: [Kani blog, "What is
checked"](https://model-checking.github.io/kani-verifier-blog/2026/12/10/what-can-kani-verify-in-your-rust-crate.html#what-is-checked)
[[28]](../SOURCES.md#ref-28).

<a id="proof-invariant-parts"></a>
### PROOF-INVARIANT-PARTS: Put four things in an invariant

**should** · check: review · standing: practice

Build an invariant from up to four parts, as a flat `×`: the postcondition made general, the bounds, what stays the
same, and the changed type's own invariant. Leave out what the loop doesn't need.

1. The postcondition made general: what is done so far, joined with what is left, equals the whole.
2. The bounds that keep arithmetic and indices in range, with `≤`, so that they still hold after the last turn.
3. What stays the same, such as the length of a buffer that the loop writes to.
4. The changed type's own invariant, if the loop changes a field of such a type.

**Why.** A loop keeps only what its invariant says. The length of a `Vec` that the loop writes to is forgotten unless
it is there. A bound such as `now.i < length now.xs.now` is false after the last turn, so it can't be
kept.

**Do**

```antt
abbrev pub count_above {𝓁} : count_above-given {𝓁, _}
count_above = record {
  loop-x = λ now.
    (now.count + above now.limit now.x-iterator ≡ above now.limit now.readings.now)
      × (now.count + length now.x-iterator ≤ length now.readings.now);
}
```

The first half gives the `ensures`. The second shows that `count` doesn't overflow.

**Sources.** [Rattle reference, "A
loop"](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/REFERENCE.md#a-loop)
[[2]](../SOURCES.md#ref-2); Rattle skill [[4]](../SOURCES.md#ref-4); [Dafny, tutorial: "Loop
Invariants"](https://github.com/dafny-lang/dafny/blob/master/docs/OnlineTutorial/guide.md#loop-invariants)
[[25]](../SOURCES.md#ref-25); [Verus, "Devising loop
invariants"](https://verus-lang.github.io/verus/guide/invariants.html#devising-loop-invariants)
[[26]](../SOURCES.md#ref-26); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: ACSL ([2.4.2 Loop invariants
and loop assigns](https://github.com/acsl-language/acsl/blob/1.25/speclang_modern.tex#L1513-L1563), [2.12.1, the Dutch
flag example](https://github.com/acsl-language/acsl/blob/1.25/speclang_modern.tex#L3557-L3560))
[[33]](../SOURCES.md#ref-33).

<a id="proof-invariant-keeps-itself"></a>
### PROOF-INVARIANT-KEEPS-ITSELF: Give an invariant that follows from itself

**should** · check: review · standing: decision

An invariant has to follow from itself and the loop's condition, and not only be true on every turn. When one that you
know to be true won't go through, add the relation between the variables that change together.

**Why.** The goal `loop-NAME-preserved` starts from any state that meets the invariant, also from states that the loop
never reaches. In the loop below, `now.done ≤ now.n` is true on every turn. But it also allows a state with `done` at
`n` and `left` above 0, and the next turn breaks it there. That the two always add up to `n` was missing, and with it
the bound follows. The ACSL manual shows the same with two counters. The values that a refused goal prints are often
such a state: see [PROOF-TRUE-FIRST](#proof-true-first).

**Do**

```rattle
#[total]
pub fn moved(n: u32) -> u32
    ensures { result ≡ n }
{
    let mut left = n;
    let mut done = 0;
    while left > 0 {
        left -= 1;
        done += 1;
    }
    done
}
```

```antt
abbrev pub moved {𝓁} : moved-given {𝓁, _}
moved = record {
  loop-left = λ now. now.done + now.left ≡ now.n;
  loop-left-measure = λ now. now.left;
}
```

**Don't**

```antt
-- True on every turn, and refused: `loop-left-preserved` stays open, and so does the overflow of
-- `done`.
moved = record { loop-left = λ now. now.done ≤ now.n; loop-left-measure = λ now. now.left }
```

**Sources.** [ACSL, 2.4.2, a loop that is not correctly
annotated](https://github.com/acsl-language/acsl/blob/1.25/inductiveloopinvariants_modern.tex#L1-L47)
[[33]](../SOURCES.md#ref-33).

<a id="proof-invariant-names"></a>
### PROOF-INVARIANT-NAMES: Name variables as an invariant sees them

**must** · check: review · standing: practice

Use the names in this table. An invariant and a measure see a reference differently.

| In the code | In the invariant | In the measure |
|---|---|---|
| `for x in items`: what is left | `now.x-iterator` | |
| `for i in a..b`: the counter and the end | `now.i`, `now.i-end` | |
| `xs: &[T]`, or another `&` | `now.xs.now` | `now.xs` |
| `v: &mut T`: its current value | `now.v.old` | `now.v` |
| `v: &mut T`: its value on entry to the function | `now.args.v.old` | |
| A field `n` of a `self` whose type has a `Model` | `now.fields_of-self.n` | |

**Why.** These names differ from those in a clause, where `v.old` is the value at the call. In an invariant `now.v.old`
is the current value and `now.v.new` the final one, so an invariant about `now.v.new` leaves its goals open. A `&` taken
without `.now` is refused as the wrong type.

**Do**

```text
loop-i = λ now. length now.v.old ≡ length now.args.v.old + now.i;
```

**Sources.** [Rattle skill,
"Invariants"](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/skills/rattle/SKILL.md#invariants)
[[4]](../SOURCES.md#ref-4); Rattle reference [[2]](../SOURCES.md#ref-2). Also in: [ACSL, 2.4.3 Default logic
labels](https://github.com/acsl-language/acsl/blob/1.25/speclang_modern.tex#L1741-L1828) [[33]](../SOURCES.md#ref-33).

<a id="proof-measure"></a>
### PROOF-MEASURE: Give total loops and recursions a measure

**must** · check: build · standing: practice

In total code, give each `while` and `loop` a field `loop-NAME-measure`, a natural number that falls on every turn. It
is usually `length now.items - now.i`. Give a total recursive function `f` an `abbrev pub f-size` in
`proofs/Invariants.antt`. The measure has to be above 0 whenever the body runs: for `while lo <= hi` write
`suc now.hi - now.lo`. Where one number falls only when another starts again, fold the two into one, as
`now.outer * (now.most + 1) + now.inner` with the invariant `now.inner ≤ now.most`, or split the loop in two.

**Why.** The measure is what proves that the loop ends. An invariant can't catch a loop that makes no progress, since
such a loop keeps its invariant. A subtraction in it stops at 0: on the last turn of `while lo <= hi` the two are
equal, `now.hi - now.lo` is already 0, and the goal `loop-lo-smaller` can't be proved. ACSL is freer. There a measure
may end below zero, or be a pair that is compared part by part.

**Do**

```antt
abbrev pub find {𝓁} : find-given {𝓁, _}
find = record {
  loop-i = λ now. (j : ℕ) → j < now.i → get_elem? now.items.now j ≢ Some now.key;
  loop-i-measure = λ now. length now.items - now.i;
}
```

For a recursive method, the size takes the arguments as a clause sees them:

```antt
abbrev pub impl-Score-for-Tree-score-size : RefValue Tree → ℕ
impl-Score-for-Tree-score-size self = size self.now
```

**Exceptions.** A `for` usually needs none: it ends by how many items it has left.

**Sources.** Rattle skill [[4]](../SOURCES.md#ref-4); [Rattle reference, with its page on goals and
answers](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/compiler/proving/derivation/README.md)
[[2]](../SOURCES.md#ref-2); [Dafny, tutorial:
"Termination"](https://github.com/dafny-lang/dafny/blob/master/docs/OnlineTutorial/guide.md#termination)
[[25]](../SOURCES.md#ref-25); [Kani, "Partial correctness vs. total
correctness"](https://model-checking.github.io/kani/reference/experimental/loop-contracts.html#partial-correctness-vs-total-correctness)
[[27]](../SOURCES.md#ref-27); ACSL ([2.4.2 Loop
variants](https://github.com/acsl-language/acsl/blob/1.25/speclang_modern.tex#L1599-L1620), [2.5.1 Measure and 2.5.2
Integer measures](https://github.com/acsl-language/acsl/blob/1.25/speclang_modern.tex#L1966-L2017), [2.5.3 General
measures](https://github.com/acsl-language/acsl/blob/1.25/speclang_modern.tex#L2019-L2045))
[[33]](../SOURCES.md#ref-33).

<a id="proof-recursion-contract"></a>
### PROOF-RECURSION-CONTRACT: Write a recursive function's `ensures` like an invariant

**should** · check: review · standing: decision

Make a recursive function's `ensures` strong enough that the outer call follows from what the inner call promises.

**Why.** In the proof of the body, the inner call is known only by the function's own contract, as at any other call.
So the contract plays the part of an induction hypothesis, and a true bound can be too weak for it. The function below
never gives more than 3,000. With that as its `ensures`, the inner call may give 3,000, and adding 3 goes past it. An
equation often goes through where a bound doesn't. A total function also needs its size: see
[PROOF-MEASURE](#proof-measure).

**Do**

```rattle
#[total]
pub fn triple(n: u32) -> u32
    requires { n ≤ 1000 }
    ensures { result ≡ 3 * n }
{
    if n == 0 { 0 } else { triple(n - 1) + 3 }
}
```

```antt
-- In proofs/Invariants.antt
abbrev pub triple-size : ℕ → ℕ
triple-size n = n
```

**Don't**

```rattle
// True, and refused: the goal `returns` doesn't follow from the inner call's promise.
    ensures { result ≤ 3000 }
```

**Sources.** [Kani blog, "Inductive
Verification"](https://model-checking.github.io/kani-verifier-blog/2024/01/29/function-contracts.html#inductive-verification)
[[28]](../SOURCES.md#ref-28); [Kani, "Recursive
functions"](https://model-checking.github.io/kani/reference/experimental/contracts.html#recursive-functions)
[[27]](../SOURCES.md#ref-27).

## Answering goals

<a id="proof-copy-names"></a>
### PROOF-COPY-NAMES: Copy names from the output

**must** · check: review · standing: practice

Never guess the name of a goal or of a fact. Copy it from what `.dev` or the build prints. To see all the facts of a
goal, name a field that doesn't exist, such as `known.zzz`, and read the refusal.

**Why.** Names come from the shape of the code: `n > i` as a condition makes `loop-n`, and a name that repeats gets its
arm's name or a count. The modules `needs`, `given`, `goals`, `contracts` and `types` are generated, and no file has
their text, so a search of the sources finds nothing.

**Do**

```antt
-- A probe, which is refused: the message lists the fields of `known`.
find-returns-clause-miss known _ i found = known.zzz
```

`record { zzz = tt }` lists a record's fields in the same way, and importing `f-zzz` lists the names that begin alike.

**Sources.** Rattle skill [[4]](../SOURCES.md#ref-4); [Rattle reference, on goals and
answers](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/compiler/proving/derivation/README.md)
[[2]](../SOURCES.md#ref-2).

<a id="proof-one-goal"></a>
### PROOF-ONE-GOAL: Answer one goal at a time

**should** · check: review · standing: practice

Answer only what the default tactic leaves, each goal in its own `f-GOAL`. Don't write a record for the whole of
`f-needs`.

**Why.** A record for `f-needs` has to fill every field, also those that the tactic would have proved, and it breaks
when an edit of the code adds a goal. Code of segments-rs has 3,160 answers to single goals and 2 records.

**Do**

```antt
pub find-returns-clause-miss {𝓁} : find-returns-clause-miss-goal {𝓁}
find-returns-clause-miss known _ i found = grind (elements, known.loop-i.invariant i)
```

**Exceptions.** A record is fine for a function that has a single goal, or in a crate with no default tactic. Upstream's
own tests often have one.

**Sources.** Rattle skill [[4]](../SOURCES.md#ref-4); [Rattle reference, on goals and
answers](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/compiler/proving/derivation/README.md)
[[2]](../SOURCES.md#ref-2); segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="proof-typed-steps"></a>
### PROOF-TYPED-STEPS: Cut a long answer into typed steps

**should** · check: review · standing: practice

Write a long answer as a chain of `let name : statement = tactic only (..) in`, and end it with a short call that uses
the steps.

**Why.** Each step says what it shows, so a failure points at one step and its statement. A tactic with one small goal
also stays far from its limit, and `grind` stopping at its limit says nothing of the goal.

**Do**

```antt
pub last_mut-loop-list-smaller {𝓁} : last_mut-loop-list-smaller-goal {𝓁}
last_mut-loop-list-smaller known =
    let before : count known.loop-list.list.old ≡ suc (count known.in-Cons.field-1) =
      ap count known.in-Cons.is in
    let after : count known.deref_mut-rest.result.old ≡ count known.in-Cons.field-1 =
      ap count known.deref_mut-rest.ensures.value in
    omega
```

**Exceptions.** A `let` that only gives a value a shorter name needs no type.

**Sources.** Rattle skill [[4]](../SOURCES.md#ref-4); segments-rs practice [[8]](../SOURCES.md#ref-8); [Verus,
"Dividing a proof into
parts"](https://verus-lang.github.io/verus/guide/breaking_proofs_into_pieces.html#dividing-a-proof-into-parts-1-2--n)
[[26]](../SOURCES.md#ref-26).

<a id="proof-branches"></a>
### PROOF-BRANCHES: Split on the branch's own fact

**should** · check: review · standing: practice

After an `if` or a `match` joins, split with `elim known.if-x-y.branch` or `elim known.match-e.branch`, and use each
arm's own facts, `way.STEP.FIELD`. To split on numbers, let `omega` prove the cases first.

**Why.** After the join, the goal knows only that one of the arms ran. What held in an arm, such as the result of its
test or of a call inside it, is under that arm.

**Do**

```antt
pub larger {𝓁} : larger-needs {𝓁}
larger = record {
  returns = λ known. elim known.if-x-y.branch [
    | inl way ↦ omega (way.if-x-y.is, way.value-is)
    | inr way ↦ omega way.value-is
  ];
}
```

On numbers, with `..` for each case's proof:

```text
let cases : (i < k) ⊎ (k ≤ i) = omega in elim cases [ inl lt ↦ .. | inr ge ↦ .. ]
```

**Sources.** Rattle skill [[4]](../SOURCES.md#ref-4); [Rattle reference, on goals and
answers](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/compiler/proving/derivation/README.md)
[[2]](../SOURCES.md#ref-2).

<a id="proof-witness"></a>
### PROOF-WITNESS: Write witnesses and sides yourself

**should** · check: review · standing: practice

Where a goal asks for a value or for one side of a `⊎`, write the value and the side, and leave only the facts about
them to a tactic: `(a, refl, inl omega)`.

**Why.** `search` and `grind` may make up data. The proof then checks, but with a value that you didn't mean, or the
call fails at a value that a reader would have seen at once.

**Do**

```antt
between : (a b : ℕ) → a + 2 ≤ b → (m : ℕ) × (a < m) × (m < b)
between a b h = (a + 1, omega, omega)
```

**Sources.** AnTT skill [[5]](../SOURCES.md#ref-5); AnTT primer [[6]](../SOURCES.md#ref-6); [F* book, "Existential
quantifiers"](https://fstar-lang.org/tutorial/book/under_the_hood/uth_smt.html#existential-quantifiers)
[[30]](../SOURCES.md#ref-30).

<a id="proof-suc"></a>
### PROOF-SUC: Join `suc i` and `i + 1` on purpose

**should** · check: review · standing: practice

Don't expect `refl` to prove `i + 1 ≡ suc i`. Use `grind`, which joins them, or state the equation as a typed `let` and
rewrite with it.

**Why.** On native numbers `i + 1` doesn't compute while `i` is a variable. `omega` proves the equation itself, but
takes `f (i + 1)` and `f (suc i)` for two unknowns.

**Do**

```text
let next : i + 1 ≡ suc i = omega in ap (λ n. take n xs) next ∙ ..
```

**Sources.** Rattle skill [[4]](../SOURCES.md#ref-4); AnTT skill [[5]](../SOURCES.md#ref-5).

<a id="proof-generic"></a>
### PROOF-GENERIC: Take a generic function's generics first

**may** · check: build · standing: practice

What you write for a generic function takes its generics before anything else. A function whose name AnTT
reserves takes the marks `«` and `»`, as in `abbrev pub «open» {𝓁} : open-given {𝓁, _}`.

**Why.** The generated types `f-given`, `f-needs` and `f-GOAL-goal` of a generic function depend on its generics.
Without the binder, AnTT says that it expected a type.

**Do**

```antt
abbrev pub run {𝓁} : (g : _) → run-given {𝓁, _} g
run g = record { loop-steps = λ _. Unit {0}; loop-steps-measure = λ now. g.S-Steps.left now.steps }
```

An answer to a single goal has no such binder in its type, and takes the generics in its clause:
`f-GOAL generics known = ..`.

**Sources.** [Rattle skill,
`references/errors.md`](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/skills/rattle/references/errors.md)
[[4]](../SOURCES.md#ref-4); [Rattle reference, with its page on goals and
answers](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/compiler/proving/derivation/README.md)
[[2]](../SOURCES.md#ref-2).

## Lemmas

<a id="proof-look-first"></a>
### PROOF-LOOK-FIRST: Look for a lemma before you prove one

**should** · check: tool · standing: practice

Search AnTT's library and Rattle's before you state a lemma about lists, numbers, bits or floats. The Rattle skill's
`references/lemmas.md` lists the common ones, and the command below finds others. If there is none, state it and prove
it.

**Why.** Most facts about `take`, `drop`, `get_or` and `++` are there already, and are proved once for everyone. A lemma
that the library lacks is no dead end: most proofs come to a few short lemmas by induction.

**Do**

```sh
# from the root of Rattle's repository, with a word that the lemma's name should have
grep -RnE -A2 '^ *((abbrev|unfoldable) )?pub [^ ]*WORD' antt/lib/native/src antt/lib/src/List* rattle/library/*/specs rattle/logic/{floats,sep}/src/Proofs
```

**Sources.** Rattle skill [[4]](../SOURCES.md#ref-4); AnTT skill [[5]](../SOURCES.md#ref-5); [Aeneas, "Finding
Existing
Specifications"](https://github.com/AeneasVerif/aeneas/blob/main/documentation/proof-strategies.md#finding-existing-specifications)
[[31]](../SOURCES.md#ref-31).

<a id="proof-lemma-by-induction"></a>
### PROOF-LEMMA-BY-INDUCTION: Prove by clauses what needs induction

**must** · check: build · standing: practice

State a fact about your spec that needs induction as a lemma. Prove it by clauses, with the recursive call listed as a
fact. If the default tactic uses it, make it `pub` and put it above the `default_tactic` line.

**Why.** Tactics do no induction. `grind` then says that it found no proof, and it says the same when the code is
wrong. In AnTT a name is visible only below its declaration, and a `pub` rule set lists only `pub` names.

**Do**

```antt
pub below-append : (limit : ℕ) (xs ys : List ℕ)
  → below limit (xs ++ ys) ≡ below limit xs ++ below limit ys
below-append _ [] _ = refl
below-append limit (x ∷ xs) ys = grind (append_assoc, below-append limit xs ys)

pub ruleset default_tactic = (auto, append-nil, append_assoc, below-append)
```

**Don't**

```antt
-- Refused: no tactic does the induction.
pub below-append : (limit : ℕ) (xs ys : List ℕ)
  → below limit (xs ++ ys) ≡ below limit xs ++ below limit ys
below-append limit xs ys = grind append_assoc
```

**Sources.** Rattle skill [[4]](../SOURCES.md#ref-4); AnTT skill [[5]](../SOURCES.md#ref-5).

<a id="proof-one-fact"></a>
### PROOF-ONE-FACT: State one fact in each lemma

**should** · check: review · standing: practice

A lemma states one fact, about variables, as generally as its proof allows, with every hypothesis in its signature.
Don't join unrelated facts by `×`.

**Why.** A tactic finds a lemma by matching its conclusion against the goal, and a fact about variables fits more goals
than one about the terms of a single proof. A joined lemma has to be taken apart at each use, and breaks as a
whole when one part changes.

**Do**

```antt
-- Two of AnTT's own, by their signatures.
length-append : (s t : List A) → length (s ++ t) ≡ length s + length t
length-take_of_le : (i : ℕ) (l : List A) → i ≤ length l → length (take i l) ≡ i
```

**Exceptions.** Facts that one induction has to prove together, or two halves that every user needs at once.

**Sources.** [Mathlib, "Conjunctions,
disjunctions"](https://mathlib.org/contribute/style.html#conjunctions-disjunctions) [[37]](../SOURCES.md#ref-37);
[Dafny, "Smaller, more isolated
definitions"](https://github.com/dafny-lang/dafny/blob/master/docs/VerificationOptimization/VerificationOptimization.md#smaller-more-isolated-definitions)
[[25]](../SOURCES.md#ref-25); [Verus, "Moving a subproof to a
lemma"](https://verus-lang.github.io/verus/guide/breaking_proofs_into_pieces.html#moving-a-subproof-to-a-lemma)
[[26]](../SOURCES.md#ref-26). Also in: [ACSL, 2.2.2, the division
lemma](https://github.com/acsl-language/acsl/blob/1.25/speclang_modern.tex#L337-L341) [[33]](../SOURCES.md#ref-33).

<a id="proof-no-unfold"></a>
### PROOF-NO-UNFOLD: Open definitions as little as possible

**should** · check: review · standing: practice

Write `unfolding f` in the lemmas about `f` itself. Everywhere else use those lemmas. If an answer to a goal has to
unfold a spec, a lemma is missing.

**Why.** AnTT compares a shut call by its arguments, which is cheap, and an opened one by computing it. A proof that
opens `f` also depends on how `f` is written, and breaks when the definition changes though its meaning doesn't.

**Do**

```antt
pub twice_lem : (count : ℕ) → twice count ≡ count + count
unfolding twice
twice_lem count = refl
```

An answer, or a rule set, then names `twice_lem` and never opens `twice`.

**Don't**

```antt
-- This checks, but each such answer depends on the body of `twice`.
pub double-returns {𝓁} : double-returns-goal {𝓁}
unfolding twice
double-returns known = grind_qf
```

**Exceptions.** An `abbrev` opens everywhere without such a line.
[SPEC-ABBREV](13-specs.md#spec-abbrev) says when a spec should be one.

**Sources.** AnTT skill [[5]](../SOURCES.md#ref-5); [Rattle reference, on goals and
answers](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/compiler/proving/derivation/README.md)
[[2]](../SOURCES.md#ref-2); [Mathlib, "Transparency and API
design"](https://mathlib.org/contribute/style.html#transparency-and-api-design) [[37]](../SOURCES.md#ref-37); [Lean,
"Tactic proofs"](https://github.com/leanprover/lean4/blob/master/doc/std/style.md#tactic-proofs)
[[38]](../SOURCES.md#ref-38); [F* book, "Opaque
definitions"](https://fstar-lang.org/tutorial/book/under_the_hood/uth_smt.html#taking-control-of-quantifier-instantiations-with-opaque-definitions)
[[30]](../SOURCES.md#ref-30); [Verus, "Modules, hiding, opaque,
reveal"](https://verus-lang.github.io/verus/guide/opaque.html#modules-hiding-opaque-reveal)
[[26]](../SOURCES.md#ref-26).

## Tactics

<a id="proof-default-tactic"></a>
### PROOF-DEFAULT-TACTIC: Start from a small default tactic

**should** · check: review · standing: decision

Start `proofs/Lib.antt` with `pub ruleset default_tactic = (auto)`, or with the one ready set that the crate needs. Add
only the crate's own lemmas that many goals need. Don't paste another crate's rule set.

**Why.** The default tactic tries every goal that you haven't answered, so a lemma in its set can cost time on each of
them. Upstream keeps the larger sets out of `auto` because other code would lose its proofs there. Practice differs: in
the code of segments-rs one set, `(with_lists, drop_next, drop_of_length-le)`, is copied nearly everywhere, and 346
files name `drop_of_length-le`, some in crates with no loop invariant of their own. Upstream starts from `auto`, and
this guide follows it. `pub from Rattle.core.specs.Lemmas.Auto use auto as default_tactic` means the same as the line
below. Write the rule set, since a lemma can be added to it.

**Do**

```antt
from Rattle.core.specs.Lemmas.Auto use auto

pub ruleset default_tactic = (auto)
```

| The crate has | Start from |
|---|---|
| Arithmetic, lengths and bounds | `auto` |
| `==` on slices or text, sorting, filling | `with_lists`, which has `auto` in it |
| `get_or`, push and pop | `with_elements`, which has `with_lists` in it |
| `1 << k` | `with_powers`, which has `auto` in it |

All four are in `Rattle.core.specs.Lemmas.Auto`.

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle skill [[4]](../SOURCES.md#ref-4); [Rattle reference, on
goals and
answers](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/compiler/proving/derivation/README.md)
[[2]](../SOURCES.md#ref-2); segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="proof-only-its-facts"></a>
### PROOF-ONLY-ITS-FACTS: Give a tactic just the facts it needs

**should** · check: review · standing: practice

In an answer that you write, list the facts after `only`: `grind only (step, known.push.ensures.value)`, `omega only
(known.requires, known.sum.is)`. Never let an exact step depend on the form that a free search leaves behind.

**Why.** Without `only`, `omega`, `grind` and `grind_qf` also read the hypotheses in scope. Such a proof runs longer,
and can break when an edit elsewhere adds a fact. Mathlib has a linter against a flexible step that feeds an exact one,
and Dafny's guide says that the prover does best with exactly the facts it needs. Mathlib and Lean also advise against
expanding the search that finishes a proof into a list, because renames break the list. In code of segments-rs, 63% of
the `grind` calls and 47% of the `omega` calls have `only`.

**Do**

```antt
pub note {𝓁} : needs.note-needs {𝓁}
note = record {
  returns = λ known. elim known.if-swap-eq0.branch [
    | inl first ↦ omega only (first.value-is, known.requires)
    | inr again ↦ omega only again.value-is
  ];
}
```

**Exceptions.** The default tactic, and a one-line call that finishes a small goal at once. Under `only`, `grind_qf` and
`grind` print no values that break the goal, so leave the word out while you look for a missing fact. `rw`, `simp` and
`grw` take no `only`, since they use their list alone.

**Sources.** Rattle skill [[4]](../SOURCES.md#ref-4); AnTT skill [[5]](../SOURCES.md#ref-5); AnTT primer
[[6]](../SOURCES.md#ref-6); Mathlib ([the flexible
linter](https://github.com/leanprover-community/mathlib4/blob/master/Mathlib/Tactic/Linter/FlexibleLinter.lean),
["Squeezing simp calls"](https://mathlib.org/contribute/style.html#squeezing-simp-calls))
[[37]](../SOURCES.md#ref-37); [Lean, "Tactic
proofs"](https://github.com/leanprover/lean4/blob/master/doc/std/style.md#tactic-proofs) [[38]](../SOURCES.md#ref-38);
[Dafny, optimization guide:
"Overview"](https://github.com/dafny-lang/dafny/blob/master/docs/VerificationOptimization/VerificationOptimization.md#overview)
[[25]](../SOURCES.md#ref-25); segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="proof-warnings"></a>
### PROOF-WARNINGS: Read warnings, and check pattern names yourself

**must** · check: review · standing: practice

Read each warning that AnTT prints. In every pattern, check that each name meant as a constructor is one and is
imported. Don't count on a warning.

**Why.** A pattern name that is no constructor in scope binds a variable and matches everything. That goes for a typo, a
constructor that isn't imported, a defined constant and `refl`. AnTT itself accepts the text, and warns only of some
cases. A crate's build turns that warning into an error, so a near miss such as `zer0` for `zero` is refused, in
`proofs/`, `specs/` and clauses. A name that is like no constructor passes without a word. Upstream's threat model
says that the warning isn't shown for a clause or for `specs/`, so don't rely on it there.

**Do**

```antt
from std.List use List, [], ◌∷◌
```

**Don't**

```antt
-- Accepted: `empty` is a variable, so this is `true` for every list. The constructor is `[]`.
is_empty : List ℕ → Bool
is_empty empty = true
```

**Sources.** AnTT skill [[5]](../SOURCES.md#ref-5); AnTT primer [[6]](../SOURCES.md#ref-6); Rattle threat model
[[3]](../SOURCES.md#ref-3). Also in: SEI CERT
([MSC00-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/miscellaneous-msc/msc00-c))
[[23]](../SOURCES.md#ref-23).

<a id="proof-antt-habits"></a>
### PROOF-ANTT-HABITS: Write AnTT, not Lean or Agda

**should** · check: review · standing: practice

Read the table "Habits to drop" in the AnTT skill before you write `.antt` text, since Lean and Agda habits give
wrong AnTT. The table below has ten of its commonest rows.

| Lean or Agda | AnTT |
|---|---|
| `by omega` | `omega` |
| `rw [a]; t` | `rw a t` |
| `sorry` | `?name` |
| `∀ x` | `(x : A) →` |
| `λ x → e`, `fun x => e` | `λ x. e` |
| `p.1` | `p.0` |
| `∧` | `×` |
| `import M` | `from M use a, b` |
| `Prop` | `Type 0` |
| `match`, `cases` | clauses, or `elim e [ p ↦ a \| q ↦ b ]` |

**Why.** AnTT looks like both and is neither. A parse error voids the whole file and hides every other error in it. Some
slips are accepted with another meaning: `p.1` on a pair is its second part, and `a+b` without spaces is one name.

**Sources.** AnTT skill [[5]](../SOURCES.md#ref-5).

## Structure

<a id="proof-place"></a>
### PROOF-PLACE: Put the header only where a goal is cited

**should** · check: review · standing: decision

Place files as [CRATE-PROOF-FILES](02-crates.md#crate-proof-files) and [CRATE-LEMMAS](02-crates.md#crate-lemmas) say. A
file `proofs/NAME.antt` starts with the two header lines, with `mod NAME`, only if it cites a goal. Leave them out of a
file of lemmas that cites none.

**Why.** The header takes the target as a parameter, which contracts need and a lemma about lists doesn't. A file
without it shows that its lemmas depend on no goal, so they survive an edit of the code and can move to `lemmas/`.
Practice is mixed: some crates keep the mathematics in files of its own, and others keep lemmas and answers in one
`proofs/Lib.antt`, the longest of 8,697 lines.

**Do**

```antt
-- proofs/Doubling.antt, which answers a goal
from RattleGenerated.Prelude use ThisTarget
mod Doubling ⦃this_target : ThisTarget⦄ where
```

`proofs/Lib.antt` then has the line `pub mod Doubling`.

**Sources.** Rattle skill [[4]](../SOURCES.md#ref-4); Rattle reference [[2]](../SOURCES.md#ref-2); segments-rs
practice [[8]](../SOURCES.md#ref-8).

<a id="proof-private-meaning"></a>
### PROOF-PRIVATE-MEANING: Keep nothing that a reader has to trust in `proofs/`

**must** · check: review · standing: practice

A definition that gives a clause its meaning goes in `specs/`. A statement that other crates rely on goes in `lemmas/`.
Don't explain a contract only in a comment under `proofs/`.

**Why.** To learn what a crate promises, a reader reads its contracts, its `specs/` and what those import, and is told
that `proofs/` can be skipped. No spec or exported clause can name anything in `proofs/`, so what is only there can't be
part of a promise.

**Do**

```antt
-- specs/Lib.antt: the contract says `result ≡ specs.larger x y`
abbrev pub larger : ℕ → ℕ → ℕ
larger x y = cond (ltb x y) y x
```

**Exceptions.** `proofs/Invariants.antt` may describe a static or a thread local, and its author picks the model. The
threat model asks a reader who relies on a library's theorem without a verdict of their own to read those. Say in the
crate's `//!` text that there is one.

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle reference [[2]](../SOURCES.md#ref-2); Rattle threat model
[[3]](../SOURCES.md#ref-3).

<a id="proof-short"></a>
### PROOF-SHORT: Keep each declaration in `proofs/` short

**should** · check: review · standing: practice

If a declaration grows past about 26 lines, cut a lemma out of it.

**Why.** A failure in a short declaration points at one place. In code of segments-rs the median declaration in
`proofs/` and `lemmas/` has 6 lines, and 90% have at most 26. The longest has 427, and such a proof is hard to repair
when the code under it changes. Upstream advises putting the mathematics in lemmas, so that an answer is a line or two.

**Do**

```antt
both : {a b : ℕ} → a ≤ 1 × b ≤ 1 → a + 2 * b ≤ 3
both (one, other) = omega only (one, other)
```

**Exceptions.** A chain of typed steps that has no natural cut. Say in a comment what the argument is.

**Sources.** [Rattle skill,
`references/large.md`](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/skills/rattle/references/large.md)
[[4]](../SOURCES.md#ref-4); [Mathlib, "Declaration
length"](https://mathlib.org/contribute/style.html#declaration-length) [[37]](../SOURCES.md#ref-37); [Verus, "Breaking
proofs into smaller
pieces"](https://verus-lang.github.io/verus/guide/breaking_proofs_into_pieces.html#breaking-proofs-into-smaller-pieces)
[[26]](../SOURCES.md#ref-26); [agda-unimath, "Small entries with simple
structure"](https://unimath.github.io/agda-unimath/CODINGSTYLE.html#small-entries-with-simple-structure)
[[36]](../SOURCES.md#ref-36); segments-rs practice [[8]](../SOURCES.md#ref-8).

## Limits

<a id="proof-at-a-limit"></a>
### PROOF-AT-A-LIMIT: At a limit, give the checker less to do

**should** · check: review · standing: practice

A limit that was met says nothing of the goal. Give the checker less to do, in the order of the list below, and
raise a tactic's own limit only as the last resort.

1. If the refusal shows an argument as `?N`, write that argument.
2. State the equation that it was comparing as a lemma at variables, and rewrite with it.
3. Shorten the `unfolding` line.
4. Give the tactic less: `only (..)`, lemmas with their arguments, a step stated as a lemma.
5. As the last resort for a tactic that stopped at its own limit, write `steps n` at the end of the call, with a comment
   that says why. Only raise it.

**Why.** There are two limits. A tactic's call has its own, which `steps n` raises. A declaration has one too, and in a
Rattle crate nothing raises that, so only cutting helps. Below its default, `steps n` makes a call drop its last tries.
Code of segments-rs has no `steps n` in it, and cuts its proofs up instead.

**Do**

```antt
-- A lemma's signature. The type of `known` is what the goal `sum-requires` of `main` knows.
sums {𝓁} : (known : main-at-sum-requires {𝓁})
    → (sum (node known.fields_of-tree.value known.borrow-at_mut.new) ≡ 12)
      × (sum (node known.fields_of-copy.value known.borrow-at_mut-2.new) ≡ 21)
```

A long answer can be cut into lemmas over `f-at-GOAL`, as here. Use that name, since the numbered one that a hole prints
can change.

**Sources.** AnTT skill [[5]](../SOURCES.md#ref-5); AnTT primer [[6]](../SOURCES.md#ref-6); [Rattle skill,
`references/large.md`](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/skills/rattle/references/large.md)
[[4]](../SOURCES.md#ref-4); [Rattle reference, on goals and
answers](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/compiler/proving/derivation/README.md)
[[2]](../SOURCES.md#ref-2); [Aeneas, "Proof Brevity and
Performance"](https://github.com/AeneasVerif/aeneas/blob/main/documentation/proof-strategies.md#proof-brevity-and-performance)
[[31]](../SOURCES.md#ref-31); [Mathlib, the linter for
`maxHeartbeats`](https://github.com/leanprover-community/mathlib4/blob/master/Mathlib/Tactic/Linter/Style.lean)
[[37]](../SOURCES.md#ref-37).

<a id="proof-slow"></a>
### PROOF-SLOW: Fix a slow proof when it appears

**should** · check: review · standing: decision

Note how long `.dev` takes for the crate, and treat a jump as a defect of the change that caused it. Find the
declaration that got slow and repair it in the same change.

**Why.** The cause is easiest to find while it is new, and every later edit of the crate pays for it again. The guides
of Verus and F* say the same, the Archive of Formal Proofs asks for a comment on a step that takes over a minute, and
Dafny's library keeps a low limit in the build. No budget is written down in the code of segments-rs, so this guide
gives no number either.

**Do**

```sh
time bazel run //PACKAGE:NAME.dev -- --only PREFIX
```

**Sources.** [Mathlib, "Profiling for
performance"](https://mathlib.org/contribute/style.html#profiling-for-performance) [[37]](../SOURCES.md#ref-37);
[Dafny, library guidelines: "On
brittleness"](https://github.com/dafny-lang/dafny/blob/master/Source/DafnyStandardLibraries/CONTRIBUTING.md#on-brittleness)
[[25]](../SOURCES.md#ref-25); [Verus, "Managing proof
performance"](https://verus-lang.github.io/verus/guide/smt_perf_overview.html#managing-proof-performance-and-why-its-critical)
[[26]](../SOURCES.md#ref-26); [F* book, "Profiling
Z3"](https://fstar-lang.org/tutorial/book/under_the_hood/uth_smt.html#profiling-z3-and-solving-proof-performance-issues)
[[30]](../SOURCES.md#ref-30); [Archive of Formal Proofs, "Submission
Guidelines"](https://isa-afp.org/submission/#submission-guidelines) [[39]](../SOURCES.md#ref-39).
