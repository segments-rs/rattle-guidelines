<!-- SPDX-FileCopyrightText: 2026 Andrii Co. -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Formatting

Where a formatter exists, it decides. `antt fmt` lays out `.antt` files and comes with the release. `rattle_format` lays out
`.rt` files and is in Rattle's repository, but not in the release. The rules here cover what the formatters leave alone,
which is mostly the AnTT text inside contract clauses, and say what to do by hand without them.

Counts of "the segments-rs code" are from December 2026. That code was written before this guide and isn't formatted by
either tool.

## Tools and general layout

<a id="fmt-tools"></a>
### FMT-TOOLS: Let the formatters decide

**should** · check: tool · standing: decision

Keep `.antt` files in the form that `antt fmt` gives, and `.rt` files in the form that `rattle_format` gives if you have it.
Don't undo by hand what either did. Without the second tool, follow Rust's layout and the rules below.

**Why.** `antt fmt` has one form and no options, so no review has to discuss it. `rattle_format` is close to Rust's
formatter, and it is proved that its output has the input's tokens and comments. Neither is in general use yet: in the
segments-rs code 1,119 of 1,271 `.rt` files and 1,121 of 2,292 `.antt` files have a line over 100 columns.
Format a file in a change of its own, so that a reader can tell layout from meaning.

**Do**

```sh
antt fmt --check specs/Lib.antt proofs/Lib.antt    # lists the files that aren't in its form
antt fmt specs/Lib.antt proofs/Lib.antt            # rewrites them
```

```sh
# In Rattle's own repository. Give full paths.
bazel run //tools/format/cli:rattle_format -- /path/to/src/lib.rt
```

**Exceptions.** `antt fmt` leaves a file alone, and says so, if it can't find the module that declares an operator which the
file uses. A crate's `specs/` and `proofs/` have no project file, so this can happen there. Then keep to its form by hand. An
item with `#[rattlefmt::skip]` stays as it is written.

**Sources.** AnTT primer [[6]](../SOURCES.md#ref-6); AnTT skill [[5]](../SOURCES.md#ref-5); [Rust Style Guide,
introduction](https://doc.rust-lang.org/nightly/style-guide/index.html) [[9]](../SOURCES.md#ref-9); segments-rs
practice [[8]](../SOURCES.md#ref-8). Also in: [Google style guides, Go:
Formatting](https://google.github.io/styleguide/go/guide#formatting) [[41]](../SOURCES.md#ref-41); [Effective Go,
Formatting](https://go.dev/doc/effective_go#formatting) [[43]](../SOURCES.md#ref-43); [Effective Dart, DO format your
code using dart format](https://dart.dev/effective-dart/style#do-format-your-code-using-dart-format)
[[42]](../SOURCES.md#ref-42); [ANSSI Rust guide,
DENV-FORMAT](https://anssi-fr.github.io/rust-guide/devenv.html#DENV-FORMAT) [[24]](../SOURCES.md#ref-24).

<a id="fmt-width"></a>
### FMT-WIDTH: Keep lines within 100 columns

**should** · check: tool · standing: decision

No line is longer than 100 columns, in code, comments or AnTT.

**Why.** Both formatters use 100, and so do the Rust Style Guide and Mathlib. Others want less: Agda's standard
library 72, agda-unimath 80. The segments-rs code is wrapped by hand near 120, and 5.9% of its code lines and 12.6% of
its AnTT lines are over 100. The formatters settle it, since a wider line doesn't survive them. Ruby's guide,
[Effective Dart](https://dart.dev/effective-dart/style#prefer-lines-80-characters-or-fewer) and Google's guides for
[C++](https://google.github.io/styleguide/cppguide.html#Line_Length), Python and Shell take 80.

**Do**

```sh
# Finds longer lines in a crate's folder. In a UTF-8 locale, `≡` counts as one column.
grep -rnE --include='*.rt' --include='*.antt' '^.{101,}$' .
```

**Exceptions.** A row of a table or a data literal that can't be broken sensibly, and generated files.

**Sources.** AnTT primer [[6]](../SOURCES.md#ref-6); [Rust Style Guide, Indentation and line
width](https://doc.rust-lang.org/nightly/style-guide/index.html#indentation-and-line-width)
[[9]](../SOURCES.md#ref-9); [Mathlib, style](https://mathlib.org/contribute/style.html) [[37]](../SOURCES.md#ref-37);
[Agda standard library, style guide](https://github.com/agda/agda-stdlib/blob/master/doc/style-guide.md)
[[34]](../SOURCES.md#ref-34); [agda-unimath, coding
style](https://github.com/UniMath/agda-unimath/blob/master/docs/CODINGSTYLE.md) [[36]](../SOURCES.md#ref-36);
segments-rs practice [[8]](../SOURCES.md#ref-8). Also in:
[TigerStyle](https://github.com/tigerbeetle/tigerbeetle/blob/main/docs/TIGER_STYLE.md) [[15]](../SOURCES.md#ref-15).

<a id="fmt-indent"></a>
### FMT-INDENT: Indent by 4 in Rattle and by 2 in AnTT

**must** · check: tool · standing: practice

Indent by 4 spaces in `.rt` files. In `.antt` files indent by 2, and by 4 where a body starts on the line below `name =`.
Never use tabs, leave no spaces at a line's end, and end a file with one line break.

**Why.** AnTT reads its layout from the indentation, so a line at the wrong column can change what the text means or
make the whole file unreadable. A tab in AnTT text is an error. In Rattle it is Rust's rule. Ruby's guide and Google's
for C++ and Shell indent by 2, and [Go](https://go.dev/doc/effective_go#formatting) by tabs: this guide stays with
what Rattle's two formatters write.

**Do**

```antt
pub record Counts (lengths counts : List ℕ) : Type 0 where
  pub short : (v : ℕ) → at lengths v ≤ 15

abbrev pub Repeats : (input : List ℕ) (at distance len : ℕ) → Type 0
Repeats input at distance len =
    (at + len ≤ length input) × (take len (drop at input) ≡ take len (drop (at - distance) input))
```

```sh
# Finds tabs, and spaces at a line's end.
grep -rnE --include='*.rt' --include='*.antt' "$(printf '\t')| +$" .
```

**Exceptions.** A tab inside a string literal is data. Prefer `\t` there too.

**Sources.** AnTT primer [[6]](../SOURCES.md#ref-6); Rust Style Guide ([Indentation and line
width](https://doc.rust-lang.org/nightly/style-guide/index.html#indentation-and-line-width), [Trailing
whitespace](https://doc.rust-lang.org/nightly/style-guide/index.html#trailing-whitespace)) [[9]](../SOURCES.md#ref-9);
segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: Ruby Style Guide ([Tabs or
Spaces?](https://rubystyle.guide/#tabs-or-spaces), [No Trailing
Whitespace](https://rubystyle.guide/#no-trailing-whitespace), [Should I Terminate Files with a
Newline?](https://rubystyle.guide/#newline-eof)) [[40]](../SOURCES.md#ref-40); PSR ([PSR-12:
Indenting](https://www.php-fig.org/psr/psr-12/#24-indenting), [PSR-12:
Files](https://www.php-fig.org/psr/psr-12/#22-files)) [[45]](../SOURCES.md#ref-45).

<a id="fmt-file-bytes"></a>
### FMT-FILE-BYTES: Save files as plain UTF-8

**should** · check: review · standing: decision

Save `.rt` and `.antt` files as UTF-8 without a byte order mark, and end each line with a line feed alone. Write a
character that can't be seen, such as a zero-width space, as an escape.

**Why.** The compiler refuses a `.rt` file that starts with a byte order mark, but takes one with carriage returns, so
those get in unnoticed and then change every line of a diff. Ruby's and PHP's guides ask for the same bytes, and
Google's for C++ for UTF-8 and the escapes. It matters more here, because clauses are full of symbols and AnTT tells
names apart by their characters. A character that nobody sees, or a letter of another alphabet that looks the same,
makes another name, and in a pattern a new variable that matches everything. In the segments-rs code none of about
4,000 files has a byte order mark or a carriage return.

**Do**

```rattle
text.as_bytes() == "\u{200b}".as_bytes()
```

```sh
# Finds carriage returns, zero-width spaces and no-break spaces.
grep -rnE --include='*.rt' --include='*.antt' "$(printf '\r|\342\200\213|\302\240')" .
```

**Sources.** [Google style guides, C++: Non-ASCII
Characters](https://google.github.io/styleguide/cppguide.html#Non-ASCII_Characters) [[41]](../SOURCES.md#ref-41); Ruby
Style Guide ([Source Encoding](https://rubystyle.guide/#utf-8), [Line Endings](https://rubystyle.guide/#crlf))
[[40]](../SOURCES.md#ref-40); PSR ([PSR-1: Character
Encoding](https://www.php-fig.org/psr/psr-1/#22-character-encoding), [PSR-12:
Files](https://www.php-fig.org/psr/psr-12/#22-files)) [[45]](../SOURCES.md#ref-45); segments-rs practice
[[8]](../SOURCES.md#ref-8). Also in: [Mathlib, style](https://mathlib.org/contribute/style.html)
[[37]](../SOURCES.md#ref-37). See also [NAME-PROOF-VARIABLES](04-names.md#name-proof-variables).

<a id="fmt-blank"></a>
### FMT-BLANK: Put one blank line between items

**should** · check: tool · standing: practice

Part functions, types and AnTT declarations by one blank line, never by two. In AnTT, no blank line stands between a
signature, its `unfolding` line and its clauses.

**Why.** Both formatters allow one at most. A second blank line looks like the start of a section, but doesn't say of
what: for that, see [FMT-SECTIONS](#fmt-sections). Google's guide for Python puts [two
lines](https://google.github.io/styleguide/pyguide.html#s3.5-blank-lines) between definitions at the top level. The
formatters rule that out here.

**Do**

```sh
# Finds the second of two blank lines.
find . -name '*.rt' -o -name '*.antt' | xargs awk 'FNR == 1 { n = 0 }
    /^$/ { if (++n == 2) print FILENAME ":" FNR; next } { n = 0 }'
```

**Sources.** [Rust Style Guide, Blank lines](https://doc.rust-lang.org/nightly/style-guide/index.html#blank-lines)
[[9]](../SOURCES.md#ref-9); AnTT primer [[6]](../SOURCES.md#ref-6); segments-rs practice [[8]](../SOURCES.md#ref-8).
Also in: Ruby Style Guide ([Empty Lines between Methods](https://rubystyle.guide/#empty-lines-between-methods), [Two
or More Empty Lines](https://rubystyle.guide/#two-or-more-empty-lines)) [[40]](../SOURCES.md#ref-40); [Mathlib,
style](https://mathlib.org/contribute/style.html) [[37]](../SOURCES.md#ref-37).

<a id="fmt-else"></a>
### FMT-ELSE: Keep `} else {` on one line

**should** · check: tool · standing: practice

Write `} else {` on one line, and one statement on each line.

**Why.** It is Rust's layout and what `rattle_format` writes. In the segments-rs code it stands on one line 3,430 times.

**Do**

```rattle
self.first = if self.first + 1 == N { 0 } else { self.first + 1 };
if count == 0 {
    return None;
} else {
    kept.push(count);
}
```

**Exceptions.** After a `let .. else` whose expression takes several lines, `else {` begins a line.

**Sources.** Rust Style Guide ([Control flow
expressions](https://doc.rust-lang.org/nightly/style-guide/expressions.html#control-flow-expressions), [Else
blocks](https://doc.rust-lang.org/nightly/style-guide/statements.html#else-blocks-let-else-statements))
[[9]](../SOURCES.md#ref-9); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: PSR ([PSR-12: if, elseif,
else](https://www.php-fig.org/psr/psr-12/#51-if-elseif-else), [PSR-12:
Lines](https://www.php-fig.org/psr/psr-12/#23-lines)) [[45]](../SOURCES.md#ref-45); [Ruby Style Guide, One Expression
Per Line](https://rubystyle.guide/#one-expression-per-line) [[40]](../SOURCES.md#ref-40).

<a id="fmt-sections"></a>
### FMT-SECTIONS: Head a section with `// ----`

**may** · check: review · standing: practice

A long file may be parted by comment lines of the form `// ---- Title`, or `-- ---- Title` in AnTT. Prefer to split the
file.

**Why.** One form can be searched for. A file that needs many of them mostly holds several subjects, and each could be a
module with a name. In the segments-rs code 37 `.rt` files have such lines.

**Do**

```rattle
// ---- These are proved by hand.
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8); Rattle skill [[4]](../SOURCES.md#ref-4).

## Signatures and clauses

<a id="fmt-signature"></a>
### FMT-SIGNATURE: Break a signature one parameter to a line

**should** · check: tool · standing: practice

A signature stands on one line if it fits. If not, each parameter gets a line, with a comma after the last one, and `)` and
the result's type go on a line of their own.

**Why.** There are then only two forms, and a new parameter changes one line of a diff. In the segments-rs code 21,403
of 21,715 signatures fit on one line. Google's guide for Go keeps a signature [on one
line](https://google.github.io/styleguide/go/decisions#func-formatting), however long, so that its rest isn't taken
for the body. Here the lone `{` parts the two.

**Do**

```rattle
pub fn stored(
    input: &[u8],
    bits: Bits,
    window: &mut [u8],
    end: usize,
) -> Result<(Bits, usize), Error>
    requires reads { specs.Reads input.now bits 0 }
    requires end { end ≤ length window.old }
```

**Sources.** [Rust Style Guide, Function
definitions](https://doc.rust-lang.org/nightly/style-guide/items.html#function-definitions)
[[9]](../SOURCES.md#ref-9); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: [PSR, PSR-12: Method and
Function Arguments](https://www.php-fig.org/psr/psr-12/#45-method-and-function-arguments)
[[45]](../SOURCES.md#ref-45).

<a id="fmt-clause-lines"></a>
### FMT-CLAUSE-LINES: Give each clause its own line

**must** · check: review · standing: practice

Each clause stands on its own line below the signature, 4 deeper than `fn`. The body's `{` then stands on a line of its own.
Without clauses, `{` ends the signature's line.

**Why.** The clauses are what a caller reads, and this keeps them apart from both the signature and the body. The lone `{`
shows where the promise ends. All 13,145 functions with clauses in the segments-rs code have this form, and `rattle_format`
writes it.

**Do**

```rattle
#[total]
pub fn find(items: &[u32], key: u32) -> Option<usize>
    ensures hit { (i : ℕ) → result ≡ Some i → item_at items.now i ≡ Some key }
    ensures miss { result ≡ None → (i : ℕ) → item_at items.now i ≢ Some key }
{
```

**Don't**

```rattle
// Accepted by the compiler, but hard to read.
pub fn max(x: u8, y: u8) -> u8 ensures { result ≡ specs.larger x y } {
```

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle skill [[4]](../SOURCES.md#ref-4); segments-rs practice
[[8]](../SOURCES.md#ref-8). Also in: [Dafny, style
guide](https://github.com/dafny-lang/dafny/blob/master/docs/StyleGuide/Style-Guide.md) [[25]](../SOURCES.md#ref-25).

<a id="fmt-clause-order"></a>
### FMT-CLAUSE-ORDER: Order the clauses of a function

**should** · check: review · standing: decision

Write clauses in this order: `ghost` parameters, `requires`, `ensures`, `canceled`, `total_if`, `panics_only_if`, then
those about IO in the order of time (`requires io`, `always io`, `ensures io`), and `spec { .. }` last.

**Why.** The compiler takes any order, so a reader has to be able to rely on one: first what a caller owes, then what it
gets, then what the function may do. `requires` comes first in all but two functions of the segments-rs code that have one.
For `always io` and `ensures io` that code has both orders, so this part is the guide's choice.

**Do**

```rattle
pub fn below(value: u8) -> u8
    ghost limit: { ℕ }
    requires { value < limit }
    ensures { result < limit }
{
    value
}

pub fn greet() -> Result<usize, Errno>
    requires io { io.old ≡ [] }
    always io { specs.Own (λ calls. length calls ≤ 1) io.log }
    ensures io { length io.new ≡ 1 }
{
    io::write(STDOUT, b"hi")
}
```

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2); [Dafny, style
guide](https://github.com/dafny-lang/dafny/blob/master/docs/StyleGuide/Style-Guide.md) [[25]](../SOURCES.md#ref-25);
segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="fmt-clause-long"></a>
### FMT-CLAUSE-LONG: Start a long clause below its brace

**must** · check: build · standing: practice

A clause of several lines starts on the line below its `{`, indented by 4, and its `}` is back at the clause's column. A line
that goes on with a formula starts with its operator (`→`, `×`, `⊎`), 4 deeper.

**Why.** The compiler refuses a clause of several lines that starts beside its `{`. The rest is so that the operator,
which says how two lines hang together, is the first thing on the line. A reader has to judge that part: no tool lays
out AnTT text in a clause. [Agda standard library, style
guide](https://github.com/agda/agda-stdlib/blob/master/doc/style-guide.md) and [Mathlib,
style](https://mathlib.org/contribute/style.html) do the opposite and leave the operator at the line's end. A clause
is Rattle text, and Rust breaks before the operator.

**Do**

```rattle
    ensures hit {
        (i : ℕ)
            → result ≡ Some i
            → (i < length items.now) × (item_at items.now i ≡ Some key)
    }
```

**Don't**

```rattle
    // The build refuses this.
    ensures hit { (i : ℕ) → result ≡ Some i
        → item_at items.now i ≡ Some key }
```

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in:
[Rust Style Guide, Binary
operations](https://doc.rust-lang.org/nightly/style-guide/expressions.html#binary-operations)
[[9]](../SOURCES.md#ref-9); [Google style guides, Shell:
Pipelines](https://google.github.io/styleguide/shellguide.html#s5.3-pipelines) [[41]](../SOURCES.md#ref-41).

<a id="fmt-clause-spaces"></a>
### FMT-CLAUSE-SPACES: Put spaces around every operator in AnTT

**must** · check: build · standing: practice

In AnTT text, in clauses too, put spaces around every operator and inside list brackets: `a + b`, `[ x ]`, `[ 1, 2 ]`.

**Why.** AnTT splits text at spaces and a few signs only. So `a+b` is one name, and `[1` doesn't parse. As a term the build
refuses it, since no such name exists. In a pattern it is worse: `x∷[]` is a new variable that matches everything, and the
build says nothing.

**Do**

```rattle
pub fn push(&mut self, value: T)
    ensures { self.new ≡ self.old ++ [ value ] }
```

**Don't**

```rattle
// The build refuses this: it looks for a field called `new≡self`.
pub fn push(&mut self, value: T)
    ensures { self.new≡self.old++[value] }
```

**Sources.** AnTT skill [[5]](../SOURCES.md#ref-5); AnTT primer [[6]](../SOURCES.md#ref-6); Rattle threat model
[[3]](../SOURCES.md#ref-3). Also in: [Rust Style Guide, Binary
operations](https://doc.rust-lang.org/nightly/style-guide/expressions.html#binary-operations)
[[9]](../SOURCES.md#ref-9); [Ruby Style Guide, Spaces and Operators](https://rubystyle.guide/#spaces-operators)
[[40]](../SOURCES.md#ref-40); [PSR, PSR-12: Binary operators](https://www.php-fig.org/psr/psr-12/#62-binary-operators)
[[45]](../SOURCES.md#ref-45).

<a id="fmt-elim"></a>
### FMT-ELIM: Lay out `elim` on one line or one arm to a line

**should** · check: review · standing: decision

Write `elim result [ .. | .. ]` on one line if it fits, with no bar before the first arm. Otherwise give each arm a line
that starts with `|`, the first too, indented by 2 from `elim`, and put `]` on a line of its own under `elim`.

**Why.** This is the form that `antt fmt` writes: no first bar on one line, a bar before every arm over several. The
formatter can't reach AnTT text inside a `.rt` file, so there the same form is kept by hand, and a clause reads the same
in both kinds of file. Upstream's code has it in 132 of its 138 clauses of several lines. Most segments-rs clauses leave
the first bar out, so this is a decision that old code doesn't follow yet.

**Do**

```rattle
    ensures { elim result [ Some n ↦ n ≤ length out.new | None ↦ ⊤ ] }
```

```rattle
    ensures {
        elim result [
          | Some i ↦ (i < length bytes.now) × (specs.get_or bytes.now i 0 ≡ wanted)
          | None ↦ specs.All (λ it. it ≢ wanted) bytes.now
        ]
    }
```

**Sources.** AnTT primer [[6]](../SOURCES.md#ref-6); Rattle reference [[2]](../SOURCES.md#ref-2); segments skill
[[7]](../SOURCES.md#ref-7); segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="fmt-parens-product"></a>
### FMT-PARENS-PRODUCT: Put parentheses around the facts of a product

**should** · check: review · standing: decision

In a `×` of several facts, put each fact that has an operator of its own in parentheses.

**Why.** `a ≤ b × c < d` is read correctly by AnTT and wrongly by many people, who know `×` as multiplication. The
segments-rs code has all of `(a ≤ b) × (c ≤ d)`, `(a ≤ b) × c ≤ d` and `a ≤ b × c < d`. A reader shouldn't need to know how
tightly each operator binds.

**Do**

```rattle
    requires { (32 ≤ end) × (end ≤ length bytes.now) }
```

**Don't**

```rattle
    // The same claim, but it has to be puzzled out.
    requires { 32 ≤ end × end ≤ length bytes.now }
```

**Exceptions.** `antt fmt` removes some parentheses, but not those around several words beside others. Leave what it leaves.

**Sources.** [agda-unimath, coding style](https://github.com/UniMath/agda-unimath/blob/master/docs/CODINGSTYLE.md)
[[36]](../SOURCES.md#ref-36); [Rust Style Guide, Binary
operations](https://doc.rust-lang.org/nightly/style-guide/expressions.html#binary-operations)
[[9]](../SOURCES.md#ref-9); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: [Google style guides, C++:
Boolean Expressions](https://google.github.io/styleguide/cppguide.html#Boolean_Expressions)
[[41]](../SOURCES.md#ref-41).

## Lists and imports

<a id="fmt-trailing-comma"></a>
### FMT-TRAILING-COMMA: End a broken list with a comma

**should** · check: tool · standing: practice

A list that is broken over lines, one item to a line, ends with a comma: parameters, struct literals, enum variants, `deps`.
A list on one line doesn't.

**Why.** A new last item then changes one line, and sorting the lines breaks nothing. Ruby's guide [leaves the comma
out](https://rubystyle.guide/#no-trailing-array-commas). Both of these reasons speak for keeping it.

**Do**

```rattle
Stack {
    top: Some(Box::new(Node { value, below: top })),
    len: len.saturating_add(1),
}
```

**Sources.** [Rust Style Guide, Trailing
commas](https://doc.rust-lang.org/nightly/style-guide/index.html#trailing-commas) [[9]](../SOURCES.md#ref-9);
segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: [Google style guides, Python: Trailing commas in sequences
of items?](https://google.github.io/styleguide/pyguide.html#s3.4.1-trailing-comma) [[41]](../SOURCES.md#ref-41).

<a id="fmt-use"></a>
### FMT-USE: Sort `use` lines in one block

**should** · check: tool · standing: decision

`mod` lines come before `use` lines. `use` lines are one block with no blank lines, sorted by path. In braces, `self` and
`super` come first, then the names in version order: numbers in names count as numbers, and names that start with a capital
come before those in lower case.

**Why.** Sorting needs no judgment, and two changes that add an import rarely clash. So the guide has no groups for
the standard library, other crates and `crate::`: the Rust Style Guide prescribes none either. It does put `use`
before `mod`, but 205 files of the segments-rs code have `mod` first, against 23. There the lines are sorted in 383
files of 623. In braces lower case comes first in 535 lists, capitals in 123, and 164 are unsorted: the guide takes
the Rust Style Guide's order over the more common one, since Rust's tools and readers expect it. Other guides do
group: [Effective Dart](https://dart.dev/effective-dart/style#do-place-dart-imports-before-other-imports),
[PSR-12](https://www.php-fig.org/psr/psr-12/#3-declare-statements-namespace-and-import-statements), and Google's for
[Go](https://google.github.io/styleguide/go/decisions#import-grouping) and
[Python](https://google.github.io/styleguide/pyguide.html#s3.13-imports-formatting). They put the standard library
first and one's own code last. One block needs no decision about where a line belongs.

**Do**

```rattle
mod cuts;
mod sink;

use core::marker::Model;
use cuts::{Marks, REACH, choose, choose_wide};
use sink::Sink;
use std::io::{self, Errno};
```

```sh
# Prints nothing if the lines are in byte order, which differs from version order
# only for numbers, `_` and a few signs.
grep -E '^use ' src/lib.rt | LC_ALL=C sort -c
```

**Exceptions.** `#[cfg(test)] mod tests;` comes after the other `mod` lines.

**Sources.** Rust Style Guide ([Sorting](https://doc.rust-lang.org/nightly/style-guide/index.html#sorting), [Ordering
of imports](https://doc.rust-lang.org/nightly/style-guide/items.html#ordering-of-imports), [Ordering list
import](https://doc.rust-lang.org/nightly/style-guide/items.html#ordering-list-import)) [[9]](../SOURCES.md#ref-9);
segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="fmt-ghost-imports"></a>
### FMT-GHOST-IMPORTS: Put each ghost import in a block of its own

**should** · check: review · standing: practice

Write each `ghost { from .. use .. };` on a line of its own, right under the `use` lines.

**Why.** A `ghost` block holds one import, so there is no shorter form. In one place, a reader sees at a glance which names in
the clauses come from outside the prelude.

**Do**

```rattle
use std::io::{self, Errno};

ghost { from native.List use get_elem?, replicate, set };
ghost { from std.List use map };
```

**Exceptions.** An import that only one module or impl needs may stand at the top of that.

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in:
[Google style guides, Python: Imports
formatting](https://google.github.io/styleguide/pyguide.html#s3.13-imports-formatting) [[41]](../SOURCES.md#ref-41).

<a id="fmt-derive-order"></a>
### FMT-DERIVE-ORDER: Write derives in one order

**should** · check: review · standing: decision

Order a `derive` as `Clone, Copy, PartialEq, Eq, PartialOrd, Ord`, then `Drop` last.

**Why.** The order changes nothing, so it should be the same everywhere and easy to search for. Where the segments-rs code
derives equality, `Drop` is last 177 times and in the middle 88 times. Some of upstream's code sorts by the alphabet instead.

**Do**

```rattle
#[derive(Clone, Copy, PartialEq, Eq, Drop)]
pub enum Fault {
    Syntax,
    TooLong,
}
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8).

## Numbers and data

<a id="fmt-numbers"></a>
### FMT-NUMBERS: Write numbers for the reader

**should** · check: review · standing: decision

Write hexadecimal digits in lower case. A long literal may have `_` between groups of three decimal or four hexadecimal
digits, and all numbers of one table do the same. Write file modes in octal, a byte that is a character as one, and a byte
that is a number as a number.

**Why.** The form says what the number is. Lower case is 97% of the segments-rs code and what the Rust Style Guide leaves
open, provided that a project picks one. `_` is mixed: there 274 long hexadecimal literals have it and 3,677 don't, while
most of upstream's do.

**Do**

```rattle
const MODE: u32 = 0o644;
const ALL_BITS: u32 = 0xffff_ffff;
const LENGTH_MOST: usize = 1_000_000;

if byte == b'"' {
```

**Don't**

```rattle
// Correct, and each one has to be looked up.
const MODE: u32 = 420;
if byte == 0x22 {
```

**Sources.** [Rust Style Guide, Hexadecimal
literals](https://doc.rust-lang.org/nightly/style-guide/expressions.html#hexadecimal-literals)
[[9]](../SOURCES.md#ref-9); AnTT primer [[6]](../SOURCES.md#ref-6); segments-rs practice [[8]](../SOURCES.md#ref-8).
Also in: [Ruby Style Guide, Underscores in Numerics](https://rubystyle.guide/#underscores-in-numerics)
[[40]](../SOURCES.md#ref-40).

<a id="fmt-data"></a>
### FMT-DATA: Lay out long data in rows

**should** · check: review · standing: decision

Lay out long constant data in rows that a reader can count: 8 or 16 values, or 64 hexadecimal digits, to a row. Put generated
data in a file of its own.

**Why.** Rows can be compared with a standard's table, and a diff shows which row changed. The segments-rs code has both
forms, mostly the other one: a table on one line, up to 240,037 characters long. Such a line can't be read or
reviewed.

**Do**

```rattle
const FIRST_ROUNDS: [u32; 16] = [
    0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
    0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
];
```

**Exceptions.** `rattle_format` fills the rows of an array of numbers itself. Its result stands.

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). See also [DOC-GENERATED](05-docs.md#doc-generated).

## AnTT files

<a id="fmt-antt-imports"></a>
### FMT-ANTT-IMPORTS: Start an AnTT file with its imports

**should** · check: tool · standing: practice

Imports come first, in `antt fmt`'s form: one flat line for each path, lines and names sorted, operators' names last. A proof
file that cites a goal starts with its two header lines, and the imports follow with no blank line between.

**Why.** An AnTT file imports nothing by itself, so the imports are long and change often. Sorted and merged, a missing name
is easy to see. `antt fmt` sorts them, and merges lines of one path. In the segments-rs code 355 of 1,662 files with several
imports have an unsorted block.

**Do**

```antt
from RattleGenerated.Prelude use ThisTarget
mod invariants ⦃this_target : ThisTarget⦄ where
from Prim.Native.Nat use ℕ, ◌+◌, ◌-◌, ◌≤◌
from Rattle.spikes.crate.given use count_above-given
from Rattle.spikes.specs use above
from native.List use length, take
from std.Path use ◌≡◌
```

```sh
antt fmt --check proofs/Invariants.antt
```

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2); AnTT primer [[6]](../SOURCES.md#ref-6); segments-rs practice
[[8]](../SOURCES.md#ref-8). Also in: [Agda standard library, style
guide](https://github.com/agda/agda-stdlib/blob/master/doc/style-guide.md) [[34]](../SOURCES.md#ref-34);
[agda-unimath, coding style](https://github.com/UniMath/agda-unimath/blob/master/docs/CODINGSTYLE.md)
[[36]](../SOURCES.md#ref-36); [Mathlib, style](https://mathlib.org/contribute/style.html)
[[37]](../SOURCES.md#ref-37).

<a id="fmt-antt-decl"></a>
### FMT-ANTT-DECL: Lay out an AnTT declaration

**should** · check: tool · standing: practice

The signature comes first, an `unfolding` line stands under it at the same column, and the clauses follow. A `where` helper is
indented and has a signature of its own. A record value that doesn't fit on one line has a line for each field, and each ends
in `;`. Don't align `=`, `:` or `↦` across lines.

**Why.** An `unfolding` line at another column isn't read as one. A helper without a signature is an error. Alignment
makes every line change when one name gets longer, and `antt fmt` removes it. [Agda standard library, style
guide](https://github.com/agda/agda-stdlib/blob/master/doc/style-guide.md) does align the colons of a record's fields.

**Do**

```antt
size-mirror {ℓ} : {A : Type ℓ} (t : Tree A) → size (mirror t) ≡ size t
unfolding size mirror
size-mirror leaf = refl
size-mirror (node l x r) = omega (size-mirror l, size-mirror r)
```

```antt
abbrev pub find {𝓁} : find-given {𝓁, _}
find = record {
  loop-i = λ now. (j : ℕ) → j < now.i → get_elem? now.items.now j ≢ Some now.key;
  loop-i-measure = λ now. length now.items - now.i;
}
```

```sh
antt fmt --check proofs/Invariants.antt
```

**Sources.** AnTT skill [[5]](../SOURCES.md#ref-5); AnTT primer [[6]](../SOURCES.md#ref-6); Rattle skill
[[4]](../SOURCES.md#ref-4). Also in: [agda-unimath, coding
style](https://github.com/UniMath/agda-unimath/blob/master/docs/CODINGSTYLE.md) [[36]](../SOURCES.md#ref-36).
