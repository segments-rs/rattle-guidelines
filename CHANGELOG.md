<!-- SPDX-FileCopyrightText: 2026 Andrii Co. -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Changes

Editions are named by date. Each entry lists new and raised `must` rules first, since those can break a project that
follows the guide, then other changes by rule name.

## 2026.12.27-draft

The first draft, written against Rattle at commit `3237c149` (segments.rs release 2026.12.26).

- Part one, the language: 20 chapters, from principles to working method.
- Part two, the segments-rs project's house rules: arguments, programs, Protocol Buffers, gRPC, crates, licenses,
  changes, words. The pages on Protocol Buffers and gRPC start with recipes: how to get one thing done, with a
  snippet from the real crates.
- `CONFLICTS.md`: the questions on which the sources disagree, and the side taken on each.
- `rules.json`, `RULES.md` and the agent skill, made from the pages by `tools/index.py`.
- The text is under CC BY 4.0 and the code under Apache-2.0. Every rule cites its sources with numbered marks that
  lead to `SOURCES.md`.

Added after the first commit, on the same day:

- `SEG-GIT-PROTECTED` (must, for segments-rs): every public repository has the rulesets "Default branch" and "Signed
  commits".
- `TRUST-SIGNED-HISTORY` (may, for everyone): sign commits, and keep the main branch from being rewritten.
- `NUM-READABLE` (must, for everyone): write a constant in the form that a person can check. Its bytes are made from
  that form when the crate is built, or the build compares them with it, or a `// TODO: maybe` line says that nobody
  has. `DOC-NO-LEFTOVERS` allows that one mark. The example crate `readable` has all three ways.
- `NAME-NUMBERS` (should, for everyone): give a number that stands for something a name.
- `SEG-CLI-NAMED-NUMBERS` (should, for segments-rs): `STDOUT`, `STDERR`, `EXIT_SUCCESS`, `EXIT_FAILURE`, `EXIT_USAGE`.
- The examples no longer write bare descriptors, statuses and defaults.
- The Protocol Buffers packages of segments-rs start with `rs.qed` since 27 December 2026, and the pages say so.
  The recipes that call the public server keep `segments.rs.v1.Status`, which it answers to until its next release.

Changed on 28 December 2026:

- `NUM-READABLE`: a test that compares a constant with its source is a check too, where the build can't compute one,
  as for a key and the certificate that it came from. A line above the constant names the test, `// Checked by
  FILE.rt`, and counts only if that test has the constant in an `assert!`. Keys were an exception until now.

How far the examples were checked, with the image `dist.segments.rs/rattle:2026.12.25` and without Bazel, so as
trials and not verdicts:

- The five crates under `examples/`: their proofs check, by `examples/check.sh`.
- Code in the rules, counted by block or by group of blocks: about 180 passed the proof step inside small crates
  when the chapters were first checked, about 20 passed the check of contracts only, about 90 are copied from
  upstream's documents, and about 35 were seen to be refused as their rule says. The program on the page about
  arguments proves against the real `args` and `files` crates, and its help text and the table of accepted forms
  were compared with a run of it.
- The rules that came in with the sources under CC BY: each Rattle example of theirs was run through the same steps
  before the rule was written, and several rules say what the toolchain did (`CON-MUST-PANIC`, `CON-NEVER-RETURNS`,
  `CON-TRAP-SIGNED-DIVISION`, `SEC-CORE-DUMPS`).
- The pages on Protocol Buffers and gRPC: the Rattle code of the recipes passed the proof step against the real
  crates, in one small crate for each page. The generator and `txtpb` were built without proofs and run on the
  page's own `.proto` file, and their bytes equal those of `protoc` 36.2. The `grpcurl` outputs were captured from
  the public server on 27 December 2026. Build files, `logios` commands, the browser's `fetch` and the `.proto`
  sketches inside rules were only read.
- About 85 examples of the first chapters were only compared with real source by reading, or not run at all: most
  are `Don't` examples that are merely unwise, build files, shell commands, and examples of comment text.

How the sources are cited:

- 66 references in `SOURCES.md`. Every rule names what it rests on, and 331 rules link at least one source to the
  exact section. 220 rules also name other guides that say the same thing, under "Also in".
- Links were checked when they were written. Nothing rechecks them.

Not yet done:

- No example has a verdict from `bazel build`.
- The crates that the fragments were checked in aren't kept, so nothing rechecks them when the language changes.
- The two pages on Protocol Buffers and gRPC name crates and programs that aren't published yet, and say so with
  the date. They have to be read again at each release.
- Rules with the standing `decision` are this draft's proposals. The segments-rs code doesn't follow all of them yet.
- The counts of segments-rs code come from pattern searches at one commit, and are close, not exact.

## Withdrawn rules

None. A rule that is withdrawn stays listed here with the edition, the reason and what replaces it, and its name is
never used again.
