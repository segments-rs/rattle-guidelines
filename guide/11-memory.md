<!-- SPDX-FileCopyrightText: 2026 Andrii Co. -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Memory and unsafe code

For most safe code the compiler proves the part about memory by itself. This chapter is about the places where it
can't, or where a proof doesn't help: raw pointers, foreign code, open descriptors, running out of heap and running
out of stack. The idea behind the rules is to stay where the compiler does the work, to keep the rest in one small
place, and to know which failures no contract covers.

## Unsafe code

<a id="mem-no-raw-pointers"></a>
### MEM-NO-RAW-POINTERS: Use indices, slices and slots, not raw pointers

**should** · check: review · standing: practice

Don't use a raw pointer where an index, `split_at_mut`, `Simd`, `std::slot` or one of the library's collections does
the job.

**Why.** Code that follows a raw pointer needs a proof by hand in separation logic, which is much more work than
answering the goals of safe code. An index has one goal, that it is in bounds. In Rust a raw pointer is often there to
skip a bounds check, and a proved index has no check to skip. House production code has no raw pointers at all.

**Do**

```rattle
let (front, rest) = line.split_at_mut(at);
```

**Don't**

```rattle
// Works, but wants a proof by hand.
let byte = unsafe { *bytes.as_ptr().add(at) };
```

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle reference [[2]](../SOURCES.md#ref-2); Rattle skill
[[4]](../SOURCES.md#ref-4); Microsoft Rust Guidelines
([M-UNSAFE](https://github.com/microsoft/rust-guidelines/blob/main/src/guidelines/correctness/M-UNSAFE.md))
[[14]](../SOURCES.md#ref-14); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: ANSSI Rust guide
([LANG-UNSAFE](https://anssi-fr.github.io/rust-guide/unsafe/generalities.html#LANG-UNSAFE),
[MEM-NORAWPOINTER](https://anssi-fr.github.io/rust-guide/unsafe/memory.html#MEM-NORAWPOINTER))
[[24]](../SOURCES.md#ref-24); [Google style guides, Rust: Unsafe
code](https://google.github.io/styleguide/rustguide.html#unsafe) [[41]](../SOURCES.md#ref-41); [Comprehensive Rust,
Calling Unsafe Functions](https://google.github.io/comprehensive-rust/unsafe-rust/unsafe-functions/calling.html)
[[16]](../SOURCES.md#ref-16).

<a id="mem-one-block"></a>
### MEM-ONE-BLOCK: Keep a raw pointer in one labeled block

**should** · check: review · standing: practice

Where a raw pointer can't be avoided, put its use in one labeled block, inside one small function with an ordinary
contract, in a crate of its own. State what the block needs and gives as `f-LABEL` in `proofs/Invariants.antt`. Start
from upstream's `docs/BY_HAND.md` and the program nearest to yours in `tests/programs/by_hand`.

**Why.** Only the block is then proved by hand, and the loop around it has the usual goals. The label alone does
nothing: it is the entry in `Invariants.antt` that asks for a proof by hand. Callers see a safe function and never
meet separation logic.

**Do**

```rattle
let mut byte = 0;
'read: {
    byte = unsafe { *bytes.as_ptr().add(index) };
}
```

```antt
abbrev pub first_zero-read {𝓁} : first_zero-read-given {𝓁, _}
first_zero-read = record {
  requires = λ old. old.index < length old.bytes.now;
  ensures = λ old new. get_elem? old.bytes.now old.index ≡ some new.byte;
}
```

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle reference [[2]](../SOURCES.md#ref-2); Rattle skill
[[4]](../SOURCES.md#ref-4). Also in: ANSSI Rust guide
([LANG-UNSAFE-ENCP](https://anssi-fr.github.io/rust-guide/unsafe/generalities.html#LANG-UNSAFE-ENCP))
[[24]](../SOURCES.md#ref-24); [Fuchsia Rust guidance, Unsafe code in
Rust](https://fuchsia.dev/fuchsia-src/development/languages/rust/unsafe) [[17]](../SOURCES.md#ref-17); [Google style
guides, Rust: Unsafe code](https://google.github.io/styleguide/rustguide.html#unsafe) [[41]](../SOURCES.md#ref-41);
[Comprehensive Rust, Unsafe Rust](https://google.github.io/comprehensive-rust/unsafe-rust/unsafe.html)
[[16]](../SOURCES.md#ref-16).

<a id="mem-unsafe-why"></a>
### MEM-UNSAFE-WHY: Give each `unsafe` its reason

**should** · check: review · standing: decision

Write above each `unsafe` why it is sound, or keep that operation in one wrapper with a contract and call the wrapper.

**Why.** `unsafe` marks the places where the borrow checker isn't enough and the logic has to show safety. A proof
shows that, and not why the author chose it. Rust's projects ask for a `SAFETY:` comment on each block. House code has
164 uses of `unsafe` in production, nearly all of them closing a file descriptor, with no comment. A wrapper is the
better of the two answers there, since one comment then serves all callers.
[DOC-UNSAFE](05-docs.md#doc-unsafe) has the form of the comment.

**Do**

```rattle
/// Closes a descriptor that this program opened. Nothing may use it afterwards.
fn close(fd: u32)
    always io { ⊤ }
{
    // Its only owner calls this, and gives it up.
    unsafe {
        sys::close(fd);
    }
}
```

**Sources.** [Rust documentation, the standard library](https://doc.rust-lang.org/std/) [[11]](../SOURCES.md#ref-11);
Clippy
([`undocumented_unsafe_blocks`](https://rust-lang.github.io/rust-clippy/master/index.html#undocumented_unsafe_blocks))
[[13]](../SOURCES.md#ref-13); Rattle reference [[2]](../SOURCES.md#ref-2); segments-rs practice
[[8]](../SOURCES.md#ref-8). Also in: [Fuchsia Rust guidance, Every unsafe block has an accompanying
justification](https://fuchsia.dev/fuchsia-src/development/api/rust#every-unsafe-block-has-an-accompanying-justification)
[[17]](../SOURCES.md#ref-17); [Google style guides, Rust: Unsafe
code](https://google.github.io/styleguide/rustguide.html#unsafe) [[41]](../SOURCES.md#ref-41); [Comprehensive Rust,
Calling Unsafe Functions](https://google.github.io/comprehensive-rust/unsafe-rust/unsafe-functions/calling.html)
[[16]](../SOURCES.md#ref-16).

<a id="mem-no-foreign"></a>
### MEM-NO-FOREIGN: Link no foreign code into a proved crate

**must** · check: review · standing: practice

Don't call foreign functions from a crate that claims a verdict. Write the function in Rattle, or run the foreign
program as a process of its own.

**Why.** A foreign function's contract becomes an axiom. One false axiom voids every guarantee of the program, memory
safety included, and no theorem covers the executable any more. A program that foreign code calls into needs
`proved = False`. [TRUST-NO-FOREIGN](19-trust.md#trust-no-foreign) says who may decide otherwise.

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle reference [[2]](../SOURCES.md#ref-2); Rattle threat model
[[3]](../SOURCES.md#ref-3).

## The heap

<a id="mem-try-alloc"></a>
### MEM-TRY-ALLOC: Ask for memory with the `try_` methods

**should** · check: review · standing: practice

Grow a `Vec` with `try_push`, `try_extend_from_copies` or `try_resize`, or with one `try_reserve` and then
`push_within_capacity`. Pick one way for a crate, and return an error when it fails.

**Why.** The plain methods abort when the heap is full. The `try_` ones promise that a failure leaves the vector as it
was, which is a clause that you can pass on. House code has three ways: `try_push`, `try_reserve(1)` with
`push_within_capacity`, and in a few places plain `push`. For one item `try_push` does what the second does, in one
call. Reserve once where the number of items is known.

**Do**

```rattle
if kept.try_push(x).is_err() {
    return Err(Error::NoMemory);
}
```

**Don't**

```rattle
// Unwise: two steps for what `try_push` does in one.
if kept.try_reserve(1).is_err() || kept.push_within_capacity(x).is_err() {
```

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in:
SEI CERT
([ERR33-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/rules/error-handling-err/err33-c),
[MEM11-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/memory-management-mem/mem11-c))
[[23]](../SOURCES.md#ref-23). See also [ERR-MEMORY](07-errors.md#err-memory).

<a id="mem-bound-before-alloc"></a>
### MEM-BOUND-BEFORE-ALLOC: Check a size from input before you allocate by it

**must** · check: review · standing: practice

Never allocate by a number that was read from input before you have checked it against a named limit, or against the
input that is really there.

**Why.** Four bytes can ask for 4 GB. The proof doesn't object: running out of memory is a permitted end of a proved
program unless a limit rules it out, and `try_reserve` may well succeed and leave nothing for others. Wuffs has the
caller look at the size first and then decide.

**Do**

```rattle
let count = two(bytes, 0)? as usize;
if count > ITEMS_MOST {
    return None;
}
let mut items: Vec<u32> = Vec::new();
if items.try_reserve(count).is_err() {
    return None;
}
```

**Don't**

```rattle
// Unwise: whoever wrote the file chooses how much memory this takes.
if items.try_reserve(count).is_err() {
```

**Exceptions.** Growing step by step as the bytes arrive, where memory never gets far ahead of the input. A total
limit is still needed.

**Sources.** [Wuffs, Allocation-Free
APIs](https://github.com/google/wuffs/blob/main/doc/note/memory-safety.md#allocation-free-apis)
[[18]](../SOURCES.md#ref-18); [TigerStyle,
Safety](https://github.com/tigerbeetle/tigerbeetle/blob/main/docs/TIGER_STYLE.md#safety) [[15]](../SOURCES.md#ref-15);
Rattle threat model [[3]](../SOURCES.md#ref-3); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: SEI CERT
([INT04-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/integers-int/int04-c),
[MSC05-J](https://cmu-sei.github.io/secure-coding-standards/sei-cert-oracle-coding-standard-for-java/rules/miscellaneous-msc/msc05-j))
[[23]](../SOURCES.md#ref-23). See also [SEC-LIMIT-EVERYTHING](17-security.md#sec-limit-everything).

<a id="mem-leaks"></a>
### MEM-LEAKS: Say what a drop leaves behind

**may** · check: review · standing: practice

If a type's derived drop leaves something, say so in the type's `///` text, or write a `Drop` impl that takes care of
it.

**Why.** No verdict rules out a leak. A `Slot` never drops its value, so a type built of slots with a derived `Drop`
leaks what is left in them. Dropping a `JoinHandle` detaches its thread, which then runs on. ANSSI's guide
([MEM-NO-LEAK](https://anssi-fr.github.io/rust-guide/unsafe/memory.html#MEM-NO-LEAK),
[MEM-FORGET](https://anssi-fr.github.io/rust-guide/unsafe/memory.html#MEM-FORGET)) allows no leak at all, and never
`mem::forget`. This guide asks only that a leak is written down, since the types that it recommends can leave one.
Where input can repeat the leak, or a secret is in it, ANSSI's rule is the right one.

**Do**

```rattle
/// A small stack. Dropping it leaks the items that are still in it, so pop them first.
#[derive(Drop)]
pub struct Stack<T> {
    slots: [Slot<T>; 8],
    len: usize,
    ghost packed: { len ≤ 8 × specs.AreFullIn slots 0 len },
}
```

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle reference [[2]](../SOURCES.md#ref-2).

## Descriptors

<a id="mem-close-what-you-open"></a>
### MEM-CLOSE-WHAT-YOU-OPEN: Close each descriptor on every path

**should** · check: review · standing: decision

Close each file, socket and pipe as soon as it is done with, on the paths that end in an error too. Hold the
descriptor in a type that is linear on purpose, so that the build finds a path that forgets it.

**Why.** Google's Python guide and the Ruby Style Guide ask for a construct that closes by itself, since an open file
that is forgotten uses up a limited number and may keep others waiting. A bare `u32` can be forgotten without a sign.
A type with a `Drop` impl closes by itself, and loses the error that closing may give. A linear type does neither: a
path that lets it go out of scope isn't compiled. The commonest such path is a `?` between the opening and the closing.

**Do**

```rattle
/// An open file. It can't be dropped: finish it with `close`.
pub struct Open {
    fd: u32,
}

/// The file's first byte. Closes the file, whether or not there is one.
pub fn version(file: Open) -> Result<u8, Fault>
    always io { ⊤ }
{
    let found = first(&file);
    file.close()?;
    found
}
```

**Don't**

```rattle
// Refused: if `first` fails, the `?` leaves with the file still open.
let byte = first(&file)?;
file.close()?;
Ok(byte)
```

**Exceptions.** A program that opens one file, reads it and ends may leave the closing to the system. A type of the
standard library that closes its descriptor when it is dropped is fine where nothing was written, so that no error of
the closing matters.

**Sources.** [Google style guides, Python: Files, Sockets, and similar Stateful
Resources](https://google.github.io/styleguide/pyguide.html#s3.11-files-sockets-closeables)
[[41]](../SOURCES.md#ref-41); [Ruby Style Guide, Auto-release External
Resources](https://rubystyle.guide/#auto-release-resources) [[40]](../SOURCES.md#ref-40); Rattle reference
[[2]](../SOURCES.md#ref-2). Also in: SEI CERT
([FIO42-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/rules/input-output-fio/fio42-c))
[[23]](../SOURCES.md#ref-23). See also [TYPE-LINEAR-ON-PURPOSE](10-types.md#type-linear-on-purpose) and
[TYPE-DROP-CANT-FAIL](10-types.md#type-drop-cant-fail).

## The stack

<a id="mem-stack"></a>
### MEM-STACK: Keep the stack small

**should** · check: review · standing: practice

Keep stack use bounded and modest. Don't recurse by input, and don't put huge arrays in functions that sit in a deep
chain of calls.

**Why.** No contract rules out a stack overflow, and none warns of it. It prints nothing, and the process dies by
`SIGTRAP`. By the letter such a program even meets its contract, so only a run shows that it gets anywhere. A thread
may have a much smaller stack than `main`, so test there too.

**Do**

```rattle
/// Takes its working space from the caller, who knows how much stack there is.
pub fn unpack(packed: &[u8], window: &mut [u8], out: &mut [u8]) -> Option<usize>
```

**Don't**

```rattle
// Unwise in a function that others call from a thread: a megabyte in each call.
let mut window = [0u8; 1048576];
```

**Exceptions.** A program that sets `stack_size` in its rule to what it needs, and is tested with that.

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle reference [[2]](../SOURCES.md#ref-2); Rattle threat model
[[3]](../SOURCES.md#ref-3); [TigerStyle,
Safety](https://github.com/tigerbeetle/tigerbeetle/blob/main/docs/TIGER_STYLE.md#safety) [[15]](../SOURCES.md#ref-15).
Also in: SEI CERT
([MEM05-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/memory-management-mem/mem05-c),
[ARR32-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/rules/arrays-arr/arr32-c))
[[23]](../SOURCES.md#ref-23). See also [FLOW-NO-INPUT-RECURSION](09-flow.md#flow-no-input-recursion).

## Vectors

<a id="mem-simd"></a>
### MEM-SIMD: Remember that `Simd` operators promise less

**may** · check: review · standing: practice

Use `Simd<T, N>` where speed needs it, and keep in mind that its operators make no goals. Specify what one lane does,
and prove the result equal to the plain spec.

**Why.** Integer lanes wrap, a shift takes its amount modulo the width, and a float lane may become a NaN. The same
line on a lone number would have a goal that says none of this happens. So changing scalar code to vectors can take a
claim away with no error. `/` and `%` on integer lanes panic at a divisor of zero. The `strict_add` and `strict_sub`
methods panic where a lane overflows.

**Do**

```rattle
#[never_panics]
fn matching(bytes: &[u8], byte: u8) -> u64
    requires { 16 ≤ length bytes.now }
    ensures { (i : ℕ) → i < 16 → specs.test_bit result i ≡ specs.has_at bytes.now i byte }
{
    let group = u8x16::from_slice(bytes);
    group.simd_eq(u8x16::splat(byte)).to_bitmask()
}
```

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle reference [[2]](../SOURCES.md#ref-2); Rattle skill
[[4]](../SOURCES.md#ref-4). See also [FAST-SIMD](18-speed.md#fast-simd).
