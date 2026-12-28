<!-- SPDX-FileCopyrightText: 2026 Andrii Co. -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Sources

This guide is written in its own words. It rests on four kinds of source: Rattle's and AnTT's own documents, other
people's published guides, the conventions of existing tools, and a survey of the segments-rs code. Every rule names
what it rests on, with a small numbered mark such as [10] that leads to the entry here. Where a rule follows one
section of a source, the source's name in the rule links to that section.

## How a rule cites

```markdown
**Sources.** [Rust API Guidelines, C-CASE](https://rust-lang.github.io/api-guidelines/naming.html#c-case)
[[10]](../SOURCES.md#ref-10); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in:
[Google style guides, C++: Naming](https://google.github.io/styleguide/cppguide.html#Naming)
[[41]](../SOURCES.md#ref-41).
```

- **Sources** names what the rule rests on: where its wording, its reason or its example comes from. A rule that
  follows a source closely says so in its **Why**, and says where it departs.
- **Also in** names other guides that say the same thing and weren't the rule's source. It shows that the rule is
  common ground, and gives a reader of that other language a way in.
- A name is the short name of an entry below, in bold there, and links to the section that is meant where the source
  has an address for it. The numbered mark is added by `python3 tools/index.py --cite`, and the script refuses a name
  that has no entry.
- "Compare" before a name means that the work is only pointed to: its license doesn't let this guide build on it.
- The way of citing, a small numbered mark and a list of references, follows PEP 8's.

## What may be built on

The guide's text is under CC BY 4.0, so it builds on work whose license asks for no more than credit:

- Apache-2.0, MIT, BSD, ISC, 0BSD, zlib, Unicode and CC0, and the public domain;
- since the owner's decision of 27 December 2026, also CC BY 3.0 and 4.0, the Etalab Open Licence 2.0, MIT-0, the
  Python Software Foundation's license, and others that ask only for attribution.

It doesn't copy, adapt or closely follow work under a ShareAlike, NonCommercial or NoDerivatives term, the GPL family,
the GFDL, the MPL, a proprietary standard, or no license at all, and such a text isn't opened to see how to word a
rule. It may be named and linked to. For every source the license was looked up first, at the source: its LICENSE
file, the header of the file, or the page's footer.

Code is under Apache-2.0: the examples in the pages and under `examples/`, and the tools. So code is taken only from
sources whose license allows that. Today that is Rattle's own documents and tests.

## References

"Credit" is the copyright line as the source states it. Each was read in December 2026.

### Rattle and AnTT

<a id="ref-1"></a>
**[1] Rattle guide.** `rattle/docs/GUIDE.md`, in [anthropics/rattle](https://github.com/anthropics/rattle) at commit
[`3237c149`](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/GUIDE.md).
Apache-2.0. Credit: Copyright 2026 Anthropic PBC.

<a id="ref-2"></a>
**[2] Rattle reference.** `rattle/docs/REFERENCE.md` of the same repository and commit
([file](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/REFERENCE.md)),
with the READMEs that it links: the contract reference (`rattle/compiler/proving/statements`), goals and answers
(`rattle/compiler/proving/derivation`), the test runner (`rattle/tests/runner`), the dialect (`rattle/tests/dialect`),
`BY_HAND.md`, and the libraries' READMEs. Apache-2.0. Credit: Copyright 2026 Anthropic PBC.

<a id="ref-3"></a>
**[3] Rattle threat model.** `rattle/docs/THREAT_MODEL.md`
([file](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/THREAT_MODEL.md))
and `THREAT_MODEL_DETAILS.md`
([file](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/THREAT_MODEL_DETAILS.md))
of the same repository and commit. Apache-2.0. Credit: Copyright 2026 Anthropic PBC.

<a id="ref-4"></a>
**[4] Rattle skill.** The agent skill `skills/rattle` of the same repository and commit
([file](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/skills/rattle/SKILL.md)),
with its `references/`. Apache-2.0. Credit: Copyright 2026 Anthropic PBC.

<a id="ref-5"></a>
**[5] AnTT skill.** The agent skill `skills/antt` of the same repository and commit
([file](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/skills/antt/SKILL.md)).
Apache-2.0. Credit: Copyright 2026 Anthropic PBC.

<a id="ref-6"></a>
**[6] AnTT primer.** `antt/docs/primer.md` and the `primer-*.md` files beside it, of the same repository and commit
([folder](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56/antt/docs)). Apache-2.0.
Credit: Copyright 2026 Anthropic PBC.

<a id="ref-7"></a>
**[7] segments skill.** The agent skill `segments` that a project made by `rattle-new` carries, from the toolchain
release of [segments.rs](https://segments.rs/install). Ours. Credit: Copyright 2026 Andrii Co.

<a id="ref-8"></a>
**[8] segments-rs practice.** What the code of the segments-rs project does: a survey of that project's repository in
December 2026, of about 480 crates, read in part and counted by patterns at one commit. The counts are close, not
exact, and nothing was built for them. A count is given so that a reader can judge how settled a practice is. The
crates are published at [segments.rs](https://segments.rs).

Examples in this guide that are marked as upstream's are taken from [1] to [6] and from the tests beside them, whole
or cut down. They are the guide's first source: where anything else disagrees with what the language requires, the
language wins.

### Rust

<a id="ref-9"></a>
**[9] Rust Style Guide.** The Rust Project. <https://doc.rust-lang.org/nightly/style-guide/>, from
[`src/doc/style-guide`](https://github.com/rust-lang/rust/tree/main/src/doc/style-guide), with rustfmt's defaults.
MIT OR Apache-2.0. Credit: Copyright (c) The Rust Project Contributors.

<a id="ref-10"></a>
**[10] Rust API Guidelines.** The Rust Project. <https://rust-lang.github.io/api-guidelines/>, from
[rust-lang/api-guidelines](https://github.com/rust-lang/api-guidelines). Cited by its own names, such as C-CASE.
MIT OR Apache-2.0. Credit: Copyright (c) 2017 The Rust Project Developers.

<a id="ref-11"></a>
**[11] Rust documentation.** The Rust Project: [The Rust Programming Language](https://doc.rust-lang.org/book/), the
[Reference](https://doc.rust-lang.org/reference/), the [rustdoc book](https://doc.rust-lang.org/rustdoc/), the
[standard library's documentation](https://doc.rust-lang.org/std/), the
[compiler's](https://rustc-dev-guide.rust-lang.org/) and the [library's](https://std-dev-guide.rust-lang.org/)
developer guides. MIT OR Apache-2.0. Credit: Copyright (c) The Rust Project Contributors; Copyright (c) 2010 The Rust
Project Developers.

<a id="ref-12"></a>
**[12] Cargo SemVer chapter.** The Cargo Book, "SemVer Compatibility".
<https://doc.rust-lang.org/cargo/reference/semver.html>. MIT OR Apache-2.0. Credit: the Cargo developers (its license
file names no holder).

<a id="ref-13"></a>
**[13] Clippy.** The Rust Project. <https://rust-lang.github.io/rust-clippy/master/index.html>, from
[rust-lang/rust-clippy](https://github.com/rust-lang/rust-clippy). Cited by lint name. MIT OR Apache-2.0. Credit:
Copyright (c) The Rust Project Contributors.

<a id="ref-14"></a>
**[14] Microsoft Rust Guidelines.** Microsoft, "Pragmatic Rust Guidelines".
<https://microsoft.github.io/rust-guidelines/>, from
[microsoft/rust-guidelines](https://github.com/microsoft/rust-guidelines). Cited by its own names, such as
M-PANIC-ON-BUG. MIT. Credit: Copyright (c) Microsoft Corporation.

<a id="ref-15"></a>
**[15] TigerStyle.** TigerBeetle, "TIGER_STYLE".
<https://github.com/tigerbeetle/tigerbeetle/blob/main/docs/TIGER_STYLE.md>. Apache-2.0. Credit: the TigerBeetle
authors (its license file names no holder).

<a id="ref-16"></a>
**[16] Comprehensive Rust.** Google, "Comprehensive Rust". <https://google.github.io/comprehensive-rust/>, from
[google/comprehensive-rust](https://github.com/google/comprehensive-rust). Text CC BY 4.0. Credit: Google LLC. Reworded.

<a id="ref-17"></a>
**[17] Fuchsia Rust guidance.** The Fuchsia project, its pages on Rust and its Rust rubric.
<https://fuchsia.dev/fuchsia-src/development/languages/rust>, <https://fuchsia.dev/fuchsia-src/development/api/rust>. Text
CC BY 4.0. Credit: The Fuchsia Authors. Reworded.

### Parsers, cryptography and untrusted input

<a id="ref-18"></a>
**[18] Wuffs.** Google, the notes of "Wrangling Untrusted File Formats Safely".
<https://github.com/google/wuffs/tree/main/doc/note>. MIT OR Apache-2.0. Credit: Copyright 2023 The Wuffs Authors.

<a id="ref-19"></a>
**[19] BoringSSL.** Google, `STYLE.md` and its notes on constant time.
<https://github.com/google/boringssl/blob/main/STYLE.md>. Apache-2.0. Credit: the BoringSSL authors; Copyright
1995-2016 The OpenSSL Project Authors.

<a id="ref-20"></a>
**[20] s2n.** Amazon Web Services, the development guide of s2n-tls.
<https://github.com/aws/s2n-tls/blob/main/docs/DEVELOPMENT-GUIDE.md>. Apache-2.0. Credit: Copyright 2014-2015
Amazon.com, Inc. or its affiliates.

<a id="ref-21"></a>
**[21] RustCrypto.** The RustCrypto project, the crates `zeroize` and `cmov`. <https://github.com/RustCrypto/utils>.
Apache-2.0 OR MIT. Credit: Copyright (c) 2018-2026 The RustCrypto Project Developers.

<a id="ref-22"></a>
**[22] Arti.** The Tor Project, the developer documents of Arti.
<https://gitlab.torproject.org/tpo/core/arti/-/tree/main/doc/dev>. MIT OR Apache-2.0. Credit: Copyright 2019-2025,
The Tor Project, Inc.

<a id="ref-23"></a>
**[23] SEI CERT.** Carnegie Mellon University, Software Engineering Institute, "SEI CERT Coding Standards".
<https://cmu-sei.github.io/secure-coding-standards/>, from
[cmu-sei/secure-coding-standards](https://github.com/cmu-sei/secure-coding-standards). Cited by its own identifiers,
such as INT30-C. Text CC BY 4.0. Credit: (c) 2026 Carnegie Mellon University. Reworded. CERT is a registered mark of
Carnegie Mellon University, which hasn't reviewed this guide and doesn't endorse it.

<a id="ref-24"></a>
**[24] ANSSI Rust guide.** Agence nationale de la sécurité des systèmes d'information (ANSSI), "Secure Rust
Guidelines", as updated on 18 May 2026. <https://anssi-fr.github.io/rust-guide/>, from
[ANSSI-FR/rust-guide](https://github.com/ANSSI-FR/rust-guide). Etalab Open Licence 2.0. Credit: ANSSI. Reworded. ANSSI
hasn't reviewed this guide and doesn't endorse it.

### Contracts and verification

<a id="ref-25"></a>
**[25] Dafny.** The Dafny project: its style guide, reference manual, guide to verification and the contributing guide
of its standard libraries. <https://github.com/dafny-lang/dafny/tree/master/docs>. MIT. Credit: Copyright (c) 2022
Dafny; Copyright (c) Microsoft Corporation.

<a id="ref-26"></a>
**[26] Verus.** The Verus guide. <https://verus-lang.github.io/verus/guide/>, from
[verus-lang/verus](https://github.com/verus-lang/verus/tree/main/source/docs/guide). MIT. Credit: Copyright (c) 2021
The Verus Contributors.

<a id="ref-27"></a>
**[27] Kani.** The Kani book and its RFCs. <https://model-checking.github.io/kani/>, from
[model-checking/kani](https://github.com/model-checking/kani). Apache-2.0 OR MIT. Credit: Copyright Kani Contributors.

<a id="ref-28"></a>
**[28] Kani blog.** The Kani Verifier Blog. <https://model-checking.github.io/kani-verifier-blog/>, from
[model-checking/kani-verifier-blog](https://github.com/model-checking/kani-verifier-blog). MIT-0. Credit: Copyright
Amazon.com, Inc. or its affiliates.

<a id="ref-29"></a>
**[29] verify-rust-std.** The book of the effort to verify Rust's standard library.
<https://github.com/model-checking/verify-rust-std>. Apache-2.0 OR MIT. Credit: its contributors.

<a id="ref-30"></a>
**[30] F\* book.** "Proof-Oriented Programming in F\*". <https://fstar-lang.org/tutorial/>, from
[FStarLang/PoP-in-FStar](https://github.com/FStarLang/PoP-in-FStar). Apache-2.0. Credit: its authors (its license file
names no holder).

<a id="ref-31"></a>
**[31] Aeneas.** The documentation of Aeneas. <https://github.com/AeneasVerif/aeneas/tree/main/documentation>.
Apache-2.0. Credit: its authors (its license file names no holder).

<a id="ref-32"></a>
**[32] VeriFast.** The reference of VeriFast for Rust. <https://github.com/verifast/verifast>. MIT. Credit: Copyright
(c) 2008-2016 Katholieke Universiteit Leuven.

<a id="ref-33"></a>
**[33] ACSL.** "ANSI/ISO C Specification Language, Version 1.25", by Patrick Baudin, Pascal Cuoq, Jean-Christophe Filliâtre,
Claude Marché, Benjamin Monate, Yannick Moy and Virgile Prevosto.
<https://github.com/acsl-language/acsl/releases/tag/1.25>. CC BY 4.0. Credit: © 2009-2026 CEA-List, Inria. Reworded.

### Proof libraries

<a id="ref-34"></a>
**[34] Agda standard library.** Its style guide.
<https://github.com/agda/agda-stdlib/blob/master/doc/style-guide.md>. MIT. Credit: Copyright (c) 2007-2026 Nils Anders
Danielsson, Ulf Norell, Shin-Cheng Mu and the other authors named in its license file.

<a id="ref-35"></a>
**[35] agda/cubical.** Its naming and contributing notes. <https://github.com/agda/cubical/blob/master/NAMING.md>.
MIT. Credit: Copyright (c) 2018 github.com/agda/cubical contributors.

<a id="ref-36"></a>
**[36] agda-unimath.** Its coding style and file conventions.
<https://github.com/UniMath/agda-unimath/blob/master/docs/CODINGSTYLE.md>. MIT. Credit: Copyright (c) 2022 Egbert
Maarten Rijke.

<a id="ref-37"></a>
**[37] Mathlib.** The Lean community: the pages on [style](https://mathlib.org/contribute/style.html),
[naming](https://mathlib.org/contribute/naming.html) and [documentation](https://mathlib.org/contribute/doc.html), and
Mathlib's [linters](https://github.com/leanprover-community/mathlib4/tree/master/Mathlib/Tactic/Linter). MIT for the
pages, Apache-2.0 for the linters. Credit: Copyright (c) 2019 Lean prover Community; the Mathlib contributors.

<a id="ref-38"></a>
**[38] Lean.** The standard library's [style](https://github.com/leanprover/lean4/blob/master/doc/std/style.md) and
[naming](https://github.com/leanprover/lean4/blob/master/doc/std/naming.md) guides, and the reference manual on
[axioms](https://github.com/leanprover/reference-manual/blob/main/Manual/Axioms.lean). Apache-2.0. Credit: the Lean
authors; Copyright (c) 2025 Lean FRO LLC.

<a id="ref-39"></a>
**[39] Archive of Formal Proofs.** Isabelle's implementation manual on style, and the Archive's
[submission page](https://isa-afp.org/submission/). BSD-3-Clause. Credit: Copyright (c) 1986-2026, University of
Cambridge, Technische Universitaet Muenchen, and contributors.

### Other languages' guides

<a id="ref-40"></a>
**[40] Ruby Style Guide.** "The Ruby Style Guide", by Bozhidar Batsov, the RuboCop HQ editors and contributors.
<https://rubystyle.guide/>, from [rubocop/ruby-style-guide](https://github.com/rubocop/ruby-style-guide). CC BY 3.0.
Reworded.

<a id="ref-41"></a>
**[41] Google style guides.** Google, the style guides for C++, Python, Shell, Go and Rust.
<https://google.github.io/styleguide/>, from [google/styleguide](https://github.com/google/styleguide). Text
[CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). Credit: Google and contributors. Reworded.

<a id="ref-42"></a>
**[42] Effective Dart.** The Dart project, "Effective Dart". <https://dart.dev/effective-dart>, from
[dart-lang/site-www](https://github.com/dart-lang/site-www). Text CC BY 4.0. Credit: Copyright 2012, the Dart project
authors. Reworded.

<a id="ref-43"></a>
**[43] Effective Go.** The Go project, "Effective Go" and "Go Code Review Comments". <https://go.dev/doc/effective_go>,
<https://go.dev/wiki/CodeReviewComments>. Text CC BY 4.0. Credit: The Go Authors. Reworded.

<a id="ref-44"></a>
**[44] Swift API Design Guidelines.** The Swift project. <https://www.swift.org/documentation/api-design-guidelines/>.
Apache-2.0. Credit: Copyright Apple Inc. and the Swift project authors.

<a id="ref-45"></a>
**[45] PSR.** The PHP Framework Interoperability Group, "PSR-1: Basic Coding Standard" and "PSR-12: Extended Coding Style
Guide". <https://www.php-fig.org/psr/>. CC BY 3.0. Credit: PHP Framework Interoperability Group and its contributors.
Reworded.

<a id="ref-46"></a>
**[46] PEP 8.** "PEP 8: Style Guide for Python Code". <https://peps.python.org/pep-0008/>. Public domain. This guide's way
of citing, a small numbered mark and a list of references, follows it.

### Command-line tools and interfaces

<a id="ref-47"></a>
**[47] clap.** The argument parser of Rust's ecosystem, and its documentation. <https://github.com/clap-rs/clap>.
MIT OR Apache-2.0. Credit: Copyright (c) Individual contributors.

<a id="ref-48"></a>
**[48] Rust CLI book.** "Command Line Applications in Rust". <https://rust-cli.github.io/book/>, from
[rust-cli/book](https://github.com/rust-cli/book). MIT. Credit: Copyright (c) 2018 rust-lang-nursery.

<a id="ref-49"></a>
**[49] Go flag.** The documentation of Go's `flag` package, in its source.
<https://github.com/golang/go/blob/master/src/flag/flag.go>. BSD-3-Clause. Credit: Copyright 2009 The Go Authors.

<a id="ref-50"></a>
**[50] Cobra.** [spf13/cobra](https://github.com/spf13/cobra) and [spf13/pflag](https://github.com/spf13/pflag).
Apache-2.0 and BSD-3-Clause. Credit: Copyright 2013-2023 The Cobra Authors; Copyright (c) 2012 Alex Ogier, Copyright
(c) 2012 The Go Authors.

<a id="ref-51"></a>
**[51] Click.** The Pallets project. <https://github.com/pallets/click>. BSD-3-Clause. Credit: Copyright 2014 Pallets.

<a id="ref-52"></a>
**[52] docopt.** <https://github.com/docopt/docopt>. MIT. Credit: Copyright (c) 2012 Vladimir Keleshev.

<a id="ref-53"></a>
**[53] argparse.** The Python documentation of `argparse`, and its tutorial.
<https://docs.python.org/3/library/argparse.html>. Python Software Foundation License Version 2. Credit: Copyright ©
2001 Python Software Foundation; All Rights Reserved. Only what the parser does is taken, in our words.

<a id="ref-54"></a>
**[54] BSD manual pages.** OpenBSD's and FreeBSD's pages for `getopt_long(3)`, `sysexits(3)`, `err(3)`, `style(9)` and
the base tools. <https://github.com/openbsd/src>, <https://github.com/freebsd/freebsd-src>. BSD-2-Clause,
BSD-3-Clause and ISC, by file. Credit: The Regents of the University of California; The FreeBSD Project; and the
authors named in each page.

<a id="ref-55"></a>
**[55] kubectl conventions.** The Kubernetes project.
<https://github.com/kubernetes/community/blob/main/contributors/devel/sig-cli/kubectl-conventions.md>. Apache-2.0.
Credit: The Kubernetes Authors.

<a id="ref-56"></a>
**[56] Fuchsia CLI guidelines.** The Fuchsia project, "Command line interface (CLI) tools guidelines" and "CLI tool help
requirements". <https://fuchsia.dev/fuchsia-src/development/api/cli>,
<https://fuchsia.dev/fuchsia-src/development/api/cli_help>. Text CC BY 4.0. Credit: The Fuchsia Authors. Reworded.

<a id="ref-57"></a>
**[57] Google documentation style guide.** Google, the developer documentation style guide and the course "Writing Helpful
Error Messages". <https://developers.google.com/style>, <https://developers.google.com/tech-writing/error-messages>.
Text CC BY 4.0. Credit: Google. Reworded.

<a id="ref-58"></a>
**[58] gRPC.** The gRPC project, the protocol documents in `doc/` of its repository: gRPC over HTTP/2, status codes,
the mapping of HTTP statuses, health checking, reflection, compression, keepalive, the interoperability tests, the
protocol of gRPC-Web, and the names of channel arguments in `include/grpc/impl/channel_arg_names.h`.
<https://github.com/grpc/grpc/tree/master/doc>. Apache-2.0. Credit: Copyright 2014 gRPC authors.

<a id="ref-59"></a>
**[59] gRPC guides.** The gRPC project, the guides of grpc.io and its "Core concepts": status codes, error handling, deadlines, cancellation,
retries, keepalive, health checking, reflection, metadata, compression, flow control and others.
<https://grpc.io/docs/guides/>, from [grpc/grpc.io](https://github.com/grpc/grpc.io). Text CC BY 4.0. Credit: Copyright
2015-present gRPC Authors. Reworded.

<a id="ref-60"></a>
**[60] Protocol Buffers.** Google, the documentation of Protocol Buffers (<https://protobuf.dev/>), read from its source,
[protocolbuffers/protocolbuffers.github.io](https://github.com/protocolbuffers/protocolbuffers.github.io), and the
design notes and conformance tests of [protocolbuffers/protobuf](https://github.com/protocolbuffers/protobuf).
BSD-3-Clause. Credit: Copyright 2021 Google Inc.; Copyright 2008 Google Inc. Its page "API Best Practices" was
withdrawn in July 2025 and is cited at its last version.

<a id="ref-61"></a>
**[61] Google AIPs.** Google, the API Improvement Proposals. <https://google.aip.dev/>, from
[aip-dev/google.aip.dev](https://github.com/aip-dev/google.aip.dev). Cited by number, such as AIP-193. Text CC BY 4.0.
Credit: Google. Reworded: portions of this guide are modifications based on work created and shared by Google and
used according to terms described in the Creative Commons 4.0 Attribution License.

<a id="ref-62"></a>
**[62] gRFCs.** The gRPC project, its design proposals, such as A6 on retries. <https://github.com/grpc/proposal>.
Apache-2.0. Credit: the gRPC authors (its license file names no holder).

<a id="ref-63"></a>
**[63] google.rpc.** Google, the error model's files `status.proto`, `code.proto` and `error_details.proto`.
<https://github.com/googleapis/googleapis/tree/master/google/rpc>. Apache-2.0. Credit: Copyright Google LLC.

<a id="ref-64"></a>
**[64] Buf.** Buf Technologies, the names and purposes of the lint and breaking-change rules, from the program's
source. <https://github.com/bufbuild/buf>. Apache-2.0. Credit: Copyright 2020-2026 Buf Technologies, Inc. Its
documentation at buf.build has no open license and wasn't used.

### Repositories

<a id="ref-65"></a>
**[65] GitHub Docs.** GitHub, the documentation of rulesets and of commit signature verification.
<https://docs.github.com/>, from [github/docs](https://github.com/github/docs). Text CC BY 4.0. Credit: GitHub, Inc.
Reworded.

<a id="ref-66"></a>
**[66] OpenSSF Scorecard.** The OpenSSF Scorecard project, the check "Branch-Protection" in its list of checks.
<https://github.com/ossf/scorecard/blob/main/docs/checks.md>. Apache-2.0. Credit: Copyright 2020 OpenSSF Scorecard
Authors.

## Pointed to, and not built on

These were not opened for their rules. Where this guide names one, it only points to it.

| Area | Works | Why |
|---|---|---|
| Command line | POSIX Utility Conventions (The Open Group); the GNU Coding Standards; the Command Line Interface Guidelines (clig.dev); no-color.org; "12 Factor CLI Apps" | All rights reserved; GFDL; CC BY-SA; no license found |
| Proofs | The seL4 proof style guides; Rocq (Coq) and its libraries; Why3; the 1Lab | CC BY-SA and GPL; LGPL; LGPL; AGPL |
| Contracts | Creusot; Frama-C; SPARK's own user's guide; OpenJML; Eiffel's documents; the JML manual; the Whiley specification; Prusti and Viper | LGPL; LGPL; GPL and GFDL; GPL; proprietary; no license found; MPL |
| Safety and security | MISRA; AUTOSAR C++14; JSF AV C++; High Integrity C++; the "Power of Ten"; Rust for Linux's guidelines; the Embedded Rust Book; OWASP's cheat sheets; cryptocoding; the LangSec papers; Rust Design Patterns | Proprietary or all rights reserved; GPL; CC BY-SA; no license found; MPL |
| Other languages | The C++ Core Guidelines; the Scala, OCaml and tidyverse style guides | For personal or internal use only; CC BY-SA |
| Unclear | AdaCore Learn, with its courses on SPARK; PHP-FIG's PER Coding Style | The repository says CC BY, each course says CC BY-SA; no license stated |

The separation wasn't perfect, and the record should say so. While licenses were being looked up, search results and
license checks showed a few lines of some of these works. To describe how safety standards classify rules and record
exceptions, the method sections (not the rules) of MISRA Compliance:2020, AUTOSAR C++14 and JSF AV C++ were read.
None of that is used in the wording of any rule. This guide's own scheme for exceptions is one sentence
([PRIN-DEPART-IN-WRITING](guide/01-principles.md#prin-depart-in-writing)), and follows Clippy's `allow` with a reason.

The words must, should and may are used as in [BCP 14](https://www.rfc-editor.org/info/bcp14), which is linked and
not quoted.

## If a credit is wrong or missing

Open an issue. A credit that is due will be added.
