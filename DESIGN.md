<!-- SPDX-FileCopyrightText: 2026 Andrii Co. -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Why the guide is built this way

A design note for people who change the guide or its tools.

## What it has to do

| Need | What follows |
|---|---|
| Two readers: people and coding agents | One hand-written text, and lists that a script makes from it. Never two texts to keep in step |
| A rule is cited for years, in reviews, commits and comments | A rule's name is permanent and is its address |
| The sources disagree | Every rule that takes a side says so (`standing: decision`), and one page lists them all |
| A wrong example teaches a wrong language | Examples come from the language's own documents, or are crates that the toolchain has proved |
| An agent can't load 17,000 lines | A list with one line for each rule, and a page for each area, loaded when needed |
| Only work whose license asks for no more than credit may be built on, and it has to be credited | Every rule cites its sources by number, and one page gives each source's license and credit |
| The language is young and its syntax still changes | Each edition names the toolchain it was written against |

## The parts

```text
guide/NN-area.md          hand-written: the rules for the language, 20 pages
segments/*.md             hand-written: one project's house rules, as a worked case
CONFLICTS.md              hand-written: each question that the sources split on, and the side taken
SOURCES.md  NOTICE        hand-written: what was built on, with licenses and credits
examples/                 crates that the toolchain proves
tools/index.py            reads every rule, checks its form and its links, writes the three lists
   ├─> rules.json                          for tools
   ├─> RULES.md                            for people: one line a rule, with links
   └─> skill/rattle-guidelines/rules.md    for agents: one line a rule, no links (rules-segments.md for the house rules)
skill/rattle-guidelines/SKILL.md           hand-written and short: how an agent uses the lists
```

The pages are the only source. `tools/index.py --check` fails when a list is out of step with them, so the lists
can't drift.

## A rule

```markdown
<a id="con-all-outcomes"></a>
### CON-ALL-OUTCOMES: Say what holds for every outcome

**should** · check: review · standing: decision

The statement.

**Why.** ..   **Do** ..   **Don't** ..   **Exceptions.** ..   **Sources.** ..
```

| Part | Why it is there |
|---|---|
| The anchor line | GitHub makes a heading's address from its words, so a reworded title would break links. The anchor is the name in lower case, since GitHub lower-cases every id |
| The name, `AREA-WORDS` | Readable when quoted alone, and stable when rules are moved. House rules start with `SEG-` |
| Level: must, should, may | Three are enough. A level can change without the name changing |
| Check: build, tool, review | Tells a reader whether the toolchain already enforces the rule, a command can, or only a person can. Many rules here are `build`: they explain an error that the reader will meet |
| Standing: practice, decision, plan | Says how settled the rule is. A `decision` is where the guide chose between sources or between habits in the code; a reviewer of the guide should read those first |
| The first paragraph | Is the rule, complete without the rest. Its first sentence is the rule's line in the lists |
| Why | A rule without its reason gets followed where it doesn't fit and dropped where it does |
| Sources | Credit, and a way to check the rule against what it claims to rest on. Each name has a numbered mark that leads to SOURCES.md, written by the script, and links to the section that the rule follows |

## Choices, and what they cost

| Choice | Instead of | Why | Cost |
|---|---|---|---|
| Pages of about 20 rules | One file for each rule | A person reads an area through, and rules in an area lean on each other | An agent loads a whole page for one rule. The one-line list is the answer |
| Names made of words | Numbers (`F.15`) | A number means nothing in a comment and moves when the page is reordered | Names are longer, and a good one takes thought |
| No level in the name | `MUST-..` | Levels change as the language settles | A reader has to look the level up |
| Lists made by a script | A hand-kept checklist | Two texts drift | A step before each commit, checked in CI |
| House rules in their own part | Mixed into the chapters | Another project can take part one alone | Some subjects are in two places, joined by links |
| Counts from one project's code in the reasons | Rules stated as bare fact | Shows which rules are settled and which are choices | The counts age, and are from one code base |
| Markdown read by regular expressions | A schema, YAML front matter | Pages read well on GitHub as they are | The form of a rule is strict: the script refuses anything else |

## What to revisit

- **One file for each rule,** if agents come to fetch single rules by name. The lists already give each rule an
  address, so the split can be made by script.
- **Checked examples in every rule.** Today the crates under `examples/` are proved, and most fragments in the rules
  are cut from upstream's documents. A script that extracts each fenced block into a crate and proves it would close
  the gap.
- **A linter.** Most `check: tool` rules give a `grep`. A real tool would read the code.
- **The levels of the `decision` rules,** once a project has lived with them.
- **Other projects' house rules.** `segments/` is one worked case. If others add theirs, the part needs a folder for
  each.
