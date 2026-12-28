<!-- SPDX-FileCopyrightText: 2026 Andrii Co. -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Tests and examples

Proofs don't replace tests here. They change what tests are for. A proof shows that the code meets its contract. Tests
show that the contract and the spec mean what the standard means, and that the trusted front end compiled what you
wrote. They also cover what the contract leaves open. So a test compares the code with the world outside it, and never
with itself.

## Why and what to test

<a id="test-still-needed"></a>
### TEST-STILL-NEEDED: Test every library, also a proved one

**must** · check: review · standing: practice

Give every library tests, also one whose functions all have full contracts. Test the results against the outside
world, and test what the contract doesn't promise.

**Why.** A spec can be wrong, and then a proof shows that the code is wrong in the same way. The step from source to
MIR is trusted and not proved, and upstream says that it silently miscompiles some programs. A run also shows that the
code gets anywhere at all, since a program that runs out of stack at once meets any contract. Of 296 main house
libraries, 276 have a test target.

**Do**

```rattle
// `max` is proved equal to `specs.larger`. The test checks that `larger` means what a person means.
#[test]
fn gives_the_larger()
    panics_only_if { ⊤ }
{
    assert!(max(3, 7) == 7);
    assert!(max(7, 3) == 7);
}
```

**Exceptions.** None for a crate that others use. If one has no tests yet, its text says so.

**Sources.** Rattle threat model [[3]](../SOURCES.md#ref-3); Rattle guide [[1]](../SOURCES.md#ref-1); segments skill
[[7]](../SOURCES.md#ref-7); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: [Kani blog, Fitting stream
frames into a QUIC
packet](https://model-checking.github.io/kani-verifier-blog/2023/05/30/how-s2n-quic-uses-kani-to-inspire-confidence.html#fitting-stream-frames-into-a-quic-packet)
[[28]](../SOURCES.md#ref-28).

<a id="test-independent-values"></a>
### TEST-INDEPENDENT-VALUES: Take expected values from somewhere else

**must** · check: review · standing: practice

Take expected values from the standard's own test vectors, or from an independent implementation that you run as a
separate program. Never take them from the code under test. Say at the top of the test file where they come from.
Don't copy the other implementation's source.

**Why.** A value that was printed by the code and pasted into its test shows only that the code hasn't changed. It
turns a bug into the expected answer. Of 320 house test files, 286 name the source of their values.

**Do**

```rattle
// Expected values: the test vectors of RFC 4648 section 10.
#[test]
fn matches_rfc_4648()
    panics_only_if { ⊤ }
{
    let mut out = [0u8; 64];
    assert!(encode(b"foobar", &mut out, 0) == Some(8));
    assert!(&out[..8] == b"Zm9vYmFy");
}
```

**Don't**

```rattle
// Unwise: the code is compared with itself, so this passes whatever `encode` writes.
let expected = encode(b"foobar", &mut other, 0);
assert!(encode(b"foobar", &mut out, 0) == expected);
```

**Exceptions.** A round trip, such as decoding what was encoded, is a good test beside independent values, and no
replacement for them.

**Sources.** Rattle skill [[4]](../SOURCES.md#ref-4); Microsoft Rust Guidelines
([M-TAUTOLOGICAL-TESTS](https://github.com/microsoft/rust-guidelines/blob/main/src/guidelines/ai/M-TAUTOLOGICAL-TESTS.md))
[[14]](../SOURCES.md#ref-14); segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="test-refusals"></a>
### TEST-REFUSALS: Test each way of refusing

**should** · check: review · standing: practice

Write one test for each error variant, with the exact input that causes it, and match the variant and not its text.
Test inputs on both sides of each limit: the largest that is taken and the smallest that isn't.

**Why.** Contracts often say less about failure than about success, so refusals are where a wrong answer gets past the
proof. A parser that refuses good input still meets a contract whose `None` or `Err` arm is `⊤`.

**Do**

```rattle
#[test]
fn refuses_each_bad_length()
    panics_only_if { ⊤ }
{
    assert!(matches!(parse(b""), Err(Fault::Empty)));
    assert!(matches!(parse(&[1u8; 65]), Err(Fault::TooLong)));
    assert!(parse(&[1u8; 64]).is_ok());
}
```

**Sources.** [TigerStyle, Safety](https://github.com/tigerbeetle/tigerbeetle/blob/main/docs/TIGER_STYLE.md#safety)
[[15]](../SOURCES.md#ref-15); [s2n, Tests](https://github.com/aws/s2n-tls/blob/main/docs/DEVELOPMENT-GUIDE.md#tests)
[[20]](../SOURCES.md#ref-20); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: [Google style guides, Go
Decisions: Test error semantics](https://google.github.io/styleguide/go/decisions#test-error-semantics)
[[41]](../SOURCES.md#ref-41). See also [ERR-EVERY-CASE](07-errors.md#err-every-case).

<a id="test-cover-the-gap"></a>
### TEST-COVER-THE-GAP: Test exactly what the contract leaves open

**should** · check: review · standing: decision

Where a contract leaves something to tests, such as an arm that is `⊤` or a result with only bounds, write a test for
that very thing. Say in the crate's text which part is proved and which is only tested.

**Why.** An open arm is fine if it is known. It is a trap if a reader takes "proved" for "correct". About 100 house
crates say in words that their contracts are bounds and that tests check the rest. Others leave `None` at `⊤` with no
word about it: of 797 public functions that give an `Option` or a `Result` and have an `ensures`, 473 leave some
failure open. The guide asks for the word and the test.

**Do**

```rattle
/// Writes the token's text into `out`. Returns its length, or None if it doesn't fit.
///
/// Proved: the length fits in `out`. Only tested: the text itself, and that None comes only when
/// `out` is too short.
pub fn write(secret: &[u8; 32], out: &mut [u8]) -> Option<usize>
    ensures { elim result [ Some n ↦ n ≤ length out.new | None ↦ ⊤ ] }
```

```rattle
#[test]
fn fails_only_when_too_short()
    panics_only_if { ⊤ }
{
    assert!(write(&[7u8; 32], &mut [0u8; 43]) == Some(43));
    assert!(write(&[7u8; 32], &mut [0u8; 42]).is_none());
}
```

**Sources.** segments skill [[7]](../SOURCES.md#ref-7); segments-rs practice [[8]](../SOURCES.md#ref-8). See also
[CON-ALL-OUTCOMES](12-contracts.md#con-all-outcomes) and [DOC-PROVED-TESTED](05-docs.md#doc-proved-tested).

<a id="test-break-it"></a>
### TEST-BREAK-IT: Test a contract by breaking the body

**must** · check: review · standing: practice

A unit test runs the code on chosen inputs and checks the code. To check a contract, change the body in a small way
that makes it wrong, and see the build refuse it. Do both. [CON-BREAK-THE-BODY](12-contracts.md#con-break-the-body)
has the rule in full.

**Why.** Passing tests say nothing of whether the contract would notice a bug, and a passing proof says nothing of it
either. A broken body that still builds shows a missing clause. If a unit test catches it, the gap is at least
covered. Look at why the build refused: a failed bounds check or an invariant that no longer fits doesn't speak for
the contract.

**Do**

```rattle
// Tried and put back: `y` and `x` swapped. The build has to refuse it at the goal `returns`.
pub fn max(x: u8, y: u8) -> u8
    ensures { result ≡ specs.larger x y }
{
    if x < y { x } else { y }
}
```

**Sources.** Rattle skill [[4]](../SOURCES.md#ref-4); segments skill [[7]](../SOURCES.md#ref-7); segments-rs practice
[[8]](../SOURCES.md#ref-8).

## Writing tests

<a id="test-proved-too"></a>
### TEST-PROVED-TOO: Expect a test to be proved

**must** · check: build · standing: practice

Write a `#[test]` function as code that has to prove, because every build of the crate proves it. Only `bazel test`
runs it. Under `#![total]` or `#![never_panics]`, give each test and each helper that asserts `panics_only_if { ⊤ }`.

**Why.** Without the clause each `assert!` is a goal that it can't fail. With it, the test may panic and still has to
end. A failed assertion in a confined crate shows no place and no values, so keep each test small and let its name say
what went wrong. [Google's Go guide](https://google.github.io/styleguide/go/decisions#useful-test-failures) asks for
more: a message with the input, what came and what was expected, and a test that goes on after a failure. That is
better where the runner can do it. Here several small tests, each with one input, come closest.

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
// Refused under `#![total]`: nothing allows the assertion to panic.
#[test]
fn takes_43_characters() {
    let mut out = [0u8; 64];
    assert!(write(&[7u8; 32], &mut out) == Some(43));
}
```

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2); segments skill [[7]](../SOURCES.md#ref-7); segments-rs
practice [[8]](../SOURCES.md#ref-8). See also [ERR-TESTS](07-errors.md#err-tests).

<a id="test-rule"></a>
### TEST-RULE: Give each crate a `rattle_test`

**must** · check: review · standing: practice

Add a `rattle_test` beside the library, named `NAME_test`, with `crate = ":NAME"`. Without it the crate's tests are
proved and never run.

**Why.** Nothing warns of tests that never run. `bazel test //...` even exits with 0 if some other crate has a test,
so a missing rule looks like success.

**Do**

```starlark
load("@rattle//bazel:rules.bzl", "rattle_library", "rattle_test")

rattle_library(
    name = "token",
    deps = [
        "@base64//:base64",
        "@rattle//library/std",
    ],
)

rattle_test(
    name = "token_test",
    size = "small",
    crate = ":token",
)
```

**Sources.** segments skill [[7]](../SOURCES.md#ref-7); segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="test-names"></a>
### TEST-NAMES: Name a test by what is true

**should** · check: review · standing: practice

Name a test as a statement in the present tense: `refuses_a_bad_length`, `reads_every_form`. Don't start it with
`test_`. [NAME-TEST](04-names.md#name-test) has the rule in full.

**Why.** A failed assertion shows no values, so the name is most of what a reader of the log gets. None of 7,526 house
tests has the prefix.

**Do**

```rattle
#[test]
fn refuses_a_bad_length()
```

**Don't**

```rattle
#[test]
fn test_length_2()
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: [Google style guides, Go Decisions: Subtest
names](https://google.github.io/styleguide/go/decisions#subtest-names) [[41]](../SOURCES.md#ref-41).

<a id="test-files"></a>
### TEST-FILES: Keep tests in files of their own

**must** · check: review · standing: practice

Put tests in `src/tests.rt`, declared by `#[cfg(test)] mod tests;`. If a script wrote the file, its first lines say
which script and where the values come from. [CRATE-TESTS-FILE](02-crates.md#crate-tests-file) has the rule in full.

**Why.** Code files stay short enough to review, and a syntax error in a test then can't fail an unproved build of the
crate. A generated file that doesn't name its script gets edited by hand and is then overwritten.

**Do**

```rattle
// Written by SCRIPT. Expected values: FIPS 180-4's examples.

use crate::sha256;
```

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in:
[Google style guides, Go Decisions: Tests in the same
package](https://google.github.io/styleguide/go/decisions#test-same-package) [[41]](../SOURCES.md#ref-41).

<a id="test-whole-messages"></a>
### TEST-WHOLE-MESSAGES: Compare a text whole

**should** · check: review · standing: practice

Compare a message, a help text or a file that people will read byte for byte, from its first byte to its last. Don't
look for a fragment in it.

**Why.** A fragment stays right while the rest goes wrong: a missing line end, a doubled word, a value in the wrong
place. The whole text in the test also shows a reviewer what the user will see. [Google's Go
guide](https://google.github.io/styleguide/go/decisions#test-error-semantics) warns against telling errors apart by
their text, which gets reworded. Both hold: [TEST-REFUSALS](#test-refusals) matches the variant, and this rule is for
the one test of the text itself.

**Do**

```rattle
let n = explain(Fault::TooLong, &mut out);
assert!(&out[..n] == b"token: the secret is too long\n");
```

**Don't**

```rattle
// Unwise: it says nothing of the rest of the line.
assert!(out[..n].starts_with(b"token"));
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: [Google style guides, Go Decisions: Full
structure comparisons](https://google.github.io/styleguide/go/decisions#compare-full-structures)
[[41]](../SOURCES.md#ref-41).

<a id="test-not-anothers-bytes"></a>
### TEST-NOT-ANOTHERS-BYTES: Compare byte for byte only what is fixed

**should** · check: review · standing: decision

Compare bytes with an expected value only where your own crate or a standard fixes them. If another crate wrote them
and is free to write them differently, read them back and compare what they mean.

**Why.** A compressor may choose other blocks in its next version, and a JSON writer another order of fields. Both are
still right, and a test that holds them to the old bytes fails for a change that broke nothing. After a few of those
people stop reading what a failure says. This limits [TEST-WHOLE-MESSAGES](#test-whole-messages), which is about texts
of your own.

**Exceptions.** A program that promises the same output for the same input, such as one that makes archives whose
hashes are published. There the bytes are the promise.

**Sources.** [Google style guides, Go Decisions: Compare stable
results](https://google.github.io/styleguide/go/decisions#compare-stable-results) [[41]](../SOURCES.md#ref-41).

<a id="test-no-timing"></a>
### TEST-NO-TIMING: Keep the clock, the network and the order out of tests

**may** · check: review · standing: practice

Write tests whose result depends on nothing but the code. Pass the time and random bytes as fixed values, and don't
rely on another test having run first. Measure speed and timing with a program of its own.

**Why.** Each test runs in a process of its own, so nothing carries over from one to the next. A test that depends on
a busy machine or a remote host fails for reasons that aren't in the change. Libraries that do no IO make this easy.

**Do**

```rattle
let mut limit = RateLimit::new(10_000, 1);
assert!(limit.allow(50_000));
assert!(!limit.allow(50_001));
assert!(limit.allow(60_000));
```

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2); [Wuffs, Hermeticity: Timing and Other
Attacks](https://github.com/google/wuffs/blob/main/doc/note/hermeticity.md#timing-and-other-attacks)
[[18]](../SOURCES.md#ref-18); Microsoft Rust Guidelines
([M-MOCKABLE-SYSCALLS](https://github.com/microsoft/rust-guidelines/blob/main/src/guidelines/libs/resilience/M-MOCKABLE-SYSCALLS.md))
[[14]](../SOURCES.md#ref-14); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: Google style guides ([Go
Decisions: Subtests](https://google.github.io/styleguide/go/decisions#subtests), [Go Best Practices: When to use a
custom TestMain entrypoint](https://google.github.io/styleguide/go/best-practices#t-custom-main))
[[41]](../SOURCES.md#ref-41). See also
[EFF-TIME-AND-RANDOM-ARE-ARGUMENTS](15-effects.md#eff-time-and-random-are-arguments).

<a id="test-setup-where-used"></a>
### TEST-SETUP-WHERE-USED: Let each test show its own input

**should** · check: review · standing: decision

Make a test's input in the test, or by a call of a helper whose name says what it makes. Put into a shared helper only
what every test that calls it needs.

**Why.** A reader of a failed test should see from the test what went in. A large common setup hides that, and it
can't be changed for one test without a look at all the others. Each test here is proved as well, so what a helper
makes but the test doesn't use adds goals and facts to its proof.

**Do**

```rattle
let mut limit = RateLimit::new(10_000, 1);
assert!(limit.allow(50_000));
```

**Sources.** [Google style guides, Go Best Practices: Keep setup code scoped to specific
tests](https://google.github.io/styleguide/go/best-practices#t-common-setup-scope) [[41]](../SOURCES.md#ref-41).

## Examples and programs

<a id="test-example"></a>
### TEST-EXAMPLE: Ship an example that is built, proved and tested

**should** · check: review · standing: practice

Give each library an example crate that is built with it: a `//!` sentence that says what it shows, one to three short
functions with `///` text for a caller, then its tests. Let it call each main function of the library at least once.

**Why.** An example in a comment goes stale, and one that is a crate can't, since the build proves it. The proof also
shows that a caller can meet each `requires`. One that no caller can meet makes its contract say nothing, and the
library's own proof doesn't notice.

**Do**

```rattle
//! Keeps the low readings of a sensor.

#![targets("x86_64-linux")]
#![total]

/// The readings below 100, in their order.
pub fn low(readings: &[u32]) -> Vec<u32> {
    sift::small(readings, 100)
}

#[test]
fn keeps_the_low_ones()
    panics_only_if { ⊤ }
{
    assert!(low(&[30, 250, 70]).as_slice() == [30u32, 70].as_slice());
}
```

**Sources.** Rust API Guidelines
([C-EXAMPLE](https://rust-lang.github.io/api-guidelines/documentation.html#c-example)) [[10]](../SOURCES.md#ref-10);
segments skill [[7]](../SOURCES.md#ref-7); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: [Effective Dart,
CONSIDER including code samples in doc
comments](https://dart.dev/effective-dart/documentation#consider-including-code-samples-in-doc-comments)
[[42]](../SOURCES.md#ref-42). See also [API-EXAMPLE](06-api.md#api-example).

<a id="test-programs"></a>
### TEST-PROGRAMS: Test a program from outside

**should** · check: review · standing: practice

Put what a program decides in a library, and test it there. Test the finished program by a script that runs it and
checks its exit status and its words, on good input and on bad.

**Why.** `main` does IO, and what is worth checking about it is what a user sees: the status, what goes to standard
output and what goes to standard error. Only a run of the verified executable shows that it gets that far. No house
program has a `rattle_test`: scripts run them.

**Do**

```sh
status=0
bazel-bin/token --length nine > out.txt 2> err.txt || status=$?
test "$status" -eq 2
test ! -s out.txt
printf 'token: the length is no number: nine\n' | cmp - err.txt
```

**Sources.** Rattle threat model [[3]](../SOURCES.md#ref-3); Rust CLI book [[48]](../SOURCES.md#ref-48); segments-rs
practice [[8]](../SOURCES.md#ref-8). See also [EFF-DECIDE-THEN-ACT](15-effects.md#eff-decide-then-act).
