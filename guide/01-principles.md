<!-- SPDX-FileCopyrightText: 2026 Andrii Co. -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Principles

These twelve rules stand behind the others. When a case comes up that no rule covers, or two rules pull apart, decide
by these. They also explain why this guide departs from Rust's habits in some places and keeps them in others: Rattle
looks like Rust, but a build here also checks a proof, and a reader trusts a crate by reading its promises and not its
code.

## What comes first

<a id="prin-promise-first"></a>
### PRIN-PROMISE-FIRST: Write the promise before the code

**should** · check: review · standing: practice

Decide what a function promises, and write that as its contract and its spec, before you write its body. The body and
the proof then serve the contract. A contract that is written afterward tends to say what the code happens to do.

**Why.** A proof shows that code meets its contract. Nothing shows that the contract is the right one, so it has to be
chosen on purpose, by someone who is thinking of the caller. Upstream's own working loop starts the same way: the
spec, the code and its contracts, then the proof.

**Do**

```rattle
#[total]
pub fn max(x: u8, y: u8) -> u8
    ensures { result ≡ specs.larger x y }
{
    if x < y { y } else { x }
}
```

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle skill [[4]](../SOURCES.md#ref-4); [Verus, A simple binary
search tree](https://verus-lang.github.io/verus/guide/container_bst_first_draft.html#the-abstract-view)
[[26]](../SOURCES.md#ref-26).

<a id="prin-readers-read-promises"></a>
### PRIN-READERS-READ-PROMISES: Spend clarity where people read

**must** · check: review · standing: practice

A person learns what a crate promises from its contracts, its `specs/`, the `lemmas/` that those import, and its Bazel
file. Write these for that reader: short, plain and complete. Nobody has to read `proofs/`, since AnTT checks them, so
a proof needs to be sound and easy to repair, and needn't be pretty.

**Why.** This is how Rattle is meant to be trusted: you can rely on a program without reading its proofs, even if
their author was careless. The other side of that is that nobody but a reader checks a contract or a spec. A spec
that is hard to read is a spec that nobody has checked.

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle reference [[2]](../SOURCES.md#ref-2); Rattle threat model
[[3]](../SOURCES.md#ref-3).

<a id="prin-prove-not-hope"></a>
### PRIN-PROVE-NOT-HOPE: Where a proof can settle it, ask for the proof

**should** · check: review · standing: decision

When Rust's advice exists because the compiler can't know something (that an index is in bounds, that a cast fits,
that a sum doesn't overflow, that a value isn't `None`), don't carry the advice over. State the fact and let the build
prove it. Keep the advice only for what no proof here covers: time, memory, the stack, and whether the contract says
enough.

**Why.** Much of a Rust style guide is defense against what can't be checked: avoid `as`, avoid indexing, avoid
`unwrap`. In Rattle each of these is a goal, and a build that passes has proved it. A rule that forbids them would
cost clear code and buy nothing. This principle settles the largest group of conflicts between Rust's guides and this
one: see [CONFLICTS.md](../CONFLICTS.md).

**Exceptions.** Code that is built without proofs, or in the Rust dialect, has Rust's hazards and keeps Rust's rules.

**Sources.** [Rattle guide, "Operators need
proofs"](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/GUIDE.md#operators-need-proofs)
[[1]](../SOURCES.md#ref-1); Rust API Guidelines
([C-VALIDATE](https://rust-lang.github.io/api-guidelines/dependability.html#c-validate)) [[10]](../SOURCES.md#ref-10);
Clippy ([as_conversions](https://rust-lang.github.io/rust-clippy/master/index.html#as_conversions),
[indexing_slicing](https://rust-lang.github.io/rust-clippy/master/index.html#indexing_slicing),
[unwrap_used](https://rust-lang.github.io/rust-clippy/master/index.html#unwrap_used),
[arithmetic_side_effects](https://rust-lang.github.io/rust-clippy/master/index.html#arithmetic_side_effects))
[[13]](../SOURCES.md#ref-13).

<a id="prin-provable-over-usual"></a>
### PRIN-PROVABLE-OVER-USUAL: Prefer the form that is easy to prove

**should** · check: review · standing: practice

Between two ways to write the same thing, pick the one whose goals are easy to state and answer: a `for` loop over a
chain of iterator adapters, an index over a raw pointer, a plain `match` arm over a guard, a named helper with a
contract over a closure. Being usual in Rust is no reason by itself.

**Why.** The cost of a construct here is the proof it asks for. Nothing yet says what some iterators yield, raw
pointers need a proof by hand in separation logic, and a caller's proof sees a helper only through its contract. Code
that is plain to the prover is also plain to the next reader.

**Sources.** [Rattle skill, "Rust habits that
fail"](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/skills/rattle/SKILL.md#rust-habits-that-fail)
[[4]](../SOURCES.md#ref-4); [Rattle reference, "What is
missing"](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/REFERENCE.md#what-is-missing)
[[2]](../SOURCES.md#ref-2).

<a id="prin-spec-never-pays"></a>
### PRIN-SPEC-NEVER-PAYS: The spec doesn't pay for the code

**must** · check: review · standing: practice

A spec is never made longer, cleverer or closer to the machine so that the code is faster or the proof shorter. Write
the plain definition, and prove the fast code equal to it.

**Why.** The spec is the part that people check by reading. Every trick moved into it is a trick that a reader has to
verify by eye, which is what the proof was for.

**Sources.** [Rattle skill,
`references/large.md`](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/skills/rattle/references/large.md)
[[4]](../SOURCES.md#ref-4); [Aeneas, Verifying Cryptographic
Code](https://github.com/AeneasVerif/aeneas/blob/main/documentation/crypto-verification.md)
[[31]](../SOURCES.md#ref-31); segments-rs practice [[8]](../SOURCES.md#ref-8).

## How much is known

<a id="prin-say-how-much"></a>
### PRIN-SAY-HOW-MUCH: Say exactly how much is known

**must** · check: review · standing: practice

Of every claim, say whether it is proved, only tested, or neither, and use those words for nothing else. "Proved"
means that a clause states it and a build with a verdict checked it. A crate, a document and a report of work all
follow this.

**Why.** A passing build tempts everyone to say "it is proved" of the whole. Often the build proved that calls stay
in bounds and end, and tests cover the result. Both are worth having, and they are different claims. A reader who
can't tell them apart will rely on the wrong one.

**Do**

```rattle
//! Base64 (RFC 4648 section 4): encoding and decoding in the caller's buffer.
//!
//! Its contracts are bounds; tests check it against the RFC's vectors.
```

**Sources.** Rattle threat model [[3]](../SOURCES.md#ref-3); segments skill [[7]](../SOURCES.md#ref-7); segments-rs
practice [[8]](../SOURCES.md#ref-8).

<a id="prin-weaker-is-not-a-fix"></a>
### PRIN-WEAKER-IS-NOT-A-FIX: A weaker promise is never a repair

**must** · check: review · standing: practice

When a proof doesn't go through, the repair is in the code, an invariant, a callee's `ensures` or a lemma. It is never
a weaker contract, a stronger `requires`, a wider limit on what a program may do, or a switch that skips the proof. A
promise changes only when its owner decides that it should.

**Why.** Each of those makes the build pass and leaves the reader with less than before, without any sign in the
result. The rules that carry this out are [TRUST-NEVER-WEAKEN](19-trust.md#trust-never-weaken) and
[TRUST-NO-HATCHES](19-trust.md#trust-no-hatches).

**Sources.** Rattle skill [[4]](../SOURCES.md#ref-4); [Verus, Using LLMs to Help Write Verus
Proofs](https://verus-lang.github.io/verus/guide/llmforverusproof.html) [[26]](../SOURCES.md#ref-26); segments-rs
practice [[8]](../SOURCES.md#ref-8).

## How to work

<a id="prin-small-pieces"></a>
### PRIN-SMALL-PIECES: Keep every piece small

**should** · check: review · standing: practice

Small crates, small functions, short clauses, one fact in a lemma. Each piece is proved alone, fails alone and is
repaired alone.

**Why.** A build proves a whole crate again after any edit, a very large function or crate can pass the checker's step
limit, a caller sees a function only through its contract, and a failed goal names one clause. So size costs more
here than in Rust, and a boundary is cheap wherever a short contract can be stated.

**Sources.** [Rattle skill,
`references/large.md`](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/skills/rattle/references/large.md)
[[4]](../SOURCES.md#ref-4); Rattle reference [[2]](../SOURCES.md#ref-2); [Mathlib, Declaration
length](https://mathlib.org/contribute/style.html#declaration-length) [[37]](../SOURCES.md#ref-37); [TigerStyle,
Safety](https://github.com/tigerbeetle/tigerbeetle/blob/main/docs/TIGER_STYLE.md#safety) [[15]](../SOURCES.md#ref-15).
Also in: [Google style guides, C++: Write Short
Functions](https://google.github.io/styleguide/cppguide.html#Write_Short_Functions) [[41]](../SOURCES.md#ref-41);
[Ruby Style Guide, Short Methods](https://rubystyle.guide/#short-methods) [[40]](../SOURCES.md#ref-40).

<a id="prin-plain-words"></a>
### PRIN-PLAIN-WORDS: Plain words, one word for one thing

**should** · check: review · standing: practice

Use common words and short sentences in names, comments, messages and documents. Within a crate, and where you can
across a project, one word means one thing: don't call the same promise `same_length` here and `sized` there.

**Why.** A contract is read by people who didn't write it, many of them in a second language, and by tools that match
names. A second word for the same thing makes a reader ask what the difference is.

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8); [Mathlib, Names of
symbols](https://mathlib.org/contribute/naming.html#names-of-symbols) [[37]](../SOURCES.md#ref-37). Also in:
[Effective Dart, DO use terms consistently](https://dart.dev/effective-dart/design#do-use-terms-consistently)
[[42]](../SOURCES.md#ref-42); [Swift API Design Guidelines, Use Terminology
Well](https://www.swift.org/documentation/api-design-guidelines/#use-terminology-well) [[44]](../SOURCES.md#ref-44).

## When rules meet

<a id="prin-order"></a>
### PRIN-ORDER: When two rules pull apart, decide in this order

**should** · check: review · standing: decision

When two rules pull apart, the one that is higher in this list wins: the toolchain, then trust, then the reader of
promises, then the prover, then Rust's convention, then the file that you are in.

1. What the toolchain requires. A rule marked `check: build` isn't a choice.
2. Trust: nothing that makes a verdict claim more than was shown, or a promise weaker than it reads
   ([chapter 19](19-trust.md)).
3. The reader of promises: the clearer contract and spec.
4. The prover: the form with the simpler goals.
5. Rust's convention, where the first four are silent.
6. The file you are in: follow what is there.

**Why.** The guide draws on sources that were written for other languages, and they disagree with each other. An
order that is stated once saves the argument each time. It is the order in which a mistake costs: a build that
fails is noticed at once, a misleading verdict perhaps never. Others start from the nearest code: the
[Ruby Style Guide](https://rubystyle.guide/#a-note-about-consistency) puts agreement within one method first and with
the guide last. Here the file comes last, since code that agrees with its neighbors can still promise too little.

**Sources.** Rattle threat model [[3]](../SOURCES.md#ref-3); this guide's own choice. Also in: Google style guides
([Go Guide: Consistency](https://google.github.io/styleguide/go/guide#consistency), [C++: Goals of the Style
Guide](https://google.github.io/styleguide/cppguide.html#Goals), [Shell: When in Doubt: Be
Consistent](https://google.github.io/styleguide/shellguide.html#s9-conclusion)) [[41]](../SOURCES.md#ref-41).

<a id="prin-depart-in-writing"></a>
### PRIN-DEPART-IN-WRITING: Depart from a rule in writing, at the place

**should** · check: tool · standing: plan

Where code doesn't follow a `should` rule, a comment on the line above says which rule and why, in this form:
`// Not FLOW-PLAIN: the guard keeps four arms apart, and no goal depends on it.` In AnTT the comment starts with
`--`. A `must` rule can be set aside only by the project's owner, and the comment then says who agreed.

**Why.** A reviewer, and the next agent, can then tell a decision from an oversight, and a script can list every
departure:

```sh
grep -rnE '(//|--) Not [A-Z]+-[A-Z][A-Z0-9]*(-[A-Z0-9]+)*:' --include='*.rt' --include='*.antt' .
```

Code that was written before a rule needs no comment until somebody changes it. Bring old code in line in a change of
its own, never mixed with a change of meaning. A name that others use stays as it is, and needs no comment either:
[PRIN-NO-BREAK-FOR-STYLE](#prin-no-break-for-style).

**Sources.** Clippy
([allow_attributes_without_reason](https://rust-lang.github.io/rust-clippy/master/index.html#allow_attributes_without_reason))
[[13]](../SOURCES.md#ref-13); this guide's own choice. Also in: [Google style guides, Python:
Lint](https://google.github.io/styleguide/pyguide.html#s2.1-lint) [[41]](../SOURCES.md#ref-41); [Ruby Style Guide, A
Note about Consistency](https://rubystyle.guide/#a-note-about-consistency) [[40]](../SOURCES.md#ref-40).

<a id="prin-no-break-for-style"></a>
### PRIN-NO-BREAK-FOR-STYLE: Never break a caller only to follow this guide

**should** · check: review · standing: decision

Don't rename or reshape a public item, a clause or a crate that others use for no other reason than a rule of this
guide. Follow the rule in what is new, and change the old name when a breaking change is due for a better reason.

**Why.** A rule about names saves a reader some thought. A renamed item costs every caller an edit, and in Rattle also
a proof, since callers cite clauses by name. The Ruby guide singles it out as the case in which its own rules give
way. An old name that stays needs no comment of the kind that [PRIN-DEPART-IN-WRITING](#prin-depart-in-writing) asks
for: that one is for code that somebody writes or changes now.

**Exceptions.** A name that misleads about what is proved or what is safe. Then the change is worth its cost, and goes
the way of any other breaking change: [API-BREAKING](06-api.md#api-breaking).

**Sources.** [Ruby Style Guide, A Note about Consistency](https://rubystyle.guide/#a-note-about-consistency)
[[40]](../SOURCES.md#ref-40). Also in: [Google style guides, Go: About](https://google.github.io/styleguide/go/#about)
[[41]](../SOURCES.md#ref-41). See also [CON-NAMES](12-contracts.md#con-names).
