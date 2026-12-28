<!-- SPDX-FileCopyrightText: 2026 Andrii Co. -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Names

Three alphabets meet in a crate: Rust's in the code, AnTT's library's in `specs/` and `proofs/`, and the names that the
compiler generates. A name crosses between them. A function `count_above` becomes `count_above-given` in
`proofs/Invariants.antt`, and its clause `sorted` becomes the goal `count_above-returns-clause-sorted-goal`. So the rules keep
each alphabet's own convention and say how they join. A good name also saves a search: a reader who guesses it finds the
thing.

Counts of "the segments-rs code" are from December 2026.

## Case and files

<a id="name-case"></a>
### NAME-CASE: Case names as Rust does

**must** · check: review · standing: practice

In `.rt` files, write types, traits and enum variants in `UpperCamelCase`, functions, methods, variables, modules and clause
names in `snake_case`, and constants and statics in `SCREAMING_SNAKE_CASE`. An acronym is cased as one word: `Ipv4`, `Hmac`,
`Http2`.

**Why.** The case says what a name is before its definition is read. AnTT's library follows the same rule for types
and functions, and cases acronyms the same way, so a type keeps its spelling in a contract. Others differ in two
points. Ruby's, Swift's and [Google's Go](https://google.github.io/styleguide/go/decisions#initialisms) guides keep an
acronym in one case (`HTTP`), and [Effective
Dart](https://dart.dev/effective-dart/style#prefer-using-lowercamelcase-for-constant-names) writes constants like
variables. Rust's library decides both here, since its names stand beside ours.

**Do**

```rattle
pub struct HmacKey {
    block: [u8; 64],
}

const BLOCK_LEN: usize = 64;
```

**Don't**

```rattle
// Accepted by the compiler, but against the convention.
pub struct HMAC_Key {
    Block: [u8; 64],
}
```

**Exceptions.** In a `.proto` file the values of an enum are in capitals with underscores, as
[AIP-126](https://google.aip.dev/126#guidance) says. That file follows protobuf's rules, and the Rattle code for it
follows this one.

**Sources.** Rust API Guidelines ([C-CASE](https://rust-lang.github.io/api-guidelines/naming.html#c-case))
[[10]](../SOURCES.md#ref-10); [Rust Style Guide, Other style
advice](https://doc.rust-lang.org/nightly/style-guide/advice.html) [[9]](../SOURCES.md#ref-9); AnTT primer
[[6]](../SOURCES.md#ref-6); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: [ANSSI Rust guide,
LANG-NAMING](https://anssi-fr.github.io/rust-guide/naming.html#LANG-NAMING) [[24]](../SOURCES.md#ref-24); Google style
guides ([Python: Guidelines derived from Guido’s
Recommendations](https://google.github.io/styleguide/pyguide.html#s3.16.4-guidelines-derived-from-guidos-recommendations),
[C++: Choosing Names](https://google.github.io/styleguide/cppguide.html#General_Naming_Rules))
[[41]](../SOURCES.md#ref-41); Ruby Style Guide ([Snake Case for Symbols, Methods and
Variables](https://rubystyle.guide/#snake-case-symbols-methods-vars), [CapitalCase for Classes and
Modules](https://rubystyle.guide/#camelcase-classes), [Screaming Snake Case for
Constants](https://rubystyle.guide/#screaming-snake-case)) [[40]](../SOURCES.md#ref-40); Effective Dart ([DO name
types using UpperCamelCase](https://dart.dev/effective-dart/style#do-name-types-using-uppercamelcase), [DO capitalize
acronyms and abbreviations longer than two letters like
words](https://dart.dev/effective-dart/style#do-capitalize-acronyms-and-abbreviations-longer-than-two-letters-like-words))
[[42]](../SOURCES.md#ref-42).

<a id="name-crate"></a>
### NAME-CRATE: Give a crate one plain lower-case name

**must** · check: build · standing: practice

A crate's name is lower case, with `_` between words. It is an identifier and no keyword, so it has no `-`, and it has no
dot, which starts a variant such as `.o3`. The name says what the crate is without its folder.

**Why.** The name is in every import and in every path of its proofs, and two crates of one name can't be in one
program. A reader of `use record::Reader;` can't see which protocol's records are meant. The build checks the form,
and a reader the sense. All 478 crates of the segments-rs code have this form. Go wants [one word with nothing
between](https://go.dev/doc/effective_go#package-names), and lets two packages share a name, as an import can rename
one. A path in a proof has the crate's real name, so here the name has to be clear and its own.

**Do**

```starlark
rattle_library(name = "ring_buffer", deps = ["@rattle//library/std"])
```

**Don't**

```starlark
# Refused: not an identifier.
rattle_library(name = "ring-buffer", deps = ["@rattle//library/std"])

# Accepted, but a record of what?
rattle_library(name = "record", deps = ["@rattle//library/std"])
```

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in:
Google style guides ([Go: Util packages](https://google.github.io/styleguide/go/best-practices#util-packages), [C++:
File Names](https://google.github.io/styleguide/cppguide.html#File_Names)) [[41]](../SOURCES.md#ref-41).

<a id="name-files"></a>
### NAME-FILES: Name files as their modules

**must** · check: build · standing: practice

A `.rt` file is lower case, one word where that is enough (`reader.rt`). An `.antt` file is in `CamelCase`
(`Reading.antt`). A folder that holds a crate is lower case, with `_` between words.

**Why.** A file's name is its module's name, in both languages, so the name in the `mod` line and the file's have to agree to
the letter. The case then follows from each language's rule for modules. In the segments-rs code 1,125 of 1,168 `.rt` files
and 2,114 of 2,141 `.antt` files are one word.

**Do**

```text
ring_buffer/src/reader.rt        mod reader;
ring_buffer/proofs/Reader.antt   pub mod Reader
```

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2); AnTT primer [[6]](../SOURCES.md#ref-6); segments-rs practice
[[8]](../SOURCES.md#ref-8). Also in: Ruby Style Guide ([Snake Case for
Files](https://rubystyle.guide/#snake-case-files), [Snake Case for
Directories](https://rubystyle.guide/#snake-case-dirs), [One Class per
File](https://rubystyle.guide/#one-class-per-file)) [[40]](../SOURCES.md#ref-40); [Effective Dart, DO name packages,
directories, and source files using
lowercase_with_underscores](https://dart.dev/effective-dart/style#do-name-packages-and-file-system-entities-using-lowercase-with-underscores)
[[42]](../SOURCES.md#ref-42); [Google style guides, Shell: Source
Filenames](https://google.github.io/styleguide/shellguide.html#s7.4-source-filenames) [[41]](../SOURCES.md#ref-41);
[Mathlib, naming](https://mathlib.org/contribute/naming.html) [[37]](../SOURCES.md#ref-37).

## Words

<a id="name-words"></a>
### NAME-WORDS: Use whole words

**should** · check: review · standing: decision

Write `message`, `value`, `address`, `request`, `buffer`, `index`. Use a short form only where the standard library has it:
`len`, `min`, `max`, `iter`, `cmp`, `abs`, `ptr`, `str`, `io`, and `mut` as an ending. Use one word for one thing within a
crate.

**Why.** A short form has to be learned, and two forms of one word look like two things. The segments-rs code mixes
them: `msg` 1,152 times beside `message` 807 times, `val` 101 beside `value` 2,406, `addr` 34 beside `address` 316,
and `idx`, `index`, `pos`, `offset` and `at` for a place. The other side is real: [Google's
AIP-140](https://google.aip.dev/140#abbreviations) prefers forms that every developer knows, such as `config`, `id`
and `info`, [Microsoft's
M-SHORT-NAMES](https://github.com/microsoft/rust-guidelines/blob/main/src/guidelines/universal/M-SHORT-NAMES.md) likes
the usual abbreviations, and Go gives a receiver [one or two
letters](https://google.github.io/styleguide/go/decisions#receiver-names). What every developer knows is a matter of
opinion, and the standard library's list isn't.

**Do**

```rattle
pub fn find_header(message: &[u8], name: &[u8]) -> Option<usize>
```

**Don't**

```rattle
pub fn find_hdr(msg: &[u8], nm: &[u8]) -> Option<usize>
```

**Exceptions.** `i`, `j` and `n` in a loop or a formula, and the names that a standard gives its own values, such as `a` to
`h` in SHA-256.

**Sources.** [agda-unimath, coding style](https://github.com/UniMath/agda-unimath/blob/master/docs/CODINGSTYLE.md)
[[36]](../SOURCES.md#ref-36); Rattle guide [[1]](../SOURCES.md#ref-1); segments-rs practice
[[8]](../SOURCES.md#ref-8). Also in: Effective Dart ([AVOID
abbreviations](https://dart.dev/effective-dart/design#avoid-abbreviations), [DO use terms
consistently](https://dart.dev/effective-dart/design#do-use-terms-consistently)) [[42]](../SOURCES.md#ref-42); Google
style guides ([C++: Choosing Names](https://google.github.io/styleguide/cppguide.html#General_Naming_Rules), [Python:
Naming](https://google.github.io/styleguide/pyguide.html#s3.16-naming), [Python: Mathematical
Notation](https://google.github.io/styleguide/pyguide.html#math-notation)) [[41]](../SOURCES.md#ref-41); [Swift API
Design Guidelines, Use Terminology
Well](https://www.swift.org/documentation/api-design-guidelines/#use-terminology-well) [[44]](../SOURCES.md#ref-44);
[TigerStyle](https://github.com/tigerbeetle/tigerbeetle/blob/main/docs/TIGER_STYLE.md) [[15]](../SOURCES.md#ref-15);
[Fuchsia CLI guidelines, Brevity](https://fuchsia.dev/fuchsia-src/development/api/cli#brevity)
[[56]](../SOURCES.md#ref-56).

<a id="name-scope"></a>
### NAME-SCOPE: Let a name say more the farther it is seen

**should** · check: review · standing: decision

Use a letter for what lives a few lines, a word for what lives through a function, and a full phrase for a `pub` item.
Count a variable that a proof cites as seen from afar.

**Why.** Next to its declaration a short name is explained by what stands around it. A name that is read in another
file has only itself. Google's guides for C++, Python and Go tie a name's length to its scope in this way. In Rattle
some local names go farther than they look: a variable of a loop is `now.x` in the invariant, and the loop's own name,
such as `loop-x`, stands in the proofs.

**Do**

```text
i, x              an index or an item, in a loop of a few lines
indent            a value that is used through the function
skip_blanks       a function that the crate uses
read_port         a function that other crates call
```

**Sources.** Google style guides ([C++: Choosing
Names](https://google.github.io/styleguide/cppguide.html#General_Naming_Rules), [Go: Variable
names](https://google.github.io/styleguide/go/decisions#variable-names), [Python: Names to
Avoid](https://google.github.io/styleguide/pyguide.html#s3.16.1-names-to-avoid)) [[41]](../SOURCES.md#ref-41). Also
in: [Effective Go, Code Review Comments: Variable Names](https://go.dev/wiki/CodeReviewComments#variable-names)
[[43]](../SOURCES.md#ref-43). See also [NAME-LOOP-LABEL](#name-loop-label).

<a id="name-role-not-type"></a>
### NAME-ROLE-NOT-TYPE: Name a value for its role, not its type

**should** · check: review · standing: decision

Name a value for what it is there for, and leave its type out: `users`, not `user_vec`. Where one thing is there in
two forms, tell them apart by the form: `port_text` and `port`.

**Why.** The signature already gives the type, so a name that repeats it leaves the reader's question open: which
bytes are these? Swift's and Google's guides both ask for the role. A clause gains most from it, since there a slice,
an array and a `Vec` are all lists of numbers, and only the names tell two of them apart.

**Do**

```rattle
/// Reads the port in `port_text`, or gives `None` if it isn't one.
pub fn read_port(port_text: &[u8]) -> Option<u16>
```

**Don't**

```rattle
pub fn read_port(slice: &[u8]) -> Option<u16>
```

**Sources.** [Swift API Design Guidelines, Promote Clear
Usage](https://www.swift.org/documentation/api-design-guidelines/#promote-clear-usage) [[44]](../SOURCES.md#ref-44);
Google style guides ([Go: Variable name vs.
type](https://google.github.io/styleguide/go/decisions#repetitive-with-type), [Python: Names to
Avoid](https://google.github.io/styleguide/pyguide.html#s3.16.1-names-to-avoid)) [[41]](../SOURCES.md#ref-41).

<a id="name-no-repeat"></a>
### NAME-NO-REPEAT: Leave the crate's and the type's name out of an item's own

**should** · check: review · standing: decision

Don't repeat in an item's name what stands beside it at each use: the crate, the module, the type of a method, or the
arguments.

**Why.** A caller writes `ring_buffer::new` and reads both parts, so `ring_buffer::new_ring_buffer` says everything
twice. Go's, Dart's and Swift's guides all have this rule. In Rattle the repetition comes back in the proofs, since
the compiler puts the module or the type in front of a function's name itself: a method `len` of `Ring` is
`impl-Ring-len` there.

**Do**

```text
ring_buffer::new
ring.len()               impl-Ring-len in the proofs
```

**Don't**

```text
ring_buffer::new_ring_buffer
ring.ring_len()          impl-Ring-ring_len in the proofs
```

**Exceptions.** An item that callers import by its bare name may need the longer one, if the short name says nothing
alone.

**Sources.** Google style guides ([Go: Package vs. exported symbol
name](https://google.github.io/styleguide/go/decisions#repetitive-with-package), [Go: Avoid
repetition](https://google.github.io/styleguide/go/best-practices#function-name-repetition))
[[41]](../SOURCES.md#ref-41); [Effective Go, Package names](https://go.dev/doc/effective_go#package-names)
[[43]](../SOURCES.md#ref-43); [Effective Dart, AVOID describing the parameters in the function's or method's
name](https://dart.dev/effective-dart/design#avoid-describing-the-parameters-in-the-functions-or-methods-name)
[[42]](../SOURCES.md#ref-42); [Swift API Design Guidelines, Promote Clear
Usage](https://www.swift.org/documentation/api-design-guidelines/#promote-clear-usage) [[44]](../SOURCES.md#ref-44).
Also in: [Dafny, style guide](https://github.com/dafny-lang/dafny/blob/master/docs/StyleGuide/Style-Guide.md)
[[25]](../SOURCES.md#ref-25). See also [NAME-GENERATED](#name-generated).

<a id="name-known-meaning"></a>
### NAME-KNOWN-MEANING: Use a library name only for what it means there

**should** · check: review · standing: decision

Give an item a name of the standard library, such as `len`, `push`, `get` or `first`, only if it does what the
library's does. Don't give that meaning another name either.

**Why.** Readers bring the meaning of a known name with them and don't look it up. A `len` that counts what is still
free misleads each of them, and the build has no objection, since a proof is about the contract and not about the
name. Effective Go and Swift's guide have the rule for both directions: the known name for the known meaning, and no
new name for it.

**Do**

```rattle
/// How many more bytes fit.
pub fn room(&self) -> usize
```

**Don't**

```rattle
/// How many more bytes fit.
pub fn len(&self) -> usize
```

**Sources.** [Effective Go, Interface names](https://go.dev/doc/effective_go#interface-names)
[[43]](../SOURCES.md#ref-43); Swift API Design Guidelines ([General
Conventions](https://www.swift.org/documentation/api-design-guidelines/#general-conventions), [Use Terminology
Well](https://www.swift.org/documentation/api-design-guidelines/#use-terminology-well)) [[44]](../SOURCES.md#ref-44).

<a id="name-read-the-call"></a>
### NAME-READ-THE-CALL: Read a call and a clause before you settle on a name

**should** · check: review · standing: decision

Before you settle on a new public name, write one call that uses it and one clause that names it or its spec, and read
both. If one of them reads wrong, change the name.

**Why.** A name is declared once and read at each use, so the declaration is the wrong place to judge it. Swift's
guide puts clarity at the place of use before all else, and Effective Dart suggests writing some code that uses the
name. In Rattle a name is used in two languages, and what reads well in a call can be puzzling in a clause.

**Do**

```rattle
// The call:
let next = raised(level);
// The clause:
    ensures { level.new ≡ specs.raised level.old }
```

**Sources.** [Swift API Design Guidelines,
Fundamentals](https://www.swift.org/documentation/api-design-guidelines/#fundamentals) [[44]](../SOURCES.md#ref-44);
[Effective Dart, CONSIDER making the code read like a
sentence](https://dart.dev/effective-dart/design#consider-making-the-code-read-like-a-sentence)
[[42]](../SOURCES.md#ref-42). See also [PRIN-PROMISE-FIRST](01-principles.md#prin-promise-first).

<a id="name-spelling"></a>
### NAME-SPELLING: Spell the American way

**should** · check: review · standing: decision

Use American spelling in names and text: `normalize`, `center`, `color`.

**Why.** Rust's and AnTT's libraries do, so a guess at a name comes out right. One spelling also makes a search complete.

**Do**

```rattle
pub fn normalize(path: &[u8], out: &mut [u8]) -> Option<usize>
```

**Sources.** AnTT primer [[6]](../SOURCES.md#ref-6); Rust documentation [[11]](../SOURCES.md#ref-11); segments-rs
practice [[8]](../SOURCES.md#ref-8). Also in: Google AIPs ([AIP-140](https://google.aip.dev/140#guidance),
[AIP-190](https://google.aip.dev/190#guidance)) [[61]](../SOURCES.md#ref-61); [Fuchsia CLI guidelines,
Naming](https://fuchsia.dev/fuchsia-src/development/api/cli#naming) [[56]](../SOURCES.md#ref-56).

<a id="name-no-get"></a>
### NAME-NO-GET: Name a getter for what it gives

**should** · check: review · standing: practice

Name a getter `len` or `first`, without `get_`. A conversion is `as_..` if it is free and borrows, `to_..` if it costs
something, and `into_..` if it consumes. A constructor is `new`, `from_..` or `parse`.

**Why.** `get_` says nothing that the parentheses don't. The three prefixes tell a caller what a call costs and who owns the
result. In the segments-rs code 6 of 11,365 functions start with `get_`.

**Do**

```rattle
pub fn as_slice(&self) -> &[u8]
pub fn to_text(&self, out: &mut [u8]) -> Option<usize>
pub fn into_vec(self) -> Vec<u8>
```

**Exceptions.** A plain `get` that takes an index or a key and gives an `Option`, as a slice has.

**Sources.** Rust API Guidelines ([C-GETTER](https://rust-lang.github.io/api-guidelines/naming.html#c-getter),
[C-CONV](https://rust-lang.github.io/api-guidelines/naming.html#c-conv),
[C-CTOR](https://rust-lang.github.io/api-guidelines/predictability.html#c-ctor)) [[10]](../SOURCES.md#ref-10);
segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: [Ruby Style Guide, Accessor/Mutator Method
Names](https://rubystyle.guide/#accessor_mutator_method_names) [[40]](../SOURCES.md#ref-40); Effective Dart ([AVOID
starting a function or method name with
get](https://dart.dev/effective-dart/design#avoid-starting-a-function-or-method-name-with-get), [PREFER naming a
method
to\_\_\_()](https://dart.dev/effective-dart/design#prefer-naming-a-method-to___-if-it-copies-the-objects-state-to-a-new-object),
[PREFER naming a method
as\_\_\_()](https://dart.dev/effective-dart/design#prefer-naming-a-method-as___-if-it-returns-a-different-representation-backed-by-the-original-object))
[[42]](../SOURCES.md#ref-42); [Google style guides, Go:
Getters](https://google.github.io/styleguide/go/decisions#getters) [[41]](../SOURCES.md#ref-41); [Effective Go,
Getters](https://go.dev/doc/effective_go#Getters) [[43]](../SOURCES.md#ref-43).

<a id="name-act-or-value"></a>
### NAME-ACT-OR-VALUE: Name an act by a verb and a value by a noun

**should** · check: review · standing: decision

Name a function that changes a `&mut` argument by a verb that says what it does: `append`, `raise`. Name one that only
gives a value by what it gives: `space`, `raised`.

**Why.** A reader of a call then knows whether anything changed. Swift's, Go's and Dart's guides draw the same line.
In Rattle a function that only gives a value often has a spec of the same name, and there a noun is the only name that
makes sense: nothing happens in a formula.

**Do**

```rattle
pub fn append(items: &mut Vec<u32>, item: u32)
    ensures { items.new ≡ items.old ++ [ item ] }

pub fn space(used: usize, limit: usize) -> usize
    ensures { result ≡ limit - used }
```

**Exceptions.** A function that returns a `bool` asks a question: see [NAME-BOOL-IS-QUESTION](#name-bool-is-question).
Work that reads or searches may have the usual verb though it changes nothing: `find`, `parse`, `count_above`.

**Sources.** [Swift API Design Guidelines, Strive for Fluent
Usage](https://www.swift.org/documentation/api-design-guidelines/#strive-for-fluent-usage)
[[44]](../SOURCES.md#ref-44); [Google style guides, Go: Naming
conventions](https://google.github.io/styleguide/go/best-practices#function-name-conventions)
[[41]](../SOURCES.md#ref-41); [Effective Dart, PREFER an imperative verb phrase for a function or method whose main
purpose is a side
effect](https://dart.dev/effective-dart/design#prefer-an-imperative-verb-phrase-for-a-function-or-method-whose-main-purpose-is-a-side-effect)
[[42]](../SOURCES.md#ref-42).

<a id="name-pairs"></a>
### NAME-PAIRS: Name an operation in place and its copying twin as a pair

**should** · check: review · standing: decision

If a crate has an operation both in place and as a function that returns a new value, make the two names a pair, such
as `raise` and `raised`. Write one by means of the other, and state both by the same spec.

**Why.** The pair tells a reader that the two do the same and differ only in where the result goes. Swift's guide
forms the names in this way, and Ruby's asks that the copying method be written with the one that changes its object.
With one spec behind both, the kinship is proved and not only hinted at by the names.

**Do**

```rattle
pub fn raise(level: &mut u8)
    ensures { level.new ≡ specs.raised level.old }
{
    if *level < 255 {
        *level += 1;
    }
}

pub fn raised(level: u8) -> u8
    ensures { result ≡ specs.raised level }
{
    let mut next = level;
    raise(&mut next);
    next
}
```

**Sources.** [Swift API Design Guidelines, Strive for Fluent
Usage](https://www.swift.org/documentation/api-design-guidelines/#strive-for-fluent-usage)
[[44]](../SOURCES.md#ref-44); [Ruby Style Guide, Relationship between Safe and Dangerous
Methods](https://rubystyle.guide/#safe-because-unsafe) [[40]](../SOURCES.md#ref-40).

<a id="name-bool-is-question"></a>
### NAME-BOOL-IS-QUESTION: Name a `bool` function as a question

**should** · check: review · standing: decision

A function that returns `bool` answers a question, and its name asks it: `is_empty`, `has_room`, `starts_with`. A function
that acts and can fail returns an `Option` or a `Result`, not `true` for success.

**Why.** After `if append(..)` a reader can't tell whether `true` means "done" or "full", and a caller can drop the
answer without noticing. The segments-rs code does both: of 1,910 functions that return `bool`, 602 start with `is_`
or `has_`, and well over a hundred are verbs such as `append`, `write` and `put` that report success. Ruby's guide
[drops the `is_`](https://rubystyle.guide/#bool-methods-prefix), but there a `?` ends the name.
[AIP-140](https://google.aip.dev/140#booleans) drops it for fields (`disabled`), which this rule doesn't speak of.

**Do**

```rattle
pub fn is_empty(&self) -> bool
pub fn append(&mut self, item: u8) -> Option<()>
```

**Don't**

```rattle
/// Whether it fitted.
pub fn append(&mut self, item: u8) -> bool
```

**Sources.** Rust API Guidelines
([C-CUSTOM-TYPE](https://rust-lang.github.io/api-guidelines/type-safety.html#c-custom-type))
[[10]](../SOURCES.md#ref-10); Clippy
([`wrong_self_convention`](https://rust-lang.github.io/rust-clippy/master/index.html#wrong_self_convention))
[[13]](../SOURCES.md#ref-13); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: [Effective Dart, PREFER a
non-imperative verb phrase for a boolean property or
variable](https://dart.dev/effective-dart/design#prefer-a-non-imperative-verb-phrase-for-a-boolean-property-or-variable)
[[42]](../SOURCES.md#ref-42); [Swift API Design Guidelines, Strive for Fluent
Usage](https://www.swift.org/documentation/api-design-guidelines/#strive-for-fluent-usage)
[[44]](../SOURCES.md#ref-44). See also [ERR-RETURN](07-errors.md#err-return).

<a id="name-positive"></a>
### NAME-POSITIVE: Name a `bool` for what is the case

**should** · check: review · standing: decision

Name a `bool` for the case that holds when it is `true`, without a "not" or "no" in the name: `has_room`, not
`is_not_full`.

**Why.** The negated name has to be negated again at some call, and `!is_not_full(..)` takes a second look. Effective
Dart gives this reason. A clause makes it worse, since there the other case is written `≡ false`. The segments-rs code
has a few such names (`has_no_zero`, `is_no_number`).

**Do**

```rattle
if has_room(used, limit) {
```

**Don't**

```rattle
// Accepted, and read twice.
if !is_not_full(used, limit) {
```

**Exceptions.** A name that a standard gives, such as the time `not_before` of a certificate.

**Sources.** [Effective Dart, PREFER the "positive" name for a boolean property or
variable](https://dart.dev/effective-dart/design#prefer-the-positive-name-for-a-boolean-property-or-variable)
[[42]](../SOURCES.md#ref-42); segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="name-units"></a>
### NAME-UNITS: Put the unit in the name

**should** · check: review · standing: decision

A number with a unit has it at the end of its name, unless its type says it: `timeout_ms`, `age_seconds`, `length_bytes`.
Spell each unit one way: `_ms`, `_seconds`, `_bytes`, `_bits`.

**Why.** Neither the compiler nor a contract can see that seconds were passed for milliseconds, since both are a `ℕ`.
In the segments-rs code most names carry a unit, but seconds are `_secs` 14 times, `_seconds` 24 times, and at times
only a comment. [AIP-142](https://google.aip.dev/142#compatibility) writes milliseconds as `_millis`. This guide keeps
the shorter `_ms`, which the segments-rs code has.

**Do**

```rattle
pub fn wait(timeout_ms: u64) -> Option<u32>
```

**Don't**

```rattle
/// Waits up to `timeout` milliseconds.
pub fn wait(timeout: u64) -> Option<u32>
```

**Exceptions.** `len` alone counts items of what it is a method or an argument of.

**Sources.** Rust API Guidelines ([C-NEWTYPE](https://rust-lang.github.io/api-guidelines/type-safety.html#c-newtype))
[[10]](../SOURCES.md#ref-10); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in:
[TigerStyle](https://github.com/tigerbeetle/tigerbeetle/blob/main/docs/TIGER_STYLE.md) [[15]](../SOURCES.md#ref-15);
Google AIPs ([AIP-141](https://google.aip.dev/141#guidance), [AIP-142](https://google.aip.dev/142#compatibility))
[[61]](../SOURCES.md#ref-61).

<a id="name-count"></a>
### NAME-COUNT: End the name of a number of things in `_count`

**should** · check: review · standing: decision

Name a number of things for the thing, and then `_count`: `word_count`. Don't write `num_words` or `n_words`. The
length of a list or a slice stays `len`, or `_len` after the name of what is measured.

**Why.** The thing comes first, so names about words sort and search together, and the ending says what kind of number
it is, as a unit does. Google's rule for its interfaces has the same form and names the prefix as the one to avoid. In
the segments-rs code `_count` ends a name 934 times, and `num_` starts one 80 times.

**Do**

```rattle
pub fn table_len(word_count: usize, word_len: usize) -> Option<usize>
```

**Exceptions.** A function that does the counting starts with the verb: `count_above`.

**Sources.** Google AIPs ([AIP-141](https://google.aip.dev/141#guidance)) [[61]](../SOURCES.md#ref-61); segments-rs
practice [[8]](../SOURCES.md#ref-8). See also [NAME-UNITS](#name-units).

<a id="name-range"></a>
### NAME-RANGE: Say by the names whether the end belongs to the range

**should** · check: review · standing: decision

Call the ends of a range `start` and `end` if the end is the first place that no longer belongs to it, as in `a..b`,
and `first` and `last` if both belong to it. Prefer `start` and `end`. If a function takes a length instead of an end,
call it `len`.

**Why.** An end that is off by one is the usual mistake with ranges, and two numbers don't show which kind they are.
Google's rule for its interfaces ties the words to the meaning, and Effective Dart asks for the half-open form
everywhere. In that form one part's `end` is the next one's `start`, and `end - start` is the length. The slices of
Rattle's library work so too. In the segments-rs code 687 signatures have `start` and `end` side by side, and 22 a
start with a length.

**Do**

```rattle
/// The bytes from `start` on, up to but not including `end`.
pub fn part(text: &[u8], start: usize, end: usize) -> &[u8]
    requires { (start ≤ end) × (end ≤ length text.now) }
    ensures { length result.now ≡ end - start }

/// Whether `byte` is one of `first` to `last`, both included.
pub fn is_between(byte: u8, first: u8, last: u8) -> bool
    ensures { result ≡ leb first byte && leb byte last }
```

**Exceptions.** A range that can reach the largest value of its type, such as all of `u8`, has no `end` in that type,
so it takes `first` and `last`.

**Sources.** Google AIPs ([AIP-145](https://google.aip.dev/145#inclusive-or-exclusive-ranges))
[[61]](../SOURCES.md#ref-61); [Effective Dart, DO use inclusive start and exclusive end parameters to accept a
range](https://dart.dev/effective-dart/design#do-use-inclusive-start-and-exclusive-end-parameters-to-accept-a-range)
[[42]](../SOURCES.md#ref-42); segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="name-limits"></a>
### NAME-LIMITS: Name every limit

**should** · check: review · standing: practice

Make every limit a named constant whose name says which way it limits: the most that is allowed, or the least. Don't write
the number where it is used.

**Why.** A caller has to be able to read the limit, a contract to cite it (`types.LIMIT`), and a reviewer to find all places
that depend on it. A bare word such as `SIZE` doesn't say whether 64 itself is allowed. The segments-rs project has an ending
of its own for this: see [its chapter on crates](../segments/crates.md).

**Do**

```rattle
/// The most levels that lists may nest.
pub const DEPTH_MOST: usize = 64;
```

**Don't**

```rattle
if depth > 64 {
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8); Rattle guide [[1]](../SOURCES.md#ref-1). Also in: SEI
CERT
([DCL06-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/declarations-and-initialization-dcl/dcl06-c))
[[23]](../SOURCES.md#ref-23); Google style guides ([Go: Constant
names](https://google.github.io/styleguide/go/decisions#constant-names), [C++: Function Argument
Comments](https://google.github.io/styleguide/cppguide.html#Function_Argument_Comments)) [[41]](../SOURCES.md#ref-41).

<a id="name-numbers"></a>
### NAME-NUMBERS: Give a number that stands for something a name

**should** · check: review · standing: decision

A number that stands for something has a name: a descriptor, an exit status, a request code, a port, a default. Write
the number once, where the name is defined, and the name wherever it is used. A number that only counts needs none: 0
and 1 in arithmetic, an index, a length.

**Why.** `write_all(2, text)` is clear only to somebody who knows that 2 is standard error, and `return 2` doesn't say
whether 2 means a failure or a wrong command line. With a name, the meaning is written down once and a search finds
every use. A clause can cite the name too, as `types.STDERR`. A comment beside the number says the same thing less
well, since nothing ties it to the number, and the next line that uses the number has no comment. Rattle's own `cat`
names its two descriptors `INPUT` and `OUTPUT`, and writes its two statuses as numbers. This guide names both.

**Do**

```rattle
/// The descriptor of standard error.
const STDERR: u32 = 2;
/// What `main` returns for a wrong command line.
const EXIT_USAGE: u8 = 2;

let _ = write_all(STDERR, b"wordcount: --least needs a number\n");
return EXIT_USAGE;
```

**Don't**

```rattle
// 4 is PR_SET_DUMPABLE, and 0 turns it off.
if sys::prctl_set_dumpable(4, 0) != 0 {
    return 1;
}
```

**Exceptions.** Code that is quoted from another project stays as that project wrote it. A table whose rows are the
definition, such as a `match` from each variant to its number, is the one place where the numbers stand.

**Sources.** [Rattle guide, the program `cat` that it links for
IO](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/tests/programs/cat/src/main.rt)
[[1]](../SOURCES.md#ref-1); SEI CERT
([DCL06-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/declarations-and-initialization-dcl/dcl06-c))
[[23]](../SOURCES.md#ref-23). Also in: Google style guides ([Go: Constant
names](https://google.github.io/styleguide/go/decisions#constant-names)) [[41]](../SOURCES.md#ref-41). See also
[NAME-LIMITS](#name-limits) and [NUM-READABLE](08-numbers.md#num-readable).

<a id="name-type-params"></a>
### NAME-TYPE-PARAMS: Keep type parameters to one capital

**may** · check: review · standing: practice

A type parameter is a single capital (`T`, `V: Validate`) and a lifetime a short lower-case word (`'a`).

**Why.** It is Rust's habit, and in a clause the parameter becomes the head of the names of its bounds' members, as in
`T-Score.value`, so a short one keeps clauses readable.

**Do**

```rattle
pub fn best<T: Score>(x: &T, y: &T) -> u8
    ensures { result ≡ specs.larger (T-Score.value x.now) (T-Score.value y.now) }
```

**Exceptions.** With several lifetimes, names that say whose they are (`'input`, `'out`).

**Sources.** Rust API Guidelines ([C-CASE](https://rust-lang.github.io/api-guidelines/naming.html#c-case))
[[10]](../SOURCES.md#ref-10); [Rust Style Guide,
Generics](https://doc.rust-lang.org/nightly/style-guide/items.html#generics) [[9]](../SOURCES.md#ref-9); segments-rs
practice [[8]](../SOURCES.md#ref-8). Also in: [Effective Dart, DO follow existing mnemonic conventions when naming
type
parameters](https://dart.dev/effective-dart/design#do-follow-existing-mnemonic-conventions-when-naming-type-parameters)
[[42]](../SOURCES.md#ref-42).

## Names that both languages see

<a id="name-reserved"></a>
### NAME-RESERVED: Avoid AnTT's reserved words for parameters

**should** · check: build · standing: practice

Don't give a parameter of a function with a contract, or the function itself, a name that AnTT reserves: `data`, `record`,
`module`, `package`, `open`, `elim`, `axiom`, `abbrev`, `unfold`, `unfolding`, `unfoldable`, `ruleset`, `mutual`, `infix`,
`infixl`, `infixr`, `Type`, `coe`, `fcoe`, `tcoe`, `com` or `hcom`. Never use `deriving`. In AnTT text, `yes` and `no` are
constructors, so don't use them as variables.

**Why.** A clause has to write such a parameter between marks, as `«package»`, and so does each proof that names such a
function. `deriving` can't be written at all. A pattern `no` matches only the constructor and binds nothing.

**Do**

```rattle
pub fn same(bundle: u64) -> u64
    ensures { result ≡ bundle }
{
    bundle
}
```

**Don't**

```rattle
// Accepted, but only with the marks.
pub fn same(package: u64) -> u64
    ensures { result ≡ «package» }
{
    package
}
```

**Exceptions.** `data: &[u8]` is common, and clauses read well with it: `data.now` needs no marks. `data` alone, as for a
`data: u64`, does.

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2); AnTT primer [[6]](../SOURCES.md#ref-6); AnTT skill
[[5]](../SOURCES.md#ref-5).

<a id="name-no-library-names"></a>
### NAME-NO-LIBRARY-NAMES: Don't import anything under a library's name

**must** · check: build · standing: practice

A `ghost` import can't bring in anything that is named like an AnTT library, such as `text`, `native` or `std`. Rename it with
`as`, and don't give a module or definition of your own `specs/` such a name.

**Why.** In a clause a library's name begins a path, so a second meaning would make every path unclear. The build refuses the
import. Importing from those libraries is fine.

**Do**

```rattle
ghost { from Rattle.app.specs.Words use text as spelling };
```

**Don't**

```rattle
// The build refuses this.
ghost { from Rattle.app.specs.Words use text };
```

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2). Also in: [Google style guides, C++: Namespace
Names](https://google.github.io/styleguide/cppguide.html#Namespace_Names) [[41]](../SOURCES.md#ref-41).

<a id="name-generated"></a>
### NAME-GENERATED: Copy generated names from the output

**must** · check: build · standing: practice

Copy the names that the compiler generates from its output. Don't guess them, and don't respell them.

**Why.** They come from the code's shape: writing `i < n` as `n > i` renames `loop-i` to `loop-n`. A wrong name is an error, and
the error often lists the right ones. This is how they are formed:

| Name | What it is |
|---|---|
| `f-given` | The type of what `Invariants.antt` gives for the function `f` |
| `f-needs` | The record of all of `f`'s goals |
| `f-GOAL-goal` | The type of one goal, which `f-GOAL` answers |
| `f-returns`, `f-returns-clause-NAME` | The answers for an unnamed `ensures` and for the one called `NAME` |
| `loop-x`, `loop-x-measure` | The invariant and the measure of the loop over `x` |
| `f-size` | The size that falls in a recursive `f` |
| `m-f` | The function `f` in the module `m` |
| `impl-TYPE-method` | A method of `TYPE` |
| `known.STEP.FIELD` | A fact that a goal may use, such as `known.push.ensures.value` |

**Do**

```antt
pub find-returns-clause-miss {𝓁} : find-returns-clause-miss-goal {𝓁}
find-returns-clause-miss known _ i found = grind (elements, known.loop-i.invariant i)
```

**Sources.** Rattle skill [[4]](../SOURCES.md#ref-4); Rattle reference [[2]](../SOURCES.md#ref-2). See also
[PROOF-COPY-NAMES](14-proofs.md#proof-copy-names).

<a id="name-loop-label"></a>
### NAME-LOOP-LABEL: Label a loop whose own name isn't enough

**should** · check: review · standing: practice

Give a loop a label when the function has two loops over the same variable, when a `break` or `continue` names it, or when its
variable says nothing. Name the label for what the loop does.

**Why.** Without a label, a loop is named after its `for` variable or the first variable of its condition, and that name is
in the proofs as `loop-i`. A label takes its place, so a changed condition renames nothing. In the segments-rs code about one
loop in ten has a label.

**Do**

```rattle
'blocks: while 128 <= len - index && !may_have(items, item, index + 128) {
    index += 128;
}
'rest: while index < len {
```

**Sources.** Rattle skill [[4]](../SOURCES.md#ref-4); segments-rs practice [[8]](../SOURCES.md#ref-8). See also
[FLOW-LABEL](09-flow.md#flow-label).

## Clauses

<a id="name-clause"></a>
### NAME-CLAUSE: Name a clause for its promise

**should** · check: review · standing: decision

Name a clause by one short `snake_case` word, or two, for what it promises: `sorted`, `reads_back`, `hit`, `miss`. Don't use a
number, the function's name or `ensures1`. A function with one `ensures` leaves it unnamed. With several, each has a name,
but one that gives the whole result (`result ≡ specs.f x`) may stay unnamed and come first.

**Why.** The name becomes the goal `returns-clause-NAME` and the callers' fact `.ensures.NAME`, so it is read more often in
proofs than here. The first unnamed clause is `.ensures.value`, and stays that when others are added. In the segments-rs code
93% of single clauses have no name. Of functions with several, 760 name all and 366 leave the first unnamed: the guide allows
the second form only where "the value" says it all.

**Do**

```rattle
pub fn find(items: &[u32], key: u32) -> Option<usize>
    ensures hit { (i : ℕ) → result ≡ Some i → item_at items.now i ≡ Some key }
    ensures miss { result ≡ None → (i : ℕ) → item_at items.now i ≢ Some key }
```

**Don't**

```rattle
// Accepted. The goals are then `returns-clause-find1` and `returns-clause-find2`.
pub fn find(items: &[u32], key: u32) -> Option<usize>
    ensures find1 { (i : ℕ) → result ≡ Some i → item_at items.now i ≡ Some key }
    ensures find2 { result ≡ None → (i : ℕ) → item_at items.now i ≢ Some key }
```

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2); Rattle skill [[4]](../SOURCES.md#ref-4); segments-rs
practice [[8]](../SOURCES.md#ref-8). Clause names are interface: see [API-BREAKING](06-api.md#api-breaking).

<a id="name-clause-words"></a>
### NAME-CLAUSE-WORDS: Use one word for one promise

**should** · check: review · standing: decision

Use the same word for the same promise in every function. `same_length`, `keeps`, `within`, `reads_back` and
`one_encoding` mean what this table says, and nothing else.

| Name | Promise |
|---|---|
| `same_length` | A `&mut` buffer keeps its length |
| `keeps` | Something is unchanged, mostly on failure |
| `within` | The result is inside a bound |
| `reads_back` | Decoding what was encoded gives the input |
| `one_encoding` | Only one text has this meaning |

**Why.** A proof that calls ten functions then writes the same field for the same fact. The segments-rs code says the first in
five ways and by no name (`same_length` about 144 times, `same` 60, `length` 5, `size` 4, `sized` 4, unnamed 9) and the second
in three (`keeps` 18, `kept` 6, `same` 3). For a bound it has `small`, `fits`, `within`, `inside`, `at_most`, `bound`, `short`
and more. `same` is the worst of these, since it also means "has the same elements".

**Do**

```rattle
pub fn pack(text: &[u8], out: &mut [u8]) -> Option<usize>
    ensures same_length { length out.new ≡ length out.old }
    ensures keeps { result ≡ None → out.new ≡ out.old }
    ensures within { (n : ℕ) → result ≡ Some n → n ≤ length out.new }
```

**Exceptions.** For a `&mut [T]` the compiler already gives callers the fact that the length stays the same, so such a clause
is needed only where a `Vec` or a model hides it, or for a reader.

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8); Rattle reference [[2]](../SOURCES.md#ref-2).

## Specifications and lemmas

<a id="name-spec"></a>
### NAME-SPEC: Name a spec for the mathematical thing

**should** · check: review · standing: practice

In `specs/`, a function is `snake_case`, and so is a test that gives a `Bool` (`below`, `is_minimal`). A definition whose
result is a `Type 0`, which is a proposition, is `CamelCase` (`IsWrong`, `AreFullIn`, `Keeps`). Name a function for what it
gives (`larger`, `below`, `above`), not for the code that computes it.

**Why.** The case tells a reader whether a clause needs `≡ true`: `specs.is_minimal m ≡ true`, but `specs.IsWrong m`. AnTT's
library counts a function into `Type` as a type and cases it so. In the segments-rs code 578 of 605 short predicates have the
capital.

**Do**

```antt
-- The items below a limit, in their order.
abbrev pub below : ℕ → List ℕ → List ℕ
below _ [] = []
below limit (x ∷ rest) = cond (ltb x limit) [ x ] [] ++ below limit rest

-- The `len` bytes from `at` on are those `distance` before them.
abbrev pub Repeats : (input : List ℕ) (at distance len : ℕ) → Type 0
Repeats input at distance len = take len (drop at input) ≡ take len (drop (at - distance) input)
```

**Don't**

```antt
-- Accepted, but it reads as a test, and is named for the code's loop.
abbrev pub check_loop : (input : List ℕ) (at distance len : ℕ) → Type 0
```

**Sources.** AnTT primer [[6]](../SOURCES.md#ref-6); Rattle guide [[1]](../SOURCES.md#ref-1); Rattle skill
[[4]](../SOURCES.md#ref-4); segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="name-lemma"></a>
### NAME-LEMMA: Build a lemma's name from its statement

**should** · check: review · standing: decision

Name a lemma as AnTT's library does. Read the statement in order and write its definitions and operators as words. Put a dash
between two definitions' names, and `_` within a name and before a law's word (`comm`, `assoc`, `refl`). The conclusion comes
first, hypotheses follow after `_of_`, and `_iff` ends a lemma that goes both ways. Leave out variables, and don't tell two
lemmas apart by a number.

**Why.** Then a guess finds the lemma. The sources disagree on the form: Lean writes `add_comm`, Agda's standard library
`+-comm` and agda/cubical `+Comm`. AnTT's library took Lean's words and order, and code imports that library everywhere. The
words matter more than the case. What Lean calls `left_distrib` is a right distributivity in agda/cubical, and `assoc` goes in
opposite directions there. AnTT follows Lean. The segments-rs crates have 4,860 names in plain snake case, 645 with dashes and
198 with both, so many can't be guessed.

These names and statements are from AnTT's library:

| Name | Statement |
|---|---|
| `add_comm` | `n + m ≡ m + n` |
| `mul_assoc` | `n * m * k ≡ n * (m * k)` |
| `mul-add` | `n * (m + k) ≡ n * m + n * k` |
| `zero-add` | `zero + n ≡ n` |
| `le_refl` | `n ≤ n` |
| `length-append` | `length (s ++ t) ≡ length s + length t` |
| `length-eq-zero_iff` | `(length l ≡ 0) ↔ (l ≡ [])` |
| `take-append_of_le` | `n ≤ length s → take n (s ++ t) ≡ take n s` |
| `get_or-append_right` | `length s ≤ n → get_or (s ++ t) n d ≡ get_or t (n - length s) d` |

**Do**

```antt
pub below-append :
    (limit : ℕ) (xs ys : List ℕ) → below limit (xs ++ ys) ≡ below limit xs ++ below limit ys
below-append _ [] _ = refl
below-append limit (x ∷ xs) ys = grind (append_assoc, below-append limit xs ys)
```

**Don't**

```antt
-- Accepted, but nobody can guess it.
pub lemma2 :
    (limit : ℕ) (xs ys : List ℕ) → below limit (xs ++ ys) ≡ below limit xs ++ below limit ys
```

**Exceptions.** A step that only one proof uses may have a name in words for what it shows (`table_is_right`).

**Sources.** AnTT primer [[6]](../SOURCES.md#ref-6); AnTT skill [[5]](../SOURCES.md#ref-5); [Mathlib,
naming](https://mathlib.org/contribute/naming.html) [[37]](../SOURCES.md#ref-37); [Lean,
naming](https://github.com/leanprover/lean4/blob/master/doc/std/naming.md) [[38]](../SOURCES.md#ref-38); [Agda
standard library, style guide](https://github.com/agda/agda-stdlib/blob/master/doc/style-guide.md)
[[34]](../SOURCES.md#ref-34); agda/cubical ([naming](https://github.com/agda/cubical/blob/master/NAMING.md), [naming
in algebra](https://github.com/agda/cubical/blob/master/Cubical/Algebra/NAMING.md)) [[35]](../SOURCES.md#ref-35);
segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="name-lemma-apart"></a>
### NAME-LEMMA-APART: Don't name a lemma like a function of the crate

**must** · check: build · standing: practice

Don't give a `pub` lemma in `proofs/` the name of a function of the crate.

**Why.** An answer is found by its name alone. A public `find` in `proofs/` counts as the answer to all goals of the function
`find`, so the build compares the lemma with those goals and refuses it.

**Do**

```antt
pub below-append :
    (limit : ℕ) (xs ys : List ℕ) → below limit (xs ++ ys) ≡ below limit xs ++ below limit ys
```

**Don't**

```antt
-- Refused in a crate that has a function `small` with something to prove.
pub small : (limit : ℕ) → below limit [] ≡ []
```

**Sources.** Rattle skill [[4]](../SOURCES.md#ref-4); segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="name-proof-variables"></a>
### NAME-PROOF-VARIABLES: Keep the usual names in proofs

**should** · check: review · standing: practice

Call the facts of a goal `known`, a branch's facts `way`, and a loop's state `now`. Write `𝓁` for the level that contracts
take, and `ℓ` for a level in plain AnTT.

**Why.** The compiler prints facts as `known.STEP.FIELD`, so its text can be pasted as it is. The two letters look alike but
are different characters. Upstream keeps them apart by use, and a search for one doesn't find the other.

**Do**

```antt
pub max-returns {𝓁} : max-returns-goal {𝓁}
max-returns known = elim known.if-x-y.branch [ inl way ↦ grind_qf | inr way ↦ grind_qf ]
```

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle skill [[4]](../SOURCES.md#ref-4); AnTT skill
[[5]](../SOURCES.md#ref-5).

## Tests

<a id="name-test"></a>
### NAME-TEST: Name a test for what is true

**should** · check: review · standing: practice

A test's name is a sentence in the present tense that says what holds: `refuses_a_bad_length`, `reads_every_form`. Don't
start it with `test_`.

**Why.** The runner prints the name alone, and a failed assertion prints no values. So the name is all that a reader
gets, and it should say what went wrong. `#[test]` already says that it is a test. None of the 7,526 tests of the
segments-rs code has the prefix. Google's guide for Python [starts the name with
`test_`](https://google.github.io/styleguide/pyguide.html#s3.16.2-naming-conventions), which Python's runner needs and
this one doesn't.

**Do**

```rattle
#[test]
fn takes_43_characters()
    panics_only_if { ⊤ }
{
    let mut out = [0u8; 64];
    assert!(write(&[7u8; 32], &mut out) == Some(43));
}
```

**Don't**

```rattle
#[test]
fn test_write_2()
```

**Sources.** segments skill [[7]](../SOURCES.md#ref-7); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in:
[Google style guides, Go: Subtest names](https://google.github.io/styleguide/go/decisions#subtest-names)
[[41]](../SOURCES.md#ref-41).
