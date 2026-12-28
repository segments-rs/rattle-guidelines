<!-- SPDX-FileCopyrightText: 2026 Andrii Co. -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Specifications

A crate's `specs/` folder holds the definitions that its contracts use. AnTT checks that the proofs are right. Nobody
checks that the specs are right except the people who read them. So the rules here all serve one reader, who knows the
subject, hasn't seen the code, and wants to agree or disagree with each definition after reading it once.

## What a spec is for

<a id="spec-for-readers"></a>
### SPEC-FOR-READERS: Write the simplest definition that is plainly right

**must** · check: review · standing: practice

Write each definition in `specs/` for a person to read and agree with. Don't make it faster, shorter or cleverer for
the sake of the code or of a proof.

**Why.** A mistake in a proof is refused. A mistake in a spec is proved: the code then meets the wrong definition, and
the verdict looks the same. The only defense is that a reader can see that the definition is right.

**Do**

```antt
-- The numbers below `limit`, in order.
abbrev pub below : ℕ → List ℕ → List ℕ
below _ [] = []
below limit (x ∷ rest) = cond (ltb x limit) [ x ] [] ++ below limit rest
```

**Don't**

```antt
-- Fits the loop, but now a reader has to work out what `done` holds, and what it has to start with.
abbrev pub below_from : ℕ → List ℕ → List ℕ → List ℕ
below_from _ done [] = done
below_from limit done (x ∷ rest) =
    below_from limit (cond (ltb x limit) (done ++ [ x ]) done) rest
```

**Exceptions.** A second definition that is shaped like the code may help a proof. Keep it apart from the one that
contracts name, and prove the two equal: see [SPEC-SIMPLE-THEN-FAST](#spec-simple-then-fast).

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle threat model [[3]](../SOURCES.md#ref-3); [Verus, "What
Verus guarantees"](https://verus-lang.github.io/verus/guide/verus-guarantees.html#what-verus-guarantees)
[[26]](../SOURCES.md#ref-26); [Aeneas, "Level 2: Lean
Specification"](https://github.com/AeneasVerif/aeneas/blob/main/documentation/crypto-verification.md#level-2-lean-specification)
[[31]](../SOURCES.md#ref-31).

<a id="spec-from-standard"></a>
### SPEC-FROM-STANDARD: Follow the standard, not the code

**should** · check: review · standing: decision

Where the crate implements a standard, write the spec in the standard's order, with the standard's names, and cite the
section above the definition. Where a spec mirrors the code instead, say so in the comment that opens it.

**Why.** A reader can then lay the two side by side. A spec that is read off the code proves that the code does what
it does. That has a use: such a spec can show that a result depends on its inputs alone, and it is much easier to
prove against. Both kinds occur in segments-rs. Its CRC-32 and SHA-256 follow their standards by section, and its AES
follows the code step by step. That spec says so, and says that its agreement with the standard is only tested.

**Do**

```antt
-- Adler-32 (RFC 1950 section 2.2): `s1` starts at 1 and adds each byte, and `s2` starts at 0 and
-- adds each new `s1`.
abbrev pub sums : (s1 s2 : ℕ) → List ℕ → ℕ
sums s1 s2 [] = s2 * 65536 + s1
sums s1 s2 (byte ∷ rest) = sums ((s1 + byte) % 65521) ((s2 + s1 + byte) % 65521) rest

abbrev pub adler32 : List ℕ → ℕ
adler32 bytes = sums 1 0 bytes
```

**Don't**

```antt
-- The code takes 5552 bytes between two divisions, and so does this.
abbrev pub adler32 : List ℕ → ℕ
```

**Exceptions.** A standard that gives only an algorithm in pseudocode is itself a program: follow its steps.

**Sources.** [Aeneas, "The Multi-Level Verification
Pipeline"](https://github.com/AeneasVerif/aeneas/blob/main/documentation/crypto-verification.md#the-multi-level-verification-pipeline)
[[31]](../SOURCES.md#ref-31); Rattle guide [[1]](../SOURCES.md#ref-1); segments-rs practice
[[8]](../SOURCES.md#ref-8). Also in: [Kani blog, "Conformance to the VirtIO
Specification"](https://model-checking.github.io/kani-verifier-blog/2023/08/31/using-kani-to-validate-security-boundaries-in-aws-firecracker.html#conformance-to-the-virtio-specification)
[[28]](../SOURCES.md#ref-28).

<a id="spec-simple-then-fast"></a>
### SPEC-SIMPLE-THEN-FAST: Write the plain spec first, and prove the fast code equal to it

**should** · check: review · standing: practice

Write the plain spec and a plain version of the code before the fast one, and give the fast version the same contract,
word for word. What a spec must never take on for the code's sake is in
[PRIN-SPEC-NEVER-PAYS](01-principles.md#prin-spec-never-pays).

**Why.** The plain version gives you lemmas and something to test against. If the contract doesn't change, a caller
can't be broken by the speed-up, and a reader has nothing new to check. What connects the two is a lemma, which AnTT
checks: for a table, that each entry is what the plain definition gives. See
[FAST-SPEC-STAYS-PLAIN](18-speed.md#fast-spec-stays-plain).

**Do**

```rattle
/// A bit at a time.
pub fn crc32_plain(data: &[u8]) -> u32
    ensures { result ≡ specs.crc32 data.now }

/// Sixteen bytes at a time, from tables.
pub fn crc32(data: &[u8]) -> u32
    ensures { result ≡ specs.crc32 data.now }
```

**Don't**

```rattle
// Now the reader has to check the table's 256 numbers too.
pub fn crc32(data: &[u8]) -> u32
    ensures { result ≡ specs.crc32_by_table specs.TABLE data.now }
```

**Sources.** Rattle skill [[4]](../SOURCES.md#ref-4); [Aeneas, "Proving equivalences between
levels"](https://github.com/AeneasVerif/aeneas/blob/main/documentation/crypto-verification.md#proving-equivalences-between-levels)
[[31]](../SOURCES.md#ref-31); segments-rs practice [[8]](../SOURCES.md#ref-8).

## Definitions

<a id="spec-abbrev"></a>
### SPEC-ABBREV: Use `abbrev pub`, and `unfoldable pub` for what is costly

**should** · check: review · standing: practice

Make a definition that a clause names `abbrev pub`, also when it is recursive. Make a costly or very large one
`unfoldable pub`, with `pub` lemmas about it, and let a proof open it by an `unfolding` line.

**Why.** A plain `pub` definition is shut outside its file, so goals that mention it can't be proved there even when
they look obvious. Tactics see inside an `abbrev`. But a proof that computes with a large definition gets slow, or
passes AnTT's step limit, and a shut one is compared by its arguments, which is cheap. In segments-rs 90% of the
definitions in `specs/` are `abbrev pub`.

**Do**

```antt
abbrev pub larger : ℕ → ℕ → ℕ
larger x y = cond (ltb x y) y x
```

```antt
unfoldable pub total : List ℕ → ℕ
total [] = 0
total (x ∷ rest) = x + total rest

pub total-cons : (x : ℕ) (rest : List ℕ) → total (x ∷ rest) ≡ x + total rest
unfolding total
total-cons x rest = refl
```

**Don't**

```antt
-- Shut for every proof outside this file.
pub larger : ℕ → ℕ → ℕ
larger x y = cond (ltb x y) y x
```

**Exceptions.** A definition that should stay shut on purpose may be a plain `pub`. Its lemmas then have to stand in
the same file.

**Sources.** Rattle skill [[4]](../SOURCES.md#ref-4); Rattle reference [[2]](../SOURCES.md#ref-2); AnTT skill
[[5]](../SOURCES.md#ref-5); [Dafny, "Opaque
definitions"](https://github.com/dafny-lang/dafny/blob/master/docs/VerificationOptimization/VerificationOptimization.md#opaque-definitions)
[[25]](../SOURCES.md#ref-25); segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="spec-type-0"></a>
### SPEC-TYPE-0: End a predicate's type in `Type 0`

**must** · check: build · standing: practice

A definition that states a proposition has a type that ends in `Type 0`. Build propositions from `≡`, `≤`, `<`, `×`,
`⊎`, `→`, `⊤` and `⊥`, and from quantifiers: `(x : A) →` for "for each", `(x : A) ×` for "there is".

**Why.** AnTT has no `Prop`. A clause has to be a type, and `Type 0` is the level that the numbers and lists of a
contract live at. Its name starts with a capital: see [NAME-SPEC](04-names.md#name-spec).

**Do**

```antt
abbrev pub AllAtLeast : ℕ → List ℕ → Type 0
AllAtLeast _ [] = ⊤
AllAtLeast low (x ∷ rest) = (low ≤ x) × AllAtLeast low rest

abbrev pub Ascending : List ℕ → Type 0
Ascending [] = ⊤
Ascending (x ∷ rest) = AllAtLeast x rest × Ascending rest
```

**Don't**

```antt
-- Refused: there is no `Prop`.
abbrev pub Ascending : List ℕ → Prop
```

**Sources.** Rattle skill [[4]](../SOURCES.md#ref-4); AnTT skill [[5]](../SOURCES.md#ref-5).

<a id="spec-native"></a>
### SPEC-NATIVE: Use the numbers and lists that clauses see

**must** · check: build · standing: practice

Import `ℕ`, `length`, `take` and `drop` from `RattleGenerated.Prelude`, or from `Prim.Native.Nat` and `native.List`,
where they come from. Don't import `ℕ` from `std.Nat` or `length` from `std.List`. For signed numbers use the `ℤ` of
`RattleIntegers.Integer`, which the prelude has too.

**Why.** AnTT has two kinds of natural numbers, and its own primer uses the other one. A spec over `std.Nat`'s doesn't
fit any clause. The error is a type mismatch that names both, such as an expected `ℕ` and a found `std.Nat.ℕ`. `omega`
and `grind` do arithmetic only on the native ones.

**Do**

```antt
from RattleGenerated.Prelude use List, length, ℕ, ◌>◌, ◌≡◌
```

**Don't**

```antt
-- Neither fits a clause.
from std.List use length
from std.Nat use ℕ
```

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2); Rattle skill [[4]](../SOURCES.md#ref-4); AnTT skill
[[5]](../SOURCES.md#ref-5).

<a id="spec-shape-fits-loop"></a>
### SPEC-SHAPE-FITS-LOOP: Give a spec the shape of the loop, if both shapes are plain

**should** · check: review · standing: practice

For a loop over items, define the spec by recursion on the list. For a loop over indices, define it by `get_or` or
`take i`. In a pattern write an index as `suc n`, never `n + 1`.

**Why.** Most ideas have several plain definitions, and the choice decides how much proof there is. For `for x in
items`, the invariant is "what is done, and the spec of what is left", and a spec that recurs on the list steps along
with it. This is a choice between definitions that a reader finds equally clear. If the shape that fits the loop is
harder to read, [SPEC-FOR-READERS](#spec-for-readers) wins, and the loop gets a lemma or another shape.

**Do**

```antt
-- For `for &x in readings`.
abbrev pub above : ℕ → List ℕ → ℕ
above _ [] = 0
above limit (x ∷ rest) = cond (ltb limit x) 1 0 + above limit rest
```

```antt
-- For `while i < readings.len()`: how many of the first `n` are above `limit`.
abbrev pub above_first : ℕ → List ℕ → ℕ → ℕ
above_first _ _ zero = 0
above_first limit readings (suc n) =
    above_first limit readings n + cond (ltb limit (get_or readings n 0)) 1 0
```

**Sources.** Rattle skill [[4]](../SOURCES.md#ref-4); AnTT skill [[5]](../SOURCES.md#ref-5); [Dafny, FAQ on functions
by method](https://github.com/dafny-lang/dafny/blob/master/docs/HowToFAQ/FAQFunctionByMethodProof.md#answer)
[[25]](../SOURCES.md#ref-25).

<a id="spec-total-definitions"></a>
### SPEC-TOTAL-DEFINITIONS: Define a spec function for every input, and show the default

**should** · check: review · standing: practice

A spec function has a value for every input. Where there is no natural one, return an `Option`, or give a default
openly and say in the comment that a claim has to name its bounds. State side conditions as predicates of their own.

**Why.** AnTT's functions are total, so a missing case is an error, and a hidden default is a trap: past the end of a
list `get_or items i 0` is 0, which may be a value of the list too. A claim that forgets the bound then says something
false or something empty.

**Do**

```antt
-- The value of a decimal digit, if this byte is one.
abbrev pub digit_value : ℕ → Option ℕ
digit_value b = cond (leb 48 b && leb b 57) (Some (b - 48)) None
```

```antt
-- The number at an index, and 0 past the end: each claim that uses it names its bounds.
abbrev pub at : List ℕ → ℕ → ℕ
at items i = get_or items i 0
```

**Don't**

```antt
-- Gives 0 for a byte below 48, and more than 9 for a letter, and says nothing of either.
abbrev pub digit_value : ℕ → ℕ
digit_value b = b - 48
```

**Sources.** [Mathlib, "Doc strings"](https://mathlib.org/contribute/doc.html#doc-strings)
[[37]](../SOURCES.md#ref-37); [Aeneas, "Inhabited Types and
`getElem!`"](https://github.com/AeneasVerif/aeneas/blob/main/documentation/proof-strategies.md#inhabited-types-and-getelem)
[[31]](../SOURCES.md#ref-31); AnTT skill [[5]](../SOURCES.md#ref-5); segments-rs practice [[8]](../SOURCES.md#ref-8).
Also in: [ACSL, 2.2.2 Semantics](https://github.com/acsl-language/acsl/blob/1.25/speclang_modern.tex#L316-L341)
[[33]](../SOURCES.md#ref-33).

<a id="spec-bool-or-prop"></a>
### SPEC-BOOL-OR-PROP: Make a test a `Bool` and a relation a proposition

**should** · check: review · standing: decision

A test that the code makes too is a function to `Bool`, such as `is_digit`, and clauses state it as `.. ≡ true`. A
relation that only contracts and proofs use is a proposition, with a type that ends in `Type 0`. If you need one
notion in both forms, prove a lemma that joins them.

**Why.** A `Bool` computes, so tactics can evaluate it and split on it, and it matches an `if` in the code. A
proposition can speak of every index or of some value that exists. Sources pull both ways: Dafny's style guide prefers
predicates throughout, while the prelude's `ltb`, `leb` and `eqb` exist for tests. Two unjoined definitions of one
notion are the real danger, since a caller may be proved against one and the code against the other.

**Do**

```antt
abbrev pub is_digit : ℕ → Bool
is_digit b = leb 48 b && leb b 57

abbrev pub AllDigits : List ℕ → Type 0
AllDigits [] = ⊤
AllDigits (b ∷ rest) = (is_digit b ≡ true) × AllDigits rest
```

**Don't**

```antt
-- A second meaning of "digit", with no lemma that says it is the same as `is_digit`.
abbrev pub IsDigit : ℕ → Type 0
IsDigit b = (47 < b) × (b < 58)
```

**Sources.** Rattle skill [[4]](../SOURCES.md#ref-4); Rattle reference [[2]](../SOURCES.md#ref-2); [Dafny, style
guide: "Predicates"](https://github.com/dafny-lang/dafny/blob/master/docs/StyleGuide/Style-Guide.md#predicates)
[[25]](../SOURCES.md#ref-25); segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="spec-model-functions"></a>
### SPEC-MODEL-FUNCTIONS: Define spec functions on the model

**should** · check: review · standing: practice

Where a type has a `Model`, let spec functions take and give the model's values, such as a list or a number, and not
the type's fields.

**Why.** The same spec then serves two implementations, for example a queue as a ring and a queue as two stacks, and a
caller can move from one to the other without a new proof. A function on the fields has to be written again for each.
The function that turns fields into the model is the one place that knows both.

**Do**

```rattle
impl<T> Model for Stack<T> {
    ghost Value = { List T };
    ghost Stack = { λ slots len. specs.contents (specs.take len slots) };
}
```

```antt
-- Of any collection whose model is a list of numbers.
abbrev pub total : List ℕ → ℕ
total [] = 0
total (x ∷ rest) = x + total rest
```

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2); [Verus, "The abstract
view"](https://verus-lang.github.io/verus/guide/container_bst_first_draft.html#the-abstract-view)
[[26]](../SOURCES.md#ref-26). Also in: [ACSL, 2.12.2 Model variables and model
fields](https://github.com/acsl-language/acsl/blob/1.25/speclang_modern.tex#L3626-L3647) [[33]](../SOURCES.md#ref-33).

<a id="spec-reads-little"></a>
### SPEC-READS-LITTLE: Give a spec function only the data that its value depends on

**should** · check: review · standing: decision

Pass a spec function the part that its value depends on, such as `take 2 packet.now`, and not the whole buffer. Where
it has to take the whole, prove a lemma that a change outside that part keeps the value.

**Why.** Code that writes to one place of a buffer has to show that what it knew of the rest still holds. If the
clause names the part, that is a fact about `take` and `set`, which the library has. If it names the whole buffer, a
reader and a proof have to open the definition to learn that the rest doesn't matter. ACSL has a clause for this, with
which a logical function declares what it reads. A function's parameters do the same here.

**Do**

```antt
-- The second byte of a packet's header, which is two bytes long.
abbrev pub tag_of : List ℕ → ℕ
tag_of header = get_or header 1 0
```

```rattle
#[total]
pub fn tag(packet: &[u8]) -> u8
    requires { 2 ≤ length packet.now }
    ensures { result ≡ specs.tag_of (take 2 packet.now) }
```

**Don't**

```rattle
// True too, but it doesn't show that a write to the packet's body leaves the tag alone.
    ensures { result ≡ specs.tag_of packet.now }
```

**Sources.** [ACSL, 2.6.10 Memory footprint specification: reads
clause](https://github.com/acsl-language/acsl/blob/1.25/speclang_modern.tex#L2597-L2630) [[33]](../SOURCES.md#ref-33).

<a id="spec-no-search"></a>
### SPEC-NO-SEARCH: Don't let a tactic or an instance choose a definition's value

**should** · check: review · standing: practice

Write out each value in a definition of `specs/`. Don't fill one in with `search`, `grind` or another tactic, and
don't leave out an instance that decides what the definition means.

**Why.** A tactic in a proof can find any proof, and all are equally good. In a definition, what it finds is the
meaning, and the checker looks only at that value's type. So the definition is whatever was found, a reader can't see
it, and it can come out otherwise when the specs are split among crates in another way.

**Do**

```antt
abbrev pub start : ℕ → ℕ → ℕ
start low high = low
```

**Don't**

```antt
-- One of the two. Nobody can say which by reading this.
abbrev pub start : ℕ → ℕ → ℕ
start low high = search
```

**Exceptions.** A field whose type is a proposition with one proof at most, such as `ordered : lo ≤ hi` in a record,
may be a tactic's.

**Sources.** Rattle threat model [[3]](../SOURCES.md#ref-3); AnTT skill [[5]](../SOURCES.md#ref-5).

<a id="spec-axiom-free"></a>
### SPEC-AXIOM-FREE: Use no axiom in a spec

**must** · check: build · standing: practice

A crate can't declare an axiom of its own, and `specs/` uses `lem` (excluded middle) or `ac` (choice) only if the
crate's rule lists them under `axioms`. Do without them: decide with `leb`, `ltb`, `eqb`, or by cases.

**Why.** An axiom is assumed and not proved, and every crate above has to list it too. ACSL lets a logical function be
[declared and then described by
axioms](https://github.com/acsl-language/acsl/blob/1.25/speclang_modern.tex#L2319-L2353), and leaves it to the author
that they don't contradict each other. Specs about numbers, bytes and lists have no need of one, since each question
about them can be computed. See [TRUST-AXIOMS](19-trust.md#trust-axioms).

**Do**

```antt
-- Decided by computing, with no excluded middle.
abbrev pub larger : ℕ → ℕ → ℕ
larger x y = cond (ltb x y) y x
```

**Don't**

```antt
-- Refused: a crate can't have an axiom of its own.
axiom sizes_fit : (n : ℕ) → n < 2 ^ 64
```

**Exceptions.** Classical mathematics that the owner agreed to, with the axioms listed in the rule.

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle reference [[2]](../SOURCES.md#ref-2); Rattle threat model
[[3]](../SOURCES.md#ref-3).

## Structure of `specs/`

<a id="spec-lib-opens"></a>
### SPEC-LIB-OPENS: Open `specs/Lib.antt` with what is specified

**should** · check: review · standing: practice

Start `specs/Lib.antt` with a comment that says what is specified, by which standard, and what is proved against what
is only tested. If the folder has several files, say what each is for.

**Why.** This is the first file that a careful reader opens. The definitions below it say what is claimed, but not
what is missing, and a reader can't see a gap by looking at what is there. See [DOC-SPEC](05-docs.md#doc-spec).

**Do**

```antt
-- Adler-32, as RFC 1950 section 2.2 defines it. The whole result is proved to be `adler32` of the
-- input. That `adler32` is the standard's is only tested, against known values.
```

**Don't**

```antt
-- Specs.
```

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="spec-split"></a>
### SPEC-SPLIT: Split a large spec by meaning, and export by an explicit list

**should** · check: review · standing: practice

Split a spec that no longer reads in one sitting into files that are named after what they say, such as `Format`,
`Layout`, `Fields` and `Claims`. Give each a `pub mod` line in `Lib.antt`, and re-export what clauses name by an
explicit list.

**Why.** `pub mod File` alone doesn't let a clause write `specs.File.name`: only what `Lib.antt` exports is reachable
as `specs.name`. The list then shows the whole vocabulary of the crate's contracts in one place. `use *` works too,
but it hides that vocabulary, and a proof can't open an `unfoldable` definition that it imported through one. In
segments-rs, 73 crates have explicit lists and 10 use `*`.

**Do**

```antt
-- `Format` says what a file holds, and `Claims` what the contracts say with it.

pub mod Claims
pub mod Format

pub from Claims use IsWritten
pub from Format use body, header
```

**Don't**

```antt
-- A clause that writes `specs.Format.header` is refused, and so is `specs.header`.
pub mod Format
```

**Exceptions.** For a short name in front, export the module instead: `pub use Rattle.CRATE.specs.Format as format`
lets a clause write `specs.format.header`.

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2); Rattle skill [[4]](../SOURCES.md#ref-4); segments-rs
practice [[8]](../SOURCES.md#ref-8). Also in: [ACSL, 2.6.11 Specification
Modules](https://github.com/acsl-language/acsl/blob/1.25/speclang_modern.tex#L2632-L2660)
[[33]](../SOURCES.md#ref-33).

<a id="spec-no-proofs"></a>
### SPEC-NO-PROOFS: Keep lemmas out of `specs/`

**should** · check: review · standing: decision

Let `specs/` hold definitions and the statements that contracts rest on. Put lemmas in `proofs/`, or in `lemmas/` if
other crates need them.

**Why.** A reader has to read all of `specs/`, and needn't read a proof, since AnTT checks it. Each lemma there makes
the part that matters harder to find. Practice is mixed: most crates of segments-rs keep lemmas out, and one has a
spec file of 1,525 lines that are mostly lemmas. Specs can't import anything from `proofs/`, so a lemma that a
definition really needs can't live there.

**Do**

```text
specs/Lib.antt        definitions, and `pub mod Lemmas`
specs/Lemmas.antt     a `pub mod` line for each file of lemmas/
lemmas/Sums.antt      lemmas that other crates may import, as Rattle.CRATE.specs.Lemmas.Sums
proofs/Sums.antt      lemmas that only this crate needs
```

**Exceptions.** A lemma about a definition that is shut outside its file has to stand beside it: see
[SPEC-ABBREV](#spec-abbrev). So does one that a definition's type or an `abbrev` needs in order to check.

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle reference [[2]](../SOURCES.md#ref-2); Rattle threat model
[[3]](../SOURCES.md#ref-3); segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="spec-no-copies"></a>
### SPEC-NO-COPIES: Import a definition, don't copy it

**should** · check: review · standing: decision

If another crate's `specs/` already defines the notion, import it, and re-export it if your clauses need it. Look in
the standard library's specs first.

**Why.** Two crates that share a definition mean the same by it, and a proof can pass from one to the other. Two
copies have to be proved equal, and one may be changed without the other. A copy does save a dependency, and that is
why segments-rs has some: `is_digit`, `AllOf` and others are each written again in about five crates.

**Do**

```antt
-- In specs/Lib.antt: sorting moves the elements, and `Perm` is the library's word for that.
pub from std.List use Perm
```

**Don't**

```antt
-- The same as `Rattle.core.specs.Numbers.Bits`'s `of_little_endian`, but nothing says so.
abbrev pub from_bytes : List ℕ → ℕ
from_bytes [] = 0
from_bytes (b ∷ rest) = b + 256 * from_bytes rest
```

**Exceptions.** A definition of a line or two, where the other crate would be a new dependency for it alone.

**Sources.** Verus [[26]](../SOURCES.md#ref-26); [Mathlib, review guide: "Do the results already
exist"](https://mathlib.org/contribute/pr-review.html#do-the-results-already-exist-possibly-in-a-more-general-form-with-a-different-name)
[[37]](../SOURCES.md#ref-37); segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="spec-imports"></a>
### SPEC-IMPORTS: Start from a full block of imports, and tidy it at the end

**may** · check: review · standing: practice

An AnTT file imports nothing by itself, not even `ℕ` or `≡`. While you work, you may paste the Rattle skill's whole
block of imports. Let `antt fmt` sort and merge the lines. Rename a name that clashes with yours by `as`.

**Why.** Missing imports are the most common error in new files, and unused ones are harmless. In a finished file, a
short list tells the reader which vocabulary the file speaks.

**Do**

```antt
from RattleGenerated.Prelude use List, length, ℕ, ◌>◌, ◌≡◌
from Rattle.CRATE.specs.Sizes use IsSmall, limit as bound
use Rattle.core.specs.Text.Utf8 as utf8
```

**Sources.** Rattle skill [[4]](../SOURCES.md#ref-4); Rattle reference [[2]](../SOURCES.md#ref-2); AnTT skill
[[5]](../SOURCES.md#ref-5).

## Checking a spec

<a id="spec-pin-by-example"></a>
### SPEC-PIN-BY-EXAMPLE: Pin a spec to known values

**should** · check: review · standing: decision

Write lemmas that give the spec's value on small inputs that a person can check: the standard's own example if it is
short, an ordinary input, an edge, and an input that must be refused. Where the definition computes, the proof is
`refl`. Put them in `proofs/`, in a file named `Examples.antt`.

**Why.** The build then computes the spec, and a wrong one fails there, before any code is proved against it. A test
of the code doesn't do this: it shows that the code gives the known value, and the proof then says the same of the
spec, but only where the contract ties the whole result to it. This isn't common practice yet: four crates of
segments-rs have such a file, and elsewhere such lemmas are mostly steps of other proofs. Keep
the inputs small: `refl` computes both sides, within AnTT's step limit.

**Do**

```antt
-- `bytes` is from `text.TextBytes`.
get_root : take_request_line (bytes "GET / HTTP/1.1") ≡ some (3, 1, 1)
get_root = refl

two_spaces : take_request_line (bytes "GET  / HTTP/1.1") ≡ none
two_spaces = refl
```

```antt
-- `total` isn't an `abbrev`, so the line `unfolding total` opens it.
pub of_three : total [ 1, 2, 3 ] ≡ 6
unfolding total
of_three = refl
```

**Don't**

```antt
-- Says only that the spec agrees with itself.
same : (items : List ℕ) → total items ≡ total items
same items = refl
```

**Exceptions.** A value that takes too long to compute, such as a hash of a long message. Leave that to a test of code
whose contract is `result ≡ specs.f ..`.

**Sources.** [Dafny, library guidelines: "Examples and
tests"](https://github.com/dafny-lang/dafny/blob/master/Source/DafnyStandardLibraries/CONTRIBUTING.md#examples-and-tests)
[[25]](../SOURCES.md#ref-25); AnTT skill [[5]](../SOURCES.md#ref-5); segments-rs practice [[8]](../SOURCES.md#ref-8).
