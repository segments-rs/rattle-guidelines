<!-- SPDX-FileCopyrightText: 2026 Andrii Co. -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Examples

Complete crates whose proofs the toolchain has checked. The guide's rules quote them, and they are the place to copy
a working shape from.

| Crate | Shows | From |
|---|---|---|
| [sift](sift) | A loop over items and a loop over indices, each with its invariant; a measure; two named clauses, `hit` and `miss`; one goal answered by hand; a lemma in the default tactic's rule set | The `rattle` skill |
| [spikes](spikes) | The invariant of a counting loop: the postcondition made general, and the bound that keeps the count from overflowing | Rattle's reference, "A loop" |
| [even](even) | A type with an invariant (a `ghost` field) and a model, and a constructor that proves both | Rattle's guide, "Invariants and models" |
| [readable](readable) | Constants that a person can read: names for descriptors and statuses, bytes that a `const fn` makes from their written form when the crate is built, bytes that the build compares with it, and the mark for a value that nobody has checked ([NUM-READABLE](../guide/08-numbers.md#num-readable)) | Ours |
| [traps](traps) | Seventeen contracts that say less than they seem: each body is plainly wrong, and the build accepts each. One for each trap in [the chapter on contracts](../guide/12-contracts.md) | This guide |

Each file says where it comes from. The first three are Anthropic's examples, under the Apache License 2.0, with our
headers and documentation lines added. `readable` and `traps` are ours, and nothing in `traps` is to be copied.

## How they were checked

```sh
./check.sh            # every crate here
./check.sh spikes     # one
```

`check.sh` runs the compiler's own steps on a crate (`interface`, `contracts`, `bodies`, `theorem`) in the Docker
image of a segments.rs release, without Bazel. On 27 December 2026, with the image `dist.segments.rs/rattle:2026.12.25`
(Rattle at commit `3237c149`), all five ended with "its proofs check". A copy of `sift` with one comparison turned
round (`x <= limit` for `x < limit`) was refused, at the goal `loop-x-preserved` of `small`.

**This is a trial, and not a verdict.** It says that the proofs check. A verdict comes only from `bazel build` in a
Rattle project ([TRUST-VERDICT](../guide/19-trust.md#trust-verdict)), and these crates haven't been built that way
by us yet. To do it, make a project with `rattle-new`, copy a crate's folder into it, and run
`bazel build //sift`.

## What isn't here

Most code in the rules is a fragment: a signature with its clauses, or a few lines of a body. A fragment is taken
from upstream's documents where one fits. The others were run through the same steps inside small crates while the
guide was written, and corrected where the toolchain refused them. Those crates aren't kept here, so nothing
rechecks the fragments when the language changes. [CHANGELOG.md](../CHANGELOG.md) says how far each edition was
checked. The program on [the page about arguments](../segments/arguments.md) needs crates that this repository doesn't
carry. On 30 December 2026 it was built as it stands on the page, with `bazel build` beside the project's own `args`,
`files`, `program` and `text`, and its verdict is that it is proved.
