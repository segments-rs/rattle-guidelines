<!-- SPDX-FileCopyrightText: 2026 Andrii Co. -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Numbers, casts and indices

In Rattle an operator on numbers is a claim. `a + b` says that the sum fits, `a[i]` that the place is there, and
`n as u8` that the number is small enough. The build asks for a proof of each, and nothing checks any of them at run
time. This chapter is about writing arithmetic whose goals follow from what the code has just tested, and about the
difference between a number in the code and the same number in a clause.

## Goals

<a id="num-goals"></a>
### NUM-GOALS: Know the goal of each operator

**must** · check: build · standing: practice

Every operator, index and cast in the table makes a goal, and none is checked at run time. Write the code so that each
goal follows from facts at hand: test the bound first, and then compute.

**Why.** Rust checks an index and, in a debug build, a sum. Rattle checks neither and proves both. A goal that a test
just above it answers is closed by the default tactic. One that rests on something far away needs an invariant or a
clause to carry it.

| You write | You prove |
|---|---|
| `a + b`, `a - b`, `a * b`, `-a` | It doesn't overflow. |
| `a / b`, `a % b` | `b` isn't zero, and the quotient doesn't overflow. |
| `a << n`, `a >> n` | `n` isn't negative, and is less than `a`'s number of bits. |
| `a[i]` | `i` is in bounds. |
| `&a[i..j]` | The range fits, and on text it falls on characters' boundaries. |
| `n as u8` | The number fits. |
| Arithmetic on `f32` or `f64` | The result isn't a NaN. |

**Do**

```rattle
let first = if at < bytes.len() { bytes[at] } else { 0 };
```

**Don't**

```rattle
// Refused, unless a clause or an invariant bounds `at`.
let first = bytes[at];
```

**Exceptions.** In the Rust dialect these operators panic, wrap or cut as in Rust, and leave no goal. The operators of
`Simd` have none either: see [MEM-SIMD](11-memory.md#mem-simd).

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle reference [[2]](../SOURCES.md#ref-2); Clippy
([`arithmetic_side_effects`](https://rust-lang.github.io/rust-clippy/master/index.html#arithmetic_side_effects),
[`indexing_slicing`](https://rust-lang.github.io/rust-clippy/master/index.html#indexing_slicing))
[[13]](../SOURCES.md#ref-13). Also in: SEI CERT
([INT30-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/rules/integers-int/int30-c),
[INT32-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/rules/integers-int/int32-c),
[INT33-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/rules/integers-int/int33-c),
[INT34-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/rules/integers-int/int34-c),
[ARR30-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/rules/arrays-arr/arr30-c),
[FLP34-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/rules/floating-point-flp/flp34-c))
[[23]](../SOURCES.md#ref-23); ANSSI Rust guide
([LANG-ARRINDEXING](https://anssi-fr.github.io/rust-guide/errors.html#LANG-ARRINDEXING)) [[24]](../SOURCES.md#ref-24).

<a id="num-check-first"></a>
### NUM-CHECK-FIRST: Test before you compute

**should** · check: review · standing: practice

Test a bound before the arithmetic that needs it, in a form that can't overflow itself: `len <= MOST - used`, not
`used + len <= MOST`. For a place in untrusted input use `checked_add` with `?`.

**Why.** The sum in the test has a goal of its own, and with numbers from outside it doesn't hold. The subtraction
has one too, that `used` is at most `MOST`, which the code's own invariant gives.

**Do**

```rattle
/// Whether `len` more bytes fit.
#[total]
pub fn has_room(used: usize, len: usize) -> bool
    requires { used ≤ types.MOST }
    ensures { result ≡ leb (used + len) types.MOST }
{
    len <= MOST - used
}
```

**Don't**

```rattle
// Refused: `used + len` may overflow, since nothing bounds `len`.
used + len <= MOST
```

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); [TigerStyle,
Safety](https://github.com/tigerbeetle/tigerbeetle/blob/main/docs/TIGER_STYLE.md#safety) [[15]](../SOURCES.md#ref-15);
segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: SEI CERT
([INT04-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/integers-int/int04-c))
[[23]](../SOURCES.md#ref-23).

<a id="num-index"></a>
### NUM-INDEX: Read untrusted bytes through `get`

**should** · check: review · standing: practice

Read a place that input chose through `get`, or through a small helper that returns an `Option`, such as `byte`,
`two` or `four`. Use `xs[i]`, `split_at` and sub-slices where the bound is proved. Don't index and hope.

**Why.** An index whose bound comes from the input has a goal that is false. `get` turns that case into a value, and
`?` passes it on. Where the bound is known, a plain index says so and does no test.

**Do**

```rattle
/// The big-endian number at `at`, or None if the bytes end before it does.
fn two(bytes: &[u8], at: usize) -> Option<u16> {
    let high = *bytes.get(at)?;
    let low = *bytes.get(at.checked_add(1)?)?;
    Some(u16::from_be_bytes([high, low]))
}
```

**Don't**

```rattle
// Refused: the length that the packet names needn't be there.
let body = &packet[2..2 + len];
```

**Sources.** Rattle skill [[4]](../SOURCES.md#ref-4); Clippy
([`indexing_slicing`](https://rust-lang.github.io/rust-clippy/master/index.html#indexing_slicing))
[[13]](../SOURCES.md#ref-13); [Wuffs, Bounds
Checking](https://github.com/google/wuffs/blob/main/doc/note/bounds-checking.md) [[18]](../SOURCES.md#ref-18);
segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: ANSSI Rust guide
([LANG-ARRINDEXING](https://anssi-fr.github.io/rust-guide/errors.html#LANG-ARRINDEXING)) [[24]](../SOURCES.md#ref-24).

## Choosing the operation

<a id="num-methods"></a>
### NUM-METHODS: Pick the method by what the sum means

**should** · check: review · standing: practice

Choose by meaning: a plain operator where a bound is at hand, `checked_*` where the numbers come from outside,
`saturating_*` for a limit, and `wrapping_*` only where a standard asks for wrapping.

**Why.** Each says something else to a reader and in a contract. A plain operator claims that the sum is exact.
`checked_add` gives the exact sum or `None`. `saturating_add` stops at the largest number, which is right for a limit
and wrong for a place. `wrapping_add` gives the sum modulo the width. ANSSI's guide
([LANG-ARITH](https://anssi-fr.github.io/rust-guide/integer.html#LANG-ARITH)) asks for a named method wherever an
overflow is possible. A proved goal says that it isn't, so the plain operator is right here. In the Rust dialect,
where nothing is proved of it, follow ANSSI.

| Use | For | Example |
|---|---|---|
| `a + b` | Numbers with a proved bound | A counter below a length |
| `checked_add` | A place or a size from input | `at.checked_add(len)?` |
| `saturating_add` | A limit, where "at least that many" is enough | `limit.saturating_add(1)` |
| `wrapping_add` | A hash, or a counter modulo 2^32 | SHA-256's word sums |

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle reference [[2]](../SOURCES.md#ref-2); segments-rs
practice [[8]](../SOURCES.md#ref-8). Also in: ANSSI Rust guide
([LANG-ARITH](https://anssi-fr.github.io/rust-guide/integer.html#LANG-ARITH)) [[24]](../SOURCES.md#ref-24).

<a id="num-wrap-means-wrap"></a>
### NUM-WRAP-MEANS-WRAP: Wrap only where wrapping is meant

**should** · check: review · standing: decision

Don't write `wrapping_add` to get rid of an overflow goal that you believe holds. If a crate does it to keep its
proofs small, its `//!` text says that those sums are believed not to wrap and that this isn't proved.

**Why.** The method makes the goal go away and the bug stay: a sum that wraps by mistake gives a wrong number, and
nothing says so. House code uses `wrapping_*` with both meanings. Three cryptographic crates write their arithmetic
that way so that no proof has to carry the bounds, leave the results to tests, and say so. The guide allows that only
with the sentence. The plain operator is the better choice where the proof can be had.

**Do**

```rattle
//! The sums of limbs are written with `wrapping_add`. None of them is believed to wrap. That isn't
//! proved, and the tests compare the results with those of a plain version.
```

**Don't**

```rattle
// Unwise: the goal is gone, and so is the claim that the total is right.
total = total.wrapping_add(size);
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8); Rattle guide [[1]](../SOURCES.md#ref-1). Also in: SEI
CERT
([INT30-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/rules/integers-int/int30-c))
[[23]](../SOURCES.md#ref-23); [Google style guides, C++: Integer
Types](https://google.github.io/styleguide/cppguide.html#Integer_Types) [[41]](../SOURCES.md#ref-41). See also
[FAST-NO-WRAP-TRICKS](18-speed.md#fast-no-wrap-tricks).

<a id="num-as"></a>
### NUM-AS: Convert with `as`

**should** · check: review · standing: practice

Convert between integer types with `as`. To cut a number on purpose, mask it first: `(x & 0xff) as u8`.

**Why.** Rust's `as` drops high bits without a word, so Clippy has lints against it and `From` is the advice there. In
plain Rattle `as` has the goal that the number fits, so it can't lose anything, and the advice turns around. The mask
says that the cut is meant, and it also proves that the rest fits. House code has 5,396 casts by `as`, no
`u32::from`, and 8 uses of `try_from`.

**Do**

```rattle
let low = (x & 0xff) as u8;
let high = (x >> 8 & 0xff) as u8;
```

**Don't**

```rattle
// Refused, unless x < 256 is known here.
let low = x as u8;
```

**Exceptions.** `try_from` where a number that doesn't fit is a case of its own. In the Rust dialect `as` cuts, as in
Rust, so Clippy's advice holds there.

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle reference [[2]](../SOURCES.md#ref-2); Clippy
([`as_conversions`](https://rust-lang.github.io/rust-clippy/master/index.html#as_conversions),
[`cast_possible_truncation`](https://rust-lang.github.io/rust-clippy/master/index.html#cast_possible_truncation),
[`cast_lossless`](https://rust-lang.github.io/rust-clippy/master/index.html#cast_lossless))
[[13]](../SOURCES.md#ref-13); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: SEI CERT
([INT31-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/rules/integers-int/int31-c))
[[23]](../SOURCES.md#ref-23); [Google style guides, C++:
Casting](https://google.github.io/styleguide/cppguide.html#Casting) [[41]](../SOURCES.md#ref-41).

## Types of numbers

<a id="num-types"></a>
### NUM-TYPES: Use unsigned numbers unless a value can be negative

**should** · check: review · standing: practice

Use `usize` for lengths and places, and the format's own unsigned width (`u8`, `u16`, `u32`, `u64`) for its numbers.
Use a signed type only where the value can be negative.

**Why.** A clause sees an unsigned number as a natural number, with the plain operators and nearly all of the lemmas.
A signed one is a `ℤ`, with operators of its own: `x <ℤ pos 100`, `x +ℤ pos 1`. TigerStyle avoids `usize`, since its
width depends on the target. A crate that says `#![targets("x86_64-linux")]` fixes that width at 64 bits. Google's C++
guide ([On Unsigned Integers](https://google.github.io/styleguide/cppguide.html#on-unsigned-integers)) goes the other
way and wants signed numbers with an assertion, because unsigned ones wrap in silence. Here a plain operator that
could wrap doesn't build, so that reason is gone.

**Do**

```rattle
pub struct Header {
    /// As it stands in the packet.
    pub length: u16,
    /// Where the body starts.
    pub body: usize,
}
```

**Don't**

```rattle
// Unwise: a length is never negative, and each clause about it now needs ℤ.
pub length: i32,
```

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2); Rattle skill [[4]](../SOURCES.md#ref-4); [BoringSSL,
Integers](https://github.com/google/boringssl/blob/main/STYLE.md#integers) [[19]](../SOURCES.md#ref-19); [TigerStyle,
Safety](https://github.com/tigerbeetle/tigerbeetle/blob/main/docs/TIGER_STYLE.md#safety) [[15]](../SOURCES.md#ref-15);
segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: SEI CERT
([INT01-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/integers-int/int01-c))
[[23]](../SOURCES.md#ref-23). See also [CRATE-TARGETS](02-crates.md#crate-targets).

<a id="num-no-floats"></a>
### NUM-NO-FLOATS: Leave floats to formats that have them

**should** · check: review · standing: practice

Use `f32` and `f64` only where the format or the task has them. Where a NaN is allowed, use `std::num::MaybeNan`.

**Why.** Float arithmetic has the goal that the result isn't a NaN. The default tactic doesn't know floats, so it
doesn't prove even `a * 2.0` for an argument `a`, which may be a NaN itself. Methods such as `mul_add` can still give
a NaN in a proved program. `MaybeNan` has no such goal, and says in the type what may come.

**Do**

```rattle
use std::num::MaybeNan;

fn doubled(value: MaybeNan<f64>) -> MaybeNan<f64> {
    value * 2.0
}
```

**Don't**

```rattle
// Unwise: integers do this too, and the tactic knows their goals.
let percent = (done as f64 / all as f64 * 100.0) as u32;
```

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle reference [[2]](../SOURCES.md#ref-2); Rattle skill
[[4]](../SOURCES.md#ref-4); Clippy
([`float_arithmetic`](https://rust-lang.github.io/rust-clippy/master/index.html#float_arithmetic))
[[13]](../SOURCES.md#ref-13); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: SEI CERT
([FLP02-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/floating-point-flp/flp02-c),
[FLP30-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/rules/floating-point-flp/flp30-c))
[[23]](../SOURCES.md#ref-23).

<a id="num-float-input"></a>
### NUM-FLOAT-INPUT: Refuse infinity as well as NaN from outside

**should** · check: review · standing: decision

Where a float comes from a file, a message or a person, test `is_finite()` where it enters, and refuse a NaN and an
infinity, unless the format has them.

**Why.** SEI CERT asks for this test because text and bytes can spell both, and either one spreads through later sums
and comparisons. The goal of a float operator covers only half of it: it says that the result isn't a NaN, and an
infinity isn't one. So an infinity can pass through a sum that is proved, and the trouble shows up later, where one
infinity is subtracted from another and the goal there can't be proved. A test at the entrance gives a fact that later
goals can use.

**Do**

```rattle
/// The value, or None if it is a NaN or an infinity.
pub fn accept(value: f64) -> Option<f64> {
    if value.is_finite() { Some(value) } else { None }
}
```

**Don't**

```rattle
// Too little: an infinity gets through.
if value.is_nan() { None } else { Some(value) }
```

**Sources.** SEI CERT
([FLP04-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/floating-point-flp/flp04-c),
[NUM08-J](https://cmu-sei.github.io/secure-coding-standards/sei-cert-oracle-coding-standard-for-java/rules/numeric-types-and-operations-num/num08-j))
[[23]](../SOURCES.md#ref-23); Rattle reference [[2]](../SOURCES.md#ref-2).

<a id="num-float-equality"></a>
### NUM-FLOAT-EQUALITY: Compare floats by a bound, or by their bits

**should** · check: review · standing: decision

Don't compare computed floats with `==`. Compare them by a stated bound on their difference, or compare `to_bits()` if
you mean the same bits.

**Why.** The Ruby Style Guide gives the reason: two ways to compute one number round differently, so results that ought
to be equal differ in their last bits. `==` also has two cases that surprise: 0 equals -0, and a NaN equals nothing,
itself included. Which bound is right depends on the task, so name it. The difference of two floats has the goal that
it isn't a NaN, and for two arguments that nothing bounds it can't be proved. `MaybeNan` has no such goal, and a
comparison with a NaN is false.

**Do**

```rattle
/// Whether the two differ by at most `most`. False if either is a NaN.
pub fn is_near(a: f64, b: f64, most: f64) -> bool {
    let gap = MaybeNan::new(a) - MaybeNan::new(b);
    gap.abs() <= MaybeNan::new(most)
}
```

**Don't**

```rattle
// Refused: nothing shows that `a - b` isn't a NaN.
(a - b).abs() <= 0.5
```

**Exceptions.** A comparison with a value that was stored and not computed, such as a 0 that means "unset" in a format.

**Sources.** [Ruby Style Guide, Float Comparison](https://rubystyle.guide/#float-comparison)
[[40]](../SOURCES.md#ref-40); Rattle reference [[2]](../SOURCES.md#ref-2).

<a id="num-literals"></a>
### NUM-LITERALS: Give a literal a type where the line doesn't show it

**may** · check: review · standing: practice

Write a suffix or a type where a reader can't see a literal's type from its line: `[0u8; 64]`,
`let mut n: usize = 0`.

**Why.** A number with no type may become an `i32`, and then clauses and invariants see a `ℤ`. The message that
follows, `expected type ℕ, but this has type ℤ`, names the clause and not the literal.

**Do**

```rattle
let mut line = [0u8; 64];
let mut used: usize = 0;
```

**Sources.** Rattle skill [[4]](../SOURCES.md#ref-4); Clippy
([`default_numeric_fallback`](https://rust-lang.github.io/rust-clippy/master/index.html#default_numeric_fallback))
[[13]](../SOURCES.md#ref-13); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: [Effective Dart, Design: DO
type annotate fields and top-level variables if the type isn't
obvious](https://dart.dev/effective-dart/design#do-type-annotate-fields-and-top-level-variables-if-the-type-isnt-obvious)
[[42]](../SOURCES.md#ref-42).

## Numbers in clauses

<a id="num-nat-in-clauses"></a>
### NUM-NAT-IN-CLAUSES: Remember that a clause counts in natural numbers

**must** · check: review · standing: practice

In clauses and specs a `u8` to `u64` and a `usize` is a natural number, where `-` stops at 0 and `n / 0` is 0. So
where a clause subtracts, state the bound too: `a - b ≡ c` doesn't say that `b ≤ a`.

**Why.** The clause `d ≡ a - b` holds of `d ≡ 0` whenever `b` is the larger one, and nothing warns of it. There is no
wrapping either: `a + b` in a clause is the true sum, even if it wouldn't fit in the code's type. Bit operations are
spelled as arithmetic, as the default tactic sees them:

| Code, on a `u32` | In a clause |
|---|---|
| `a & b`, `a \| b`, `a ^ b` | `bit_and a b`, `bit_or a b`, `bit_xor a b` |
| `x << k` | `x * 2 ^ k % 2 ^ 32` |
| `x >> k` | `x / 2 ^ k` |
| `!x` | `2 ^ 32 - 1 - x` |

**Do**

```rattle
/// How far `a` is above `b`, or None if it is below.
fn gap(a: u32, b: u32) -> Option<u32>
    ensures { elim result [ Some d ↦ (b ≤ a) × (d ≡ a - b) | None ↦ a < b ] }
{
    a.checked_sub(b)
}
```

**Don't**

```rattle
// Too weak: `Some 0` meets it for every b above a.
    ensures { elim result [ Some d ↦ d ≡ a - b | None ↦ a < b ] }
```

**Sources.** Rattle skill [[4]](../SOURCES.md#ref-4); AnTT skill [[5]](../SOURCES.md#ref-5); Rattle threat model
[[3]](../SOURCES.md#ref-3).

## Constants

<a id="num-readable"></a>
### NUM-READABLE: Write a constant in the form that a person can check

**must** · check: tool · standing: decision

Write a constant's value in the form in which its source gives it: text as text, an object identifier as
`1.2.840.113549.1.1.11`, a date as a date. Where the code needs other bytes, a `const fn` makes them from that form
when the crate is built. If that can't be done, the build compares the bytes with the written form in both
directions. If that isn't done yet, `// TODO(NUM-READABLE): maybe` and the written form stand on the line above the
bytes. In each case the written form stands beside the bytes.

Those are three ways, and the first that can be done is the one to take:

1. Make the bytes from the written form, with a `const fn` that the compiler runs when it builds the crate. The
   function reads its own result back into the form before it returns it.
2. Keep the bytes, and have the build compare them with the written form in both directions: the form made into
   bytes, and the bytes read back as the form.
3. Keep the bytes, and write `// TODO(NUM-READABLE): maybe` and the written form on the line above them. That line
   says that nothing checks the value yet, and what the value is meant to be. The name in brackets is this rule's,
   as [DOC-TODO-ID](05-docs.md#doc-todo-id) asks of every mark.

**Why.** Nobody can check `\x2a\x86\x24\x02\x01\x01\x01\x01\x02\x02\x01` by reading it. A comment that says what the
bytes mean is as easy to get wrong as the bytes, and nothing notices when the two disagree. With the first way there
is nothing to disagree: the written form is the only place where the value stands. With the second, a difference
stops the build at the line of the check. The third gives no assurance. It is honest about that, and a search counts
how much of it is left, which is a measure of the code that somebody can work down.

Both directions are asked for because each alone leaves something out. A function that makes bytes from a form can
be wrong in the same way every time, and then it agrees with itself. The function that reads bytes back is written
apart from it, so the two would have to make the same mistake to agree. For a reader they are also two questions that
the build has answered: are these the bytes of that form, and is that the form of these bytes.

The written form stands beside the bytes in all three ways: in the initializer, in the check on the next lines, or in
the line above. A check somewhere else, in a test or in another file, leaves the reader at the constant with bytes
alone. So it doesn't count here, however good the test is.

The language has what the first two need. What the compiler computes for a constant is run when the crate is built,
and a fault in that run, such as a failed `assert!`, is an error of the build. The `const fn` is proved like any other
function, so it can't read outside its input. A crate whose constants take a byte string says `const_eval = True` in
its rule. The example crate [`readable`](../examples/readable/src/lib.rt) has the three ways. Its maker `oid` is
43 lines and its reader `reads_as_oid` is 53, and they share no code.

The published crate [`readable`](https://segments.rs/s/readable) has more of them. For the first way it has `oid` and
`oid_element` for an object identifier, without and with its tag and length, `hex` for a long number in the groups in
which its standard prints it, and `printable_name` for the name of a certificate's subject or issuer. Each reads its own
result back. For the second way it has `same`, `reads_as_oid`, `reads_as_hex` and `reads_as_name`. It has nothing for a
date or for a key's fingerprint. It is the segments-rs project's own (`codec/readable`), under the PolyForm Small
Business License 1.0.0. The example crate is under Apache-2.0, so it can be copied where that license doesn't fit.

**Do**

```rattle
// 1. Made from the written form. The length is part of the type, so a wrong one stops the build.
/// DSTU 7564, Kupyna-256.
pub const KUPYNA256: [u8; 11] = oid(b"1.2.804.2.1.1.1.1.2.2.1");

// 2. Kept as it came, and compared with the written form when the crate is built, in both directions.
/// id-kp-timeStamping, as a capture of a certificate has it.
pub const STAMPING: &[u8] = b"\x2b\x06\x01\x05\x05\x07\x03\x08";
const STAMPING_IS_CHECKED: () = assert!(
    same(STAMPING, &oid::<8>(b"1.3.6.1.5.5.7.3.8")) && reads_as_oid(STAMPING, b"1.3.6.1.5.5.7.3.8")
);

// 3. Nothing here turns a date into seconds yet, so nothing checks this number.
// TODO(NUM-READABLE): maybe 2026-12-27 00:00:00 UTC
pub const WRITTEN_AFTER: u64 = 1_798_329_600;
```

A key is the hard case. What a person can compare of it is a fingerprint, the SHA-256 of its key info, which
registers of certificates print. Until the build hashes the key and compares, the fingerprint stands above it:

```rattle
/// The pinned root's key, 04 and its x and y.
// TODO(NUM-READABLE): maybe key info SHA-256 4179EDD9 81EF7474 77B49626 408AF43D AA2CA7AB 7F9E082C 1060F840 96774348
pub const ROOT_KEY: &[u8; 97] = b"\
    \x04\x1f\x4f\x33\x87\x33\x29\x8a\xa1\x84\xde\xcb\xc7\x21\x58\x41\x89\xea\x56\x9d\x2b\x4b\x85\xc6\x1d\
    \x4c\x27\xbc\x7f\x26\x51\x72\x6f\xe2\x9f\xd6\xa3\xca\xcc\x45\x14\x46\x8b\xad\xef\x7e\x86\x8c\xec\xb1\
    \x7e\x2f\xff\xa9\x71\x9d\x18\x84\x45\x04\x41\x55\x6e\x2b\xea\x26\x7f\xbb\x90\x01\xe3\x4b\x19\xba\xe4\
    \x54\x96\x45\x09\xb1\xd5\x6c\x91\x44\xad\x84\x13\x8e\x9a\x8c\x0d\x80\x0c\x32\xf6\xe0\x27";
```

Text is the simplest case of the first way, since a byte string takes it as it is:

```rattle
pub const SUMMARY: &[u8] = b"### Not proved\n";
```

**Don't**

```rattle
// Accepted. The comment and the bytes can each be wrong, and nothing compares them.
/// 1.2.804.2.1.1.1.1.2.1, Kupyna-256
pub const KUPYNA256: &[u8] = b"\x06\x0b\x2a\x86\x24\x02\x01\x01\x01\x01\x02\x02\x01";

pub const SUMMARY: &[u8] = b"\x23\x23\x23\x20\x4e\x6f\x74\x20\x70\x72\x6f\x76\x65\x64\x0a";
```

The comment in that example is wrong, by the way: after the tag and the length, the bytes are those of
`1.2.804.2.1.1.1.1.2.2.1`.

To count what is left of the third way:

```sh
grep -rn --include='*.rt' 'TODO(NUM-READABLE): maybe' . | wc -l
```

**Exceptions.** A value whose source gives it in hexadecimal, such as a digest in a standard's test vectors, is in its
written form already. Random bytes have none. A constant that a script writes names the script, and the script holds
the written form. A test's own expected values are another matter: they come from another program, as
[TEST-INDEPENDENT-VALUES](16-tests.md#test-independent-values) asks.

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2); segments-rs practice [[8]](../SOURCES.md#ref-8). See also
[NAME-NUMBERS](04-names.md#name-numbers) and [DOC-NO-LEFTOVERS](05-docs.md#doc-no-leftovers).

## Consistency

<a id="num-byte-order"></a>
### NUM-BYTE-ORDER: Build numbers from bytes in one way

**may** · check: review · standing: decision

Turn bytes into a number either with the library's `from_be_bytes` and `from_le_bytes`, or by arithmetic
(`high * 256 + low`, or shifts and `|`). Use one way within a crate.

**Why.** Each is right, and each shows a proof other terms: the library's methods speak of `specs.bits.of_big_endian`,
and arithmetic speaks of itself. A crate with both needs lemmas between them. House code mostly writes with the
library's `to_be_bytes` and reads by small helpers, and it has shifts (`<< 8`, 235 times) beside products (`* 256`, 58
times). Follow the crate's spec: if it says `high * 256 + low`, so does the code. SEI CERT
([INT14-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/integers-int/int14-c))
advises against bit operations and arithmetic on the same data, for the reader's sake. In a codec the two meet by
nature, and one way within the crate serves the reader as well.

**Do**

```rattle
let length = u16::from_be_bytes([high, low]);
```

**Sources.** Rattle skill [[4]](../SOURCES.md#ref-4); segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="num-compound"></a>
### NUM-COMPOUND: Use the compound assignment

**may** · check: review · standing: decision

Write `count += 1` and `flags |= bit`, not `count = count + 1` and `flags = flags | bit`.

**Why.** The short form can't name two different variables by mistake. The goals are the same. House code agrees for
`+` (1,449 against 62) and not for `|` (115 against 144) or `^` (21 against 174), with no reason written down.

**Do**

```rattle
differs |= a[i] ^ b[i];
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: [Ruby Style Guide,
Self-assignment](https://rubystyle.guide/#self-assignment) [[40]](../SOURCES.md#ref-40).
