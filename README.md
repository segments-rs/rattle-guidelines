<!-- SPDX-FileCopyrightText: 2026 Andrii Co. -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Rattle guidelines

How to write Rattle: code, contracts, specifications and proofs. For people, and for the coding agents that now write
most of it.

[Rattle](https://github.com/anthropics/rattle) looks like Rust, and a build of it also checks a proof: where the types
can't show that code is safe, the language asks for one, and the same machinery proves that code meets its contract.
Contracts and proofs are written in AnTT, a proof checker with Agda-like syntax. So a Rattle crate has three texts,
each with its own reader: code for the machine, proofs for the checker, and contracts with their specifications for
the person who has to decide whether to trust it. Rust's style guides cover the first, a proof library's guide part of
the second, and none covers the third. This guide covers all three, and says where the others' advice turns around
here.

It is the work of the [segments-rs](https://segments.rs) project, which publishes proved Rattle crates. Rattle and
AnTT are Anthropic's. Anthropic hasn't reviewed this guide and doesn't endorse it.

> **Draft.** This edition is `2026.12.27-draft`, written against Rattle at commit `3237c149` (segments.rs release
> 2026.12.26). Upstream says that contract syntax is still changing, and this guide will follow it.

## Start here

| You are | Read |
|---|---|
| New to Rattle | [Principles](guide/01-principles.md), then [Contracts](guide/12-contracts.md) and [Verdicts and trust](guide/19-trust.md) |
| Coming from Rust | [CONFLICTS.md](CONFLICTS.md): where Rust's habits turn around, and why |
| Coming from Lean, Agda or Dafny | [Proofs](guide/14-proofs.md), [Specifications](guide/13-specs.md), [Names](guide/04-names.md) |
| Reviewing a change | [RULES.md](RULES.md): every rule on one line, by name |
| A coding agent, or setting one up | [For agents](#for-agents) below |
| Writing for segments-rs | [segments/](segments/README.md): the project's own rules |

## How to read a rule

```markdown
### CON-ALL-OUTCOMES: Say what holds for every outcome

**should** · check: review · standing: decision
```

- **The name** (`CON-ALL-OUTCOMES`) is permanent. Cite it in a review or a commit. A rule that is withdrawn keeps its
  name in [CHANGELOG.md](CHANGELOG.md), and the name is never used for another rule.
- **The level.** `must`: a change that breaks it isn't merged without a written exception. `should`: follow it unless
  you can say why not, and say so at the place ([PRIN-DEPART-IN-WRITING](guide/01-principles.md#prin-depart-in-writing)).
  `may`: a choice that the guide permits, or its default. These are the MUST, SHOULD and MAY of
  [BCP 14](https://www.rfc-editor.org/info/bcp14).
- **The check.** `build`: the toolchain refuses code that breaks it, so the rule is there to explain. `tool`: a
  command in the rule finds it. `review`: a reader has to judge.
- **The standing.** `practice`: upstream's documents, or nearly all the code we surveyed, already do this.
  `decision`: sources or code disagree, and the guide picks one side and says what the other was. `plan`: nothing
  does it yet.

Each rule then has its statement, the reason (**Why**), usually an example (**Do**, **Don't**), its exceptions, and
its sources. A source's name links to the section that the rule follows, and the small number after it, such as
[10], leads to that source's entry in [SOURCES.md](SOURCES.md), with its license and credit. **Also in** lists other
guides that say the same and weren't the rule's source.

## The guide

Part one is for anyone who writes Rattle.

| | Chapter | About |
|---|---|---|
| 1 | [Principles](guide/01-principles.md) | What decides when no rule does |
| 2 | [Crates and files](guide/02-crates.md) | `src/`, `specs/`, `proofs/`, `lemmas/`, the build file |
| 3 | [Formatting](guide/03-format.md) | Layout of code, of clauses and of AnTT |
| 4 | [Names](guide/04-names.md) | Three alphabets: Rust's, AnTT's, and the compiler's |
| 5 | [Comments and documentation](guide/05-docs.md) | What the words say beside the contract |
| 6 | [Interfaces and their stability](guide/06-api.md) | A contract is interface; what breaks a caller |
| 7 | [Errors and panics](guide/07-errors.md) | A panic is a goal, a failure is a value |
| 8 | [Numbers, casts and indices](guide/08-numbers.md) | Operators are goals |
| 9 | [Loops, recursion and control flow](guide/09-flow.md) | Loops that can be proved, and that end |
| 10 | [Types and traits](guide/10-types.md) | Linear types, invariants, models |
| 11 | [Memory and unsafe code](guide/11-memory.md) | Without raw pointers where possible |
| 12 | [Contracts](guide/12-contracts.md) | Saying enough, and not less than it seems |
| 13 | [Specifications](guide/13-specs.md) | The text that people check by reading |
| 14 | [Proofs](guide/14-proofs.md) | Proofs that survive a change elsewhere |
| 15 | [Effects: IO, limits and programs](guide/15-effects.md) | What a program may do |
| 16 | [Tests and examples](guide/16-tests.md) | What tests are for when there are proofs |
| 17 | [Untrusted input and secrets](guide/17-security.md) | What no verdict covers |
| 18 | [Speed](guide/18-speed.md) | Fast code under a plain spec |
| 19 | [Verdicts and trust](guide/19-trust.md) | What "proved" means, and the shortcuts never taken |
| 20 | [Working method](guide/20-agents.md) | For coding agents and for people |

Part two is the house rules of the segments-rs project. They show how one project applies part one, and they hold
for that project's code.

| Page | About |
|---|---|
| [Arguments](segments/arguments.md) | How a program reads its command line, with a proved parser |
| [Programs](segments/programs.md) | Exit status, output, messages, files and secrets |
| [Protocol Buffers](segments/protobuf.md) | Writing `.proto` files, generating code, and reading and writing messages: recipes and rules |
| [gRPC](segments/grpc.md) | Defining a service, making and answering calls, statuses and deadlines: recipes and rules |
| [Crates as segments](segments/crates.md) | What a published crate has to have |
| [Licenses](segments/licenses.md) | Whose work may be built on |
| [Changes](segments/changes.md) | Building, committing, publishing |
| [Words](segments/words.md) | How the project writes |

Then:

- [CONFLICTS.md](CONFLICTS.md): each question on which the sources disagree, with the side this guide takes.
- [SOURCES.md](SOURCES.md): what the guide is built on, what it only cites, and what it didn't read.
- [examples/](examples/README.md): complete crates whose proofs the toolchain has checked, and how.
- [DESIGN.md](DESIGN.md): why the guide is built this way.

## For agents

The guide is too long to load whole. Three files are made from the pages by `tools/index.py`, and are always in step
with them:

| File | For |
|---|---|
| [skill/rattle-guidelines/](skill/rattle-guidelines/SKILL.md) | An [Agent Skill](https://agentskills.io): a short `SKILL.md`, with `rules.md` and `rules-segments.md`, which have one line for each rule |
| [rules.json](rules.json) | A tool: every rule's name, level, check, standing, statement, sources and address |
| [RULES.md](RULES.md) | A person: the same list with links |

To install the skill with every page beside it, so that it works without the network, run this in a clone of the
guide. The folder is where your agent looks for skills, `.claude/skills/` for Claude Code:

```sh
python3 tools/index.py --skill ~/.claude/skills/rattle-guidelines
```

Copying the folder `skill/rattle-guidelines` alone works too: the agent then fetches a page when it needs one. To
point another agent at the guide, add this to the project's `AGENTS.md`:

```markdown
Rattle code, contracts and proofs here follow the Rattle guidelines
(https://github.com/segments-rs/rattle-guidelines). Read `skill/rattle-guidelines/rules.md` there before you write, and
the chapter for the area you work in. Rules marked `!` are binding. Never get a build to pass by weakening a contract,
strengthening a `requires`, widening a limit, or switching proofs off.
```

## Changing the guide

Open an issue that names the rule, or propose a new one in the form that [CONTRIBUTING.md](CONTRIBUTING.md) gives.
A rule needs a reason and a source, and an example that the toolchain accepts.

## License

- **The text** is under the [Creative Commons Attribution 4.0 International License](LICENSE) (CC BY 4.0). You may
  copy it, change it and publish it, also for money, if you give credit. A credit names the guide, links to it, names
  the license and says whether you changed anything: "Rattle guidelines, by the segments-rs project
  (https://github.com/segments-rs/rattle-guidelines), CC BY 4.0".
- **The code** is under the [Apache License 2.0](LICENSE-CODE): the examples inside the pages, the crates under
  `examples/` and the tools. So an example can go into a crate without a credit line in that crate's documents.

The guide draws on other people's published guides. Each rule cites what it rests on with a numbered mark, and
[SOURCES.md](SOURCES.md) lists every source with its license and its credit. [NOTICE](NOTICE) has the notices that
those licenses ask to be passed on. Examples that are taken from Rattle's own documentation are Copyright 2026
Anthropic PBC, under the Apache License 2.0.
