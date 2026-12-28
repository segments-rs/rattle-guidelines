<!-- SPDX-FileCopyrightText: 2026 Andrii Co. -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Working on this repository

This repository is a guide: Markdown pages with rules for writing Rattle, and one script that checks them. To *use*
the guide in another project, see "For agents" in [README.md](README.md). This page is for changing the guide itself.

| To | Read |
|---|---|
| Add or change a rule | [CONTRIBUTING.md](CONTRIBUTING.md): the form is strict, and a script refuses anything else |
| Understand the layout | [DESIGN.md](DESIGN.md) |
| Check your change | `python3 tools/index.py`, which also writes `rules.json`, `RULES.md` and the two lists of the skill |

- **The pages in `guide/` and `segments/` are the only source.** Never edit `rules.json`, `RULES.md`,
  `skill/rattle-guidelines/rules.md` or `rules-segments.md` by hand: run the script.
- **A rule's name is permanent.** Don't rename one. To withdraw a rule, list it in [CHANGELOG.md](CHANGELOG.md).
- **Never invent Rattle or AnTT syntax.** Neither is Rust, Lean or Agda. Take an example from the language's own
  documents (`rattle/docs/GUIDE.md`, `REFERENCE.md`, the `rattle` and `antt` skills), or prove it as a crate under
  `examples/`. A wrong example is worse than none.
- **Rule on licenses.** The text is under CC BY 4.0, and builds only on work whose license asks for no more than
  credit: Apache-2.0, MIT, BSD, ISC, 0BSD, zlib, Unicode, CC0, the public domain, and by the owner's decision of 27
  December 2026 also CC BY 3.0 and 4.0, Etalab 2.0, MIT-0, the Python license and their like. Don't open a source
  under a ShareAlike, NonCommercial or NoDerivatives term, the GPL family, the GFDL, the MPL, a proprietary standard
  or no license to see how to word a rule: name it, link to it, and write "compare". Look a license up first, at the
  source. For a license that is on neither list, ask.
- **Code is under Apache-2.0,** in the pages and under `examples/`. Take code only from a source that allows that,
  which today means Rattle's own documents and tests.
- **Every source is cited.** A rule's **Sources** names each one by its short name in [SOURCES.md](SOURCES.md), linked
  to the exact section where there is one. Add a new source there as the next number, with its license and credit,
  and to [NOTICE](NOTICE), in the same change. Then run `python3 tools/index.py --cite`, which writes the numbered
  marks. Never write a mark's number by hand.
- **Two rules that settle the same question differently are a defect.** If your rule reverses another, change that
  one too, and add the question to [CONFLICTS.md](CONFLICTS.md).
- **Plain words.** Short sentences, common words, no praise. Say the rule, then the reason.
- **Every commit and tag is signed** with the project's release key. If the key isn't at hand, stop and ask.
- Every page starts with the two SPDX lines; `python3 tools/index.py --headers` adds them where they are missing.
