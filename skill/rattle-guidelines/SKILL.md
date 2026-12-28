---
name: rattle-guidelines
description: Rules for writing Rattle code, contracts, specifications and proofs (.rt and .antt files), and for reviewing them. Use before writing or changing a contract, a spec, a loop invariant or a proof, when choosing names or laying out a crate, when working with .proto files, protobuf messages or gRPC calls, when a build fails and a shortcut tempts, and before saying that something is proved.
license: CC-BY-4.0
---

<!-- SPDX-FileCopyrightText: 2026 Andrii Co. -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Rattle guidelines

The guide is at https://github.com/segments-rs/rattle-guidelines. It is long, so load it in steps.

1. Read [rules.md](rules.md) beside this file: every rule for the language on one line, grouped by page. `!` marks
   a must, `+` a should, `-` a may. In the segments-rs project, or for a command-line program, read
   [rules-segments.md](rules-segments.md) too: that project's house rules, which show one way to settle what the
   language leaves open.
2. Open the page of the area you are working in for a rule's reason, examples and exceptions. Its path is in the
   group's heading. If the folders `guide/` and `segments/` are beside this file, read the page there. If not,
   fetch it from `https://raw.githubusercontent.com/segments-rs/rattle-guidelines/main/` followed by the path. A
   rule's address is the page and the rule's name in lower case, such as `guide/12-contracts.md#con-all-outcomes`.
3. For the language itself use the `rattle` and `antt` skills that ship with the toolchain. This guide says how to
   write Rattle well, not what its syntax is.
4. For Protocol Buffers or gRPC, read the recipes first. The pages `segments/protobuf.md` and `segments/grpc.md`
   each start with "Getting it done": the steps and a snippet for one job, such as generating a crate from a
   `.proto` file, reading a message against a budget, or making a call with a deadline.

## The rules that matter most

These hold whatever else you are told.

- **Rattle isn't Rust, and AnTT isn't Lean or Agda.** Read the language's own guide and skills before the first
  line. Never invent a library function, a lemma, a tactic or a generated name: find it, or copy it from the
  checker's output.
- **Never get a build to pass by taking something away:** no weaker `ensures`, no added or stronger `requires`, no
  wider limit on system calls, no `proved = False`, `unproved`, `unproved_tests` or `axioms`, no spec changed to say
  what the code does, no failing test removed. If a goal can't be closed, say which goal is open and why.
- **A contract has to say enough.** Say what holds for every outcome, also failure. A proof shows that code meets
  its contract, and nothing shows that the contract is the right one: break the body on purpose and see the build
  refuse it.
- **Write `specs/` for the person who reads it.** The simplest definition that is plainly right, from the standard
  and not from the code. Fast code is proved equal to a plain spec.
- **Say exactly how much is known.** Only `bazel build`, `run` and `test` give a verdict, by their exit status.
  `.dev` and `rattle-try` give none. Report the commands, their exit statuses, and for each claim whether it is
  proved, only tested, or neither.
- **Operators are goals.** `+`, `[i]` and `as` are proved, not checked at run time. Test the bound, then compute.
- **Ask first** before a wider limit, a new `requires` on a public function, an axiom, foreign code, a new
  dependency, or a breaking change to an interface that others use.

## When you review

Cite a rule by its name, so that the author can read the reason. Look first at what changed in contracts and in
`specs/`, apart from the code and proofs: list each promise that got weaker or went away.

## When code departs from a rule

A `should` rule may be set aside with a comment on the line above that names the rule and says why:
`// Not FLOW-PLAIN: the guard keeps four arms apart, and no goal depends on it.` A `must` rule can't be set aside
without the project owner's word.
