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

- New: `DOC-TODO-ID` (must, for everyone): a mark of open work is written only as `// TODO(ID): text`, where `ID`
  is a rule, an issue, or an identifier that the project lists. So a search counts the marks by group, and somebody
  can take a group and work it down. A project that followed `DOC-NO-LEFTOVERS` as it was has no mark, and the new
  rule asks nothing more of it.
- `DOC-NO-LEFTOVERS` no longer forbids every `TODO`. It forbids the note that names nothing, and leaves the form of
  a mark to `DOC-TODO-ID`. `CONFLICTS.md` has the side now taken on `TODO`.
- `NUM-READABLE`: a constant's check is made in both directions, the written form into bytes and the bytes back into
  the form, by two functions that share no code. A maker reads its own result back before it returns it. The written
  form always stands beside the bytes: in the initializer, in the check, or in the line above.
- The mark for a value that nothing checks yet names the rule and has the written form:
  `// TODO(NUM-READABLE): maybe 2026-12-27 00:00:00 UTC`. `DOC-NO-LEFTOVERS` allows the mark in this form. Keys are no
  exception any more: their written form is a fingerprint, which stands above them until the build compares it.
- For some hours on this day the rule also took a test in another file as a check, named by a line above the
  constant. That is gone: it left the reader at the constant with bytes alone.
- The example crate `readable` has a reader, `reads_as_oid`, beside its maker `oid`.

Changed on 29 December 2026:

- The Protocol Buffers packages of segments-rs start with `re.qed`, and no longer with `rs.qed`. The pages say so, and
  `SEG-PB-API-NAME` says what that means for Python. `SEG-GRPC-STATUS-SERVICE` has the new name in its title.
- The recipes that call the public server use `rs.qed.status.v1.Status`, which it has answered to since its release of
  this day, and their output is captured again. They change once a release has `re.qed`.

Changed on 30 December 2026:

- The recipes that call the public server use `re.qed.status.v1.Status`. The server has answered to it since its release
  of this day, and no longer to `rs.qed.status.v1.Status`. Their output is captured again, and the two commands that
  stood without theirs have it now.
- `SEG-CLI-NAMED-NUMBERS`: a program takes the six names from the crate `program`, which is published, and no longer
  defines them itself. The program on the page about arguments does so too.
- `NUM-READABLE` names the published crate `readable`, and says what it has and what it lacks.
- The pages on Protocol Buffers and gRPC no longer say that `protobuf_json` and the crates of Google's types are
  unpublished, or that the published `txtpb` takes no `.proto` file and no JSON.
