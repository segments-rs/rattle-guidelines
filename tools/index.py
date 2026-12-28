#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Andrii Co.
# SPDX-License-Identifier: Apache-2.0
"""Reads every rule of the guide, checks its form, and writes the lists that are made from the rules.

    python3 tools/index.py            check the rules, then write rules.json, RULES.md and the skill's list
    python3 tools/index.py --check    the same checks; fail if a written file would change (for CI)
    python3 tools/index.py --headers  put the two license lines at the top of each page that lacks them
    python3 tools/index.py --cite [PAGE..]
                                      put the numbered mark of SOURCES.md after each source that a rule names,
                                      in every page or in the pages given
    python3 tools/index.py --skill DEST   write the agent skill to DEST with every page beside it, so that it
                                      works without the repository

The pages in guide/ and segments/ are the only text written by hand. A rule is:

    <a id="area-name"></a>
    ### AREA-NAME: Title

    **must** · check: review · standing: practice

    The statement, one paragraph that stands alone.

The anchor is the rule's name in lower case, since GitHub lower-cases every id. Only the standard library is used.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FOLDERS = {"guide": "language", "segments": "segments"}
LEVELS = ("must", "should", "may")
CHECKS = ("build", "tool", "review")
STANDINGS = ("practice", "decision", "plan")
FENCES = {"rattle", "antt", "starlark", "sh", "console", "text", "json", "proto", "textproto", "markdown", "toml",
          "yaml"}
ID = r"[A-Z]+(?:-[A-Z0-9]+)+"
HEADER = ["<!-- SPDX-FileCopyrightText: 2026 Andrii Co. -->", "<!-- SPDX-License-Identifier: CC-BY-4.0 -->"]
VERSION_FILE = ROOT / "VERSION"
GENERATED = (ROOT / "rules.json", ROOT / "RULES.md", ROOT / "skill/rattle-guidelines/rules.md",
             ROOT / "skill/rattle-guidelines/rules-segments.md")
SKILL_TAKES = ("guide", "segments", "CONFLICTS.md", "SOURCES.md", "LICENSE", "LICENSE-CODE", "NOTICE")

REFERENCES: dict[str, int] = {}  # a reference's short name in SOURCES.md, and its number
FREE_SOURCES = ("this guide's own choice",)  # what a rule may name without an entry in SOURCES.md
MARK = r"\[\[(\d+)\]\]\(((?:\.\./)?)SOURCES\.md#ref-(\d+)\)"

problems: list[str] = []


def problem(where: str, what: str) -> None:
    problems.append(f"{where}: {what}")


def pages() -> list[Path]:
    return [p for folder in FOLDERS for p in sorted((ROOT / folder).glob("*.md"))]


def strip_fences(lines: list[str], where: str | None) -> list[tuple[int, str]]:
    """The lines outside code fences, with their numbers. With a place given, also checks each fence's language."""
    outside, fence = [], None
    for number, line in enumerate(lines, 1):
        mark = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
        if mark and fence is None:
            fence = mark[1]
            language = mark[2].strip()
            if where is not None and language not in FENCES:
                problem(f"{where}:{number}", f"a code fence is marked `{language}`; use one of {', '.join(sorted(FENCES))}")
        elif mark and fence is not None and mark[1][0] == fence[0] and len(mark[1]) >= len(fence) and not mark[2].strip():
            fence = None
        elif fence is None:
            outside.append((number, line))
    if fence is not None and where is not None:
        problem(where, "a code fence is never closed")
    return outside


def read_references() -> None:
    """The numbered entries of SOURCES.md: `<a id="ref-7"></a>` and under it `**[7] Short name.** ..`."""
    lines = (ROOT / "SOURCES.md").read_text(encoding="utf-8").split("\n")
    expected = 1
    for at, line in enumerate(lines):
        entry = re.match(r"^\*\*\[(\d+)\] (.+?)\.\*\*", line)
        if not entry:
            continue
        number, name = int(entry[1]), entry[2].replace("\\", "")
        if lines[at - 1] != f'<a id="ref-{number}"></a>':
            problem(f"SOURCES.md:{at + 1}", f'the line above reference [{number}] has to be <a id="ref-{number}"></a>')
        if number != expected:
            problem(f"SOURCES.md:{at + 1}", f"reference [{number}] stands where [{expected}] is due: number them in order")
        if name in REFERENCES:
            problem(f"SOURCES.md:{at + 1}", f"two references are named {name}")
        expected = number + 1
        REFERENCES[name] = number


def split_top(text: str, separators: str) -> list[str]:
    """The parts of `text` between separators that aren't inside round or square brackets."""
    parts, depth, current = [], 0, ""
    for c in text:
        if c in "([":
            depth += 1
        elif c in ")]":
            depth = max(0, depth - 1)
        if c in separators and depth == 0:
            parts.append(current)
            current = ""
        else:
            current += c
    parts.append(current)
    return [part.strip() for part in parts if part.strip()]


def first_list(text: str) -> tuple[list[str], str]:
    """The entries up to the first full stop outside brackets, and what follows it."""
    depth, end = 0, len(text)
    for at, c in enumerate(text):
        if c in "([":
            depth += 1
        elif c in ")]":
            depth = max(0, depth - 1)
        elif c == "." and depth == 0 and (at + 1 == len(text) or text[at + 1] == " "):
            end = at
            break
    listed, after = text[:end], text[end + 1 :].strip()
    return split_top(listed, ";" if split_top(listed, ";")[1:] else ",;"), after


def sources_parts(said: str) -> tuple[list[str], list[str], str]:
    """A Sources paragraph in three parts: what the rule rests on; after "Also in:", the guides that say the same
    and weren't its source; and the rest, such as "See also ..".
    """
    rests_on, after = first_list(said)
    also_in: list[str] = []
    if after.startswith("Also in:"):
        also_in, after = first_list(after[len("Also in:") :].strip())
    return rests_on, also_in, after


def plain(entry: str) -> str:
    """An entry without its mark, and with each link replaced by its text."""
    entry = re.sub(MARK, "", entry)
    entry = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", entry)
    return " ".join(entry.replace("\\", "").split())


def reference_of(entry: str) -> tuple[int | None, str]:
    """The number and the name of the reference that an entry starts with."""
    text = plain(entry)
    for name in sorted(REFERENCES, key=len, reverse=True):
        if text == name or (text.startswith(name) and text[len(name)] in " ,(:"):
            return REFERENCES[name], name
    return None, text


def is_free(entry: str) -> bool:
    text = plain(entry).lower()
    return text in FREE_SOURCES or text.startswith("compare ")


def cite(path: Path) -> int:
    """Puts each source's numbered mark after it, in every Sources paragraph of a page. Returns how many changed."""
    import textwrap
    lines = path.read_text(encoding="utf-8").split("\n")
    out, changed, fence, at = [], 0, None, 0
    while at < len(lines):
        line = lines[at]
        mark = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
        if mark and fence is None:
            fence = mark[1]
        elif mark and fence is not None and mark[1][0] == fence[0] and len(mark[1]) >= len(fence) and not mark[2].strip():
            fence = None
        if fence is not None or not line.startswith("**Sources.**"):
            out.append(line)
            at += 1
            continue
        end = at
        while end + 1 < len(lines) and lines[end + 1].strip() and not lines[end + 1].startswith(("<a id=", "#")):
            end += 1
        said = " ".join(" ".join(lines[at : end + 1]).split())[len("**Sources.**") :].strip()
        rests_on, also_in, after = sources_parts(said)

        def with_marks(entries: list[str]) -> str:
            marked = []
            for entry in entries:
                entry = re.sub(r"\s*" + MARK, "", entry).strip()
                number, _ = reference_of(entry)
                marked.append(entry if number is None else f"{entry} [[{number}]](../SOURCES.md#ref-{number})")
            return "; ".join(marked)

        text = "**Sources.** " + with_marks(rests_on) + "."
        text += (" Also in: " + with_marks(also_in) + "." if also_in else "") + (" " + after if after else "")
        wrapped = textwrap.wrap(text, width=118, break_long_words=False, break_on_hyphens=False)
        if wrapped != lines[at : end + 1]:
            changed += 1
        out += wrapped
        at = end + 1
    if changed:
        path.write_text("\n".join(out), encoding="utf-8")
    return changed


def cite_table(path: Path) -> int:
    """Puts a source's mark after its name in the two middle cells of each row of a page of tables (CONFLICTS.md):
    the sides of a question. A name inside a link gets its mark after the link, and one that is followed by a
    bracket, as in `Google style guides (C++, Go)`, after the bracket. Returns how many rows changed.
    """
    names = sorted(REFERENCES, key=len, reverse=True)
    pattern = re.compile(r"(?<![\w/`-])(" + "|".join(re.escape(n.replace("*", "\\*")) for n in names) + r")(?![\w-])")
    prefix = "" if path.parent == ROOT else "../"

    def mark_cell(cell: str) -> str:
        cell = re.sub(r"\s*" + MARK, "", cell)
        seen, out, at = set(), "", 0
        while True:
            found = pattern.search(cell, at)
            if not found:
                break
            name = found[1].replace("\\", "")
            end = found.end()
            opened = cell.rfind("[", 0, found.start())
            closed = cell.rfind("]", 0, found.start())
            if opened > closed:  # inside a link's text: go to the end of the link
                after = re.compile(r"\]\([^)]*\)").search(cell, end)
                end = after.end() if after else end
            else:
                bracket = re.compile(r" \((?:[^()]|\([^()]*\))*\)").match(cell, end)
                end = bracket.end() if bracket else end
            out += cell[at:end]
            if name not in seen:
                seen.add(name)
                number = REFERENCES[name]
                out += f" [[{number}]]({prefix}SOURCES.md#ref-{number})"
            at = end
        return out + cell[at:]

    lines = path.read_text(encoding="utf-8").split("\n")
    changed = 0
    for at, line in enumerate(lines):
        if not line.startswith("| ") or line.startswith("|---") or line.count(" | ") < 3:
            continue
        cells = line[2:].rstrip().rstrip("|").rstrip().split(" | ")
        if len(cells) != 4 or cells[0] in ("Question",):
            continue
        new = [cells[0], mark_cell(cells[1]), mark_cell(cells[2]), cells[3]]
        rebuilt = "| " + " | ".join(new) + " |"
        if rebuilt != line:
            lines[at] = rebuilt
            changed += 1
    if changed:
        path.write_text("\n".join(lines), encoding="utf-8")
    return changed


def first_sentence(text: str) -> str:
    """Up to the first full stop that ends a sentence; a full stop inside backquotes doesn't."""
    depth = False
    for i, c in enumerate(text):
        if c == "`":
            depth = not depth
        elif c in ".:" and not depth and (i + 1 == len(text) or text[i + 1] == " ") and c == ".":
            return text[: i + 1]
    return text


def read_page(path: Path) -> tuple[str, list[dict]]:
    where = str(path.relative_to(ROOT))
    lines = path.read_text(encoding="utf-8").split("\n")
    outside = strip_fences(lines, where)
    title = next((line[2:].strip() for _, line in outside if line.startswith("# ")), "")
    if not title:
        problem(where, "no `# ` title")
    rules: list[dict] = []
    for at, (number, line) in enumerate(outside):
        heading = re.match(rf"^### ({ID}): (.+)$", line)
        if line.startswith("### ") and not heading:
            problem(f"{where}:{number}", f"a `###` heading that isn't `### ID: Title`: {line[:60]}")
        if not heading:
            continue
        rule_id, rule_title = heading[1], heading[2].strip()
        here = f"{where}:{number} {rule_id}"
        before = outside[at - 1][1] if at else ""
        if before != f'<a id="{rule_id.lower()}"></a>':
            problem(here, f'the line above the heading has to be <a id="{rule_id.lower()}"></a>')
        rest = [text for _, text in outside[at + 1 :]]
        end = next((i for i, text in enumerate(rest) if re.match(r"^#{1,3} ", text) or text.startswith("<a id=")), len(rest))
        body = rest[:end]
        while body and not body[0].strip():
            body.pop(0)
        meta = re.match(r"^\*\*(\w+)\*\* · check: (\w+) · standing: (\w+)$", body[0] if body else "")
        if not meta:
            problem(here, "the line under the heading has to be `**level** · check: how · standing: which`")
            continue
        level, check, standing = meta.groups()
        if level not in LEVELS:
            problem(here, f"level `{level}`; one of {LEVELS}")
        if check not in CHECKS:
            problem(here, f"check `{check}`; one of {CHECKS}")
        if standing not in STANDINGS:
            problem(here, f"standing `{standing}`; one of {STANDINGS}")
        paragraphs, current = [], []
        for text in body[1:]:
            if text.strip():
                current.append(text.strip())
            elif current:
                paragraphs.append(" ".join(current))
                current = []
        if current:
            paragraphs.append(" ".join(current))
        statement = next((p for p in paragraphs if not p.startswith("**")), "")
        first_line = next((text.strip() for text in body[1:] if text.strip()), "")
        if not statement:
            problem(here, "no statement under the line of level, check and standing")
        elif " ".join(statement.split()) != " ".join(paragraphs[0].split()) or re.match(r"^(\d+\.|[-*|]) ", first_line):
            problem(here, "the first paragraph has to be the statement, in sentences: not a list, a table or a part")
        elif statement.endswith(":"):
            problem(here, "the statement ends in a colon: say the rule in it, since it is all that the lists show")
        said = next((p[len("**Sources.**") :].strip() for p in paragraphs if p.startswith("**Sources.**")), "")
        rests_on, also_said, after = sources_parts(said)
        sources, also_in = [], []
        for entries, into in ((rests_on, sources), (also_said, also_in)):
            for entry in entries:
                number, name = reference_of(entry)
                if number is None:
                    if not is_free(entry):
                        problem(here, f"names the source `{name[:60]}`, which has no entry in SOURCES.md")
                    into.append({"ref": None, "name": plain(entry), "cited": plain(entry), "links": []})
                    continue
                if not entry.endswith(f"[[{number}]](../SOURCES.md#ref-{number})"):
                    problem(here, f"`{name}` lacks its mark [{number}]: run python3 tools/index.py --cite")
                into.append({"ref": number, "name": name, "cited": plain(entry),
                             "links": [u for u in re.findall(r"\]\(([^)\s]+)\)", entry) if "SOURCES.md#ref-" not in u]})
        if not rests_on:
            problem(here, "**Sources.** names nothing that the rule rests on")
        if not said:
            problem(here, "no **Sources.** paragraph")
        see_also = re.findall(rf"\[({ID})\]", after)
        if not any(p.startswith("**Why.**") for p in paragraphs):
            problem(here, "no **Why.** paragraph")
        for label in re.findall(r"^\*\*([A-Z][A-Za-z' ]*?)\.?\*\*", "\n".join(paragraphs), re.M):
            if label not in ("Why", "Do", "Don't", "Exceptions", "Sources"):
                problem(here, f"a part named **{label}**; the parts are Why, Do, Don't, Exceptions, Sources")
        area = rule_id.split("-")[1] if rule_id.startswith("SEG-") else rule_id.split("-")[0]
        rules.append({
            "id": rule_id, "title": rule_title, "level": level, "check": check, "standing": standing,
            "scope": FOLDERS[path.parent.name], "area": ("SEG-" if rule_id.startswith("SEG-") else "") + area,
            "page": where, "link": f"{where}#{rule_id.lower()}", "statement": statement,
            "summary": first_sentence(statement), "sources": sources, "also_in": also_in, "see_also": see_also,
        })
    return title, rules


def check_links(all_rules: dict[str, dict]) -> None:
    for path in [*pages(), *(ROOT / n for n in ("README.md", "CONFLICTS.md", "SOURCES.md", "DESIGN.md", "CONTRIBUTING.md"))]:
        if not path.exists():
            continue
        where = str(path.relative_to(ROOT))
        for number, line in strip_fences_quiet(path):
            for mark in re.finditer(MARK, line):
                if mark[1] != mark[3] or int(mark[1]) not in REFERENCES.values():
                    problem(f"{where}:{number}", f"the mark {mark[0]} names no reference of SOURCES.md, or two numbers")
                elif (mark[2] == "") != (path.parent == ROOT):
                    problem(f"{where}:{number}", f"the mark {mark[0]} has the wrong path to SOURCES.md from this file")
            for target in re.findall(r"\]\(([^)\s]+)\)", line):
                if re.match(r"^[a-z]+:", target):
                    continue
                file, _, anchor = target.partition("#")
                goal = (path.parent / file).resolve() if file else path
                if not goal.exists() and goal not in GENERATED:
                    problem(f"{where}:{number}", f"a link to `{target}`, and there is no such file")
                elif re.fullmatch(ID, anchor):
                    problem(f"{where}:{number}", f"a link to `#{anchor}`: write a rule's anchor in lower case, `#{anchor.lower()}`")
                elif re.fullmatch(ID, anchor.upper()) and anchor.upper().split("-")[0] in AREAS:
                    rule = all_rules.get(anchor.upper())
                    if rule is None:
                        problem(f"{where}:{number}", f"a link to the rule {anchor.upper()}, and there is no such rule")
                    elif (ROOT / rule["page"]).resolve() != goal:
                        problem(f"{where}:{number}", f"the rule {anchor.upper()} is in {rule['page']}, and the link goes to {file or 'this page'}")
            for mentioned in re.findall(rf"(?<![\w#\[`-])({ID})(?![\w-])", re.sub(r"`[^`]*`|\[[^\]]*\]\([^)]*\)|<[^>]*>", "", line)):
                if mentioned.split("-")[0] in AREAS and mentioned not in all_rules and not line.startswith("### "):
                    problem(f"{where}:{number}", f"names the rule {mentioned}, and there is no such rule")


AREAS: set[str] = set()


def strip_fences_quiet(path: Path) -> list[tuple[int, str]]:
    return strip_fences(path.read_text(encoding="utf-8").split("\n"), None)


def rules_page(by_page: list[tuple[Path, str, list[dict]]], version: str) -> str:
    out = [*HEADER, "", "# Every rule on one page", "",
           f"Rattle guidelines {version}. This page is written by `tools/index.py` from the pages in `guide/` and",
           "`segments/`: don't edit it. Each line is a rule's name, its level, and its first sentence. The name links to",
           "the rule, with its reason, examples and sources.", ""]
    counts = {level: sum(1 for _, _, rules in by_page for r in rules if r["level"] == level) for level in LEVELS}
    out += [f"{sum(counts.values())} rules: {counts['must']} must, {counts['should']} should, {counts['may']} may.", ""]
    for scope, heading in (("language", "## The language"), ("segments", "## The segments-rs project")):
        out += [heading, ""]
        for path, title, rules in by_page:
            if not rules or FOLDERS[path.parent.name] != scope:
                continue
            out += [f"### {title}", ""]
            out += [f"- [{r['id']}]({r['link']}) ({r['level']}): {r['summary']}" for r in rules]
            out.append("")
    everything = [r for _, _, rules in by_page for r in rules]
    for standing, heading, text in (
        ("decision", "## Decisions", "Where sources or code disagreed, and the guide picked a side. Read these first when you review the guide."),
        ("plan", "## Plans", "What nothing does yet."),
    ):
        chosen = [r for r in everything if r["standing"] == standing]
        out += [heading, "", f"{len(chosen)} rules. {text}", ""]
        out += [f"- [{r['id']}]({r['link']}) ({r['level']}): {r['title']}" for r in chosen]
        out.append("")
    return "\n".join(out).rstrip("\n") + "\n"


def skill_list(by_page: list[tuple[Path, str, list[dict]]], scope: str) -> str:
    """The same list without links, for an agent's context: one line a rule, grouped by page. One file for the
    language's rules and one for the house rules, so that each stays under what agent tools load by default.
    """
    by_page = [(path, title, rules) for path, title, rules in by_page if FOLDERS[path.parent.name] == scope]
    heading = "# The rules, one line each" if scope == "language" else "# The segments-rs house rules, one line each"
    out = [*HEADER, "", heading, "",
           "Written by `tools/index.py`: don't edit. Each line is a rule's name and its title. `!` marks a must, `+` a",
           "should, `-` a may. A page's path is from the guide's root. The rule itself, with its reason, examples and",
           "exceptions, is on that page under its name.", ""]
    mark = {"must": "!", "should": "+", "may": "-"}
    for path, title, rules in by_page:
        if not rules:
            continue
        out += [f"## {title} (`{path.relative_to(ROOT)}`)", ""]
        out += [f"{mark[r['level']]} {r['id']}: {r['title']}" for r in rules]
        out.append("")
    return "\n".join(out).rstrip("\n") + "\n"


def add_headers() -> None:
    names = [*pages(), *(p for p in ROOT.glob("*.md")), *(ROOT / "skill").rglob("*.md"), *(ROOT / "examples").rglob("*.md")]
    for path in names:
        if path in GENERATED:
            continue
        text = path.read_text(encoding="utf-8")
        if "SPDX-License-Identifier" in "\n".join(text.split("\n")[:6]):
            continue
        if text.startswith("---\n"):  # a skill's front matter has to stay first
            end = text.index("\n---\n", 4) + 5
            text = text[:end] + "\n" + "\n".join(HEADER) + "\n" + text[end:]
        else:
            text = "\n".join(HEADER) + "\n\n" + text
        path.write_text(text, encoding="utf-8")
        print(f"header added: {path.relative_to(ROOT)}")


def write_skill(destination: Path) -> None:
    """The skill with every page beside it: SKILL.md, rules.md, guide/, segments/ and the credits."""
    import shutil
    destination.mkdir(parents=True, exist_ok=True)
    for path in (ROOT / "skill/rattle-guidelines").iterdir():
        shutil.copy2(path, destination / path.name)
    for name in SKILL_TAKES:
        source = ROOT / name
        if source.is_dir():
            shutil.copytree(source, destination / name, dirs_exist_ok=True)
        else:
            shutil.copy2(source, destination / name)
    print(f"skill written to {destination}")


def main() -> int:
    if "--headers" in sys.argv:
        add_headers()
        return 0
    if "--cite" in sys.argv:
        read_references()
        named = [ROOT / a for a in sys.argv[sys.argv.index("--cite") + 1 :] if not a.startswith("--")]
        changed = sum(cite(path) for path in (named or pages()) if path.name != "CONFLICTS.md")
        tables = cite_table(ROOT / "CONFLICTS.md") if not named or ROOT / "CONFLICTS.md" in named else 0
        print(f"{changed} Sources paragraphs changed, {tables} rows of CONFLICTS.md")
        return 1 if problems and print("\n".join(problems), file=sys.stderr) is None else 0
    if "--skill" in sys.argv:
        where = sys.argv.index("--skill") + 1
        if where >= len(sys.argv):
            print("--skill needs the folder to write to", file=sys.stderr)
            return 2
        if main_checks() != 0:
            return 1
        write_skill(Path(sys.argv[where]).expanduser())
        return 0
    return main_checks()


def main_checks() -> int:
    version = VERSION_FILE.read_text().strip() if VERSION_FILE.exists() else "draft"
    by_page, all_rules = [], {}
    read_references()
    for path in pages():
        title, rules = read_page(path)
        by_page.append((path, title, rules))
        for rule in rules:
            if rule["id"] in all_rules:
                problem(rule["page"], f"the rule {rule['id']} is also in {all_rules[rule['id']]['page']}")
            all_rules[rule["id"]] = rule
            AREAS.add(rule["id"].split("-")[0])
    check_links(all_rules)
    if problems:
        print("\n".join(problems), file=sys.stderr)
        print(f"\n{len(problems)} problem(s) in {len(all_rules)} rules", file=sys.stderr)
        return 1
    index = {
        "guide": "Rattle guidelines", "version": version, "home": "https://github.com/segments-rs/rattle-guidelines",
        "license": "CC-BY-4.0", "code_license": "Apache-2.0",
        "levels": {"must": "a change that breaks it isn't merged without a written exception",
                   "should": "follow it unless you can say why not, and say so in the change",
                   "may": "a choice that the guide permits, or its default"},
        "checks": {"build": "the toolchain refuses code that breaks it", "tool": "a command given in the rule finds it",
                   "review": "a reader has to judge"},
        "standings": {"practice": "upstream's documents or nearly all of the code already do this",
                      "decision": "sources or code disagree, and the guide picks one",
                      "plan": "nothing does it yet"},
        "references": [{"number": number, "name": name, "link": f"SOURCES.md#ref-{number}"}
                       for name, number in REFERENCES.items()],
        "pages": [{"page": str(p.relative_to(ROOT)), "title": t, "scope": FOLDERS[p.parent.name], "rules": [r["id"] for r in rs]}
                  for p, t, rs in by_page],
        "rules": [{k: v for k, v in r.items() if k != "summary"} | {"summary": r["summary"]} for r in all_rules.values()],
    }
    written = {
        ROOT / "rules.json": json.dumps(index, ensure_ascii=False, indent=1) + "\n",
        ROOT / "RULES.md": rules_page(by_page, version),
        ROOT / "skill/rattle-guidelines/rules.md": skill_list(by_page, "language"),
        ROOT / "skill/rattle-guidelines/rules-segments.md": skill_list(by_page, "segments"),
    }
    stale = [p for p, text in written.items() if not p.exists() or p.read_text(encoding="utf-8") != text]
    if "--check" in sys.argv:
        for p in stale:
            print(f"stale: {p.relative_to(ROOT)}; run python3 tools/index.py", file=sys.stderr)
        return 1 if stale else 0
    for p, text in written.items():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    levels = {level: sum(1 for r in all_rules.values() if r["level"] == level) for level in LEVELS}
    print(f"{len(all_rules)} rules in {sum(1 for _, _, rs in by_page if rs)} pages: {levels}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
