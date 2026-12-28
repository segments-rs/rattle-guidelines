<!-- SPDX-FileCopyrightText: 2026 Andrii Co. -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Crates and files

A crate keeps its promises apart from its proofs, so that a reader can learn what it does without reading how that was
shown. The rules here say where each kind of file goes, what the root looks like, and how large a crate should be. Many of
them are the build's own: it finds files by their folders and names.

Counts of "the segments-rs code" are of its 478 crates (374 libraries and 104 programs) in December 2026.

## What a crate is

<a id="crate-folders"></a>
### CRATE-FOLDERS: Give each kind of file its folder

**must** · check: build · standing: practice

A crate is a folder with `BUILD.bazel`, `src/` for the code and its contracts, `specs/` for the definitions that contracts
use, and `proofs/` for the private proofs. If other crates need its lemmas, it also has `lemmas/`.

**Why.** Who reads a file decides where it goes. To learn what a crate promises, a person reads its contracts, `specs/`,
what those import from `lemmas/`, and the build file. Nobody has to read `proofs/`, since AnTT checks it. So a definition
that a claim rests on never hides in `proofs/`, and a proof never pads `specs/`.

**Do**

```text
sift/
  BUILD.bazel
  src/lib.rt              code and contracts
  src/tests.rt            tests
  specs/Lib.antt          what the contracts' words mean
  specs/Allows.antt       which effects the code may have
  proofs/Lib.antt         default tactic and answers
  proofs/Invariants.antt  loop invariants and measures
```

**Exceptions.** A crate in the Rust dialect that has no contracts needs neither `specs/` nor `proofs/`.

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle reference [[2]](../SOURCES.md#ref-2); Rattle skill
[[4]](../SOURCES.md#ref-4); segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="crate-one-per-package"></a>
### CRATE-ONE-PER-PACKAGE: Declare one crate in each Bazel package

**must** · check: build · standing: practice

Give every crate a folder of its own. A library and the program over it are two folders with a `BUILD.bazel` each.

**Why.** By default every rule in a package takes that package's `src/`, `specs/` and `proofs/`. Two crates in one folder
would each get the other's proofs, which cite goals that they don't have. In the segments-rs code no package declares two
crates by hand.

**Do**

```text
token/BUILD.bazel      rattle_library(name = "token", ..)
login/BUILD.bazel      rattle_binary(name = "login", ..), with "//token" in its deps
```

**Exceptions.** A second rule for the same source, as in [CRATE-O3-NAME](#crate-o3-name), and the `rattle_test` of a
library stand beside the rule that they belong to.

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2); segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="crate-root"></a>
### CRATE-ROOT: Name the root `src/lib.rt` or `src/main.rt`

**must** · check: build · standing: practice

A library starts at `src/lib.rt` and a program at `src/main.rt`. The crate's name is the `name` of its rule in
`BUILD.bazel`, and is written nowhere else.

**Why.** The rules look for the root under these names. The crate's name is the first part of every path to it, in code
(`sift::small`), and the second in AnTT (`Rattle.sift.specs`).

**Do**

```starlark
load("@rattle//bazel:rules.bzl", "rattle_library")

rattle_library(name = "sift", deps = ["@rattle//library/std"])
```

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle reference [[2]](../SOURCES.md#ref-2); Rattle skill
[[4]](../SOURCES.md#ref-4).

<a id="crate-size"></a>
### CRATE-SIZE: Split a crate at about a thousand lines

**should** · check: review · standing: decision

Split a crate when its code, without tests, passes about a thousand lines. Cut where one part can be described without the
other, and give the cut a contract.

**Why.** A build proves the whole crate again after any edit, and a very large function or crate can pass AnTT's step limit,
which can't be raised. Upstream advises a thousand lines. The segments-rs code often goes past that: 61 of its 296 main
libraries have 1,000 lines or more, and single files reach 7,612 and 10,629 lines. The guide takes upstream's side, because
the cost comes back with each edit.

**Exceptions.** Long constant data doesn't count. It goes in a file of its own: see
[FMT-DATA](03-format.md#fmt-data).

**Sources.** Rattle skill [[4]](../SOURCES.md#ref-4); Rattle reference [[2]](../SOURCES.md#ref-2); segments-rs
practice [[8]](../SOURCES.md#ref-8). Also in: [Google style guides, Go: Package
size](https://google.github.io/styleguide/go/best-practices#package-size) [[41]](../SOURCES.md#ref-41).

<a id="crate-thin-main"></a>
### CRATE-THIN-MAIN: Keep `main` a thin shell

**should** · check: review · standing: practice

Put logic in libraries that do no IO. A program's crate reads its input, calls them, and writes what they decided.

**Why.** Total code does no IO, so what stays in the program can't be `#[total]`. It also has no tests of its own: none of
the 104 programs of the segments-rs code has a `rattle_test`, and what should be tested is in a library.

**Do**

```starlark
rattle_binary(
    name = "login",
    deps = [
        "//token",
        "@rattle//library/std",
    ],
)
```

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); segments skill [[7]](../SOURCES.md#ref-7); segments-rs practice
[[8]](../SOURCES.md#ref-8). Also in: [Google style guides, Go: Complex command-line
interfaces](https://google.github.io/styleguide/go/best-practices#complex-clis) [[41]](../SOURCES.md#ref-41). See also
the [chapter on effects](15-effects.md).

<a id="crate-deps-few"></a>
### CRATE-DEPS-FEW: Depend on little

**should** · check: review · standing: practice

Add a dependency for a job that it does, and only if you have read its contracts. Don't make a crate of mixed helpers that
all others depend on.

**Why.** Your build proves each dependency again, and your own claims lean on its contracts saying enough. A shared crate of
odds and ends makes every crate above it wait for each edit to any of them. In the segments-rs code 228 of 374 libraries
have at most one dependency of their own project, and no crate is called `util`, `common` or `helpers`.

**Exceptions.** A small shared vocabulary, such as the reasons for refusing a key that several crates return, is a subject
and not a collection.

**Sources.** segments skill [[7]](../SOURCES.md#ref-7); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in:
Google style guides ([Go: Maintainability](https://google.github.io/styleguide/go/guide#maintainability), [Go: Util
packages](https://google.github.io/styleguide/go/best-practices#util-packages)) [[41]](../SOURCES.md#ref-41); [Fuchsia
Rust guidance, Architecture
review](https://fuchsia.dev/fuchsia-src/development/languages/rust/external_crates/review#architecture)
[[17]](../SOURCES.md#ref-17); [Comprehensive Rust, Auditing Third Party
Crates](https://google.github.io/comprehensive-rust/chromium/adding-third-party-crates/reviews-and-audits.html)
[[16]](../SOURCES.md#ref-16); [ANSSI Rust guide,
LIBS-VETTING-DIRECT](https://anssi-fr.github.io/rust-guide/libraries.html#LIBS-VETTING-DIRECT)
[[24]](../SOURCES.md#ref-24).

<a id="crate-deps-record"></a>
### CRATE-DEPS-RECORD: Write down who read an outside crate

**should** · check: review · standing: decision

For each crate from outside the project, keep a record in the repository: the version, who read its contracts, and
what they found. Add to it at each update, and look then for faults that others have reported.

**Why.** A build proves that a crate meets its contracts. That they say enough for your use is a judgment, and
somebody has to make it by reading. Without a record nobody can tell whether that was done, or for which version.
ANSSI asks Rust projects to validate each direct dependency and to keep track of it, advises the same for the ones
behind it, and wants a reason written down for a version that stays old. Here a new version needs reading for one more
reason: it can promise less, and your build notices that only where a proof of yours used the promise.

**Do**

```text
token 0.3.0   read by A. Reader, 2026-12-20. The contracts bound the lengths and no more. That the
              text is right is tested against the standard's examples. No IO, no axioms.
```

**Exceptions.** Rattle's own library, which comes with the toolchain and has its version: see [CRATE-PIN](#crate-pin).

**Sources.** ANSSI Rust guide
([LIBS-VETTING-DIRECT](https://anssi-fr.github.io/rust-guide/libraries.html#LIBS-VETTING-DIRECT),
[LIBS-VETTING-TRANSITIVE](https://anssi-fr.github.io/rust-guide/libraries.html#LIBS-VETTING-TRANSITIVE),
[LIBS-OUTDATED](https://anssi-fr.github.io/rust-guide/libraries.html#LIBS-OUTDATED),
[LIBS-AUDIT](https://anssi-fr.github.io/rust-guide/libraries.html#LIBS-AUDIT)) [[24]](../SOURCES.md#ref-24). Also in:
[Fuchsia Rust guidance, Review
Guidelines](https://fuchsia.dev/fuchsia-src/development/languages/rust/external_crates/review#review-guidelines)
[[17]](../SOURCES.md#ref-17). See also [TRUST-CONTRACTS-MISLEAD](19-trust.md#trust-contracts-mislead).

## The root of a crate

<a id="crate-root-order"></a>
### CRATE-ROOT-ORDER: Write the parts of a root in one order

**should** · check: review · standing: practice

Order a root like this: license header, `//!` text, `#![..]` attributes with `targets` first, `mod` lines, `use` lines,
`ghost { from .. use .. };` lines, `pub use` lines, constants, types, functions. `main` comes last.

**Why.** A reader finds what the crate is, what holds for all of it, and what it exports, before the first function. The
segments-rs code puts the `//!` text above the attributes in all 447 roots that have both. Constants come before types in
262 files of 406, so that part is the weaker habit. Some of Rattle's own crates put the `ghost` lines above `mod`.

**Do**

```rattle
// SPDX-License-Identifier: Apache-2.0

//! Runs of equal bytes: finding the longest one, and counting them.

#![targets("x86_64-linux")]
#![total]

mod scan;
#[cfg(test)]
mod tests;

ghost { from native.List use get_elem? as item_at };

pub use scan::longest;

/// The longest run that is counted.
pub const RUN_MOST: usize = 258;
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8); [Rust Style Guide,
Items](https://doc.rust-lang.org/nightly/style-guide/items.html) [[9]](../SOURCES.md#ref-9). Also in: Google style
guides ([C++: Declaration Order](https://google.github.io/styleguide/cppguide.html#Declaration_Order), [Shell:
main](https://google.github.io/styleguide/shellguide.html#s7.7-main)) [[41]](../SOURCES.md#ref-41); [Ruby Style Guide,
Consistent Classes](https://rubystyle.guide/#consistent-classes) [[40]](../SOURCES.md#ref-40); [PSR, PSR-12: Declare
Statements, Namespace, and Import
Statements](https://www.php-fig.org/psr/psr-12/#3-declare-statements-namespace-and-import-statements)
[[45]](../SOURCES.md#ref-45).

<a id="crate-targets"></a>
### CRATE-TARGETS: State the target

**should** · check: review · standing: practice

Start the attributes of every root with `#![targets("x86_64-linux")]`.

**Why.** That is the only target so far, and a crate builds for it without the line. But then each of its goals has to hold
for a 32-bit `usize` too, so casts and sums that are fine on the real machine stay open. A crate's dependencies have to
support its targets. All 374 libraries of the segments-rs code have the line.

**Do**

```rattle
#![targets("x86_64-linux")]
```

**Exceptions.** A crate that is meant to hold for a 32-bit `usize` leaves it out, and says so in its `//!` text.

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2); Rattle skill [[4]](../SOURCES.md#ref-4); segments-rs
practice [[8]](../SOURCES.md#ref-8).

<a id="crate-total"></a>
### CRATE-TOTAL: Set totality once, at the root

**should** · check: review · standing: practice

A library says `#![total]` at its root and a program `#![never_panics]`. A function that can't keep that opts out by
`#[partial]` or by its own `total_if` or `panics_only_if`, and its text says why. Don't repeat `#[total]` on functions under
`#![total]`.

**Why.** With the attribute at the root, a new function is total unless somebody writes that it isn't. A mark on each
function turns this round: the one that lacks it looks like an oversight. Total code does no IO, since a system call may
block, so programs take the weaker attribute. In the segments-rs code 347 of 374 libraries are `#![total]`.

**Do**

```rattle
#![targets("x86_64-linux")]
#![total]

/// Returns at once, or never if `forever` is true: that is what it is for.
#[partial]
pub fn wait(forever: bool) {
    while forever {}
}
```

**Exceptions.** A library that does IO says `#![never_panics]`.

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle reference [[2]](../SOURCES.md#ref-2); segments-rs
practice [[8]](../SOURCES.md#ref-8). See also [CON-TOTAL](12-contracts.md#con-total).

<a id="crate-modules"></a>
### CRATE-MODULES: Keep modules private and re-export

**should** · check: review · standing: practice

Declare modules by private `mod` lines, sorted, and export what callers need by `pub use`. The module `name` is the file
`src/name.rt`, and its own modules are in `src/name/`. Don't write a `mod.rt`.

**Why.** Callers then see one flat interface, and files can be cut and joined without breaking them. In the segments-rs code
677 `mod` lines are private and 49 are public, and no `mod.rt` exists.

**Do**

```rattle
mod bits;
mod code;
mod output;

pub use bits::Bits;
pub use code::Code;
pub use output::{SLACK, copy, copy_exact, copy_short};
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8); Rust API Guidelines
([C-HIDDEN](https://rust-lang.github.io/api-guidelines/documentation.html#c-hidden)) [[10]](../SOURCES.md#ref-10).

<a id="crate-pub-is-api"></a>
### CRATE-PUB-IS-API: Write `pub` only on what the crate exports

**should** · check: review · standing: decision

`pub` is for items that other crates may use. An item that only other modules of the crate use is `pub(crate)`.

**Why.** Then every `pub` item is a promise, and a reader or a script can list the interface without following `pub use`
lines. The other side has a point: inside a private module a plain `pub` can't be reached from outside anyway, and Rust's
own lints disagree here (`unreachable_pub` against `redundant_pub_crate`). The segments-rs code mostly writes plain `pub`:
8,370 items against 960 with `pub(crate)`.

**Do**

```rattle
/// Where the next token starts, after any blanks.
pub(crate) fn skip_blanks(text: &[u8], at: usize) -> usize
```

**Sources.** Clippy
([`redundant_pub_crate`](https://rust-lang.github.io/rust-clippy/master/index.html#redundant_pub_crate))
[[13]](../SOURCES.md#ref-13); Rust API Guidelines
([C-HIDDEN](https://rust-lang.github.io/api-guidelines/documentation.html#c-hidden)) [[10]](../SOURCES.md#ref-10);
segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: [Ruby Style Guide, Leverage Access
Modifiers](https://rubystyle.guide/#visibility) [[40]](../SOURCES.md#ref-40); [Effective Dart, PREFER making
declarations private](https://dart.dev/effective-dart/design#prefer-making-declarations-private)
[[42]](../SOURCES.md#ref-42). See also [API-CONTRACT-IS-INTERFACE](06-api.md#api-contract-is-interface).

## Tests

<a id="crate-tests-file"></a>
### CRATE-TESTS-FILE: Keep tests in `src/tests.rt`, with a rule that runs them

**must** · check: review · standing: practice

Put a crate's tests in `src/tests.rt`, declared by `#[cfg(test)] mod tests;` after the other `mod` lines. Add a
`rattle_test` named `NAME_test`. Further test files are `src/TOPIC_tests.rt`.

**Why.** Every build of a crate proves its tests, but only `bazel test` runs them, and only through a `rattle_test`. A crate
without one never runs its tests, and nothing says so. In a file of their own, tests also don't push the code apart. In the
segments-rs code all 282 test rules have this name, but further files are named in three ways (`X_tests.rt`, `tests_X.rt`,
`X/tests.rt`), and the guide takes the first.

**Do**

```rattle
mod scan;
#[cfg(test)]
mod tests;
```

```starlark
rattle_test(
    name = "token_test",
    size = "small",
    crate = ":token",
)
```

**Sources.** segments skill [[7]](../SOURCES.md#ref-7); Rattle reference [[2]](../SOURCES.md#ref-2); segments-rs
practice [[8]](../SOURCES.md#ref-8). Also in: [Google style guides, Go: Tests in the same
package](https://google.github.io/styleguide/go/decisions#test-same-package) [[41]](../SOURCES.md#ref-41). See also
[TEST-RULE](16-tests.md#test-rule).

## Specifications, proofs and lemmas

<a id="crate-proof-files"></a>
### CRATE-PROOF-FILES: Name proof files for what they prove

**should** · check: review · standing: decision

In `proofs/`, `Lib.antt` holds the default tactic and short answers, and `Invariants.antt` the loop invariants, measures and
ghost arguments. Answers for the goals of `src/x.rt` go in `proofs/X.antt`. Lemmas about the specs go in a file named for
their subject. `Lib.antt` has a `pub mod` line for each file but `Invariants`, and a folder `NAME` needs a `NAME.antt`
beside it.

**Why.** When code changes, its goals open again, and the file's name says where their answers are. The code isn't uniform:
in the segments-rs crates with several modules, 73 proof files have a module's name and 136 another one, often an `-ing`
form of it (`Writing` for `write`). A file that no `mod` line names isn't read, and its answers don't count.

**Do**

```text
src/reader.rt      proofs/Reader.antt      answers for its goals
src/writer.rt      proofs/Writer.antt      answers for its goals
                   proofs/Runs.antt        lemmas about runs, which cite no goal
```

```antt
from RattleGenerated.Prelude use ThisTarget
mod proofs ⦃this_target : ThisTarget⦄ where
pub mod Reader
pub mod Runs
pub mod Writer
pub from Rattle.core.specs.Lemmas.Auto use auto as default_tactic
```

**Exceptions.** A crate with a few short answers keeps them all in `Lib.antt`. What only tests need goes in `ForTests.antt`,
in `proofs/` or `proofs/Invariants/`, which an ordinary build doesn't read.

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2); Rattle skill [[4]](../SOURCES.md#ref-4); segments-rs
practice [[8]](../SOURCES.md#ref-8).

<a id="crate-lemmas"></a>
### CRATE-LEMMAS: Put lemmas for other crates in `lemmas/`

**should** · check: review · standing: decision

A lemma that other crates may import goes in `lemmas/NAME.antt`. List each file by a `pub mod` line in
`specs/Lemmas.antt`, and write `pub mod Lemmas` in `specs/Lib.antt`. Don't use `specs/Lemmas/` or `proofs/Lemmas/` for it.

**Why.** The folder tells a reader that these are proofs, which can be skipped unless a contract cites one, and that they are
offered to others. What is in `proofs/` can't be imported by another crate. Upstream's reference names `lemmas/`, and 19
crates of the segments-rs code have it, against 2 with `specs/Lemmas/` and 2 with `proofs/Lemmas/`.

**Do**

```text
specs/Lib.antt         has  pub mod Lemmas
specs/Lemmas.antt      has  pub mod Registers
lemmas/Registers.antt  is   Rattle.CRATE.specs.Lemmas.Registers
```

**Exceptions.** A lemma that a definition in `specs/` itself needs stays in `specs/`.

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2); Rattle threat model [[3]](../SOURCES.md#ref-3); segments-rs
practice [[8]](../SOURCES.md#ref-8).

<a id="crate-antt-only"></a>
### CRATE-ANTT-ONLY: Keep everything but `.antt` files out of `proofs/` and `lemmas/`

**must** · check: build · standing: practice

`proofs/` and `lemmas/` hold only `.antt` files, and no Bazel package. Notes, scripts and data go somewhere else.

**Why.** A reviewer may skip these folders, so the build makes sure that they can't hold anything that it would run. It
stops with an error that names the file.

**Don't**

```text
proofs/NOTES.md        the build refuses this
proofs/tables.py       and this
```

**Sources.** Rattle threat model [[3]](../SOURCES.md#ref-3); segments skill [[7]](../SOURCES.md#ref-7).

<a id="crate-no-empty-files"></a>
### CRATE-NO-EMPTY-FILES: Leave out an empty `Invariants.antt`

**may** · check: review · standing: decision

A `proofs/Invariants.antt` that would hold only its two header lines may be left out.

**Why.** The build takes whichever proof files are there. An empty file tells a reader to look for invariants that don't
exist. The other side is that all crates then have the same files: in the segments-rs code 212 such files are kept, and only
9 main libraries leave theirs out.

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2); segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="crate-allows"></a>
### CRATE-ALLOWS: Say what a library may do in `specs/Allows.antt`

**should** · check: review · standing: practice

Give each library a `specs/Allows.antt`, with `pub mod Allows` in `specs/Lib.antt`. Its entry for `""` is `no_more` if the
crate does no IO and doesn't allocate, `fallible_allocations` if it allocates only by the `try_` methods, and `allocations`
if it may abort when the heap is full.

**Why.** A program with a system-call limit owes a proof for each call that might do more than the limit allows. A callee
whose allowance is no larger than the caller's leaves no such goal. Without the file a function may do anything, as far as
its callers know. Upstream calls this form provisional, so it may change.

**Do**

```antt
from Prim.Native.String use String
from RattleDescriptions.Mode use Allowance, no_more
from std.List use List, [], ◌∷◌

abbrev pub allowances {𝓁} : List (String × Allowance {𝓁})
allowances = [
  ("", no_more),
]
```

**Exceptions.** The table doesn't limit `main` or an `async` function. `main` takes a `limited_to`: see
[EFF-LIMIT-ON-MAIN](15-effects.md#eff-limit-on-main).

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2); Rattle threat model [[3]](../SOURCES.md#ref-3); segments
skill [[7]](../SOURCES.md#ref-7); segments-rs practice [[8]](../SOURCES.md#ref-8).

## The build file

<a id="crate-build-file"></a>
### CRATE-BUILD-FILE: Write every rule in the same shape

**should** · check: review · standing: practice

Put a comment of one to three lines above the rule that says what the crate is. Order its attributes: `name`, switches
(`const_eval`, `o3`), `visibility`, `test_deps`, `deps`. Sort `deps`, with `@rattle//library/std` last. Write a short label
where folder and name agree. A test has `name`, `size` and `crate`.

**Why.** The build file is part of what a reviewer reads, since it can turn proofs off or add axioms. If all rules look
alike, an odd attribute stands out. In the segments-rs code `deps` is last in 373 of 374 libraries, and 326 of 351 lists are
sorted this way.

**Do**

```starlark
# Session tokens: 32 bytes as base64url text.
rattle_library(
    name = "token",
    deps = [
        "//codec/base64",
        "//codec/hex",
        "@rattle//library/std",
    ],
)
```

**Don't**

```starlark
rattle_library(
    deps = ["@rattle//library/std", "//codec/hex:hex", "//codec/base64:base64"],
    name = "token",
)
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8); segments skill [[7]](../SOURCES.md#ref-7).

<a id="crate-const-eval"></a>
### CRATE-CONST-EVAL: Set `const_eval` for constants that call another crate

**must** · check: build · standing: practice

If a constant or a static calls into another crate or the library, add `const_eval = True` to the crate's rule. A
`thread_local!` needs it too.

**Why.** Computing such a constant means running the other crate's code during the build, and a crate's build normally reads
only the interfaces of its dependencies.

**Do**

```rattle
static STARTS: AtomicUsize = AtomicUsize::new(0);
```

```starlark
rattle_library(
    name = "starts",
    # `STARTS` is made by the library's `AtomicUsize::new`.
    const_eval = True,
    deps = ["@rattle//library/std"],
)
```

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle reference [[2]](../SOURCES.md#ref-2).

<a id="crate-pin"></a>
### CRATE-PIN: Pin the toolchain and each outside module

**should** · check: review · standing: decision

Keep the exact version of the Rattle toolchain and of each outside module in the repository. Give a `bazel_dep` its
version, and commit `MODULE.bazel.lock`, which has the hash of each file that Bazel took from a registry. A
`local_path_override` has neither version nor hash, so write the toolchain's commit beside it.

**Why.** A verdict is for one set of sources, checked by one toolchain. If either can change without a change in the
repository, the commit that passed today can fail tomorrow, and nobody can repeat the verdict. ANSSI asks for the same
in Rust projects: the lock file under version control, and a stable toolchain. In Rattle the contract syntax is still
changing, so the toolchain matters more. The segments-rs repository does half of this: its README names the
toolchain's commit, but its lock file isn't committed, and its one other outside module is a set of rules for shell
tests.

**Do**

```starlark
bazel_dep(name = "rattle")
bazel_dep(name = "rules_shell", version = "0.8.0")

# Rattle at commit 3237c1496bb7566637d2bacf51c67d8c984d4e56.
local_path_override(
    module_name = "rattle",
    path = "../rattle/rattle",
)
```

**Don't**

```text
# In .gitignore: the hashes are then lost.
/MODULE.bazel.lock
```

**Sources.** ANSSI Rust guide ([DENV-CARGO-LOCK](https://anssi-fr.github.io/rust-guide/devenv.html#DENV-CARGO-LOCK),
[DENV-STABLE](https://anssi-fr.github.io/rust-guide/devenv.html#DENV-STABLE)) [[24]](../SOURCES.md#ref-24);
segments-rs practice [[8]](../SOURCES.md#ref-8). See also [TRUST-VERDICT](19-trust.md#trust-verdict).

<a id="crate-o3-name"></a>
### CRATE-O3-NAME: Name a second build of a crate after a dot

**may** · check: build · standing: practice

A second rule for the same proved source is named `NAME.` and a word for what differs, such as `NAME.o3`.

**Why.** A crate's name is its target's name up to the first dot, and the proofs cite that name in their paths. Under
another name, such as `reports_fast`, the same proofs would cite a crate that doesn't exist.

**Do**

```starlark
rattle_binary(
    name = "reports",
)

rattle_binary(
    name = "reports.o3",
    o3 = True,
    whole_program = True,
)
```

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2). See also [FAST-O3](18-speed.md#fast-o3).
