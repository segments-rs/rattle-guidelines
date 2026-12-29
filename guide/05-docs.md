<!-- SPDX-FileCopyrightText: 2026 Andrii Co. -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Comments and documentation

A contract is the exact statement of what a function promises. The text beside it says the same in words, for a reader who
doesn't know the definitions yet, and it says what the contract leaves out. Where the two differ, the contract holds and the
text is a bug, so keep the text short enough to stay true.

Counts of "the segments-rs code" are from December 2026.

## What each item says

<a id="doc-crate"></a>
### DOC-CRATE: Open a crate with what it is

**must** · check: review · standing: practice

Start a root with `//!` text. Its first sentence ends in a period, says what the crate is, and names the standard, mostly as a
noun phrase of under about 25 words. The rest says what the crate doesn't do, its limits, what is proved and what is only
tested.

**Why.** Lists and searches show the first sentence alone, so it has to stand without the rest. What a crate leaves out is
the part that a user can't find in its interface. In the segments-rs code 377 of 378 first sentences end in a period, and the
median has 21 words.

**Do**

```rattle
//! Ed448 signatures (RFC 8032, FIPS 186-5): making keys, signing and checking.
//!
//! It doesn't do the variant that signs a hash. That no branch depends on a key is neither proved
//! nor tested.
```

**Don't**

```rattle
//! This crate provides a set of useful functions for working with signatures
```

**Exceptions.** A program's first sentence starts with its name and says what it does, as in "`words`: counts the words of a
file."

**Sources.** [Rust documentation, rustdoc book: How to write
documentation](https://doc.rust-lang.org/nightly/rustdoc/how-to-write-documentation.html)
[[11]](../SOURCES.md#ref-11); Rust API Guidelines
([C-CRATE-DOC](https://rust-lang.github.io/api-guidelines/documentation.html#c-crate-doc))
[[10]](../SOURCES.md#ref-10); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: Effective Dart ([CONSIDER
writing a library-level doc
comment](https://dart.dev/effective-dart/documentation#consider-writing-a-library-level-doc-comment), [DO start doc
comments with a single-sentence
summary](https://dart.dev/effective-dart/documentation#do-start-doc-comments-with-a-single-sentence-summary), [PREFER
starting library or type comments with noun
phrases](https://dart.dev/effective-dart/documentation#prefer-starting-library-or-type-comments-with-noun-phrases))
[[42]](../SOURCES.md#ref-42); Google style guides ([Go: Package
comments](https://google.github.io/styleguide/go/decisions#package-comments), [Python:
Modules](https://google.github.io/styleguide/pyguide.html#s3.8.2-comments-in-modules), [Shell: File
Header](https://google.github.io/styleguide/shellguide.html#s4.1-file-header)) [[41]](../SOURCES.md#ref-41); Microsoft
Rust Guidelines
([M-FIRST-DOC-SENTENCE](https://microsoft.github.io/rust-guidelines/guidelines/docs/index.html#M-FIRST-DOC-SENTENCE))
[[14]](../SOURCES.md#ref-14).

<a id="doc-pub"></a>
### DOC-PUB: Describe every `pub` item in a sentence

**should** · check: review · standing: practice

Give every `pub` item `///` text. For a function it is one sentence in the third person: "Writes ..", "Whether .." for a
`bool`, "The .." for one that is named for its value. Say what `None` or an error means. In a run of constants each has a
line, or one type groups them and has the text.

**Why.** A signature shows the types and a clause the exact claim, but neither says what the item is for. In the
segments-rs code 82% of public functions have such text and 38% of public constants. Most of the others share one `//`
comment above a run, which a page made from the `///` text can't show. Go starts the text with [the item's
name](https://google.github.io/styleguide/go/decisions#doc-comments). Here the name stands right below it, and the
verb says more.

**Do**

```rattle
/// Writes the token's text into `out`. Returns its length, or `None` if it doesn't fit.
pub fn write(secret: &[u8; 32], out: &mut [u8]) -> Option<usize>
    ensures { elim result [ Some n ↦ n ≤ length out.new | None ↦ ⊤ ] }
```

**Don't**

```rattle
/// The write function. Takes a secret and an output slice and returns an Option<usize>.
pub fn write(secret: &[u8; 32], out: &mut [u8]) -> Option<usize>
```

**Sources.** [Rust documentation, rustdoc book: Documenting
components](https://doc.rust-lang.org/nightly/rustdoc/how-to-write-documentation.html#documenting-components)
[[11]](../SOURCES.md#ref-11); [Mathlib, documentation](https://mathlib.org/contribute/doc.html)
[[37]](../SOURCES.md#ref-37); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: Effective Dart ([PREFER
writing doc comments for public
APIs](https://dart.dev/effective-dart/documentation#prefer-writing-doc-comments-for-public-apis), [PREFER starting
comments of a function or method with third-person
verbs](https://dart.dev/effective-dart/documentation#prefer-starting-comments-of-a-function-or-method-with-third-person-verbs-if-its-main-purpose-is-a-side-effect),
[PREFER starting a boolean variable or property comment with
"Whether"](https://dart.dev/effective-dart/documentation#prefer-starting-a-boolean-variable-or-property-comment-with-whether-followed-by-a-noun-or-gerund-phrase))
[[42]](../SOURCES.md#ref-42); Google style guides ([C++: Function
Comments](https://google.github.io/styleguide/cppguide.html#Function_Comments), [Go: Doc
comments](https://google.github.io/styleguide/go/decisions#doc-comments), [Python: Functions and
Methods](https://google.github.io/styleguide/pyguide.html#s3.8.3-functions-and-methods)) [[41]](../SOURCES.md#ref-41);
[Swift API Design Guidelines, Fundamentals](https://www.swift.org/documentation/api-design-guidelines/#fundamentals)
[[44]](../SOURCES.md#ref-44).

<a id="doc-sentence-first"></a>
### DOC-SENTENCE-FIRST: Write a function's one sentence before its body

**should** · check: review · standing: decision

Write the sentence that says what a function does before you write its body. If it needs an "and" or an "unless", see
whether there are two functions in it.

**Why.** What is hard to say simply is often badly cut, and that is cheapest to see while there is no code. Swift's
guide gives writing the comment as a test of the design. The sentence is also the first draft of the contract: each
"and" in it tends to become a clause, and each "unless" a case that the proof has to treat apart.

**Do**

```rattle
/// Where the next token starts, after any blanks.
```

**Don't**

```rattle
/// Skips the blanks and reads the token's length, unless the text ends, and then starts over.
```

**Sources.** [Swift API Design Guidelines,
Fundamentals](https://www.swift.org/documentation/api-design-guidelines/#fundamentals) [[44]](../SOURCES.md#ref-44).
See also [PRIN-PROMISE-FIRST](01-principles.md#prin-promise-first) and
[PRIN-SMALL-PIECES](01-principles.md#prin-small-pieces).

<a id="doc-first-paragraph"></a>
### DOC-FIRST-PARAGRAPH: Give the first sentence of a long text its own paragraph

**should** · check: review · standing: decision

When a `///` or `//!` text has more than two sentences, put an empty comment line after the first.

**Why.** Lists and searches show the first paragraph of a text. If that is the whole text, the list is too long to
scan, and if a tool cuts it, it cuts anywhere. Effective Dart and Microsoft's Rust guidelines ask for the break, and
Rust's own tool shows what stands before the first empty line.

**Do**

```rattle
/// How many pairs of items are equal.
///
/// It compares each item with all later ones, so the time grows with the square of the length. An
/// item is never paired with itself.
pub fn equal_pairs(items: &[u32]) -> usize
```

**Sources.** [Effective Dart, DO separate the first sentence of a doc comment into its own
paragraph](https://dart.dev/effective-dart/documentation#do-separate-the-first-sentence-of-a-doc-comment-into-its-own-paragraph)
[[42]](../SOURCES.md#ref-42); [Rust documentation, rustdoc book: How to write
documentation](https://doc.rust-lang.org/nightly/rustdoc/how-to-write-documentation.html)
[[11]](../SOURCES.md#ref-11). Also in: Microsoft Rust Guidelines
([M-FIRST-DOC-SENTENCE](https://microsoft.github.io/rust-guidelines/guidelines/docs/index.html#M-FIRST-DOC-SENTENCE))
[[14]](../SOURCES.md#ref-14).

<a id="doc-private"></a>
### DOC-PRIVATE: Describe a private function whose contract doesn't say what it is for

**should** · check: review · standing: decision

Give a private function `///` text if its name and its contract don't say what it is for.

**Why.** A private function has readers too. When one of its goals opens after a change, somebody has to know what the
function was meant to do before they can say whether the code or the invariant is wrong. Dart's and Google's guides
ask for such a comment where a private function is long or its purpose isn't plain. In Rattle the contract often does
this work, and then no text is needed.

**Do**

```rattle
/// Where the first byte at or after `at` is that is no blank, or the text's length.
fn skip_blanks(text: &[u8], at: usize) -> usize
```

**Sources.** [Effective Dart, CONSIDER writing doc comments for private
APIs](https://dart.dev/effective-dart/documentation#consider-writing-doc-comments-for-private-apis)
[[42]](../SOURCES.md#ref-42); Google style guides ([C++: Function
Comments](https://google.github.io/styleguide/cppguide.html#Function_Comments), [Python: Functions and
Methods](https://google.github.io/styleguide/pyguide.html#s3.8.3-functions-and-methods)) [[41]](../SOURCES.md#ref-41).

<a id="doc-words-and-clause"></a>
### DOC-WORDS-AND-CLAUSE: Make the text and the clauses agree

**should** · check: review · standing: decision

The text and the clauses of a function say the same thing, and the text adds what the clauses leave out, such as "The text
itself is only tested". If a clause is as plain as a sentence, don't repeat it in words. Change both in one change.

**Why.** Nothing checks the text, so a promise that stands only there looks proved and isn't. Some guides want every
precondition in words too. Here the clause is already in the interface, and a second copy is one more thing to go stale.

**Do**

```rattle
/// Writes the token's text into `out`, and returns its length.
///
/// `None` means that it doesn't fit. The clause gives only the bound: that the text is right is
/// tested.
pub fn write(secret: &[u8; 32], out: &mut [u8]) -> Option<usize>
    ensures { elim result [ Some n ↦ n ≤ length out.new | None ↦ ⊤ ] }
```

**Don't**

```rattle
/// Always writes the token's text into `out`.
pub fn write(secret: &[u8; 32], out: &mut [u8]) -> Option<usize>
    ensures { elim result [ Some n ↦ n ≤ length out.new | None ↦ ⊤ ] }
```

**Sources.** [Dafny, contributing to the standard
libraries](https://github.com/dafny-lang/dafny/blob/master/Source/DafnyStandardLibraries/CONTRIBUTING.md)
[[25]](../SOURCES.md#ref-25); Rattle threat model [[3]](../SOURCES.md#ref-3); segments-rs practice
[[8]](../SOURCES.md#ref-8). Also in: [Effective Dart, AVOID redundancy with the surrounding
context](https://dart.dev/effective-dart/documentation#avoid-redundancy-with-the-surrounding-context)
[[42]](../SOURCES.md#ref-42); [Google style guides, Go: Parameters and
configuration](https://google.github.io/styleguide/go/best-practices#documentation-conventions-params)
[[41]](../SOURCES.md#ref-41); [Ruby Style Guide, Comment Upkeep](https://rubystyle.guide/#comment-upkeep)
[[40]](../SOURCES.md#ref-40). See also [CON-ALL-OUTCOMES](12-contracts.md#con-all-outcomes).

<a id="doc-proved-tested"></a>
### DOC-PROVED-TESTED: Say what is proved, what is tested, and what is neither

**must** · check: review · standing: practice

Write "proved" only of what a clause states and the build checks. Write "tested" of what tests check, and say with what. Say so
when something is neither. A crate whose contracts are only bounds says that in its `//!` text.

**Why.** "It never panics" and "it is correct" are different claims, and a passing build may mean only the first. A reader who
is told that a crate is proved will take it for the second.

**Do**

```rattle
//! Base32 text (RFC 4648 section 6), written and read.
//!
//! It is proved that no call panics and that a length never passes the end of `out`. Its contracts
//! are bounds; tests check the text against the examples of RFC 4648 section 10. That reading takes
//! the same time for every text is neither proved nor tested.
```

**Don't**

```rattle
//! A fully verified implementation of base32.
```

**Sources.** segments skill [[7]](../SOURCES.md#ref-7); Rattle threat model [[3]](../SOURCES.md#ref-3); segments-rs
practice [[8]](../SOURCES.md#ref-8).

<a id="doc-cost"></a>
### DOC-COST: Say when a call costs more than it looks

**should** · check: review · standing: decision

If a function's time or memory grows faster than its input, or if a short name such as `len` hides a loop, say so in
its `///` text.

**Why.** No clause speaks of time, and `#[total]` says only that the function ends. So a function that takes a minute
on a large input can be fully proved, and its text is the one place where a caller can learn it. Swift's guide asks
for the cost of a property that isn't constant, since readers take it for a stored value, and Google's guides ask for
a word on calls that are expensive.

**Do**

```rattle
/// How many pairs of items are equal. The time grows with the square of the length.
pub fn equal_pairs(items: &[u32]) -> usize
```

**Sources.** [Swift API Design Guidelines, General
Conventions](https://www.swift.org/documentation/api-design-guidelines/#general-conventions)
[[44]](../SOURCES.md#ref-44); Google style guides ([C++: Function
Comments](https://google.github.io/styleguide/cppguide.html#Function_Comments), [Go:
Getters](https://google.github.io/styleguide/go/decisions#getters)) [[41]](../SOURCES.md#ref-41). See also
[DOC-PROVED-TESTED](#doc-proved-tested).

<a id="doc-spec"></a>
### DOC-SPEC: Say in words what each spec means

**should** · check: review · standing: decision

Put a `--` comment above each `pub` definition in `specs/` that says in words what it means. Open `specs/Lib.antt` with what is
specified, by which standard, and what is proved against what is only tested.

**Why.** People check the specs, and AnTT doesn't: it only shows that the code meets them. With the meaning in words, a reader
can compare two statements and find the one that is wrong. In the segments-rs code about half of the public definitions
(2,162 of 4,260) have a comment.

**Do**

```antt
-- What the contracts of `deflate` and `inflate` say.

-- `stream` is a deflate stream for `content`, whatever follows it.
abbrev pub Deflates : (content stream : List ℕ) → Type 0
Deflates content stream = (rest : List ℕ) → inflate (stream ++ rest) ≡ some (content, rest)

-- Stored blocks for n bytes take no more bytes than this.
abbrev pub deflate_bound : ℕ → ℕ
deflate_bound n = n + 5 * (n / 65535 + 1)
```

**Exceptions.** A definition that only lists names or repeats a constant of the code.

**Sources.** [Mathlib, documentation](https://mathlib.org/contribute/doc.html) [[37]](../SOURCES.md#ref-37); [Lean,
documentation style](https://github.com/leanprover/lean4/blob/master/doc/style.md) [[38]](../SOURCES.md#ref-38);
Rattle guide [[1]](../SOURCES.md#ref-1); segments-rs practice [[8]](../SOURCES.md#ref-8). See also
[SPEC-LIB-OPENS](13-specs.md#spec-lib-opens).

<a id="doc-no-sections"></a>
### DOC-NO-SECTIONS: Use no headings in doc comments

**should** · check: review · standing: decision

Write doc comments as plain paragraphs, without `#` headings. A bold sentence may lead a part of a long `//!` text.

**Why.** Rust's guides ask for sections named Examples, Panics, Errors and Safety (C-EXAMPLE, C-FAILURE), because a Rust
signature can't say these things. Here each has a better place, which the build checks:

| Rust's section | Its place here |
|---|---|
| Examples | The example crate, which is proved and tested: [TEST-EXAMPLE](16-tests.md#test-example) |
| Panics | `#[total]`, `#[never_panics]` or `panics_only_if` |
| Errors | The `ensures`, and the sentence that says what an error means |
| Safety | The `requires`, and the caller's proof of it |

The segments-rs code has no heading in any doc comment. Google's guide for Python has [sections for arguments, results
and exceptions](https://google.github.io/styleguide/pyguide.html#s3.8.3-functions-and-methods), and [Comprehensive
Rust](https://google.github.io/comprehensive-rust/unsafe-rust/unsafe-traits.html) keeps `# Safety`. Effective Dart is
on this guide's side. Nobody checks a section.

**Do**

```rattle
/// The value less 1.
pub fn checked(n: u8) -> u8
    panics_only_if { n ≡ 0 }
```

**Don't**

```rattle
/// Subtracts 1 from the value.
///
/// # Panics
///
/// Panics if the value is 0.
pub fn checked(n: u8) -> u8
```

**Sources.** Rust API Guidelines
([C-EXAMPLE](https://rust-lang.github.io/api-guidelines/documentation.html#c-example),
[C-FAILURE](https://rust-lang.github.io/api-guidelines/documentation.html#c-failure)) [[10]](../SOURCES.md#ref-10);
Rattle reference [[2]](../SOURCES.md#ref-2); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: Effective Dart
([DO use prose to explain parameters, return values, and
exceptions](https://dart.dev/effective-dart/documentation#do-use-prose-to-explain-parameters-return-values-and-exceptions),
[AVOID using markdown excessively](https://dart.dev/effective-dart/documentation#avoid-using-markdown-excessively))
[[42]](../SOURCES.md#ref-42); [Google style guides, Go:
Commentary](https://google.github.io/styleguide/go/decisions#commentary) [[41]](../SOURCES.md#ref-41).

## Comments in code and proofs

<a id="doc-why"></a>
### DOC-WHY: Say why, above the code

**should** · check: review · standing: practice

A comment inside a function says why, in full sentences, on the line above the code. Say what a reader can't see there: the
invariant that the code relies on, the standard's rule, the reason for an odd order or bound.

**Why.** What the code does can be read from the code, and that part of a comment goes stale first. A comment on a
line of its own keeps its place when the line below is changed or formatted. Google's guides for
[Go](https://google.github.io/styleguide/go/decisions#comment-sentences) and
[Python](https://google.github.io/styleguide/pyguide.html#s3.8.5-block-and-inline-comments) allow a short remark at
the line's end.

**Do**

```rattle
// A write may take only some of the bytes, so go on with the rest.
while bytes.len() > 0 {
    let written = io::write(OUTPUT, bytes)?;
    bytes = bytes.split_at(written).1;
}
```

**Don't**

```rattle
while bytes.len() > 0 { // loop while there are bytes
```

**Sources.** [Rust Style Guide, Comments](https://doc.rust-lang.org/nightly/style-guide/index.html#comments)
[[9]](../SOURCES.md#ref-9); [Rust documentation, compiler developer guide:
Conventions](https://rustc-dev-guide.rust-lang.org/conventions.html) [[11]](../SOURCES.md#ref-11); [Agda standard
library, style guide](https://github.com/agda/agda-stdlib/blob/master/doc/style-guide.md)
[[34]](../SOURCES.md#ref-34); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: Ruby Style Guide ([Rationale
Comments](https://rubystyle.guide/#rationale-comments), [No Superfluous
Comments](https://rubystyle.guide/#no-superfluous-comments)) [[40]](../SOURCES.md#ref-40); Google style guides ([C++:
Implementation Comments](https://google.github.io/styleguide/cppguide.html#Implementation_Comments), [Go: Why is the
code doing what it does?](https://google.github.io/styleguide/go/guide#clarity-rationale), [Shell: Implementation
Comments](https://google.github.io/styleguide/shellguide.html#s4.3-implementation-comments))
[[41]](../SOURCES.md#ref-41); [TigerStyle](https://github.com/tigerbeetle/tigerbeetle/blob/main/docs/TIGER_STYLE.md)
[[15]](../SOURCES.md#ref-15).

<a id="doc-mark-the-odd"></a>
### DOC-MARK-THE-ODD: Point at a line that differs by one sign

**should** · check: review · standing: decision

Where a line differs by one sign from what a reader expects, such as `<=` for `<` or `==` for `!=`, put a comment
above it that names the difference.

**Why.** Readers see the usual form and not the sign, and the next one "corrects" it. Google's guide for Go asks for
such a comment above a test for success where nearly all others test for failure. In Rattle a wrong correction opens a
goal only if a clause depends on the sign, so the comment still has work to do.

**Do**

```rattle
// `<=`, not `<`: an empty rest is a rest.
if at <= text.len() {
    return Some(&text[at..]);
}
```

**Sources.** Google style guides ([Go: Signal
boosting](https://google.github.io/styleguide/go/best-practices#signal-boost), [C++: Goals of the Style
Guide](https://google.github.io/styleguide/cppguide.html#Goals)) [[41]](../SOURCES.md#ref-41).

<a id="doc-fix-the-code"></a>
### DOC-FIX-THE-CODE: Change a name instead of explaining it

**should** · check: review · standing: decision

If a comment has to explain what a name means or what a tangle does, change the name or the code. Keep comments for
reasons.

**Why.** The comment stands in one place and the name in many, so most readers meet the name without its explanation.
Ruby's guide has this as "refactor, don't comment", and Google's guide for C++ prefers a clear name to a comment on an
unclear one. In Rattle the name also goes into the goals and the proofs, where no comment follows it.

**Do**

```rattle
let indent = skip_blanks(text, 0);
```

**Don't**

```rattle
// n is where the text starts after its blanks.
let n = skip_blanks(text, 0);
```

**Sources.** [Ruby Style Guide, Refactor, Don’t Comment](https://rubystyle.guide/#refactor-dont-comment)
[[40]](../SOURCES.md#ref-40); [Google style guides, C++:
Comments](https://google.github.io/styleguide/cppguide.html#Comments) [[41]](../SOURCES.md#ref-41).

<a id="doc-cite"></a>
### DOC-CITE: Cite a standard by number and section

**should** · check: review · standing: decision

Cite a standard in one form, its number and then the word "section": `RFC 9110 section 5.1`, `FIPS 186-5 section 6.4`,
`NIST SP 800-38D section 7`. Once a comment has named the standard, `section 5.1` alone will do.

**Why.** A reader has to find the sentence, and a search has to find every place that rests on it. In the segments-rs code 594
of about 615 citations of an RFC's section have this form. The others are `RFC 1951, 3.2.7`, which upstream writes too,
`RFC 9580, section 6.1` and one with `§`.

**Do**

```rattle
/// The register after these bytes, by the definition in RFC 1952 section 8.
```

**Don't**

```rattle
/// The register after these bytes, see the gzip RFC (§8).
```

**Exceptions.** An algorithm or a table that has a number of its own is cited by that: `FIPS 203 algorithm 7`.

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8); [agda/cubical,
contributing](https://github.com/agda/cubical/blob/master/CONTRIBUTING.md) [[35]](../SOURCES.md#ref-35).

<a id="doc-unsafe"></a>
### DOC-UNSAFE: Give each `unsafe` block its reason

**should** · check: review · standing: decision

Put a comment above each `unsafe` block that says why it is sound, or keep the block in one small function whose contract says
so. Name the fact that it rests on.

**Why.** The proof shows that the block is safe, but not to a reader, who sees only that the borrow checker was put
aside. In an unproved build nothing else speaks for it. Rust's own library has such a comment on every block. Outside
one crate about shared memory, the only `unsafe` in the segments-rs code is the call that closes a file descriptor, in
26 crates, and none has a comment. Rust's library and Fuchsia's guide start the comment with the fixed word `SAFETY:`.
This guide asks for the reason and leaves its form open.

**Do**

```rattle
pub unsafe fn byte_at(bytes: &[u8], index: usize) -> u8
    requires { index < length bytes.now }
    ensures { get_elem? bytes.now index ≡ Some result }
{
    // The `requires` puts `index` inside the slice, so this reads one of its bytes.
    unsafe { *bytes.as_ptr().add(index) }
}
```

**Sources.** [Rust documentation, library developer guide: Safety
comments](https://std-dev-guide.rust-lang.org/policy/safety-comments.html) [[11]](../SOURCES.md#ref-11); Clippy
([`undocumented_unsafe_blocks`](https://rust-lang.github.io/rust-clippy/master/index.html#undocumented_unsafe_blocks))
[[13]](../SOURCES.md#ref-13); Rattle guide [[1]](../SOURCES.md#ref-1); segments-rs practice
[[8]](../SOURCES.md#ref-8). Also in: [Fuchsia Rust guidance, Every unsafe block has an accompanying
justification](https://fuchsia.dev/fuchsia-src/development/api/rust#every-unsafe-block-has-an-accompanying-justification)
[[17]](../SOURCES.md#ref-17); [Comprehensive Rust, Dereferencing Raw
Pointers](https://google.github.io/comprehensive-rust/unsafe-rust/dereferencing.html) [[16]](../SOURCES.md#ref-16).

<a id="doc-proof"></a>
### DOC-PROOF: Comment a proof only for its idea

**may** · check: review · standing: practice

Give a proof a comment where its idea isn't obvious: one line that says the idea, such as "By induction on the list; the step is
`append_assoc`". Leave the steps to the code.

**Why.** AnTT checks the steps, so nobody has to follow them. But somebody will have to repair the proof when the code changes,
and the idea is what survives the change.

**Do**

```antt
-- By induction on the first list. `append_assoc` moves the step's item to the front.
pub below-append :
    (limit : ℕ) (xs ys : List ℕ) → below limit (xs ++ ys) ≡ below limit xs ++ below limit ys
below-append _ [] _ = refl
below-append limit (x ∷ xs) ys = grind (append_assoc, below-append limit xs ys)
```

**Sources.** [Mathlib, style](https://mathlib.org/contribute/style.html) [[37]](../SOURCES.md#ref-37); segments-rs
practice [[8]](../SOURCES.md#ref-8).

<a id="doc-no-leftovers"></a>
### DOC-NO-LEFTOVERS: Commit no leftovers

**must** · check: tool · standing: practice

Commit no code that is commented out, no `/* */` comments, and no note of open work that names nothing. Write open
work where the project keeps it, and what the crate can't do yet in its `//!` text. A line that is known to fall short
may carry a mark, in the one form that [DOC-TODO-ID](#doc-todo-id) gives.

**Why.** A note that names nothing has no owner, and a reader can't tell whether it still holds. Old code is in the
history. `/* */` hides whole blocks, so a reader of one line can't see that it is dead. The segments-rs code has none
of the three. Google's guide for C++ and Go's allow block comments.

**Do**

```sh
# Finds the block comments, and the marks that aren't in the form. Code that is commented out takes a reader.
grep -rnE --include='*.rt' --include='*.antt' '^ *(//|--).*(TODO|FIXME)|^ */\*' . |
    grep -vE ':[0-9]+: *(//|--) TODO\([^() ]+\): [^ ]'
```

**Don't**

```rattle
// TODO: handle longer keys
// let key = shorten(key);
```

**Sources.** [Rust Style Guide, Comments](https://doc.rust-lang.org/nightly/style-guide/index.html#comments)
[[9]](../SOURCES.md#ref-9); [Rust documentation, compiler developer guide:
Conventions](https://rustc-dev-guide.rust-lang.org/conventions.html) [[11]](../SOURCES.md#ref-11); segments-rs
practice [[8]](../SOURCES.md#ref-8). Also in: [Ruby Style Guide, RD (Block)
Comments](https://rubystyle.guide/#no-block-comments) [[40]](../SOURCES.md#ref-40).

<a id="doc-todo-id"></a>
### DOC-TODO-ID: Give every `TODO` an identifier

**must** · check: tool · standing: decision

Write a mark of open work only as `// TODO(ID): text`, where `ID` is a rule, an issue, or an identifier that the
project lists. The word is always `TODO`, the brackets are never left out, and the mark stands on the line above what
it is about.

| `ID` | Written as | The mark says |
|---|---|---|
| A rule of this guide or of the project | Its name: `NUM-READABLE` | This line doesn't do yet what the rule asks |
| An issue | `#412`, or `owner/name#412` for another repository | This line is part of that issue's work |
| An identifier from the project's list | As the list has it: `OPENPGP-V6` | This line belongs to that piece of work |

- The project's list is one file in the repository. For each identifier it says what the work is and where it is
  written down. An identifier that is no rule, no issue and not on the list names nothing.
- The identifier has no space and no bracket in it, so one pattern finds every mark.
- After the colon come a few words on what this line lacks. A rule may fix those words, as
  [NUM-READABLE](08-numbers.md#num-readable) does with `maybe` and the written form.
- The mark is a plain comment, `//` in Rattle and `--` in AnTT. `///` and `//!` text is published with the item, and a
  mark is for the people who work on the code.
- A person's name is no identifier.
- The change that does the work takes the mark out. An issue isn't closed, and an entry isn't taken off the list,
  while a mark still names it.

**Why.** A mark with an identifier belongs to a group. One search counts each group, somebody can take a group and
work it down, and the counts are a measure of the code that a project can watch. A mark that names nothing has no
owner: nobody can tell what it waits for, or whether it still holds.

The mark and the place that it names do different work. The rule, the issue or the list says what is to be done, and
when it is done. The mark says where. Without it, a reader of the line doesn't learn that the line is known to fall
short, and a reader of the issue has to find the lines again.

The sources split here. Ruby's guide has [five words](https://rubystyle.guide/#annotate-keywords), one for each kind
of work, and no identifier. Google's wants a [`TODO` with a link to its
issue](https://google.github.io/styleguide/cppguide.html#TODO_Comments). This guide takes one word, since the
identifier says the kind of work better than a second word can. It takes a rule's name beside an issue, since a line
that doesn't meet a rule yet needs no issue to say what is missing. A person's name groups the marks by who wrote the
line, and that person may be gone when somebody acts on them.

A mark doesn't make a line right. A line that names a `must` rule still breaks it, unless the rule gives the mark as
one of its own ways, as NUM-READABLE does. Whether such a line may land is for the reviewer. The mark makes sure that
the line is seen and counted.

**Do**

```rattle
// TODO(NUM-READABLE): maybe 2026-12-27 00:00:00 UTC
pub const WRITTEN_AFTER: u64 = 1_798_329_600;

// TODO(#412): takes keys of up to 64 bytes only
pub const KEY_MOST: usize = 64;
```

A project's list, in a file that its README names:

```text
| Identifier | The work | Written down in |
|---|---|---|
| OPENPGP-V6 | Keys and signatures of version 6 | plans/openpgp.md |
```

```sh
# Every mark that isn't in the form. No output means that the form holds everywhere.
grep -rnE --include='*.rt' --include='*.antt' '(//|--).*(TODO|FIXME)' . |
    grep -vE ':[0-9]+: *(//|--) TODO\([^() ]+\): [^ ]'

# The marks by identifier, the largest group first. A reviewer checks that each identifier exists.
grep -rhoE --include='*.rt' --include='*.antt' '(//|--) TODO\([^() ]+\): ' . |
    sed -E 's/.*TODO\(([^)]*)\).*/\1/' | sort | uniq -c | sort -rn
```

**Don't**

```rattle
// The build accepts all five: no identifier, another word, a person, no colon, and a mark in an item's own text.
// The first search finds four of them. The person's name takes a reviewer.
// TODO: handle longer keys
// FIXME(#412): longer keys
// TODO(maria): ask about longer keys
// TODO(#412) longer keys
/// TODO(#412): takes keys of up to 64 bytes only
pub const KEY_MOST: usize = 64;
```

**Sources.** [Google style guides, C++: TODO
Comments](https://google.github.io/styleguide/cppguide.html#TODO_Comments) [[41]](../SOURCES.md#ref-41); segments-rs
practice [[8]](../SOURCES.md#ref-8).

<a id="doc-generated"></a>
### DOC-GENERATED: Mark generated files

**should** · check: review · standing: practice

A generated file says in its first lines what made it, from what, and that it isn't edited by hand.

**Why.** An edit by hand is lost at the next run. And a reviewer needs to know to read the generator and its source instead of
10,000 lines of tables.

**Do**

```rattle
// Generated by make_tables.py from the code tables of RFC 7541 appendix B. Do not edit.
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8); Rattle reference [[2]](../SOURCES.md#ref-2).

<a id="doc-text-style"></a>
### DOC-TEXT-STYLE: Write plain, short sentences

**should** · check: review · standing: practice

Write full sentences in plain words, one idea in each. Contractions are fine. Use American spelling, and no jokes that need
context. Put code in a doc comment in a fence marked `rattle` or `antt`, and names in backquotes.

**Why.** Many readers aren't native speakers, and some are programs. A fence without a language isn't highlighted, and a tool
that collects examples can't tell code from output. In the segments-rs code only 39 of 228 fence lines name a language.

**Do**

```rattle
/// Where the last item that equals `key` is, or `None` if there isn't one.
```

**Don't**

```rattle
/// Performs the localization of the final matching element, blazingly fast!
```

**Sources.** [Rust documentation, library developer guide: How to write
documentation](https://std-dev-guide.rust-lang.org/development/how-to-write-documentation.html)
[[11]](../SOURCES.md#ref-11); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: Effective Dart ([DO format
comments like sentences](https://dart.dev/effective-dart/documentation#do-format-comments-like-sentences), [PREFER
brevity](https://dart.dev/effective-dart/documentation#prefer-brevity), [PREFER backtick fences for code
blocks](https://dart.dev/effective-dart/documentation#prefer-backtick-fences-for-code-blocks))
[[42]](../SOURCES.md#ref-42); [Ruby Style Guide, English Syntax](https://rubystyle.guide/#english-syntax)
[[40]](../SOURCES.md#ref-40); Google style guides ([C++: Punctuation, Spelling, and
Grammar](https://google.github.io/styleguide/cppguide.html#Punctuation_Spelling_and_Grammar), [Go: Comment
sentences](https://google.github.io/styleguide/go/decisions#comment-sentences)) [[41]](../SOURCES.md#ref-41); [Fuchsia
CLI guidelines, Writing errors](https://fuchsia.dev/fuchsia-src/development/api/cli#writing_errors)
[[56]](../SOURCES.md#ref-56). See also [NAME-SPELLING](04-names.md#name-spelling).

## Commands in documents

<a id="doc-placeholders"></a>
### DOC-PLACEHOLDERS: Explain each placeholder of a command

**should** · check: review · standing: decision

Write a placeholder in capitals and name it for the thing that it stands for: `KEY_FILE`, never `YOUR_FILE` or `xxx`.
Say after the command what each one stands for, in the command's order.

**Why.** A reader has to see which parts to replace, and by what. A name such as `FILE` alone leaves open which file
is meant, and "your" adds nothing. Google's documentation style asks for the explanation at the first use, in the
order of the command, and for names without "my" and "your".

**Do**

```sh
bazel run //PACKAGE:NAME.dev -- --only PREFIX
```

```text
PACKAGE is the crate's folder, NAME the crate's name, and PREFIX the start of the names of the functions to check.
```

**Exceptions.** A placeholder that the same page has explained isn't explained again.

**Sources.** Google documentation style guide ([Explain
placeholders](https://developers.google.com/style/placeholders#explain-placeholders), [Placeholder
text](https://developers.google.com/style/placeholders#placeholder-text)) [[57]](../SOURCES.md#ref-57).

<a id="doc-command-runs-as-shown"></a>
### DOC-COMMAND-RUNS-AS-SHOWN: Show commands that run as they stand

**should** · check: review · standing: decision

A command in a document runs as it is written, once its placeholders are filled in. It has no prompt, no brackets
around optional parts, no bar for "or" and no `...`. Its output stands in a block of its own.

**Why.** People and agents copy commands whole. A shell takes `|` for a pipe and `[` for a pattern, so notation from a
manual fails there, or does something else. Google's documentation style has the rule for commands that are meant to
be copied. Optional parts belong in the program's help, where nobody copies them.

**Do**

```sh
antt fmt --check specs/Lib.antt
```

**Don't**

```text
$ antt fmt [--check] FILE...
```

**Exceptions.** A line that shows a command's usage and isn't meant to be copied, as in a program's help.

**Sources.** Google documentation style guide ([Optional arguments in click-to-copy
commands](https://developers.google.com/style/code-syntax#click-to-copy-commands), [Command
prompt](https://developers.google.com/style/code-syntax#prompt), [Output from
commands](https://developers.google.com/style/code-syntax#output)) [[57]](../SOURCES.md#ref-57). See also
[DOC-PLACEHOLDERS](#doc-placeholders).
