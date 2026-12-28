<!-- SPDX-FileCopyrightText: 2026 Andrii Co. -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Errors and panics

Rust splits failure in two: a `Result` for what may go wrong, and a panic for a bug. In proved Rattle the second half
is mostly gone, since a panic is something that you prove can't happen. What is left is to report bad input, lack of
memory and failed calls as values, in types that a contract can speak about. This chapter says how to shape those
types, how to pass them on, and where the word panic still belongs.

## Panics

<a id="err-panic-is-a-goal"></a>
### ERR-PANIC-IS-A-GOAL: Never report bad input by a panic

**must** · check: build · standing: practice

Under `#![total]` or `#![never_panics]` each call that could panic, such as `unwrap`, `assert!` or `panic!`, is a goal
to prove, and so is each index and each division. Return a value for bad input. Don't write a call that panics on it.

**Why.** The build refuses such code, because no proof can show that bad input never comes. Where a crate has no mark
the panic is allowed, and it is a poor report: the process dies by `SIGILL`, no destructor runs, and `panic!` and
`assert!` print nothing in a confined crate. A plain operator doesn't even panic, and a wrong index is undefined
behavior in a build without proofs. Production house code has no `unwrap`, `expect`, `panic!`, `assert!` or `todo!`.
Google's Rust guide ([Reporting errors](https://google.github.io/styleguide/rustguide.html#reporting-errors)) and SEI
CERT
([MSC11-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/miscellaneous-msc/msc11-c))
want a panic or an assertion for a broken invariant, to bring bugs to light. In a crate with a mark the open goal does
that before the program runs. In a crate with no mark their advice is right, for bugs and never for input.

**Do**

```rattle
let Some(byte) = packet.get(0) else {
    return Err(Fault::Empty);
};
```

**Don't**

```rattle
// Refused in a total crate: nothing shows that the packet isn't empty.
let byte = packet.get(0).unwrap();
```

**Exceptions.** Tests: see [ERR-TESTS](#err-tests).

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle reference [[2]](../SOURCES.md#ref-2); Clippy
([`unwrap_used`](https://rust-lang.github.io/rust-clippy/master/index.html#unwrap_used),
[`expect_used`](https://rust-lang.github.io/rust-clippy/master/index.html#expect_used),
[`panic`](https://rust-lang.github.io/rust-clippy/master/index.html#panic),
[`panic_in_result_fn`](https://rust-lang.github.io/rust-clippy/master/index.html#panic_in_result_fn))
[[13]](../SOURCES.md#ref-13); Microsoft Rust Guidelines
([M-PANIC-IS-STOP](https://github.com/microsoft/rust-guidelines/blob/main/src/guidelines/correctness/M-PANIC-IS-STOP.md))
[[14]](../SOURCES.md#ref-14); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: ANSSI Rust guide
([LANG-LIMIT-PANIC](https://anssi-fr.github.io/rust-guide/errors.html#LANG-LIMIT-PANIC),
[LANG-LIMIT-PANIC-SRC](https://anssi-fr.github.io/rust-guide/errors.html#LANG-LIMIT-PANIC-SRC))
[[24]](../SOURCES.md#ref-24); Google style guides ([Go: Don't
panic](https://google.github.io/styleguide/go/decisions#dont-panic), [Go: Program checks and
panics](https://google.github.io/styleguide/go/best-practices#checks-and-panics), [Python:
Exceptions](https://google.github.io/styleguide/pyguide.html#244-decision)) [[41]](../SOURCES.md#ref-41); [Effective
Go, Panic](https://go.dev/doc/effective_go#panic) [[43]](../SOURCES.md#ref-43); SEI CERT
([ERR06-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/error-handling-err/err06-c))
[[23]](../SOURCES.md#ref-23); [Comprehensive Rust,
Panics](https://google.github.io/comprehensive-rust/error-handling/panics.html) [[16]](../SOURCES.md#ref-16).

<a id="err-unreachable"></a>
### ERR-UNREACHABLE: Keep `unreachable!()` for an arm that a proof rules out

**may** · check: review · standing: practice

Use `unreachable!()` only in an arm that can't be taken and that the language still asks for, such as the arm that a
linear enum's `match` needs. Bind the arm's linear fields, as in `Some(_rest)`.

**Why.** Under `#![total]` the arm has the goal that it is never reached, so the claim is proved and not hoped for. A
`match` uses up a linear enum only if each arm takes its linear fields, and that includes an arm that panics. In house
production code the macro occurs once.

**Do**

```rattle
match tickets.pop() {
    // The invariant says that the list is empty here.
    Some(_rest) => unreachable!(),
    None => tickets.destroy_empty(),
}
```

**Don't**

```rattle
// Refused for a linear type: the ticket is lost in this arm.
Some(_) => unreachable!(),
```

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2); Rattle skill [[4]](../SOURCES.md#ref-4); Clippy
([`unreachable`](https://rust-lang.github.io/rust-clippy/master/index.html#unreachable)) [[13]](../SOURCES.md#ref-13);
segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="err-tests"></a>
### ERR-TESTS: Let a test panic, and say so

**must** · check: build · standing: practice

In a crate with `#![total]`, give each `#[test]` function that asserts something `panics_only_if { ⊤ }`.

**Why.** A test reports failure by a panic, and that is its job. Tests are proved with the crate and inherit its mark,
so without the clause each `assert!` is a goal that it holds. `panics_only_if { ⊤ }` allows the panic and keeps the
claim that the test ends.

**Do**

```rattle
#[test]
fn keeps_the_larger()
    panics_only_if { ⊤ }
{
    assert!(max(3, 7) == 7);
}
```

**Exceptions.** `#[partial]` on a test that may also not end.

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2); Rattle skill [[4]](../SOURCES.md#ref-4); segments skill
[[7]](../SOURCES.md#ref-7). See also [TEST-PROVED-TOO](16-tests.md#test-proved-too).

## Results

<a id="err-return"></a>
### ERR-RETURN: Report failure in the result

**should** · check: review · standing: decision

Return an `Option` when the only bad answer is "no", and a `Result<T, E>` when the caller needs the reason. Don't
return a `bool` that says whether the work was done.

**Why.** A `bool` is easy to drop and easy to read the wrong way round, and it can't carry the value that success
gives. House code is mixed here: of the functions that append to a `Vec`, 292 return a `bool` for success, 224 a
`Result` and 19 an `Option`. The guide picks the last two. A function that returns `bool` is a question: see
[NAME-BOOL-IS-QUESTION](04-names.md#name-bool-is-question).

**Do**

```rattle
/// Adds a line's end. Fails only if memory runs out, and `out` then stays as it was.
fn end_line(out: &mut Vec<u8>) -> Result<(), Error>
```

**Don't**

```rattle
// Unwise: does `false` mean that it failed, or that there was nothing to add?
fn end_line(out: &mut Vec<u8>) -> bool
```

**Sources.** Rust documentation ([the Book,
9.3](https://doc.rust-lang.org/book/ch09-03-to-panic-or-not-to-panic.html),
[std::error](https://doc.rust-lang.org/nightly/std/error/index.html)) [[11]](../SOURCES.md#ref-11); [BoringSSL, Return
values](https://github.com/google/boringssl/blob/main/STYLE.md#return-values) [[19]](../SOURCES.md#ref-19);
segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: Google style guides ([Rust: Reporting
errors](https://google.github.io/styleguide/rustguide.html#reporting-errors), [Go: Returning
errors](https://google.github.io/styleguide/go/decisions#returning-errors)) [[41]](../SOURCES.md#ref-41); SEI CERT
([ERR02-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/error-handling-err/err02-c))
[[23]](../SOURCES.md#ref-23); [Effective Go, Errors](https://go.dev/doc/effective_go#errors)
[[43]](../SOURCES.md#ref-43).

<a id="err-no-ignore"></a>
### ERR-NO-IGNORE: Don't drop a result in silence

**should** · check: review · standing: decision

Handle each `Option` and `Result`, or pass it on. Where ignoring one is right, such as a failed write to standard
error that can't be reported anywhere, write `let _ = ..;` with a comment that says why.

**Why.** The proof doesn't notice a dropped result unless a clause speaks of it, so a program that ignores a failed
write can meet its contract. `let _ =` shows a reader that it was meant, and the comment shows the reason. House code
writes `let _ =` about 400 times, mostly for messages to standard error and mostly with no comment, so the comment is
this guide's decision. One comment for a group of such lines, or on the helper that they share, is enough.

**Do**

```rattle
// Nothing is left to report to if standard error is closed.
let _ = write_all(STDERR, b"the file is cut short\n");
```

**Sources.** Clippy
([`let_underscore_must_use`](https://rust-lang.github.io/rust-clippy/master/index.html#let_underscore_must_use),
[`unused_result_ok`](https://rust-lang.github.io/rust-clippy/master/index.html#unused_result_ok))
[[13]](../SOURCES.md#ref-13); [Rust documentation, the standard library](https://doc.rust-lang.org/std/)
[[11]](../SOURCES.md#ref-11); [TigerStyle,
Safety](https://github.com/tigerbeetle/tigerbeetle/blob/main/docs/TIGER_STYLE.md#safety) [[15]](../SOURCES.md#ref-15);
segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: SEI CERT
([ERR33-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/rules/error-handling-err/err33-c),
[POS54-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/rules/posix-pos/pos54-c),
[EXP12-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/expressions-exp/exp12-c))
[[23]](../SOURCES.md#ref-23); Google style guides ([Go: Handle
errors](https://google.github.io/styleguide/go/decisions#handle-errors), [Shell: Checking Return
Values](https://google.github.io/styleguide/shellguide.html#s8.1-checking-return-values))
[[41]](../SOURCES.md#ref-41); [Ruby Style Guide, Suppressing
Exceptions](https://rubystyle.guide/#dont-hide-exceptions) [[40]](../SOURCES.md#ref-40); [Effective Dart, Usage: DON'T
discard errors from catches without on
clauses](https://dart.dev/effective-dart/usage#dont-discard-errors-from-catches-without-on-clauses)
[[42]](../SOURCES.md#ref-42).

<a id="err-every-case"></a>
### ERR-EVERY-CASE: Specify failure as tightly as success

**should** · check: review · standing: decision

Say in the contract what each `None` and each `Err` means. An error that the contract leaves as `⊤` may be returned
for good input.

**Why.** A function that always fails meets a contract that speaks only of success. In house code, 473 of the 797
public functions that give an `Option` or a `Result` and have an `ensures` leave an outcome as `⊤`, nearly always the
failure, so this rule is stricter than much of that code.
[CON-ALL-OUTCOMES](12-contracts.md#con-all-outcomes) has the general rule.

**Do**

```rattle
/// The line's first byte.
pub fn first(line: &[u8]) -> Result<u8, Fault>
    ensures reads { (byte : ℕ) → result ≡ Ok byte → get_elem? line.now 0 ≡ Some byte }
    ensures empty { result ≡ Err types.Fault.Empty → line.now ≡ [] }
    ensures too_long { result ≡ Err types.Fault.TooLong → types.LINE_MOST < length line.now }
```

**Don't**

```rattle
// Too weak: a body that is just `Err(Fault::Empty)` meets it.
pub fn first(line: &[u8]) -> Result<u8, Fault>
    ensures reads { (byte : ℕ) → result ≡ Ok byte → get_elem? line.now 0 ≡ Some byte }
```

**Exceptions.** Running out of memory can't be tied to the input. Leave that one open, and say so in the variant's
text.

**Sources.** Rattle skill [[4]](../SOURCES.md#ref-4); [TigerStyle,
Safety](https://github.com/tigerbeetle/tigerbeetle/blob/main/docs/TIGER_STYLE.md#safety) [[15]](../SOURCES.md#ref-15);
segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: SEI CERT
([MSC01-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/miscellaneous-msc/msc01-c))
[[23]](../SOURCES.md#ref-23).

<a id="err-need-more"></a>
### ERR-NEED-MORE: Keep "not yet" apart from "wrong"

**should** · check: review · standing: practice

A parser that gets its input in pieces has two different results for "the input is wrong" and "the input isn't all
here yet". The first is final. After the second the caller reads more and asks again.

**Why.** A caller that can't tell them apart either gives up on a slow peer or waits forever on a broken one. Wuffs
builds the same split into its statuses. In house code about ten crates call the second case `More`, as a variant of
what the parser returns and not of its error. The crates that pull bytes from a source have another split: `Invalid`
for bad data, and `Unread(Fault)` for a source that gave nothing.

**Do**

```rattle
/// How far a line has come.
#[derive(Clone, Copy, Drop)]
pub enum Line {
    /// Its end isn't here yet: read more.
    More,
    /// It ends before this place.
    Done(usize),
    /// It is longer than `LINE_MOST`, so more bytes can't help.
    TooLong,
}
```

**Don't**

```rattle
// Unwise: does None mean "read more" or "close the connection"?
pub fn line_end(bytes: &[u8]) -> Option<usize>
```

**Sources.** [Wuffs, Statuses](https://github.com/google/wuffs/blob/main/doc/note/statuses.md)
[[18]](../SOURCES.md#ref-18); segments-rs practice [[8]](../SOURCES.md#ref-8).

## The error type

<a id="err-enum"></a>
### ERR-ENUM: Make the error one small enum

**should** · check: review · standing: practice

Give a crate one small enum of its own for its errors, with unit variants or small fields, derived
`Clone, Copy, PartialEq, Eq, Drop`. Its `///` text starts with "Why", and each variant has a `///` line. Use no
`Box<dyn Error>` and no text as an error.

**Why.** A clause can name a variant (`types.Fault.Empty`), and it can say nothing useful of a `dyn`. With `Copy` and
`Drop` the value is free to pass around, and with `Eq` a test can compare it. In house code 124 of the 136 error
types are enums, with a median of 5 variants, and about nine in ten of the commonly named ones have text that starts
with "Why".

**Do**

```rattle
/// Why a line isn't read.
#[derive(Clone, Copy, PartialEq, Eq, Drop)]
pub enum Fault {
    /// It has no bytes.
    Empty,
    /// It is longer than `LINE_MOST`.
    TooLong,
}
```

**Exceptions.** Where a protocol defines numbers for its errors, a function at the protocol's edge may return that
number.

**Sources.** Rust API Guidelines
([C-GOOD-ERR](https://rust-lang.github.io/api-guidelines/interoperability.html#c-good-err))
[[10]](../SOURCES.md#ref-10); Clippy
([`result_unit_err`](https://rust-lang.github.io/rust-clippy/master/index.html#result_unit_err))
[[13]](../SOURCES.md#ref-13); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: Comprehensive Rust ([Dynamic
Error Types](https://google.github.io/comprehensive-rust/error-handling/error.html),
[anyhow](https://google.github.io/comprehensive-rust/error-handling/anyhow.html)) [[16]](../SOURCES.md#ref-16); Google
style guides ([Go: Error structure](https://google.github.io/styleguide/go/best-practices#error-structure), [Rust:
Specific guidance for important traits](https://google.github.io/styleguide/rustguide.html#important-traits))
[[41]](../SOURCES.md#ref-41).

<a id="err-names"></a>
### ERR-NAMES: Name an error for what is wrong

**should** · check: review · standing: decision

Name the error type for the kind of failure, and keep one word for one kind throughout a project. Name the variants by
adjectives or noun phrases for what is wrong: `Malformed`, `TooLong`, `NoMemory`. Don't number them, and don't name
them after the function that failed.

**Why.** Rust's library names errors verb, object, `Error`, as in `ParseIntError`. House code took short nouns instead
and never settled on one: `Fault` has 33 definitions, `Refusal` 15, `Error` 11, `Trouble` 9, `Refused` 5, `Problem` 5,
and others fewer. Running out of memory is `NoMemory` 30 times, `Memory` 20 and `OutOfMemory` 4. Any of these is fine
alone. A reader who meets three of them looks for a difference that isn't there. The house vocabulary is in
[SEG-CRATE-ERROR-WORDS](../segments/crates.md#seg-crate-error-words). Google's Python guide
([Exceptions](https://google.github.io/styleguide/pyguide.html#s2.4-exceptions)) ends each such name in `Error`, and
the Ruby Style Guide ([Standard Exceptions](https://rubystyle.guide/#standard-exceptions)) prefers the standard
library's own. A crate's own enum is needed here, since a clause names its variants, and one ending for all of them
would tell a reader nothing about the kind.

**Do**

```rattle
pub enum Fault {
    Malformed,
    TooLong,
    NoMemory,
}
```

**Don't**

```rattle
// Unwise: none of these says what is wrong with the input.
pub enum ParseLineError {
    Error1,
    ParseLineFailed,
    Other,
}
```

**Sources.** Rust API Guidelines ([C-WORD-ORDER](https://rust-lang.github.io/api-guidelines/naming.html#c-word-order))
[[10]](../SOURCES.md#ref-10); Microsoft Rust Guidelines
([M-SHORT-NAMES](https://github.com/microsoft/rust-guidelines/blob/main/src/guidelines/universal/M-SHORT-NAMES.md))
[[14]](../SOURCES.md#ref-14); segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="err-text"></a>
### ERR-TEXT: Give text for people by one method

**should** · check: review · standing: practice

Don't implement `Display`, `Debug` or `Error` for a library's error. If people will read it, give it
`fn text(self) -> &'static [u8]`, which returns half a sentence in lower case with no period. The program joins that
into its message.

**Why.** This departs from C-GOOD-ERR and C-DEBUG on purpose. Formatting pulls in code with weak contracts, and a
`Display` impl can meet its contract by returning an error. A constant byte string is total, takes no memory, and can
be joined to a name and a colon. House code has 31 such methods in 25 crates and no `Display` or `Debug` impl. The
form of the text, lower case with no final period, is Rust's own. ANSSI's guide
([LANG-ERRWRAP](https://anssi-fr.github.io/rust-guide/errors.html#LANG-ERRWRAP)) and Comprehensive Rust ([Error Type
Compatibility](https://google.github.io/comprehensive-rust/error-handling/compatibility.html)) also ask for the three
traits, so that errors of different crates fit together. The price there is a contract that says little, and this
guide won't pay it.

**Do**

```rattle
impl Fault {
    /// The reason in words, to follow a file's name and a colon.
    pub fn text(self) -> &'static [u8] {
        match self {
            Fault::Empty => b"the line is empty",
            Fault::TooLong => b"the line is too long",
        }
    }
}
```

**Sources.** [Rust documentation, the standard library](https://doc.rust-lang.org/std/) [[11]](../SOURCES.md#ref-11);
Rust API Guidelines ([C-GOOD-ERR](https://rust-lang.github.io/api-guidelines/interoperability.html#c-good-err))
[[10]](../SOURCES.md#ref-10); Rattle skill [[4]](../SOURCES.md#ref-4); segments-rs practice
[[8]](../SOURCES.md#ref-8). Also in: [Google style guides, Go: Error
strings](https://google.github.io/styleguide/go/decisions#error-strings) [[41]](../SOURCES.md#ref-41).

<a id="err-where"></a>
### ERR-WHERE: Say where the input is wrong

**should** · check: review · standing: decision

A parser's error for text that people write says where the fault is: a struct with the place and the reason,
`{ at: usize, why: Fault }`, or a place in the variant, `Syntax(usize)`. Use one form within a crate.

**Why.** "The file is wrong" sends a person through the whole file. House code has three forms: a struct of place and
reason, a number in each variant, and no place at all, which is usual in binary formats. The guide takes either of the
first two. The struct is better where most variants would carry the number, and the variant where only some have a
place.

**Do**

```rattle
/// Where a text is wrong, and why.
#[derive(Clone, Copy, PartialEq, Eq, Drop)]
pub struct Problem {
    /// How many bytes into the text it is.
    pub at: usize,
    pub why: Fault,
}
```

**Exceptions.** Binary formats that no person edits, and checks where the place would tell an attacker something.

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8); BoringSSL [[19]](../SOURCES.md#ref-19).

## Passing errors on

<a id="err-convert"></a>
### ERR-CONVERT: Convert errors where a reader can see it

**should** · check: review · standing: practice

Turn one crate's error into another's by a `match` or by a named function, not by a `From` impl behind `?` or by a
closure in `map_err`. Use `?` where the types already agree, and `let .. else { return ..; }` to leave early.

**Why.** Microsoft's guide prefers `From` for this (M-FROM-ERROR). Here a conversion often carries a claim, such as
"no memory stays no memory", and a named function has a contract that states it. Closures are harder to prove things
about than functions. House code has 2 `From` impls and 64 uses of `map_err`, nearly all in one crate, against 9,578
uses of `?` where the types agree. Comprehensive Rust ([Try
Conversions](https://google.github.io/comprehensive-rust/error-handling/try-conversions.html)) teaches `From` impls
too, so that `?` converts without being asked.

**Do**

```rattle
/// The reader's fault as this crate's error.
fn from_reader(fault: Fault) -> Error {
    match fault {
        Fault::NoMemory => Error::NoMemory,
        Fault::Closed => Error::CutShort,
    }
}
```

**Don't**

```rattle
// Unwise: the cause is gone, and the closure is one more thing to prove about.
let line = read(source).map_err(|_| Error::CutShort)?;
```

**Sources.** Rattle skill [[4]](../SOURCES.md#ref-4); Microsoft Rust Guidelines
([M-FROM-ERROR](https://github.com/microsoft/rust-guidelines/blob/main/src/guidelines/libs/ux/M-FROM-ERROR.md))
[[14]](../SOURCES.md#ref-14); Clippy
([`map_err_ignore`](https://rust-lang.github.io/rust-clippy/master/index.html#map_err_ignore))
[[13]](../SOURCES.md#ref-13); segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="err-report-once"></a>
### ERR-REPORT-ONCE: Return an error or print it, not both

**should** · check: review · standing: decision

A function that returns an error doesn't also print it. In a program, one place turns errors into messages, near
`main`. A library prints nothing.

**Why.** Google's Go guide asks for one of the two, since each level that both logs and returns tells the same failure
once more, and a reader takes three lines for three faults. In Rattle there is a second reason. A function that prints
has IO clauses, and so has everything that calls it. One that only returns the error can be total, and is easier to
prove and to test.

**Do**

```rattle
let Some(byte) = packet.get(0) else {
    return Err(Fault::Empty);
};
```

**Don't**

```rattle
let Some(byte) = packet.get(0) else {
    // Unwise: the caller reports the same fault again.
    let _ = write_all(STDERR, b"the packet is empty\n");
    return Err(Fault::Empty);
};
```

**Exceptions.** An error that is dealt with on the spot and goes no further, such as one bad line that a program skips.

**Sources.** [Google style guides, Go: Logging
errors](https://google.github.io/styleguide/go/best-practices#error-logging) [[41]](../SOURCES.md#ref-41). See also
[EFF-DECIDE-THEN-ACT](15-effects.md#eff-decide-then-act).

<a id="err-memory"></a>
### ERR-MEMORY: Return an error when memory runs out

**should** · check: review · standing: practice

Allocate with the `try_` methods, and return the crate's "no memory" variant when one fails.

**Why.** `push` and its like abort the process when the heap is full, and a contract doesn't rule that out by itself.
Code that uses only the `try_` methods can list `fallible_allocations` in `specs/Allows.antt`, and then a program's
limit can promise that it never aborts for lack of heap.

**Do**

```rattle
if out.try_extend_from_copies(line).is_err() {
    return Err(Error::NoMemory);
}
```

**Don't**

```rattle
// Unwise in a library: this aborts the caller's process if the heap is full.
out.extend_from_slice(line);
```

**Exceptions.** A short-lived tool that has nothing to save may abort, if it says so.

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2); segments skill [[7]](../SOURCES.md#ref-7); segments-rs
practice [[8]](../SOURCES.md#ref-8). Also in: SEI CERT
([MEM11-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/memory-management-mem/mem11-c))
[[23]](../SOURCES.md#ref-23). See also [MEM-TRY-ALLOC](11-memory.md#mem-try-alloc).
