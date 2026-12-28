<!-- SPDX-FileCopyrightText: 2026 Andrii Co. -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Verdicts and trust

A verdict is the build's answer that a program's proofs check. This chapter says what that answer covers, what it leaves
out, which shortcuts are never taken, and what to do before you write the word "proved". Rattle is designed so that a
careless author can't get a wrong proof past the checker. It doesn't defend against a contract that says too little, so
that part is left to people.

## What a verdict says

If everything that it trusts is right, every run of a verified executable without foreign code has no undefined
behavior, for any input and any schedule of its threads. It meets `main`'s contract, and doesn't panic if that contract
says so. It ends if `main` is total, no thread is starved and Linux answers the runtime's calls.

<a id="trust-verdict"></a>
### TRUST-VERDICT: Go by the exit status of a proving command

**must** · check: review · standing: practice

Take a verdict only from `bazel build`, `bazel run` or `bazel test` on a proved target, and only from the command's exit
status. Take none from a `.dev` target, `rattle-try`, `rattle build --unproved` or a file that lies in `bazel-bin`.

**Why.** A passing build usually prints nothing about its proofs, so silence means nothing by itself. A failed build
leaves the last good executable where it was, so the file's existence means nothing either. `.dev` keeps its cache and
gives no verdict. An unproved build promises nothing, even of safe code.

**Do**

```sh
bazel build //PACKAGE:NAME; echo "exit status $?"
```

**Don't**

```sh
# Neither shows that anything is proved.
bazel run //PACKAGE:NAME.dev
ls bazel-bin/PACKAGE/NAME
```

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle reference [[2]](../SOURCES.md#ref-2); Rattle threat model
[[3]](../SOURCES.md#ref-3); segments skill [[7]](../SOURCES.md#ref-7).

<a id="trust-say-what"></a>
### TRUST-SAY-WHAT: Say what you ran and what it shows

**must** · check: review · standing: practice

Report the commands that you ran and their exit statuses. For each claim, say whether it is proved, only tested, or
neither. Say which targets you ran: a run of one crate isn't a proof run of the project.

**Why.** "It never panics" and "it is correct" are different claims, and "proved" alone doesn't say which was meant. A
changed contract or spec can break the proofs of every crate that depends on it, and a run of the one crate doesn't
show that. Where a whole range is too costly to check, the Kani blog [checks chosen intervals near the
edges](https://model-checking.github.io/kani-verifier-blog/2024/12/02/safety-of-methods-for-numeric-primitive-types.html#3-handling-large-input-spaces).
That is a good plan for tests, and here it is reported as tested: "proved" means every input that the contract allows.

**Do**

```text
Ran `bazel test //token/...`: exit status 0. Nothing else was built.
Proved: `write` is total, never panics, and returns a length that fits in `out`.
Tested only: the text has 43 characters for a secret of 32 bytes.
Neither: that the text is base64url.
```

**Don't**

```text
Everything is proved and works.
```

**Sources.** segments skill [[7]](../SOURCES.md#ref-7); [Verus, "What Verus
guarantees"](https://verus-lang.github.io/verus/guide/verus-guarantees.html#what-verus-guarantees)
[[26]](../SOURCES.md#ref-26); [Kani, "What Kani does not
check"](https://model-checking.github.io/kani/soundness.html#what-kani-does-not-check) [[27]](../SOURCES.md#ref-27);
[VeriFast, "Soundness of
VeriFast"](https://github.com/verifast/verifast/blob/master/docs/rust-reference/src/introduction.md#soundness-of-verifast)
[[32]](../SOURCES.md#ref-32). Also in: [Kani blog, "How to read the
results"](https://model-checking.github.io/kani-verifier-blog/2026/12/10/what-can-kani-verify-in-your-rust-crate.html#how-to-read-the-results)
[[28]](../SOURCES.md#ref-28).

<a id="trust-say-for-which"></a>
### TRUST-SAY-FOR-WHICH: Say for which inputs and which build it is proved

**should** · check: review · standing: decision

When you say that something is proved, name the conditions: the function's `requires`, `total_if` and
`panics_only_if`, the bounds of its generics, and the build's features and targets.

**Why.** "Proved" is true only under the conditions of the contract and the build, and a reader takes it to mean
always. The Kani blog says of its own results that a success holds for the inputs, sizes and type instances that were
covered, and marks them so. A contract covers every size, but its conditions are easy to leave out of the sentence.
`total_if` says nothing of the other inputs, and a mark on a generic function holds only for types whose methods have
it ([CON-TRAP-GENERIC-MARK](12-contracts.md#con-trap-generic-mark)).

**Do**

```text
Proved: `tokens` gives the whole number of tokens, if `per_token` isn't 0. Built for x86_64-linux with no features.
```

**Don't**

```text
Proved: `tokens` is correct.
```

**Sources.** [Kani blog, "Success: what is proved, and for which
inputs"](https://model-checking.github.io/kani-verifier-blog/2026/12/10/what-can-kani-verify-in-your-rust-crate.html#success-what-is-proved-and-for-which-inputs)
[[28]](../SOURCES.md#ref-28).

<a id="trust-level"></a>
### TRUST-LEVEL: State a crate's level of proof in one of four words

**should** · check: review · standing: plan

In the crate's `//!` text, say how much is proved by one of four words: safe, total, partly specified or fully
specified. The level is that of the weakest `pub` function. Name the exceptions, as in "total, except `wait`".

**Why.** "Proved" is said of a crate that can't corrupt memory and of one whose every answer is fixed by a spec. A
user has to read all the contracts to learn which it is. The idea of a table that sets apart what each kind of
evidence shows comes from the Kani blog. The four levels are this guide's own. SPARK has a well-known scale of levels,
and this isn't a version of it: its text wasn't read for this guide. No segments-rs crate has such a line yet, and
nobody has counted how many would have which level.

| Level | What is proved | What shows it in Rattle | What a caller still can't assume |
|---|---|---|---|
| Safe | No undefined behavior, and no IO of its own | The proved build passes. No mark is needed. | That a call returns, that it doesn't panic, or that its answer is right |
| Total | Also: every call ends, and none panics | `#![total]` at the root. Code that does IO has `#![never_panics]` in its place, which leaves out "ends": call that one "never panics". | Anything about the answer |
| Partly specified | Also: the properties that the text lists, such as "the length fits" | Named `ensures` clauses, and `always io` rules or a limit for effects. An arm that is `⊤` has a comment. | Whatever the list leaves out |
| Fully specified | Also: the whole result of each `pub` function, for every outcome, and what stays unchanged | Each `ensures` fixes the result, or gives the relation that all right answers meet. No arm is `⊤`, but for lack of memory. Each `&mut` has its frame. | That `specs/` means what the standard means, which only people and tests can check |

- Look for what lowers a level in silence: `#[partial]`, `total_if`, `panics_only_if`, a `spec` that replaces the mark
  ([CON-TRAP-SPEC-MARK](12-contracts.md#con-trap-spec-mark)), and a mark on a generic function.
- A crate with `proved = False`, or with modules under `unproved`, is below all four: say "not proved". An axiom or a
  foreign function doesn't change the level, and is named beside it.
- What no verdict covers is outside every level: see [TRUST-NOT-COVERED](#trust-not-covered).
- The level is about the crate. Whether one claim is proved, tested or neither is said besides, as
  [TRUST-SAY-WHAT](#trust-say-what) asks.

**Do**

```rattle
//! Tokens for sessions, as text.
//!
//! Level: partly specified. Proved: every call ends, none panics, and the length that `write`
//! returns fits in `out`. Tested only: the text has 43 characters for a secret of 32 bytes.
//! Neither: that the text is base64url.
```

**Don't**

```rattle
//! Tokens for sessions, as text. Formally verified.
```

**Sources.** [Kani blog, "What is
checked"](https://model-checking.github.io/kani-verifier-blog/2026/12/10/what-can-kani-verify-in-your-rust-crate.html#what-is-checked)
[[28]](../SOURCES.md#ref-28).

## What a verdict doesn't say

<a id="trust-not-covered"></a>
### TRUST-NOT-COVERED: Know what no verdict covers

**must** · check: review · standing: practice

Don't claim anything from this table on the strength of a verdict. Run the verified executable too, on real input.

| Not covered | What that means |
|---|---|
| Running out of stack | It may happen at any call, and no contract can rule it out. |
| Running out of heap | It may abort the program, unless a limit on `main` rules that out. |
| Running out of threads or of room for types | A type that is too large or too deeply nested can abort a proved program. |
| Progress | A program that aborts at once for lack of stack or memory meets any contract. |
| Time and memory use | There is no bound on either, and a leak is allowed. |
| Side channels | Nothing is said of timing, nor that old bytes stay secret. |
| What ends up on disk | A contract about IO describes the system calls that the program makes. |
| What a panic prints | If `main` may panic, its claim leaves that write out. |
| Other configurations | A verdict is for one choice of features, `cfg`s and `--env` values. |
| The trusted base | A bug there can make a verdict wrong. |

The trusted base is AnTT (its kernel, elaborator and cache), the front end down to MIR, the definitions of the logic and
the library's contracts, the model of x86-64 and Linux, the driver, the `rattle` executable and its bootstrap, and Bazel
with its rules and caches. The borrow checker and the generator of proofs aren't in it, since AnTT checks what they
produce.

**Why.** The backend's theorem allows a stack overflow at any call, so an executable that overflows at once satisfies
it. Only running the verified executable shows that it gets anywhere, since another build may need less stack.

**Don't**

```rattle
// This always runs out of memory, since the length can't fit in a `usize`. So it meets any
// `ensures`.
let mut all = std::vec::from_elem(0u8, !0);
all.push(0);
let _count = all.len();
0
```

**Sources.** Rattle threat model [[3]](../SOURCES.md#ref-3); Rattle guide [[1]](../SOURCES.md#ref-1). Also in: [Kani
blog, "Success: what is proved, and for which
inputs"](https://model-checking.github.io/kani-verifier-blog/2026/12/10/what-can-kani-verify-in-your-rust-crate.html#success-what-is-proved-and-for-which-inputs)
[[28]](../SOURCES.md#ref-28); [ACSL, 3.3 Memory
leaks](https://github.com/acsl-language/acsl/blob/1.25/libraries_modern.tex#L117-L123) [[33]](../SOURCES.md#ref-33).

<a id="trust-contracts-mislead"></a>
### TRUST-CONTRACTS-MISLEAD: Read the contract, not only the verdict

**must** · check: review · standing: practice

A verdict says that code meets its contract, not that the contract says what you need. Before you rely on a crate, read
its contracts, its `specs/`, the `lemmas/` that they import, and its Bazel file.

**Why.** A contract can say less than it appears to, and nothing warns of it. `Some LIMIT` in a pattern matches any
`Some`, a `requires` that can't hold makes every claim empty, and `-` on naturals stops at 0. The threat model lists
many more. [CON-TRAP-PATTERN](12-contracts.md#con-trap-pattern), [CON-TRAP-VACUOUS](12-contracts.md#con-trap-vacuous)
and the other `CON-TRAP` rules say how to avoid the common ones.

**Don't**

```rattle
// The contract holds, though this never writes a token.
pub fn write(secret: &[u8; 32], out: &mut [u8]) -> Option<usize>
    ensures { elim result [ Some n ↦ n ≤ length out.new | None ↦ ⊤ ] }
{
    None
}
```

**Sources.** Rattle threat model [[3]](../SOURCES.md#ref-3); Rattle reference [[2]](../SOURCES.md#ref-2); segments
skill [[7]](../SOURCES.md#ref-7). Also in: [Kani blog, "Success: what is proved, and for which
inputs"](https://model-checking.github.io/kani-verifier-blog/2026/12/10/what-can-kani-verify-in-your-rust-crate.html#success-what-is-proved-and-for-which-inputs)
[[28]](../SOURCES.md#ref-28).

<a id="trust-library-alone"></a>
### TRUST-LIBRARY-ALONE: Rely on a library through a verified program

**should** · check: review · standing: practice

Don't rely on a library's contract only because the library builds. Rely on it from a program that calls the library and
has its own verdict.

**Why.** Some checks run only on a whole program. A library may have modules that its rule lists as `unproved`, may
assume the contracts of foreign functions, and is proved against what it believes of its dependencies. A program that
needs one of those gets no verdict, or prints the axiom. If you don't trust a library's author, a program with an
`ensures` of your own also checks what the contract means, for the uses that you write.

**Do**

```rattle
#[total]
fn main() -> u8
    ensures { result ≡ 4 }
{
    a::max(3, 4)
}
```

**Sources.** Rattle threat model [[3]](../SOURCES.md#ref-3); [Dafny, library guidelines: "Examples and
tests"](https://github.com/dafny-lang/dafny/blob/master/Source/DafnyStandardLibraries/CONTRIBUTING.md#examples-and-tests)
[[25]](../SOURCES.md#ref-25).

<a id="trust-front-end"></a>
### TRUST-FRONT-END: Test what the proof takes from the front end

**should** · check: review · standing: practice

Test proved code too, above all code whose meaning depends on method lookup, coercions, named impls or macros. In such
places, write the call so that only one meaning is possible.

**Why.** The proof is about the MIR that the front end made, and not about the source as you read it. The front end is
trusted, and has known bugs. It can pick another method than you would expect, with no error, and the program still
verifies. A contract on the result catches this only as far as it pins the result down.
[The chapter on tests](16-tests.md) says what to test.

**Sources.** Rattle threat model [[3]](../SOURCES.md#ref-3).

<a id="trust-signed-history"></a>
### TRUST-SIGNED-HISTORY: Sign commits, and keep the main branch from being rewritten

**may** · check: tool · standing: decision

A project may sign its commits and tags, and set its repository to refuse three things: a commit without a valid
signature, a forced push to the main branch, and the deletion of that branch. If it does, nobody is exempt, and the
owner isn't either.

**Why.** A verdict is the verdict of one commit, and a published result names that commit. If the branch can be
rewritten, the commit that a reader checked can vanish. A proof shows that the code meets its contract, and nothing
about who wrote the contract. Anybody can put any name into a commit, and only a signature shows who made it. That
weighs more here than elsewhere: a changed `requires` or spec changes what "proved" means, and every build still
passes ([TRUST-DIFF](#trust-diff)). The OpenSSF Scorecard counts a block on forced pushes and on deletion as the
first step in protecting a branch, before any rule about review. An exception for administrators takes the rule away
in the one case that it is for.

It is optional because it has a price. Each contributor needs a key and has to keep it safe, a lost key stops the
work, and a mistake in the history can no longer be repaired by rewriting it. A project of one person on one machine
may well do without. The segments-rs project asks it of itself:
[SEG-GIT-PROTECTED](../segments/changes.md#seg-git-protected).

**Do**

```sh
git config commit.gpgsign true
git config tag.gpgsign true
# G is a good signature. Anything else is a reason not to push.
git log --format='%h %G? %s' origin/main..
```

**Exceptions.** A history that holds what must not stay public, such as a secret or unlawful content, is rewritten all
the same. The owner lifts the rule for that one push, says so, and sets it again.

**Sources.** GitHub Docs ([About commit signature
verification](https://docs.github.com/en/authentication/managing-commit-signature-verification/about-commit-signature-verification),
[Available rules for rulesets: Require signed
commits](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets#require-signed-commits),
[Block force
pushes](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets#block-force-pushes),
[Restrict
deletions](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets#restrict-deletions))
[[65]](../SOURCES.md#ref-65); [OpenSSF Scorecard,
Branch-Protection](https://github.com/ossf/scorecard/blob/main/docs/checks.md#branch-protection)
[[66]](../SOURCES.md#ref-66).

## Shortcuts that are never taken

<a id="trust-never-weaken"></a>
### TRUST-NEVER-WEAKEN: Never weaken a promise to pass a build

**must** · check: review · standing: practice

Don't get a build to pass by weakening a contract, strengthening a `requires`, widening a limit or an allowlist, or
adding a way around a proof. If a claim can't be proved, say which goal is open and why.

**Why.** Each of these turns a failure that everyone sees into a promise that is quietly gone. The build passes, and
nobody learns that the code never did what the old contract said.

**Do**

```text
`find` doesn't build. Open goal: `find-returns-clause-miss`. The loop's invariant says nothing of the items before `i`.
```

**Don't**

```rattle
// `ensures miss` was dropped here, because its goal stayed open.
pub fn find(items: &[u32], key: u32) -> Option<usize>
    ensures hit { (i : ℕ) → result ≡ Some i → item_at items.now i ≡ Some key }
```

**Exceptions.** The owner asked for exactly that change. Then say in the change which promise got weaker.

**Sources.** Rattle skill [[4]](../SOURCES.md#ref-4); segments skill [[7]](../SOURCES.md#ref-7); [Verus, "Use a cheat
checker"](https://verus-lang.github.io/verus/guide/llmforverusproof.html#use-a-cheat-checker)
[[26]](../SOURCES.md#ref-26); segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="trust-no-hatches"></a>
### TRUST-NO-HATCHES: Ship nothing that goes around a proof

**must** · check: tool · standing: practice

Nothing that ships has `proved = False`, `unproved`, `unproved_tests` or `axioms` in its Bazel rule. The command below prints
nothing, or only what the owner agreed to.

```sh
grep -rnE 'proved *= *False|proves_on_build|unproved|axioms *=' --include='*.bazel' --include='*.bzl' --include='.bazelrc' --include='user.bazelrc' .
```

| In the rule | What it does |
|---|---|
| `proved = False` | Skips the crate's proofs and those of the crates below it. Nothing is guaranteed, even of safe code, and a proved crate can't depend on it. |
| `unproved` | Lists modules that the crate's theorem leaves out, except for what its other modules use. A program that needs the rest at run time gets no verdict. |
| `unproved_tests` | The same for modules that only tests have. |
| `axioms` | Lists the axioms that specs and proofs may use. |
| `proves_on_build = False` | Leaves the proofs to a verdict or a theorem test, so the crate's own build doesn't check them. |

**Why.** These lines are in a build file, far from the contract that they empty. No published crate of segments-rs has
one. Its only two uses of `proved = False` are test harnesses that aren't published.

**Exceptions.** A second target for timing or testing a design before it is proved, which nothing proved depends on and
which isn't shipped. An axiom that the owner accepted: see [TRUST-AXIOMS](#trust-axioms).

`--define checked=take` isn't in the command's list. It takes recorded proofs of the logic and the standard library, so
you also trust whoever recorded them.

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2); Rattle threat model [[3]](../SOURCES.md#ref-3); segments
skill [[7]](../SOURCES.md#ref-7); [Verus, "No-cheating
mode"](https://verus-lang.github.io/verus/guide/tcb.html#no-cheating-mode) [[26]](../SOURCES.md#ref-26); [Dafny,
`dafny audit`](https://dafny.org/latest/DafnyRef/DafnyRef#sec-dafny-audit) [[25]](../SOURCES.md#ref-25); segments-rs
practice [[8]](../SOURCES.md#ref-8). Also in: ANSSI Rust guide
([LANG-UNSAFE](https://anssi-fr.github.io/rust-guide/unsafe/generalities.html#LANG-UNSAFE))
[[24]](../SOURCES.md#ref-24); [Comprehensive Rust, "Including `unsafe` Rust
Code"](https://google.github.io/comprehensive-rust/chromium/build-rules/unsafe.html) [[16]](../SOURCES.md#ref-16).

<a id="trust-axioms"></a>
### TRUST-AXIOMS: Know every axiom by name

**must** · check: tool · standing: practice

Use no axiom unless the owner decided on it. After an up-to-date build, check with the command below that no `*.verdict.axioms` file names one
that the owner doesn't know.

```sh
find bazel-bin/ -name '*.verdict.axioms' -size +0 -print -exec cat {} \;
```

**Why.** By default a proof can use no axiom, and a crate can't declare its own. Excluded middle (`Prim.Axiom.lem`) and
choice (`Prim.Axiom.ac`) need the rule's `axioms`, every crate above has to list them too, and the verdict prints each.
A false axiom proves any contract. AnTT is expected to be consistent with those two, but that isn't proved. Upstream's
logic, library and compiler use none.

**Do**

```starlark
rattle_library(name = "shapes", axioms = ["Prim.Axiom.lem", "Prim.Axiom.ac"])
```

This is the form when the owner has agreed. A test's list is in `NAME_harness.verdict.axioms`.

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle reference [[2]](../SOURCES.md#ref-2); Rattle threat model
[[3]](../SOURCES.md#ref-3); segments skill [[7]](../SOURCES.md#ref-7); [Lean, "Displaying Axiom
Dependencies"](https://lean-lang.org/doc/reference/latest/Axioms/#print-axioms) [[38]](../SOURCES.md#ref-38). Also in:
[ACSL, 2.6.4 Axiomatic definitions](https://github.com/acsl-language/acsl/blob/1.25/speclang_modern.tex#L2342-L2353)
[[33]](../SOURCES.md#ref-33).

<a id="trust-no-foreign"></a>
### TRUST-NO-FOREIGN: Add no foreign code without a decision

**must** · check: review · standing: practice

Don't add a foreign function, or a dependency that has one, unless the owner decided on it. Where there is one, read
`NAME.verdict.axioms` after each up-to-date build, line by line.

**Why.** Each foreign function's contract becomes an axiom, and one false axiom voids every guarantee, memory safety
included. The verdict prints these axioms. It is also a weaker verdict: such a program is verified only down to MIR, so
the backend's handling of it, the linker, libc and the foreign code itself are trusted.

**Don't**

```rattle
// Nothing checks this `ensures`. It is assumed of whatever the linker finds under that name.
unsafe extern "C" {
    #[total]
    #[link_name = "htons"]
    safe fn swap_bytes(x: u16) -> u16
        ensures { result ≡ x % 256 * 256 + x / 256 };
}
```

**Sources.** Rattle threat model [[3]](../SOURCES.md#ref-3); Rattle guide [[1]](../SOURCES.md#ref-1); segments-rs
practice [[8]](../SOURCES.md#ref-8). Also in: [Kani blog, "Soundness and Comparison with
Stubbing"](https://model-checking.github.io/kani-verifier-blog/2024/01/29/function-contracts.html#soundness-and-comparison-with-stubbing)
[[28]](../SOURCES.md#ref-28); [Comprehensive Rust, "Unsafe External
Functions"](https://google.github.io/comprehensive-rust/unsafe-rust/unsafe-functions/extern-c.html)
[[16]](../SOURCES.md#ref-16).

<a id="trust-outside-may-fail"></a>
### TRUST-OUTSIDE-MAY-FAIL: Let an assumed contract allow all that the real code can do

**should** · check: review · standing: decision

Where a contract is assumed and not proved, as a foreign function's is, let it allow every outcome that the real code
can have, each error included. When in doubt, promise less.

**Why.** A proof of the caller covers only the outcomes that the assumed contract allows. If the real code can do
something else, the proof says nothing of that run, and the axiom is false, which voids the rest too. The Kani blog
says this of stand-ins for real functions: they have to allow at least what the original does, and a parser's stand-in
that always succeeds is its example of the mistake. A contract that allows too much costs the caller an extra case.
One that allows too little costs the proof its meaning.

**Sources.** Kani blog (["Risks of
Stubbing"](https://model-checking.github.io/kani-verifier-blog/2023/02/28/kani-internship-projects-2022-stubbing.html#risks-of-stubbing),
["Soundness and Comparison with
Stubbing"](https://model-checking.github.io/kani-verifier-blog/2024/01/29/function-contracts.html#soundness-and-comparison-with-stubbing))
[[28]](../SOURCES.md#ref-28); Rattle threat model [[3]](../SOURCES.md#ref-3).

<a id="trust-limit-is-a-promise"></a>
### TRUST-LIMIT-IS-A-PROMISE: Treat a system-call limit as a promise

**must** · check: review · standing: practice

Widen a program's system-call limit only when the owner decided so, and by the one call that is needed. Never delete
`proofs/Guarantee.antt`, or its `mod Guarantee` line, to make a build pass.

**Why.** The limit is part of what the verdict claims, so a wider one is a weaker promise and not a repair.
`Guarantee.antt` states the claim a second time and proves by `refl` that the two are equal. It fails when the claim
changes, which is its purpose. A goal that ends in `-allowed` and stays open is a call outside the limit, or one that
needs an answer by hand: find out which before you touch the limit.

**Do**

```antt
from RattleDescriptions.Mode use Effects, ◌∪◌
from RattleGenerated.Prelude.Allowed use call_named, call_on

abbrev pub allowed {𝓁} : Effects {𝓁}
allowed = call_on "write" 1 ∪ call_on "write" 2
```

`call_on` names the descriptor too, so it allows less than `call_named "write"`.

**Sources.** segments skill [[7]](../SOURCES.md#ref-7); Rattle threat model [[3]](../SOURCES.md#ref-3); segments-rs
practice [[8]](../SOURCES.md#ref-8). Also in: SEI CERT
([POS02-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/posix-pos/pos02-c))
[[23]](../SOURCES.md#ref-23).

## Before you say "proved"

<a id="trust-clean-build"></a>
### TRUST-CLEAN-BUILD: Rebuild from nothing after you move a library

**should** · check: review · standing: practice

After you move or change an AnTT library, delete old files and all checked files, and rebuild every step. Don't save a
file while it is being verified. If you did, delete the build's outputs and caches, and build again.

**Why.** AnTT has accepted false statements because of stale files. The threat model lists this first among its known
holes, and knows of no case under Bazel. A source that is saved during a build may get a verdict for its earlier text,
under Bazel too.

**Do**

```sh
bazel clean
bazel test //...
```

`bazel clean` doesn't empty a disk cache or a remote cache. If you have set one up, leave it out of this run.

**Sources.** Rattle threat model [[3]](../SOURCES.md#ref-3).

<a id="trust-diff"></a>
### TRUST-DIFF: Compare the contracts with the last published version

**should** · check: review · standing: practice

Before a merge or a release, compare the contracts, `specs/`, imported `lemmas/` and build files with those of the last
published version. Tell the owner of each promise that got weaker or went away.

**Why.** A build can't notice a missing clause: it proves the contract that is there. A changed definition or constant
also changes every claim that names it, though no contract's text moves. A merge can drop a clause that neither side
meant to drop.

**Do**

```sh
git diff LAST_RELEASE -- '*.rt' '*specs/*' '*lemmas/*' '*BUILD.bazel'
```

Look for an `ensures` that is gone or looser, a new `requires`, a wider limit, and a changed definition under an
unchanged clause.

**Sources.** segments skill [[7]](../SOURCES.md#ref-7); Rattle threat model [[3]](../SOURCES.md#ref-3); [Dafny, `dafny
audit`](https://dafny.org/latest/DafnyRef/DafnyRef#sec-dafny-audit) [[25]](../SOURCES.md#ref-25); [Verus, "Use a cheat
checker"](https://verus-lang.github.io/verus/guide/llmforverusproof.html#use-a-cheat-checker)
[[26]](../SOURCES.md#ref-26); segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="trust-checklist"></a>
### TRUST-CHECKLIST: Go through five checks before you say "proved"

**must** · check: review · standing: practice

Before you say that something is proved, go through five checks in the state that you hand over: the tests, the
escape hatches, the axioms, the diff of the contracts, and a body broken on purpose.

1. The full test command, `bazel test //...`, exits with 0.
2. The search in [TRUST-NO-HATCHES](#trust-no-hatches) prints nothing that the owner didn't agree to.
3. No `*.verdict.axioms` file names an axiom that the owner doesn't know: [TRUST-AXIOMS](#trust-axioms).
4. The diff weakens no contract, or you say which one: [TRUST-DIFF](#trust-diff).
5. The contracts notice a bug. Break the body in two or three small ways, one at a time, and see each build fail. Then
   put the code back: [CON-BREAK-THE-BODY](12-contracts.md#con-break-the-body).

**Why.** Each check catches what the others can't. An exit status of 0 is also what an unproved crate gives, a crate
with no hatch can still have an empty contract, and a strong contract can have been stronger yesterday. Then report as
[TRUST-SAY-WHAT](#trust-say-what) says.

**Exceptions.** `bazel test //...` exits with 4 if everything built but there are no tests. Say so.

**Sources.** segments skill [[7]](../SOURCES.md#ref-7); Rattle skill [[4]](../SOURCES.md#ref-4).
