<!-- SPDX-FileCopyrightText: 2026 Andrii Co. -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Types and traits

A type in Rattle can say more than in Rust. It can hold a fact that every value meets, name the mathematical value
that contracts see in its place, and refuse to be forgotten. It also promises less by default: a value has to be used
up unless its type has `Drop` or `Copy`. This chapter says which of these to use when, and which of Rust's types make
proofs hard.

## Dropping and deriving

<a id="type-drop"></a>
### TYPE-DROP: Derive `Drop` for ordinary types

**must** · check: build · standing: practice

A value is linear unless its type has `Drop` or `Copy`, and letting a linear value go out of scope is an error. Derive
`Drop` for ordinary types, and `Clone, Copy, Drop` for plain data. Write `T: Drop`, `impl Fn(u8) + Drop` and
`Box<dyn S + Drop>` where such a value is dropped.

**Why.** Rust drops everything without asking. Here a type says that its values may be forgotten, and so do type
parameters, closures and `dyn`s, which are linear too. The build's message is `a value that can't be dropped is lost
here`.

**Do**

```rattle
#[derive(Drop)]
struct Pause {
    is_over: bool,
}
```

**Don't**

```rattle
// Refused where a `Pause` goes out of scope.
struct Pause {
    is_over: bool,
}
```

**Exceptions.** Types that are linear on purpose: see [TYPE-LINEAR-ON-PURPOSE](#type-linear-on-purpose). In the Rust
dialect every type that a module declares can be dropped.

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle reference [[2]](../SOURCES.md#ref-2); Rattle skill
[[4]](../SOURCES.md#ref-4).

<a id="type-linear-on-purpose"></a>
### TYPE-LINEAR-ON-PURPOSE: Leave a type linear only when it must not be forgotten

**may** · check: review · standing: practice

Leave out `Drop` only for a value that has to be finished or handed back, and say so in the type's `///` text,
together with what uses it up.

**Why.** The build then finds each path that forgets the value, which no Rust type can do. Without the text a reader
takes the missing derive for a slip. The check isn't complete: linearity doesn't rule out a leak, since safe code can
leave a value in a static, a cycle of `Rc`s or a `Slot`.

**Do**

```rattle
/// A place in the queue. It can't be dropped: hand it back with `Queue::leave`.
pub struct Place {
    number: u32,
}
```

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle reference [[2]](../SOURCES.md#ref-2). Also in:
[Comprehensive Rust, Drop Bombs: Enforcing API
Correctness](https://google.github.io/comprehensive-rust/idiomatic/leveraging-the-type-system/raii/drop_bomb.html)
[[16]](../SOURCES.md#ref-16); [Google style guides, Go:
Cleanup](https://google.github.io/styleguide/go/best-practices#documentation-conventions-cleanup)
[[41]](../SOURCES.md#ref-41).

<a id="type-drop-cant-fail"></a>
### TYPE-DROP-CANT-FAIL: Put nothing in `drop` that can fail

**should** · check: review · standing: decision

A `Drop` impl does nothing whose failure a caller should know of. If finishing can fail, write a method that takes
`self` and returns a `Result`, and leave the type linear.

**Why.** ANSSI's guide forbids a panic in a destructor, and Comprehensive Rust points out that one can't return an
error. Both hold here: `drop` gets a `&mut self`, gives nothing back, and is called by the compiler at a place that
the source doesn't show. A failed write inside it is lost in silence, and no contract mentions it. In Rust the way out
is a `close` that a caller may forget. In Rattle the type can be linear, and then the build finds whoever forgets it.

**Do**

```rattle
impl Open {
    /// Closes the file. An error may mean that not all of it was written.
    pub fn close(self) -> Result<(), Fault>
```

**Don't**

```rattle
impl Drop for Open {
    fn drop(&mut self) {
        // Unwise: if this fails, nobody hears of it.
        let _ = self.flush();
    }
}
```

**Exceptions.** Giving back memory, or another step whose failure changes nothing for anyone.

**Sources.** ANSSI Rust guide
([LANG-DROP-NO-PANIC](https://anssi-fr.github.io/rust-guide/standard.html#LANG-DROP-NO-PANIC),
[LANG-DROP](https://anssi-fr.github.io/rust-guide/standard.html#LANG-DROP)) [[24]](../SOURCES.md#ref-24);
[Comprehensive Rust, RAII: Drop
trait](https://google.github.io/comprehensive-rust/idiomatic/leveraging-the-type-system/raii.html)
[[16]](../SOURCES.md#ref-16); Rattle reference [[2]](../SOURCES.md#ref-2). Also in: Rust API Guidelines
([C-DTOR-FAIL](https://rust-lang.github.io/api-guidelines/dependability.html#c-dtor-fail))
[[10]](../SOURCES.md#ref-10). See also [MEM-CLOSE-WHAT-YOU-OPEN](11-memory.md#mem-close-what-you-open).

<a id="type-derive"></a>
### TYPE-DERIVE: Derive what callers need and no more

**should** · check: review · standing: practice

Derive `Clone, Copy` for small plain data, `PartialEq, Eq` where values are compared, and `Drop`. Add others when a
caller needs them.

**Why.** The Rust API Guidelines say to implement all common traits up front (C-COMMON-TRAITS, C-DEBUG), since users
can't add them. Here each derive is code that every build proves, and taking one away later breaks callers, while
adding one is easy. House code has 1,641 derives and no `Debug`, `Default` or `Hash` among them.

**Do**

```rattle
#[derive(Clone, Copy, PartialEq, Eq, Drop)]
pub struct Version {
    pub major: u8,
    pub minor: u8,
}
```

**Exceptions.** A type that holds a secret: see [SEC-SECRET-TYPES](17-security.md#sec-secret-types).

**Sources.** Rust API Guidelines
([C-COMMON-TRAITS](https://rust-lang.github.io/api-guidelines/interoperability.html#c-common-traits),
[C-DEBUG](https://rust-lang.github.io/api-guidelines/debuggability.html#c-debug)) [[10]](../SOURCES.md#ref-10);
segments-rs practice [[8]](../SOURCES.md#ref-8). See also [FMT-DERIVE-ORDER](03-format.md#fmt-derive-order).

<a id="type-no-handwritten-eq"></a>
### TYPE-NO-HANDWRITTEN-EQ: Derive equality and order

**should** · check: review · standing: practice

Derive `PartialEq`, `Eq`, `PartialOrd` and `Ord`. Write one by hand only if the type needs another equality or order
than that of its fields.

**Why.** These traits have laws in Rattle. A handwritten impl has to state its function in `specs/Impls.antt` and to
prove in `proofs/Impls.antt` that it is lawful, for example that the order is transitive. A derive needs neither.

**Do**

```rattle
#[derive(Clone, Copy, PartialEq, Eq, Drop)]
pub struct Point {
    pub x: u32,
    pub y: u32,
}
```

If the order has to differ, such as jobs that sort by when they are due with the earliest first, the spec is short
and the laws are the work:

```antt
abbrev pub impl-Ord-for-Job-cmp : Job → Job → cmp.Ordering
impl-Ord-for-Job-cmp x y = cmp.nat_cmp y.due x.due
```

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle reference [[2]](../SOURCES.md#ref-2). Also in: ANSSI Rust
guide ([LANG-CMP-DERIVE](https://anssi-fr.github.io/rust-guide/standard.html#LANG-CMP-DERIVE),
[LANG-CMP-INV](https://anssi-fr.github.io/rust-guide/standard.html#LANG-CMP-INV)) [[24]](../SOURCES.md#ref-24);
[Google style guides, Rust: Use derive if possible](https://google.github.io/styleguide/rustguide.html#derive)
[[41]](../SOURCES.md#ref-41); [Effective Dart, Design: DO make your == operator obey the mathematical rules of
equality](https://dart.dev/effective-dart/design#do-make-your-operator-obey-the-mathematical-rules-of-equality)
[[42]](../SOURCES.md#ref-42).

<a id="type-order-counts"></a>
### TYPE-ORDER-COUNTS: Say so where the order of fields or variants matters

**should** · check: review · standing: decision

If a type derives `PartialOrd` or `Ord`, say in its `///` text that the order of its fields or variants counts. Give
each variant its number on the wire explicitly, never by its place in the list.

**Why.** A derived order goes by the order in which the fields or variants are written, so sorting the list for looks
changes what "less" means. ANSSI's guide asks for care with it, and SEI CERT warns against giving a meaning to a
variant's place. A proof notices only if a clause speaks of the order. A number that is written out stays the same
when a variant is added in the middle.

**Do**

```rattle
/// How urgent a job is. The order of the variants is the order of urgency, the least first.
#[derive(Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Drop)]
pub enum Urgency {
    Idle,
    Normal,
    Now,
}

impl Urgency {
    /// The number that the format has for it.
    pub fn code(self) -> u8 {
        match self {
            Urgency::Idle => 9,
            Urgency::Normal => 5,
            Urgency::Now => 1,
        }
    }
}
```

**Sources.** ANSSI Rust guide ([LANG-CMP-DERIVE](https://anssi-fr.github.io/rust-guide/standard.html#LANG-CMP-DERIVE))
[[24]](../SOURCES.md#ref-24); SEI CERT
([DCL56-J](https://cmu-sei.github.io/secure-coding-standards/sei-cert-oracle-coding-standard-for-java/recommendations/declarations-and-initialization-dcl/dcl56-j))
[[23]](../SOURCES.md#ref-23).

## Facts and models

<a id="type-invariant"></a>
### TYPE-INVARIANT: State what is always true as a `ghost` field

**should** · check: review · standing: practice

Write a fact that holds of every value of a type as a named `ghost` field. Put the ghost fields after the real ones.

**Why.** Code that makes or changes a value has to prove the fact, and code that has a value may assume it. In a
comment the same sentence helps nobody's proof. The name shows up in goals and facts, so it should say what is true:
`packed`, `within`, `even`.

**Do**

```rattle
#[derive(Drop)]
pub struct Even {
    n: u8,
    ghost even: { n % 2 ≡ 0 },
}
```

**Don't**

```rattle
#[derive(Drop)]
pub struct Even {
    /// Always even. (Unwise: nothing holds the code to it, and no proof can use it.)
    n: u8,
}
```

**Exceptions.** A fact that is broken for a while inside a method is asked again when the method ends. A loop has to
restate it, since a loop keeps only what its own invariant says.

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle reference [[2]](../SOURCES.md#ref-2); Rattle skill
[[4]](../SOURCES.md#ref-4). Also in: [Kani blog, Representation
invariants](https://model-checking.github.io/kani-verifier-blog/2022/06/01/using-the-kani-rust-verifier-on-a-rust-standard-library-cve.html#representation-invariants)
[[28]](../SOURCES.md#ref-28). See also [API-INVARIANT-IN-TYPE](06-api.md#api-invariant-in-type).

<a id="type-no-second-copy"></a>
### TYPE-NO-SECOND-COPY: Don't store what the other fields give

**should** · check: review · standing: decision

Don't keep in a field what a function can work out from the other fields. If you have to, for speed that you measured,
tie the two by a `ghost` field, so that each change has to prove that they still agree.

**Why.** Effective Dart calls such a field a cache: it takes room, and it goes stale when a change updates one side
and forgets the other. Its remedy is to compute the value when it is asked for, and to explain an exception in a
comment. Rattle has a better one for the exception. With the `ghost` field below, the build refuses a `grow` that
moves `end` and leaves `len` as it was.

**Do**

```rattle
/// Bytes `start` up to `end` of a file.
#[derive(Clone, Copy, Drop)]
pub struct Span {
    start: usize,
    end: usize,
    /// Kept beside the other two because every read asks for it.
    len: usize,
    ghost tied: { start + len ≡ end },
}
```

**Don't**

```rattle
/// Bytes `start` up to `end` of a file. (Unwise: nothing holds `len` to the other two.)
#[derive(Clone, Copy, Drop)]
pub struct Span {
    start: usize,
    end: usize,
    len: usize,
}
```

**Sources.** [Effective Dart, Usage: AVOID storing what you can
calculate](https://dart.dev/effective-dart/usage#avoid-storing-what-you-can-calculate) [[42]](../SOURCES.md#ref-42);
Rattle guide [[1]](../SOURCES.md#ref-1). Also in: [TigerStyle, Cache
Invalidation](https://github.com/tigerbeetle/tigerbeetle/blob/main/docs/TIGER_STYLE.md#cache-invalidation)
[[15]](../SOURCES.md#ref-15).

<a id="type-model"></a>
### TYPE-MODEL: Say what clauses see of a type

**should** · check: review · standing: practice

Where the fields aren't what callers think in, add an `impl Model`: `Value` is the type that clauses see, and a member
with the type's name computes it. That member's `λ` names every real field, in order.

**Why.** After that, clauses speak of an `Even` as a number and can't see its field, not even in private methods.
The `λ` takes the fields by position, so reread it when you add or reorder a field: two fields of one type can
trade places with no error.

**Do**

```rattle
impl Model for Even {
    ghost Value = { ℕ };
    ghost Even = { λ n. n };
}
```

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle reference [[2]](../SOURCES.md#ref-2); Rattle skill
[[4]](../SOURCES.md#ref-4). See also [API-MODEL](06-api.md#api-model) and
[SPEC-MODEL-FUNCTIONS](13-specs.md#spec-model-functions).

<a id="type-constructor-proves"></a>
### TYPE-CONSTRUCTOR-PROVES: Say in `new` what the value is

**should** · check: review · standing: practice

Give each constructor an `ensures` about the model, or about the fields where there is no model.

**Why.** The constructor is where the invariant is proved for the first time. It is also the only source of what a
caller knows about a fresh value. With no `ensures`, a caller of `new` has some value of the type, and no proof about
the next call can start.

**Do**

```rattle
impl Even {
    #[total]
    pub fn new() -> Even
        ensures { result ≡ 0 }
    {
        Even { n: 0 }
    }
}
```

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle reference [[2]](../SOURCES.md#ref-2). Also in: [Kani
blog, A proof about
with_capacity](https://model-checking.github.io/kani-verifier-blog/2022/08/17/using-the-kani-rust-verifier-on-tokio-bytes.html#a-proof-about-with_capacity)
[[28]](../SOURCES.md#ref-28).

<a id="type-self"></a>
### TYPE-SELF: Write the type's name in a constructor's result

**may** · check: review · standing: decision

Write `-> Even`, not `-> Self`, in the result of a constructor.

**Why.** The name can be read without looking for the `impl` line, on a page of signatures or in a search result.
Upstream's guide and reference write it so, though its library has both. In house code `-> Self` occurs in 2 crates.
Where the type has many parameters, `Self` is shorter and fine.

**Do**

```rattle
pub fn new() -> Even
```

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle reference [[2]](../SOURCES.md#ref-2); segments-rs
practice [[8]](../SOURCES.md#ref-8).

## Choosing a type

<a id="type-enum-not-bool"></a>
### TYPE-ENUM-NOT-BOOL: Use an enum for a choice and a newtype for a unit

**should** · check: review · standing: practice

Use an enum with named variants, not a `bool` or a number that stands for a choice. Use a struct of one field for a
number that has a unit or an invariant and could be mistaken for another.

**Why.** `write(text, true)` says nothing at the call. An enum does, and a clause can name `types.Mode.Append`, where
a number would need a comment. This is C-CUSTOM-TYPE and C-NEWTYPE in Rust's guidelines. Newtypes are rare in house
code, so the second half asks for more than it does today.

**Do**

```rattle
#[derive(Clone, Copy, PartialEq, Eq, Drop)]
pub enum Mode {
    Append,
    Replace,
}

pub fn write(text: &[u8], mode: Mode, out: &mut [u8]) -> Option<usize>
```

**Don't**

```rattle
// Unwise: the call reads `write(text, true, out)`.
pub fn write(text: &[u8], is_append: bool, out: &mut [u8]) -> Option<usize>
```

**Exceptions.** Numbers that a protocol defines and may add to. There a constant of the wire's type is often better
than an enum, since a value that isn't in the list is still valid.

**Sources.** Rust API Guidelines
([C-CUSTOM-TYPE](https://rust-lang.github.io/api-guidelines/type-safety.html#c-custom-type),
[C-NEWTYPE](https://rust-lang.github.io/api-guidelines/type-safety.html#c-newtype)) [[10]](../SOURCES.md#ref-10);
Microsoft Rust Guidelines
([M-STRONG-TYPES](https://github.com/microsoft/rust-guidelines/blob/main/src/guidelines/libs/resilience/M-STRONG-TYPES.md))
[[14]](../SOURCES.md#ref-14); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: Google style guides ([Rust:
Prefer enum over bool in APIs](https://google.github.io/styleguide/rustguide.html#enum-vs-bool), [Rust: Newtypes
versus type aliases](https://google.github.io/styleguide/rustguide.html#newtypes-vs-type-aliases), [C++: Function
Argument Comments](https://google.github.io/styleguide/cppguide.html#Function_Argument_Comments))
[[41]](../SOURCES.md#ref-41); [Fuchsia Rust guidance, Arguments convey meaning through
types](https://fuchsia.dev/fuchsia-src/development/api/rust#arguments_convey_meaning_through_types_not_bool_or_option)
[[17]](../SOURCES.md#ref-17); [Comprehensive Rust, Semantic
Confusion](https://google.github.io/comprehensive-rust/idiomatic/leveraging-the-type-system/newtype-pattern/semantic-confusion.html)
[[16]](../SOURCES.md#ref-16); [Effective Dart, Design: AVOID positional boolean
parameters](https://dart.dev/effective-dart/design#avoid-positional-boolean-parameters) [[42]](../SOURCES.md#ref-42);
[Google AIPs, AIP-126: When to use enums](https://google.aip.dev/126#when-to-use-enums) [[61]](../SOURCES.md#ref-61).

<a id="type-plain-data"></a>
### TYPE-PLAIN-DATA: Build on plain owned data

**should** · check: review · standing: practice

Use owned structs, slices and indices. Keep `Rc`, `Arc`, `Cell`, `RefCell` and `dyn` out of code with contracts,
unless the design needs shared state, and then use them in a program and not in a library.

**Why.** A clause sees nothing inside a `Cell`, a `RefCell`, a `Mutex` or an atomic, so a contract over one says
almost nothing. A graph of indices into a `Vec` is a list of numbers, which the tactics know. House production code
has none of these types.

**Do**

```rattle
/// A tree in a list: each node names its parent's place.
#[derive(Drop)]
pub struct Tree {
    parents: Vec<usize>,
}
```

**Don't**

```rattle
// Hard to prove: no clause can say what the cell holds.
pub struct Node {
    parent: Option<Rc<RefCell<Node>>>,
}
```

**Sources.** Rattle threat model [[3]](../SOURCES.md#ref-3); Rattle skill [[4]](../SOURCES.md#ref-4); Microsoft Rust
Guidelines
([M-AVOID-WRAPPERS](https://github.com/microsoft/rust-guidelines/blob/main/src/guidelines/libs/ux/M-AVOID-WRAPPERS.md))
[[14]](../SOURCES.md#ref-14); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: ANSSI Rust guide
([MEM-MUT-REC-RC](https://anssi-fr.github.io/rust-guide/standard.html#MEM-MUT-REC-RC)) [[24]](../SOURCES.md#ref-24);
Google style guides ([Rust: Avoid Rc and Arc](https://google.github.io/styleguide/rustguide.html#avoid-rc-arc), [C++:
Ownership and Smart Pointers](https://google.github.io/styleguide/cppguide.html#Ownership_and_Smart_Pointers))
[[41]](../SOURCES.md#ref-41).

<a id="type-slot"></a>
### TYPE-SLOT: Use `Slot` for room that may be empty

**should** · check: review · standing: practice

For a buffer that is partly full use `std::slot::Slot<T>`, not raw memory. Where an invariant has to speak of a value
that the code no longer has, keep a snapshot in a `std::cell::Seen<T>`.

**Why.** A `Slot` is room for a `T` with no flag, and a clause sees an `Option T`. So the buffer is safe code, and
its invariant says which slots are full. All its methods but `put` require a full slot, which that invariant shows. A
`Seen` takes no space.

**Do**

```rattle
pub struct Stack<T> {
    slots: [Slot<T>; 8],
    len: usize,
    ghost packed: { len ≤ 8 × specs.AreFullIn slots 0 len },
}
```

```rattle
#[derive(Drop)]
pub struct Countdown {
    start: Seen<u32>,
    left: u32,
    ghost within: { left ≤ start.1 },
}
```

**Exceptions.** Where `T` is a number or other plain data, an array that starts as zeros and a length are simpler.

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2); Rattle skill [[4]](../SOURCES.md#ref-4). Also in: ANSSI Rust
guide ([MEM-UNINIT](https://anssi-fr.github.io/rust-guide/unsafe/memory.html#MEM-UNINIT))
[[24]](../SOURCES.md#ref-24). See also [MEM-LEAKS](11-memory.md#mem-leaks).

<a id="type-static-tables"></a>
### TYPE-STATIC-TABLES: Choose `const` or `static` once

**may** · check: review · standing: decision

Make a table of constants a `const`. Make it a `static` if it is large and used in many places. Use one of the two
within a crate.

**Why.** A `static` has one place in memory, and a `const` is a value that each use may write out again. House code
has both: 24 `static`s, all lookup tables and mostly in compression and checksums, and `const` for the other tables.
Proofs see the value of either as it was computed.

**Do**

```rattle
const DAYS: [u8; 12] = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
```

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2); segments-rs practice [[8]](../SOURCES.md#ref-8). See also
[CRATE-CONST-EVAL](02-crates.md#crate-const-eval) and [FAST-TABLES](18-speed.md#fast-tables).

## Types to be careful with

<a id="type-no-impl-trait-nesting"></a>
### TYPE-NO-IMPL-TRAIT-NESTING: Return named types

**may** · check: review · standing: practice

Return a named type, not an `impl Trait`, from a function that others will call inside further generic calls. Don't
write a recursion that makes its type parameters larger with each call.

**Why.** A returned `impl Trait` holds the impls that its function was given, so its size multiplies as calls nest:
about 12 calls that take an iterator may nest, or 9 that take a closure, and about 6 in a proved build. A generic
recursion that grows its types compiles, and then aborts at run time when they nest too deeply, even in a proved
program.

**Do**

```rattle
pub fn words<'a>(line: &'a [u8]) -> Words<'a>
```

**Don't**

```rattle
// Unwise in a library: each further adapter around it makes the hidden type larger.
pub fn words<'a>(line: &'a [u8]) -> impl Iterator<Item = &'a [u8]> + Drop
```

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2); Rattle guide [[1]](../SOURCES.md#ref-1). Also in: [Google
style guides, Go: Interfaces](https://google.github.io/styleguide/go/decisions#interfaces)
[[41]](../SOURCES.md#ref-41).

<a id="type-threads"></a>
### TYPE-THREADS: Know what a lock's level proves

**should** · check: review · standing: practice

Keep threads and locks in programs, not in libraries. Use a `Mutex<T, Leveled>` where a deadlock would matter, and
claim that a program is free of deadlock only if its `main` is `#[total]`.

**Why.** A plain `Mutex` needs no proof and may deadlock. With levels you prove that locks are taken from the highest
level to the lowest and that each guard is released. That adds up to a claim about the whole program only under a
total `main`, which can't read or write. In other programs the levels still catch taking the same lock again.

**Do**

```rattle
let locked = Mutex::with_level(tally);
```

The level is a ghost argument, which the caller's `proofs/Invariants.antt` gives:

```antt
with_level-locked-ghosts = record { level = some 0 }
```

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle reference [[2]](../SOURCES.md#ref-2). Also in: SEI CERT
([CON35-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/rules/concurrency-con/con35-c),
[POS51-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/rules/posix-pos/pos51-c))
[[23]](../SOURCES.md#ref-23); [Google style guides, Go: Synchronous
functions](https://google.github.io/styleguide/go/decisions#synchronous-functions) [[41]](../SOURCES.md#ref-41). See
also [EFF-THREADS](15-effects.md#eff-threads).
