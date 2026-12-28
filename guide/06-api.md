<!-- SPDX-FileCopyrightText: 2026 Andrii Co. -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Interfaces and their stability

This chapter is about what a crate offers to others: which items it exports, what their contracts ask and promise,
and what may change later without breaking a caller. Rattle looks like Rust, but a caller's proof sees only a
callee's contract and never its body. So the clauses, the spec definitions that they name and even the clauses' names
are part of the interface. Several habits from the Rust API Guidelines turn around for that reason, and the rules say
where.

## What the interface is

<a id="api-small"></a>
### API-SMALL: Export little

**should** · check: review · standing: practice

Make an item `pub` only if a caller needs it. Every `pub` function is a promise that has to be specified, proved,
documented and kept.

**Why.** In Rust an extra `pub` function costs a doc comment and a compatibility promise. Here it also needs a
contract that says enough for a caller's proof, and that contract can't be weakened later without breaking those
proofs. An item that only the crate's own modules use is `pub(crate)`: see
[CRATE-PUB-IS-API](02-crates.md#crate-pub-is-api).

**Do**

```rattle
mod digits;
mod scan;

pub use scan::{Fault, scan};
```

**Don't**

```rattle
// Unwise: every helper of both modules is now a promise.
pub mod digits;
pub mod scan;
```

**Sources.** Rust API Guidelines ([C-HIDDEN](https://rust-lang.github.io/api-guidelines/documentation.html#c-hidden),
[C-STRUCT-PRIVATE](https://rust-lang.github.io/api-guidelines/future-proofing.html#c-struct-private))
[[10]](../SOURCES.md#ref-10); Microsoft Rust Guidelines
([M-NO-GLOB-REEXPORTS](https://github.com/microsoft/rust-guidelines/blob/main/src/guidelines/libs/resilience/M-NO-GLOB-REEXPORTS.md))
[[14]](../SOURCES.md#ref-14); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: SEI CERT
([DCL15-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/declarations-and-initialization-dcl/dcl15-c),
[OBJ51-J](https://cmu-sei.github.io/secure-coding-standards/sei-cert-oracle-coding-standard-for-java/recommendations/object-orientation-obj/obj51-j))
[[23]](../SOURCES.md#ref-23); [Effective Dart, Design: PREFER making declarations
private](https://dart.dev/effective-dart/design#prefer-making-declarations-private) [[42]](../SOURCES.md#ref-42).

<a id="api-contract-is-interface"></a>
### API-CONTRACT-IS-INTERFACE: Count the clauses and specs as interface

**must** · check: review · standing: decision

Treat all of these as the crate's interface: its `pub` items and their clauses, the names of those clauses, the
definitions in `specs/` that the clauses name, its `lemmas/`, its crate marks such as `#![total]`, and
`specs/Allows.antt`. A change to any of them is a change for callers.

**Why.** A caller's proof cites a callee's promises as facts, by name: `known.push.ensures.value`, or the clause's
own name in place of `value`. It computes with the spec definitions, imports the lemmas, and leans on the marks to
show that it ends and doesn't panic. Rust's SemVer rules cover only names and types, so the wider view is this guide's
decision. No Rust source covers contracts.

**Do**

```rattle
// All of this is interface: the signature, both clauses, the names `hit` and `miss`, and `item_at`.
#[total]
pub fn find(items: &[u32], key: u32) -> Option<usize>
    ensures hit { (i : ℕ) → result ≡ Some i → item_at items.now i ≡ Some key }
    ensures miss { result ≡ None → (i : ℕ) → item_at items.now i ≢ Some key }
```

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle reference [[2]](../SOURCES.md#ref-2); Rattle skill
[[4]](../SOURCES.md#ref-4); [Cargo SemVer chapter, change
categories](https://doc.rust-lang.org/nightly/cargo/reference/semver.html#change-categories)
[[12]](../SOURCES.md#ref-12). Also in: [Google AIPs, AIP-180: Guidance](https://google.aip.dev/180#guidance)
[[61]](../SOURCES.md#ref-61).

<a id="api-breaking"></a>
### API-BREAKING: Know which changes break a caller

**must** · check: review · standing: decision

Treat every change in the left column below, and every one that Cargo's SemVer chapter calls major, as breaking.
Announce it, and give it the version step that the project uses for a breaking change.

**Why.** A caller has to prove each `requires`, and may use each `ensures`. So asking for more or promising less
breaks a proof somewhere else, even if no signature moved. The Rust sources say nothing of contracts. The table
carries their logic over.

| Breaking | Not breaking |
|---|---|
| Adding or strengthening a `requires` | Weakening or removing a `requires` |
| Removing or weakening an `ensures` | Adding an `ensures` with a new name |
| Renaming or removing a named clause, since callers cite `known.CALL.ensures.NAME` | |
| Giving a name to a first clause that had none, since callers cite it as `.ensures.value` | |
| Changing what a spec definition means, even under unchanged clauses | Adding a definition or a lemma |
| Shutting a definition: making an `abbrev` an `unfoldable` or a plain one | |
| Changing a constant that a clause names as `types.LIMIT` | |
| Dropping `#[total]` or `#[never_panics]`, on a function or on the crate | Adding such a mark to a function that isn't generic |
| Widening `panics_only_if`, or narrowing `total_if` | Narrowing `panics_only_if`, or widening `total_if` |
| Allowing more in `specs/Allows.antt`, or in a `limited_to` | Allowing less |
| Adding an axiom, which every crate above has to list too | Removing one |
| Removing `Drop`, `Copy` or another derive | |

On a trait's method both directions break someone. Each impl owes what each caller gets, so a stronger `ensures` or a
weaker `requires` breaks the impls that others wrote.

From Cargo's SemVer chapter, for the Rust part of the interface:

| Major | Minor |
|---|---|
| Renaming, moving or removing a public item | Adding a public item |
| Adding a private field to a struct whose fields are all public, or a public field where none is private | Changing private fields where the struct has some already |
| Adding an enum variant, or a field to a variant | |
| Adding a trait item with no default, or changing a trait item's signature | |
| Adding a type parameter with no default to a trait | Adding a type parameter that has a default |
| Tightening a generic bound, or making a function generic so that old calls don't fit | Loosening a bound, or making a function generic so that old calls still fit |
| Adding or removing a function's parameter | |
| Changing the layout of a type whose layout is defined, as by `repr(C)` | Making an `unsafe` function safe |
| Capturing more generic parameters in a returned `impl Trait` | |

The chapter also names changes that may break code, such as adding a trait item that has a default, or an inherent
method whose name a caller's trait already uses.

**Exceptions.** A caller's handwritten proof may need an edit even after a change in the right column, for instance
if it answers the goal of a `requires` that is gone. That isn't counted as breaking, as a new lint isn't in Rust.

**Sources.** [Cargo SemVer chapter, change
categories](https://doc.rust-lang.org/nightly/cargo/reference/semver.html#change-categories)
[[12]](../SOURCES.md#ref-12); Rattle guide [[1]](../SOURCES.md#ref-1); Rattle reference [[2]](../SOURCES.md#ref-2);
Rattle skill [[4]](../SOURCES.md#ref-4). Also in: Google AIPs ([AIP-180: Semantic
changes](https://google.aip.dev/180#semantic-changes), [AIP-203: Backwards
compatibility](https://google.aip.dev/203#backwards-compatibility)) [[61]](../SOURCES.md#ref-61).

<a id="api-private-definitions"></a>
### API-PRIVATE-DEFINITIONS: Publish lemmas about a costly definition, not its body

**should** · check: review · standing: decision

If a spec definition is recursive in a costly way or long, make it `unfoldable pub` and put `pub` lemmas about it
beside it. Keep the small definitions that contracts have to compute with as `abbrev pub`.

**Why.** Proofs that see a body depend on it, so each change of the body can break each of them, and a large body
costs steps wherever it is opened. Dafny, Verus and Mathlib all advise closed definitions with lemmas. The Rattle
skill starts from the other side: `abbrev pub`, also for recursive definitions, so that tactics see inside. House code
has 3,724 `abbrev pub` and 202 `unfoldable pub` definitions under `specs/`. The guide keeps `abbrev pub` as the normal
case and asks for the other form where size or cost calls for it. See
[SPEC-ABBREV](13-specs.md#spec-abbrev).

**Do**

```antt
unfoldable pub weight : List ℕ → ℕ
weight [] = 0
weight (x ∷ rest) = x + weight rest

pub weight_step : (x : ℕ) (rest : List ℕ) → weight (x ∷ rest) ≡ x + weight rest
unfolding weight
weight_step _ _ = refl
```

**Exceptions.** A definition as short as this one can stay `abbrev pub`. It is short here only to show the form.

**Sources.** [Dafny, Opaque
definitions](https://github.com/dafny-lang/dafny/blob/master/docs/VerificationOptimization/VerificationOptimization.md#opaque-definitions)
[[25]](../SOURCES.md#ref-25); [Verus, spec functions](https://verus-lang.github.io/verus/guide/spec_functions.html)
[[26]](../SOURCES.md#ref-26); [Mathlib, Transparency and API
design](https://mathlib.org/contribute/style.html#transparency-and-api-design) [[37]](../SOURCES.md#ref-37); Rattle
skill [[4]](../SOURCES.md#ref-4); AnTT skill [[5]](../SOURCES.md#ref-5); segments-rs practice
[[8]](../SOURCES.md#ref-8).

## What a function asks

<a id="api-no-requires-on-input"></a>
### API-NO-REQUIRES-ON-INPUT: Don't put a `requires` on outside data

**should** · check: review · standing: practice

A function that takes data from outside, such as a parser, a decoder or a checker, has no `requires` about that data.
It returns `None` or an error for what it can't take. Keep `requires` for what a proved caller knows: a bound, a
length, an invariant of the crate.

**Why.** Nothing checks a `requires` at run time. A caller that isn't proved can break it without a sign, and the
code behind it may then index out of bounds or overflow, which is undefined behavior here and no panic. The Rust API
Guidelines say to validate arguments (C-VALIDATE), and design by contract says to state what you assume and not to
test it. Rattle settles it by where the fact comes from: outside data is tested, and a fact that the caller has proved
is required. In house code 299 of 5,142 public functions (6%) have a `requires`, and none of those that were read
constrains data from outside.

**Do**

```rattle
/// The packet's version, or None if the packet is empty.
pub fn version(packet: &[u8]) -> Option<u8>
    ensures { result ≡ get_elem? packet.now 0 }
{
    match packet.get(0) {
        Some(byte) => Some(*byte),
        None => None,
    }
}
```

**Don't**

```rattle
// Unwise: a caller with bytes from a socket has to test them, and nothing stops one that forgets.
pub fn version(packet: &[u8]) -> u8
    requires { 0 < length packet.now }
```

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rust API Guidelines
([C-VALIDATE](https://rust-lang.github.io/api-guidelines/dependability.html#c-validate)) [[10]](../SOURCES.md#ref-10);
[Wuffs, Statuses](https://github.com/google/wuffs/blob/main/doc/note/statuses.md) [[18]](../SOURCES.md#ref-18);
segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: [Kani blog, Conformance to the VirtIO
Specification](https://model-checking.github.io/kani-verifier-blog/2023/08/31/using-kani-to-validate-security-boundaries-in-aws-firecracker.html#conformance-to-the-virtio-specification)
[[28]](../SOURCES.md#ref-28). See also [CON-REQUIRES-LITTLE](12-contracts.md#con-requires-little).

<a id="api-invariant-in-type"></a>
### API-INVARIANT-IN-TYPE: Turn a repeated `requires` into a type's invariant

**should** · check: review · standing: practice

When the same `requires` appears on many functions, make a type that has it as a `ghost` field. The fact is then
proved once, where a value is made, and is free wherever a value is used.

**Why.** Each `requires` is a goal at each call. An invariant is a goal only where a value is built or changed, and
code that has a value may assume it. It is Rust's newtype with a checking constructor (C-NEWTYPE,
M-STRONG-TYPES-GUARD), and here the build holds you to it.

**Do**

```rattle
/// A share of a whole, from 0 to 100.
#[derive(Clone, Copy, Drop)]
pub struct Percent {
    n: u8,
    ghost small: { n ≤ 100 },
}

impl Percent {
    /// The share that `n` names, or None if it is more than 100.
    pub fn new(n: u8) -> Option<Percent> {
        if n <= 100 { Some(Percent { n }) } else { None }
    }
}
```

**Don't**

```rattle
// Unwise: each caller of each function proves the bound again.
pub fn rest(percent: u8) -> u8
    requires { percent ≤ 100 }
pub fn of(percent: u8, whole: u32) -> u32
    requires { percent ≤ 100 }
```

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle reference [[2]](../SOURCES.md#ref-2); Rust API Guidelines
([C-NEWTYPE](https://rust-lang.github.io/api-guidelines/type-safety.html#c-newtype),
[C-VALIDATE](https://rust-lang.github.io/api-guidelines/dependability.html#c-validate)) [[10]](../SOURCES.md#ref-10);
[Rust documentation, the Book, 9.3](https://doc.rust-lang.org/book/ch09-03-to-panic-or-not-to-panic.html)
[[11]](../SOURCES.md#ref-11); Microsoft Rust Guidelines
([M-STRONG-TYPES-GUARD](https://github.com/microsoft/rust-guidelines/blob/main/src/guidelines/libs/resilience/M-STRONG-TYPES-GUARD.md))
[[14]](../SOURCES.md#ref-14). Also in: [Comprehensive Rust, Enforce Invariants at
Construction](https://google.github.io/comprehensive-rust/idiomatic/leveraging-the-type-system/newtype-pattern/parse-don-t-validate.html)
[[16]](../SOURCES.md#ref-16); [Kani blog, Failure: a question, not a
verdict](https://model-checking.github.io/kani-verifier-blog/2026/12/10/what-can-kani-verify-in-your-rust-crate.html#failure-a-question-not-a-verdict)
[[28]](../SOURCES.md#ref-28). See also [TYPE-INVARIANT](10-types.md#type-invariant).

<a id="api-model"></a>
### API-MODEL: Give an encoded type a model

**should** · check: review · standing: practice

If a type's fields are an encoding of something simpler, such as a buffer with a length or a tree that stands for a
set, give it an `impl Model` and write its contracts about the model. Keep the fields private.

**Why.** A caller of a stack wants to know about a list and not about eight slots and a counter. With a model the
clauses say so, and the fields can change later without a change to any contract.

**Do**

```rattle
impl<T> Model for Stack<T> {
    ghost Value = { List T };
    ghost Stack = { λ slots len. specs.contents (specs.take len slots) };
}

impl<T> Stack<T> {
    pub fn pop(&mut self) -> T
        requires { 0 < length self.old }
        ensures { self.old ≡ self.new ++ [ result ] }
```

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle reference [[2]](../SOURCES.md#ref-2); Rust API Guidelines
([C-STRUCT-PRIVATE](https://rust-lang.github.io/api-guidelines/future-proofing.html#c-struct-private))
[[10]](../SOURCES.md#ref-10). Also in: [Google style guides, C++: Access
Control](https://google.github.io/styleguide/cppguide.html#Access_Control) [[41]](../SOURCES.md#ref-41); [ACSL, 2.12.2
Model variables and model fields](https://github.com/acsl-language/acsl/blob/1.25/speclang_modern.tex#L3567-L3575)
[[33]](../SOURCES.md#ref-33). See also [CON-MODEL](12-contracts.md#con-model) and
[TYPE-MODEL](10-types.md#type-model).

## The shape of a function

<a id="api-caller-buffer"></a>
### API-CALLER-BUFFER: Write bytes into the caller's buffer

**should** · check: review · standing: practice

A function that produces bytes takes `out: &mut [u8]`, returns how many it wrote, or `None` if they don't fit, and
promises that the count is at most the buffer's length and that the buffer keeps its length. Inputs come first and
`out` comes last.

**Why.** The library then needs no heap, can't run out of memory, and can say so in `specs/Allows.antt`. The Rust API
Guidelines advise against out-parameters but make this exception for a caller's buffer (C-NO-OUT). That a `&mut [u8]`
keeps its length follows from its type, so callers know it even without the clause `same_length`, which says it to a
reader. On the order house code is split, with `out` last 640 times and first 614. The guide picks last, so that data
reads from left to right. Google's C++ guide ([Inputs and
Outputs](https://google.github.io/styleguide/cppguide.html#Inputs_and_Outputs)) prefers a returned value to any output
argument. Here a returned `Vec` would need a heap, and could run out of it.

**Do**

```rattle
/// Copies `text` to the start of `out`. Returns its length, or None if it doesn't fit.
pub fn put(text: &[u8], out: &mut [u8]) -> Option<usize>
    ensures writes {
        elim result [
          | Some n ↦ (n ≤ length out.new) × (take n out.new ≡ text.now)
          | None ↦ length out.old < length text.now
        ]
    }
    ensures same_length { length out.new ≡ length out.old }
{
    if out.len() < text.len() {
        return None;
    }
    out.split_at_mut(text.len()).0.copy_from_slice(text);
    Some(text.len())
}
```

**Exceptions.** Where the result's size can't be known or bounded before the work is done, append to a `Vec` that the
caller lends, with the `try_` methods: see [MEM-TRY-ALLOC](11-memory.md#mem-try-alloc).

**Sources.** Rust API Guidelines ([C-NO-OUT](https://rust-lang.github.io/api-guidelines/predictability.html#c-no-out),
[C-CALLER-CONTROL](https://rust-lang.github.io/api-guidelines/flexibility.html#c-caller-control))
[[10]](../SOURCES.md#ref-10); [Wuffs, Allocation-Free
APIs](https://github.com/google/wuffs/blob/main/doc/note/memory-safety.md#allocation-free-apis)
[[18]](../SOURCES.md#ref-18); Microsoft Rust Guidelines
([M-MEM-REUSE](https://github.com/microsoft/rust-guidelines/blob/main/src/guidelines/performance/M-MEM-REUSE.md))
[[14]](../SOURCES.md#ref-14); segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="api-bytes"></a>
### API-BYTES: Take and give text as bytes

**should** · check: review · standing: practice

Use `&[u8]` and `b".."` for the text of protocols and files, not `&str` and `String`.

**Why.** A clause sees a `&str` as the list of its bytes anyway, so nothing is gained for the contract. A `&str` also
has to be UTF-8, which is one more thing to show or to test, and slicing one has the goal that the range falls on
characters' boundaries. House code has `&str` 67 times in 734 files. C-CONV-SPECIFIC prefers `str` to `[u8]`, which
suits text for people and not wire formats.

**Do**

```rattle
/// The number that these ASCII digits spell, or None if they aren't digits or it doesn't fit.
pub fn number(digits: &[u8]) -> Option<u32>
```

**Don't**

```rattle
// Unwise: the caller has bytes, and has to check them for something that nobody needs here.
pub fn number(digits: &str) -> Option<u32>
```

**Exceptions.** Text that a person reads or types, where the program already has a `String`.

**Sources.** Rattle skill [[4]](../SOURCES.md#ref-4); Rattle reference [[2]](../SOURCES.md#ref-2); segments-rs
practice [[8]](../SOURCES.md#ref-8).

<a id="api-arg-order"></a>
### API-ARG-ORDER: Put the data before the place in it

**may** · check: review · standing: decision

Where a function takes some data and a place in it, the data comes first: `(bytes, at)`.

**Why.** Two orders in one project make swapped arguments likely. House code has `(bytes, at)` 393 times and
`(at, bytes)` 8 times, so this names what is already usual. With `out` last, the whole order is data, place, other
inputs, `out`.

**Do**

```rattle
fn two(bytes: &[u8], at: usize) -> Option<u16>
```

**Exceptions.** A cursor function that writes at a place in `out` may keep the two together, as `(out, at, bytes)`,
if every such function of the crate does.

**Sources.** Microsoft Rust Guidelines
([M-PARAMETER-CONSISTENCY](https://github.com/microsoft/rust-guidelines/blob/main/src/guidelines/libs/ux/M-PARAMETER-CONSISTENCY.md))
[[14]](../SOURCES.md#ref-14); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: SEI CERT
([API03-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/application-programming-interfaces-api/api03-c))
[[23]](../SOURCES.md#ref-23).

<a id="api-no-special-values"></a>
### API-NO-SPECIAL-VALUES: Give no value a second meaning

**should** · check: review · standing: decision

Don't let a number, a length or a byte string also stand for "none", "no limit" or "not found". Take or return an
`Option` for that, so that a clause can name the case.

**Why.** Effective Dart and Google's Go guide both warn of a value that looks like all the others and secretly means
that there is none, such as -1 or an empty string: nothing in the signature shows it, and one caller forgets. In
Rattle it costs more. Each clause that speaks of the number then needs a case for the special one, and a proof that
leaves it out is a proof of something false or useless. With an `Option` the type has the case, and `elim` asks for
both arms. [ERR-RETURN](07-errors.md#err-return) says the same of failure in a result.

**Do**

```rattle
/// How many bytes to read next: what is left, but at most `most` if there is a limit.
pub fn next_read(left: usize, most: Option<usize>) -> usize
    ensures { elim most [ Some m ↦ result ≡ min left m | None ↦ result ≡ left ] }
```

**Don't**

```rattle
// Unwise: a caller whose limit is worked out to be 0 gets no limit at all.
/// At most `most` bytes, or any number if `most` is 0.
pub fn next_read(left: usize, most: usize) -> usize
```

**Exceptions.** A field of a wire format whose standard gives a number such a meaning. Turn it into an `Option` where
the field is read.

**Sources.** [Effective Dart, Design: AVOID mandatory parameters that accept a special "no argument"
value](https://dart.dev/effective-dart/design#avoid-mandatory-parameters-that-accept-a-special-no-argument-value)
[[42]](../SOURCES.md#ref-42); [Google style guides, Go: In-band
errors](https://google.github.io/styleguide/go/decisions#in-band-errors) [[41]](../SOURCES.md#ref-41). Also in: SEI
CERT
([ERR02-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/error-handling-err/err02-c))
[[23]](../SOURCES.md#ref-23).

<a id="api-empty-is-not-none"></a>
### API-EMPTY-IS-NOT-NONE: Return an empty list when there is nothing to list

**should** · check: review · standing: decision

Return an empty list, not `None`, when there is nothing to list. Return an `Option` of a list only where "none" and
"empty" mean two different things, and say in a clause what each means.

**Why.** Effective Dart and Google's Go guide advise it because a caller mostly treats the two alike, and has to write
the same code twice if both can come. Here it is also the shorter contract: `result ≡ specs.below limit items.now`
covers the empty case by itself, since a spec that recurs on a list already gives `[]` there. An `Option` adds an arm
to each clause and to each proof about a call.

**Do**

```rattle
#[total]
pub fn small(items: &[u32], limit: u32) -> Vec<u32>
    ensures { result ≡ specs.below limit items.now }
```

**Don't**

```rattle
// Unwise: None and Some of an empty list both say that no item is small.
pub fn small(items: &[u32], limit: u32) -> Option<Vec<u32>>
```

**Exceptions.** A function that can fail. There `None` or an error says that the list couldn't be made, and the clause
says when.

**Sources.** [Effective Dart, Design: AVOID returning nullable Future, Stream, and collection
types](https://dart.dev/effective-dart/design#avoid-returning-nullable-future-stream-and-collection-types)
[[42]](../SOURCES.md#ref-42); [Google style guides, Go: Nil
slices](https://google.github.io/styleguide/go/decisions#nil-slices) [[41]](../SOURCES.md#ref-41); Rattle skill
[[4]](../SOURCES.md#ref-4).

<a id="api-few-parameters"></a>
### API-FEW-PARAMETERS: Take at most four parameters beside `self`

**may** · check: review · standing: decision

Give a function at most four parameters beside `self`, not counting ghost ones. Put more of them in a struct with named
fields, or split the function.

**Why.** The number is the Ruby Style Guide's upper limit, and no measurement of Rattle code stands behind it. The
reason comes from Google's guides for Go and C++: in a long call nobody sees which argument is which, and two neighbors
of one type trade places without an error. The fields of a struct have names at the call. A struct can also hold what
is true of the settings together as a `ghost` field, which the function then needn't require. In house code about 8%
of the functions (554 of 6,850, by a pattern count) take more than four.

**Do**

```rattle
/// How a table is drawn.
#[derive(Clone, Copy, Drop)]
pub struct Look {
    pub width: usize,
    pub indent: usize,
    pub gap: usize,
}

pub fn draw(rows: &[u32], look: Look, out: &mut [u8]) -> Option<usize>
```

**Don't**

```rattle
// Unwise: three neighbors of one type, and nothing at the call tells them apart.
pub fn draw(rows: &[u32], width: usize, indent: usize, gap: usize, out: &mut [u8]) -> Option<usize>
```

**Exceptions.** Arithmetic whose operands have an order that everyone knows, and a function that mirrors a system call
or a formula of a standard.

**Sources.** [Ruby Style Guide, Too Many Params](https://rubystyle.guide/#too-many-params)
[[40]](../SOURCES.md#ref-40); Google style guides ([Go: Function argument
lists](https://google.github.io/styleguide/go/best-practices#funcargs), [C++: Function Argument
Comments](https://google.github.io/styleguide/cppguide.html#Function_Argument_Comments)) [[41]](../SOURCES.md#ref-41);
segments-rs practice [[8]](../SOURCES.md#ref-8). See also [TYPE-ENUM-NOT-BOOL](10-types.md#type-enum-not-bool).

<a id="api-borrow-read-only"></a>
### API-BORROW-READ-ONLY: Change an argument only if that is the purpose

**should** · check: review · standing: decision

Take `&` or a value, unless changing the argument is what the function is for. Don't take `&mut` for convenience, such
as to sort a caller's list before searching it.

**Why.** The Ruby Style Guide asks not to change parameters, and Google's C++ guide to let the signature show what
stays as it was. In Rattle the difference is part of the proof. After a call with `&items` the caller still knows
everything about `items`. After a call with `&mut items` it knows only what an `ensures` says of `items.new`, so the
function owes a clause about what was kept, and each caller has to use it.

**Do**

```rattle
/// Whether `key` is among the items.
pub fn has(items: &[u32], key: u32) -> bool
```

**Don't**

```rattle
// Unwise: the caller's proof loses the list, unless a clause gives it back.
pub fn has(items: &mut [u32], key: u32) -> bool
```

**Exceptions.** An output buffer, a cursor or a reader, whose change is the purpose.

**Sources.** [Ruby Style Guide, No Param Mutations](https://rubystyle.guide/#no-param-mutations)
[[40]](../SOURCES.md#ref-40); [Google style guides, C++: Use of
const](https://google.github.io/styleguide/cppguide.html#Use_of_const) [[41]](../SOURCES.md#ref-41); Rattle skill
[[4]](../SOURCES.md#ref-4). See also [CON-FRAME](12-contracts.md#con-frame).

<a id="api-no-global-state"></a>
### API-NO-GLOBAL-STATE: Keep no changing state in a library's statics

**should** · check: review · standing: decision

A library has no `static` that changes, so no atomic, lock or cell in one. Keep the state in a value that the caller
owns and passes in. A `static` that is a table of constants is fine.

**Why.** Google's guides for Python, Go and C++ give the usual reason: two users of the library in one program get in
each other's way, and tests depend on the order in which they run. Rattle has no `static mut`, so such state could
only be in an atomic, a lock or a cell, and no clause sees inside one: see
[CON-TRAP-CELL](12-contracts.md#con-trap-cell). A contract could then say nothing of what a call did. As a value with
fields, the same state has `self.old` and `self.new`.

**Do**

```rattle
/// Numbers that are given out in turn. The caller keeps it, and each user has its own.
#[derive(Drop)]
pub struct Tickets {
    next: u32,
}

impl Tickets {
    /// The next number, or None if they are used up.
    pub fn take(&mut self) -> Option<u32>
```

**Don't**

```rattle
// Unwise: every user of the library shares it, and no clause can say what it holds.
static NEXT: AtomicU32 = AtomicU32::new(0);
```

**Exceptions.** A program's own state that a signal handler or several threads have to reach.

**Sources.** Google style guides ([Python: Mutable Global
State](https://google.github.io/styleguide/pyguide.html#s2.5-global-state), [Go: Global
state](https://google.github.io/styleguide/go/best-practices#globals), [C++: Static and Global
Variables](https://google.github.io/styleguide/cppguide.html#Static_and_Global_Variables))
[[41]](../SOURCES.md#ref-41); Rattle reference [[2]](../SOURCES.md#ref-2). Also in: Microsoft Rust Guidelines
([M-AVOID-STATICS](https://github.com/microsoft/rust-guidelines/blob/main/src/guidelines/libs/resilience/M-AVOID-STATICS.md))
[[14]](../SOURCES.md#ref-14).

## Generic code and traits

<a id="api-generic"></a>
### API-GENERIC: Prefer generics to `dyn`, and ask for few bounds

**should** · check: review · standing: practice

Write a function that works for many types as generic over a trait, not over a `dyn`. Ask for `T: Drop` only where the
function drops a `T`. If a generic function calls none of its bounds' methods, write `total_if { ⊤ }` and
`panics_only_if { ⊥ }` in place of a mark.

**Why.** A `dyn` loses its impl's totality, and one in a field loses its trait's ghost members, so little can be
proved about it. A type parameter is linear unless it has `Drop`, and an unneeded bound shuts out linear types. A mark
such as `#[total]` on a generic function assumes the same of all its bounds' methods, also of those that it never
calls, so each caller has to show something that has no use.

**Do**

```rattle
/// Gives the value back.
pub fn keep<T: Ord>(value: T) -> T
    ensures { result ≡ value }
    total_if { ⊤ }
    panics_only_if { ⊥ }
{
    value
}
```

**Don't**

```rattle
// Unwise: a caller now has to show that `T`'s `cmp` is total, though nothing here calls it.
#[total]
pub fn keep<T: Ord>(value: T) -> T
```

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2); Rattle skill [[4]](../SOURCES.md#ref-4); Rust API Guidelines
([C-GENERIC](https://rust-lang.github.io/api-guidelines/flexibility.html#c-generic)) [[10]](../SOURCES.md#ref-10);
Microsoft Rust Guidelines
([M-DI-HIERARCHY](https://github.com/microsoft/rust-guidelines/blob/main/src/guidelines/libs/ux/M-DI-HIERARCHY.md))
[[14]](../SOURCES.md#ref-14). Also in: [Google style guides, Rust: Generics versus dyn
Trait](https://google.github.io/styleguide/rustguide.html#generics-vs-dyn-trait) [[41]](../SOURCES.md#ref-41).

<a id="api-generic-second-use"></a>
### API-GENERIC-SECOND-USE: Make a function generic when a second type needs it

**should** · check: review · standing: decision

Write a function for the one type that it is used with. Give it a type parameter when a second type really needs it.

**Why.** Google's Go guide gives this order because the step to generic code is easy later and the step back isn't. In
Rattle a type parameter also has a price in proofs. The function's entries in `proofs/Invariants.antt` take the generics
first, a `T` can't be dropped without a bound, and a claim about a trait's method rests on that trait's clauses, where
one about `u32` rests on arithmetic that the default tactic knows. Making `f(x: u32)` generic later doesn't break a
caller as long as the old calls still fit: see [API-BREAKING](#api-breaking).

**Exceptions.** A collection, or an algorithm that is published for any type, such as a sort.

**Sources.** [Google style guides, Go: Generics](https://google.github.io/styleguide/go/decisions#generics)
[[41]](../SOURCES.md#ref-41); Rattle skill [[4]](../SOURCES.md#ref-4); [Cargo SemVer chapter, generalizing a
function](https://doc.rust-lang.org/nightly/cargo/reference/semver.html#fn-generic-new) [[12]](../SOURCES.md#ref-12).

<a id="api-trait-clauses"></a>
### API-TRAIT-CLAUSES: Put a method's clauses on the trait

**must** · check: build · standing: practice

An impl can't add clauses to a trait's method. State them on the trait, over a `ghost` member that each impl defines.

**Why.** A generic caller knows only the trait, so a promise that stood on one impl would be of no use to it. The
build refuses `ghost`, `requires` and `ensures` clauses on an impl's method. The `ghost` member lets each impl say
what the shared clause means for its type.

**Do**

```rattle
pub trait Score {
    ghost value: { Self → ℕ };

    fn score(&self) -> u8
        ensures { result ≡ value self.now };
}

impl Score for Card {
    ghost value = { λ it. it.rank };

    fn score(&self) -> u8 {
        self.rank
    }
}
```

**Exceptions.** An impl may say when its method ends and what it does, as with `total_if`, `panics_only_if` or a mark.

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2); Rattle skill [[4]](../SOURCES.md#ref-4).

<a id="api-final"></a>
### API-FINAL: Mark a provided method `final` if nothing overrides it

**may** · check: review · standing: practice

If no impl overrides a trait's provided method, mark the method `final`.

**Why.** Each impl otherwise verifies again the provided methods that it inherits, which can take a lot of memory for
a large trait. The mark also tells a reader that the default is the only version.

**Do**

```rattle
pub trait Score {
    fn score(&self) -> u8;

    final fn is_zero(&self) -> bool {
        self.score() == 0
    }
}
```

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2). Also in: [Effective Dart, Design: DO use class modifiers to
control if your class can be
extended](https://dart.dev/effective-dart/design#do-use-class-modifiers-to-control-if-your-class-can-be-extended)
[[42]](../SOURCES.md#ref-42).

## Living with other crates

<a id="api-no-copy-to-change"></a>
### API-NO-COPY-TO-CHANGE: Wrap a library to change its contract

**must** · check: review · standing: practice

Don't copy a library's source into your project to give a function another contract. Write a function that calls it,
and prove the contract that you want on that one.

**Why.** A copy stops getting fixes, and its types aren't the library's types any more. A wrapper costs one proof,
and that proof shows whether the contract that you want follows from the one that is there. If it doesn't, the library
promises too little, and that is worth telling its author.

**Do**

```rattle
/// `Vec::try_push` with this crate's own error.
fn push(out: &mut Vec<u8>, byte: u8) -> Result<(), Error>
    ensures adds { result ≡ Ok tt → out.new ≡ out.old ++ [ byte ] }
{
    if out.try_push(byte).is_err() {
        return Err(Error::NoMemory);
    }
    Ok(())
}
```

**Sources.** segments skill [[7]](../SOURCES.md#ref-7). Also in: [Kani blog, A Neat Trick: Contracts for Non-local
Functions](https://model-checking.github.io/kani-verifier-blog/2024/01/29/function-contracts.html#a-neat-trick-contracts-for-non-local-functions)
[[28]](../SOURCES.md#ref-28).

<a id="api-example"></a>
### API-EXAMPLE: Ship one proved example with each library

**should** · check: review · standing: practice

Give each library one example that is built, proved and tested with it, and that makes the calls in the right order.

**Why.** Rust asks for an example on every public item (C-EXAMPLE). One small crate that calls the library does more
here: it shows that a caller can prove each `requires`, and it can't go stale, since the build proves it.
[TEST-EXAMPLE](16-tests.md#test-example) says what is in it.

**Sources.** Rust API Guidelines
([C-EXAMPLE](https://rust-lang.github.io/api-guidelines/documentation.html#c-example)) [[10]](../SOURCES.md#ref-10);
segments skill [[7]](../SOURCES.md#ref-7); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: [Google style
guides, Go: Examples](https://google.github.io/styleguide/go/decisions#examples) [[41]](../SOURCES.md#ref-41).
