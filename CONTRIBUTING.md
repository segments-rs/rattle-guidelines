<!-- SPDX-FileCopyrightText: 2026 Andrii Co. -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Changing the guide

## Proposing a change

Open an issue that names the rule (`CON-ALL-OUTCOMES`) and says what should change and why. For a new rule, give it in
the form below. A rule is accepted when it has:

1. **A statement** that a reader can follow without the rest.
2. **A reason** that is a fact about the language, the toolchain or readers, and not a taste.
3. **A source,** cited: the language's own documents, a guide whose license allows it ([SOURCES.md](SOURCES.md)),
   or a practice that you can point to in code.
4. **An example** that the toolchain accepts, if it shows code. Say how you checked it.
5. **No conflict** with another rule. If it reverses one, change that one in the same proposal and add a row to
   [CONFLICTS.md](CONFLICTS.md).

## The form of a rule

```markdown
<a id="area-short-name"></a>
### AREA-SHORT-NAME: The rule as a short imperative sentence

**should** · check: review · standing: practice

One to three sentences that state the rule.

**Why.** The reason.

**Do**

(an example, in a fenced block marked rattle, antt, starlark, sh, console or text)

**Don't**

(what to avoid, and whether the build refuses it or only a reviewer should)

**Exceptions.** If any.

**Sources.** Short names from SOURCES.md, each linked to the section that the rule follows; `--cite` adds the numbers.
```

- **The name** is the area's prefix and two to four words in capitals, joined by `-`. House rules of the segments-rs
  project start with `SEG-`. A name is never changed and never used again: a rule that is withdrawn is listed in
  [CHANGELOG.md](CHANGELOG.md) with the edition, the reason and what replaces it.
- **Level:** `must`, `should` or `may`. **Check:** `build`, `tool` (give the command) or `review`. **Standing:**
  `practice`, `decision` or `plan`. [README.md](README.md) says what each means.
- Write in plain words and short sentences ([PRIN-PLAIN-WORDS](guide/01-principles.md#prin-plain-words)).
- Never invent syntax in an example. Take it from the language's documents, or prove it.

## Before you send it

```sh
python3 tools/index.py           # checks every rule's form and every link, and writes the lists
python3 tools/index.py --check   # what CI runs: fails if a list is out of step
```

Commit the pages together with the lists that the script wrote (`rules.json`, `RULES.md`,
`skill/rattle-guidelines/rules.md` and `rules-segments.md`).

## Sources and licenses

The guide's text is under CC BY 4.0 and its code under Apache-2.0. The text builds only on work whose license asks
for no more than credit: [SOURCES.md](SOURCES.md) has the list, and the kinds of license that stay out. Look up a
source's license before you read it for rules. Give it the next number in SOURCES.md, with its license and credit,
and a line in [NOTICE](NOTICE), in the same change. Write the rule in your own words, link the source's name to the
section that you followed, and run `python3 tools/index.py --cite` for the numbered marks. A contribution is offered
under the guide's two licenses.

## Editions

An edition is named by its date (`2026.12.27`) and says which Rattle it was written against. Adding a `must`, or
raising a rule to `must`, is the change that can break a project that follows the guide: the changelog lists those
first.
