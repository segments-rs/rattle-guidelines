<!-- SPDX-FileCopyrightText: 2026 Andrii Co. -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Speed

The spec never pays for speed. Fast code is proved equal to a plain spec, so making code faster can't make it wrong as
long as the contract stays as it is. What a proof can't show is that the code is fast, so that is measured. Proofs
cost time as well, and the last section is about that cost.

## The spec and the fast code

<a id="fast-spec-stays-plain"></a>
### FAST-SPEC-STAYS-PLAIN: Keep the spec plain when the code gets fast

**must** · check: review · standing: practice

Never change a spec to follow the fast code's tables, blocks or tricks. The fast version has the same contract as the
plain one, word for word. [SPEC-SIMPLE-THEN-FAST](13-specs.md#spec-simple-then-fast) says in which order to work, and
[PRIN-SPEC-NEVER-PAYS](01-principles.md#prin-spec-never-pays) is the principle behind both.

**Why.** A spec that repeats the code's tricks has to be trusted as much as the code. A plain one can be read beside
the standard. The plain version isn't wasted either: it gives you lemmas, and an oracle to test against. Upstream's
zlib has three implementations, one with machine code, that all prove the same theorem.

**Do**

```rattle
/// The checksum of `data`. It takes sixteen bytes at a time, and the contract knows nothing of
/// that.
pub fn crc32(data: &[u8]) -> u32
    ensures { result ≡ specs.crc32 data.now }
```

```antt
-- One bit leaves the register, the lowest first.
unfoldable pub shift : ℕ → ℕ
shift c = cond (eqb (c % 2) 1) (bit_xor 0xedb88320 (c / 2)) (c / 2)
```

**Sources.** Rattle skill [[4]](../SOURCES.md#ref-4); segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="fast-no-wrap-tricks"></a>
### FAST-NO-WRAP-TRICKS: Don't trade a proof for speed in silence

**should** · check: review · standing: practice

Don't write `wrapping_add` where the sum must not wrap, only to be rid of its goal. If a crate does so to keep its
proofs small, its `//!` text says it. [NUM-WRAP-MEANS-WRAP](08-numbers.md#num-wrap-means-wrap) has the rule in full.

**Why.** It saves no check: nothing tests a plain `+` for overflow at run time, since that was proved. What is lost is
the proof that the number is right.

**Do**

```rattle
fn midpoint(low: usize, high: usize) -> usize
    requires { low ≤ high }
    ensures { (low ≤ result) × (result ≤ high) }
{
    low + (high - low) / 2
}
```

**Don't**

```rattle
// Accepted without the `ensures`, and wrong once the sum wraps.
fn midpoint(low: usize, high: usize) -> usize {
    low.wrapping_add(high) / 2
}
```

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="fast-tables"></a>
### FAST-TABLES: Tie a lookup table to what it stands for

**should** · check: review · standing: practice

Make a lookup table a constant. Then either the build proves it equal to the spec's function, or a test compares every
entry with a plain computation. Say which in the table's text.

**Why.** One wrong entry among thousands is found by no reader, and by a test only if its input happens to reach it.
Proofs see a constant's value, so a checker function in AnTT that computes to `true` over the whole table can be
proved by `refl`, as the house CRC-32 does. Where that is too slow or the spec has no such function, the test is a
loop.

**Do**

```rattle
/// `REVERSED[n]` is the four bits of `n` in the opposite order. A test compares every entry.
const REVERSED: [u8; 16] = [0, 8, 4, 12, 2, 10, 6, 14, 1, 9, 5, 13, 3, 11, 7, 15];

#[test]
fn every_entry_is_right()
    panics_only_if { ⊤ }
{
    for n in 0..16usize {
        let turned = n % 2 * 8 + n / 2 % 2 * 4 + n / 4 % 2 * 2 + n / 8;
        assert!(REVERSED[n] as usize == turned);
    }
}
```

**Don't**

```rattle
// Unwise: nothing says where the numbers come from, or what checks them.
const T: [u8; 16] = [0, 8, 4, 12, 2, 10, 6, 14, 1, 9, 5, 13, 3, 11, 7, 15];
```

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2); Microsoft Rust Guidelines
([M-DOCUMENTED-MAGIC](https://github.com/microsoft/rust-guidelines/blob/main/src/guidelines/universal/M-DOCUMENTED-MAGIC.md))
[[14]](../SOURCES.md#ref-14); segments-rs practice [[8]](../SOURCES.md#ref-8). See also
[TYPE-STATIC-TABLES](10-types.md#type-static-tables).

<a id="fast-simd"></a>
### FAST-SIMD: Hold SIMD code to the plain code's contract

**should** · check: review · standing: practice

Give SIMD code the same contract as the plain code, and prove it equal to the same spec, lane by lane. Where that
isn't done, the crate's text says "only tested" of that part.

**Why.** The operators of `Simd` have no goals. Integer lanes wrap, a shift takes its amount modulo the width, and a
float lane may become a NaN, so a wrong vector program passes a build that asks for nothing. In house code some fast
versions are proved equal to a plain spec, and some are proved only to be free of panics and tested for the rest.

**Do**

```rattle
/// A bit for each of the first 16 bytes that is this one.
#[never_panics]
fn matching(bytes: &[u8], byte: u8) -> u64
    requires { 16 ≤ length bytes.now }
    ensures { (i : ℕ) → i < 16 → specs.test_bit result i ≡ specs.has_at bytes.now i byte }
{
    let group = u8x16::from_slice(bytes);
    group.simd_eq(u8x16::splat(byte)).to_bitmask()
}
```

The contract speaks of bytes and bits, and names no lane.

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle reference [[2]](../SOURCES.md#ref-2); Rattle skill
[[4]](../SOURCES.md#ref-4); segments-rs practice [[8]](../SOURCES.md#ref-8). The example is from upstream's
`rattle/tests/prover/vectors`. See also [MEM-SIMD](11-memory.md#mem-simd).

## Measuring and building

<a id="fast-measure"></a>
### FAST-MEASURE: Measure before and after

**should** · check: review · standing: practice

Measure on an `o3` build before you change code for speed, and again after. Write the number down with the machine,
the input, the command and the commit. Make no claim about speed without one. Try each trick alone, and drop what is
within the noise before you prove it.

**Why.** A verdict makes no claim about time, so a number is the only evidence there is. Proving a trick is the
expensive part, and many tricks gain nothing. The skill's order for looking is: algorithm and data layout, allocation,
branches, SIMD, threads, assembly. Time inputs that you didn't tune on, both large and tiny.

**Do**

```text
COMMIT, o3 with whole_program, PROCESSOR, one core, FILE of SIZE, best of 5 runs of COMMAND
before: NUMBER MB/s    after: NUMBER MB/s    noise between runs: PERCENT
```

**Don't**

```text
Much faster now.
```

**Sources.** Rattle skill [[4]](../SOURCES.md#ref-4); Rattle threat model [[3]](../SOURCES.md#ref-3); Microsoft Rust
Guidelines
([M-HOTPATH](https://github.com/microsoft/rust-guidelines/blob/main/src/guidelines/performance/M-HOTPATH.md))
[[14]](../SOURCES.md#ref-14); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: Google style guides ([Rust:
Unsafe code](https://google.github.io/styleguide/rustguide.html#unsafe), [Go Decisions: Receiver
type](https://google.github.io/styleguide/go/decisions#receiver-type)) [[41]](../SOURCES.md#ref-41); [Comprehensive
Rust, Calling Unsafe Functions](https://google.github.io/comprehensive-rust/unsafe-rust/unsafe-functions/calling.html)
[[16]](../SOURCES.md#ref-16).

<a id="fast-o3"></a>
### FAST-O3: Build a second target for speed

**may** · check: review · standing: practice

Set `o3 = True` in a program's rule for a release build, and `whole_program = True` with it to optimize all its crates
as one. To keep a dev build beside it, add a second rule named `NAME.o3`. Never judge speed by a dev build.

**Why.** The default is a dev build with a small budget for optimizing. A crate's name is its target's up to the first
dot, so `program.o3` is the same proved crate, and any other name would be another one. O3 may use more stack than a
dev build for the same recursion, so run the tests of the finished program on the build that you ship.

**Do**

```starlark
load("@rattle//bazel:rules.bzl", "rattle_binary")

rattle_binary(
    name = "program",
    deps = ["@rattle//library/std"],
)

rattle_binary(
    name = "program.o3",
    o3 = True,
    whole_program = True,
    deps = ["@rattle//library/std"],
)
```

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2); Rattle guide [[1]](../SOURCES.md#ref-1); Rattle threat model
[[3]](../SOURCES.md#ref-3). See also [CRATE-O3-NAME](02-crates.md#crate-o3-name).

<a id="fast-hot-loops"></a>
### FAST-HOT-LOOPS: Give hot code small functions of its own

**should** · check: review · standing: practice

Keep a hot loop in a function of its own, and the step that it repeats in a small function with a contract. Mark that
step `#[inline(always)]`. Move cold paths, such as the making of an error, out of the loop.

**Why.** A small function is proved once, and its caller sees only its contract, so the loop's proof stays short. The
mark usually removes the call, so the split costs no time. O3 may decline a large function, and then it isn't
optimized at all: only a note in the build's output says so.

**Do**

```rattle
#[inline(always)]
pub fn load16(s: &[u8], at: usize) -> u16
    requires { at + 2 ≤ length s.now }
    ensures { specs.Loaded 2 result (drop at s.now) }
{
    let s = s.split_at(at).1;
    s[0] as u16 | (s[1] as u16) << 8
}
```

**Sources.** Rattle skill [[4]](../SOURCES.md#ref-4); segments-rs practice [[8]](../SOURCES.md#ref-8). The example is
from upstream's `rattle/examples/zlib`. See also
[FLOW-FUNCTION-IS-A-PROOF-UNIT](09-flow.md#flow-function-is-a-proof-unit).

<a id="fast-generic-cost"></a>
### FAST-GENERIC-COST: Don't count on monomorphization

**may** · check: review · standing: practice

A generic function may be compiled once and take its types' sizes and methods at run time. Measure a hot generic
function before you rely on its speed, and write it for the one type if that turns out to matter.

**Why.** In Rust each use of a generic function gets its own copy. In Rattle that is an optimization that the compiler
is free to make or not. The proof is made once either way, so a generic function costs nothing there.

**Do**

```rattle
// Only `u32` is ever counted, and this loop is hot.
fn count_above(readings: &[u32], limit: u32) -> usize
```

**Don't**

```rattle
// Accepted. The comparison may be a call through a table for each item.
fn count_above<T: Ord + Copy>(readings: &[T], limit: T) -> usize
```

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle reference [[2]](../SOURCES.md#ref-2).

## The time that proofs take

<a id="fast-proof-time"></a>
### FAST-PROOF-TIME: Keep the checks short

**should** · check: review · standing: practice

While you edit, run `.dev` with `-- --only PREFIX`. Split a crate at about a thousand lines. Set `sliced = True` for a
large library of which programs use little. Give each tactic only the facts that it needs.

**Why.** A build proves the whole of an edited crate again, so a crate's size is what each edit costs. Each
declaration also has a limit on its steps that can't be raised in a crate, and a tactic that reads every fact in scope
is the usual way to meet it. A slow proof run gets run less often, and then faults are found late.

**Do**

```sh
bazel run //PACKAGE:NAME.dev -- --only find    # rechecks what changed, and gives no verdict
```

```antt
let fits : n ≤ 2 ^ prec f = omega only (under, small) in ..
```

**Exceptions.** A crate of generated tables or of one large state machine may be longer. A sliced crate can't depend
on one that isn't sliced.

**Sources.** Rattle skill [[4]](../SOURCES.md#ref-4); Rattle reference [[2]](../SOURCES.md#ref-2); segments-rs
practice [[8]](../SOURCES.md#ref-8). See also [CRATE-SIZE](02-crates.md#crate-size),
[PROOF-ONLY-ITS-FACTS](14-proofs.md#proof-only-its-facts) and [PROOF-SLOW](14-proofs.md#proof-slow).
