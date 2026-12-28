<!-- SPDX-FileCopyrightText: 2026 Andrii Co. -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Arguments: how a program reads its command line

A segments-rs program says what it takes in constant tables, and the crate `args` (`cli/args`) reads the command line
against them. So every program takes the same forms, words its complaints alike and writes its help from the same
table that it is read by. How the line is taken apart is proved. A few other things are only tested, and these rules
say which.

The counts are from a survey of the 33 programs that called `args::parse` on 27 December 2026.
[Programs](programs.md) goes on from here: statuses, output, files and secrets.

## The shape in one page

`wordcount` is made up, but its shape is that of the real ones. It counts the words of a file, and `--least 4` leaves
out those shorter than four bytes.

`BUILD.bazel`:

```starlark
load("@rattle//bazel:rules.bzl", "rattle_binary")

# wordcount: how many words a file has.
rattle_binary(
    name = "wordcount",
    # The option table is a constant built from slices of structs.
    const_eval = True,
    o3 = True,
    deps = [
        "//cli/args",
        "//cli/files",
        "//cli/text",
        "@rattle//library/std",
    ],
)
```

`src/main.rt`:

```rattle
//! `wordcount`: says how many words a file has.
//!
//! It exits with 0 if all went well, 1 if the file can't be read or the answer can't be written,
//! and 2 if the command line is wrong.
//!
//! `main` carries a whole-program allowlist (`specs.allowed`): open and read files and standard
//! input, write to descriptors, close what it opened, and grow the heap. It never panics, whatever
//! is in the file.

#![targets("x86_64-linux")]
#![never_panics]

use args::{Check, Command, NoCustom, Opt, Positional, Problem, Takes};
use files::{read_input, write_all};
use text::Text;

/// The descriptors that the program starts with.
const STDOUT: u32 = 1;
const STDERR: u32 = 2;

/// What `main` returns: it did what was asked, something failed, or the command line is wrong.
const EXIT_SUCCESS: u8 = 0;
const EXIT_FAILURE: u8 = 1;
const EXIT_USAGE: u8 = 2;

/// The fewest bytes of a word that counts, if `--least` gives no other number.
const SHORTEST_WORD: u64 = 1;

const HELP: usize = 0;
const LEAST: usize = 1;

const OPTIONS: &[Opt] = &[
    Opt { names: &[b"-h", b"--help"], takes: Takes::Nothing, check: Check::Any, required: false, repeats: true, stops: true, help: b"show this help" },
    Opt { names: &[b"--least"], takes: Takes::Value(b"LENGTH"), check: Check::Number { least: 1, most: 1000 }, required: false, repeats: false, stops: false, help: b"leave out words of fewer bytes than this (default 1)" },
];

const FILE: usize = 0;

const POSITIONALS: &[Positional] = &[
    Positional { name: b"FILE", check: Check::Any, required: true, repeats: false, help: b"the file, or - for standard input" },
];

const COMMAND: Command = Command {
    program: b"wordcount",
    summary: b"Says how many words a file has.",
    options: OPTIONS,
    positionals: POSITIONALS,
    help_hint: b"wordcount --help",
};

/// A line on standard error, after the program's name. `about` is text that somebody else chose.
fn complain(what: &[u8], about: &[u8])
    always io { ⊤ }
    spec { λ run. limited_to (λ _ _ _. specs.allowed) this-clauses run }
{
    let mut line = Text::new();
    line.add(b"wordcount: ");
    line.add(what);
    line.visible(about);
    line.add(b"\n");
    // If standard error can't be written, there is nobody left to tell.
    let _ = write_all(STDERR, &line.bytes);
}

/// How many words of at least `least` bytes the text has.
fn words(text: &[u8], least: u64) -> u64 {
    let mut count: u64 = 0;
    let mut length: u64 = 0;
    for &b in text {
        if b == b' ' || b == b'\t' || b == b'\n' {
            if length >= least {
                count = count.saturating_add(1);
            }
            length = 0;
        } else {
            length = length.saturating_add(1);
        }
    }
    if length >= least { count.saturating_add(1) } else { count }
}

fn main() -> u8
    always io { ⊤ }
    spec { λ run. limited_to (λ _. specs.allowed) this-clauses run }
{
    let mut argv = std::env::args();
    let _program = argv.next_bytes();
    let mut list: [&'static [u8]; args::ARGS_MOST] = [b""; args::ARGS_MOST];
    let mut count: usize = 0;
    let mut text = [0u8; 8192];
    for _ in 0..args::ARGS_MOST + 1 {
        let Some(a) = argv.next_bytes() else { break };
        if count >= args::ARGS_MOST {
            let n = args::explain(&COMMAND, Problem::TooMany, &mut text);
            // If standard error can't be written, there is nobody left to tell.
            let _ = write_all(STDERR, &text[..n]);
            return EXIT_USAGE;
        }
        list[count] = a;
        count += 1;
    }
    let Some(given) = list.get(..count) else { return EXIT_USAGE };
    let m = match args::parse(&COMMAND, given, &NoCustom) {
        Ok(m) => m,
        Err(problem) => {
            let n = args::explain(&COMMAND, problem, &mut text);
            // If standard error can't be written, there is nobody left to tell.
            let _ = write_all(STDERR, &text[..n]);
            return EXIT_USAGE;
        }
    };
    if m.has(HELP) {
        let n = args::help(&COMMAND, &mut text);
        // Help that can't be written is nobody's loss.
        let _ = write_all(STDOUT, &text[..n]);
        return EXIT_SUCCESS;
    }
    // `parse` has tested both, but its contract doesn't say so.
    let Some(path) = m.positional(FILE) else { return EXIT_USAGE };
    let least = match m.value(LEAST) {
        Some(digits) => match args::number(digits) {
            Some(n) => n,
            None => return EXIT_USAGE,
        },
        None => SHORTEST_WORD,
    };

    let Ok(file) = read_input(path) else {
        complain(b"can't read ", path);
        return EXIT_FAILURE;
    };
    let mut line = Text::new();
    line.number(words(&file, least));
    line.add(b"\n");
    if line.is_whole && write_all(STDOUT, &line.bytes) { EXIT_SUCCESS } else { EXIT_FAILURE }
}
```

`specs/Lib.antt`:

```antt
-- What wordcount may do: open files, read them and standard input, write to descriptors, close what
-- it opened, and grow
-- the heap (reading argv, and the Vec that holds the file).

from RattleDescriptions.Mode use Effects, ◌∪◌
from RattleGenerated.Prelude.Allowed use
    call_named, futexes, maps_pages, runs_out_of_heap, unmaps_pages

pub mod Allows

abbrev pub allowed {𝓁} : Effects {𝓁}
allowed =
    call_named "openat2" ∪ call_named "openat" ∪ call_named "read" ∪ call_named "close"
      ∪ call_named "write" ∪ maps_pages ∪ unmaps_pages ∪ futexes ∪ runs_out_of_heap
```

`specs/Allows.antt` says what the functions without `io` clauses may do, here `words`: allocate without aborting, and
nothing else.

```antt
from Prim.Native.String use String
from RattleDescriptions.Mode use Allowance, fallible_allocations
from std.List use List, [], ◌∷◌

abbrev pub allowances {𝓁} : List (String × Allowance {𝓁})
allowances = [
  ("", fallible_allocations),
]
```

`proofs/` then has a default tactic in `Lib.antt` and the pinned guarantee of [SEG-CLI-PIN](programs.md#seg-cli-pin).
This program needs no invariants: the rule set `(with_lists, drop_next, drop_of_length-le)`, which `filehash` has too,
answers every goal. This is the help that the table gives:

```text
Usage: wordcount [OPTIONS] FILE

Says how many words a file has.

Arguments:
  FILE                    the file, or - for standard input

Options:
  -h, --help              show this help
  --least LENGTH          leave out words of fewer bytes than this (default 1)
```

## What the user may type

These are the parser's forms, the same in every program.

| Typed | What happens |
|---|---|
| `--port 53`, `--port=53` | Accepted |
| `-p 53`, `-p53`, `-p=53` | Accepted. With `=`, the `=` isn't part of the value |
| `-type=mx`, `-type mx` | Accepted for a name declared with one dash |
| `+short`, `+tries=3`, `@192.0.2.53` | Accepted for names declared so |
| `FILE --port 53` | Accepted: options may come after operands |
| `-` | An operand, or an option's value |
| `--` | Ends the options. All that follow are operands, a second `--` too |
| `--port=` | The value is empty, and the row's check decides |
| `--name=--` | Accepted: only a separate `--` is no value |
| `-p --` | Refused: `'-p' needs a value: -p PORT` |
| `--port --help` | `--help` is taken as the port, and the row's check then decides |
| `-ab` for `-a -b` | Refused as an unknown option. If `-a` takes a value, `b` is that value |
| `--verb` for `--verbose` | Refused: no abbreviations, though the message may suggest the full name |
| `--PORT` for `--port` | Refused: names are compared byte by byte. The suggestion ignores case |
| `-t MX` where the table has `mx` | Accepted: `Check::OneOf` ignores case, and the program gets `MX` |
| `--short=yes` for a flag | Refused: `'--short' takes no value, but was given 'yes'` |
| The same option twice | Refused, unless its row has `repeats: true` |
| An operand too many | Refused: `unexpected argument 'extra'` |
| One word for `[METHOD] URL` | It is the URL: an optional operand gets a value only if there are enough for all |
| `--help --bogus` | Help: nothing is read after an option that `stops` |
| `--bogus --help` | Refused: the line is read from left to right |
| More than 64 arguments | Refused: `too many arguments (the most is 64)` |
| `GET` for the verb `get` | Refused: a verb in a `Verbs` table is written exactly as declared |

## The tables

<a id="seg-arg-parse"></a>
### SEG-ARG-PARSE: Read the command line with `args::parse`

**must** · check: review · standing: practice

Every program reads its command line with `args::parse` over constant tables. No program loops over its arguments
looking for options.

**Why.** A person who knows one program then knows the forms of all, and gets a suggestion for a typo. The contract of
`parse` says how the line was taken apart, which a loop in `main` wouldn't. 33 programs do it. Nine others still parse
by hand: they take only `--name VALUE`, with no help and no suggestions.

**Do**

```rattle
let m = match args::parse(&COMMAND, given, &NoCustom) {
    Ok(m) => m,
    Err(problem) => {
        let n = args::explain(&COMMAND, problem, &mut text);
        // If standard error can't be written, there is nobody left to tell.
        let _ = write_all(STDERR, &text[..n]);
        return EXIT_USAGE;
    }
};
```

**Exceptions.** A program that takes no options: see [SEG-ARG-DAEMONS](#seg-arg-daemons).

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: [Fuchsia CLI guidelines, Technical
guidelines](https://fuchsia.dev/fuchsia-src/development/api/cli#technical-guidelines) [[56]](../SOURCES.md#ref-56);
[Ruby Style Guide, OptionParser](https://rubystyle.guide/#optionparser) [[40]](../SOURCES.md#ref-40).

<a id="seg-arg-tables"></a>
### SEG-ARG-TABLES: Declare the arguments as three constants

**must** · check: review · standing: practice

Declare `OPTIONS: &[Opt]`, `POSITIONALS: &[Positional]` and one `COMMAND: Command`, all `const`. Write every field of
every row, and set `const_eval = True` in the program's rule.

**Why.** There is no builder and no default, so a row says all that is true of its option. The parser, the messages
and the help read the same rows, so they can't disagree. A constant made of slices of structs needs the compiler to
evaluate it, which is what `const_eval` allows. Help lists options in the table's order, with help first, so put
related ones together. [Fuchsia's help page](https://fuchsia.dev/fuchsia-src/development/api/cli_help#options) asks
for the order of the alphabet, which parts options that are used together.

**Do**

```rattle
const COMMAND: Command = Command {
    program: b"wordcount",
    summary: b"Says how many words a file has.",
    options: OPTIONS,
    positionals: POSITIONALS,
    help_hint: b"wordcount --help",
};
```

**Exceptions.** A program with a `Verbs` table has one `Command` for each verb: see
[SEG-ARG-ACTIONS](#seg-arg-actions).

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: [argparse,
usage](https://docs.python.org/3/library/argparse.html#usage) [[53]](../SOURCES.md#ref-53). See also
[CRATE-CONST-EVAL](../guide/02-crates.md#crate-const-eval).

<a id="seg-arg-row-on-one-line"></a>
### SEG-ARG-ROW-ON-ONE-LINE: Keep a row on one line

**may** · check: review · standing: practice

A row of `OPTIONS` or `POSITIONALS` stays on one line, also where it is longer than the line width. This is a stated
exception to [FMT-WIDTH](../guide/03-format.md#fmt-width).

**Why.** The table is read down its columns: which options take a value, which repeat, which are required. Seven fields
on seven lines turn a table of ten options into eighty lines, and hide the one field that differs.

**Do**

```rattle
Opt { names: &[b"-q", b"--quiet"], takes: Takes::Nothing, check: Check::Any, required: false, repeats: true, stops: false, help: b"write nothing if all is well" },
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="seg-arg-index-names"></a>
### SEG-ARG-INDEX-NAMES: Name the place of each option and positional

**should** · check: review · standing: decision

Give each option a `usize` constant for its place in the table, and each positional one too. Declare them right above
the table, in the table's order. Don't write a bare `m.positional(0)`.

**Why.** `has`, `value` and `positional` take an index, and nothing checks that it is the one you meant. Names in the
table's order let a reader check them at a glance. Most programs name their options, but many fetch positionals by a
bare number. The guide asks for names in both, because a number says nothing where it is used.

**Do**

```rattle
const HELP: usize = 0;
const LEAST: usize = 1;

const FILE: usize = 0;

let Some(path) = m.positional(FILE) else { return EXIT_USAGE };
```

**Don't**

```rattle
// Accepted by the build, but a reader has to look up what 0 is.
let Some(path) = m.positional(0) else { return EXIT_USAGE };
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="seg-arg-collect"></a>
### SEG-ARG-COLLECT: Collect the arguments with the standard block

**must** · check: review · standing: practice

`main` drops the program's name and copies `std::env::args()` into a fixed array of `args::ARGS_MOST` (64) byte
strings. A 65th argument prints `explain` of `Problem::TooMany` and ends with the status for a wrong command line.
Copy the block from [the shape in one page](#the-shape-in-one-page) as it is.

**Why.** An argument on Linux is any bytes without a zero, so it is `&[u8]` and never `String`: a file's name needn't
be UTF-8. The fixed array has a known limit. `args` does no IO, so reading the arguments is `main`'s own effect and
the block can't be in the library. 31 of the 33 programs have the same lines, so a reader can skip them.

**Do**

```rattle
for _ in 0..args::ARGS_MOST + 1 {
    let Some(a) = argv.next_bytes() else { break };
    if count >= args::ARGS_MOST {
        let n = args::explain(&COMMAND, Problem::TooMany, &mut text);
        // If standard error can't be written, there is nobody left to tell.
        let _ = write_all(STDERR, &text[..n]);
        return EXIT_USAGE;
    }
    list[count] = a;
    count += 1;
}
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="seg-arg-program-name"></a>
### SEG-ARG-PROGRAM-NAME: Call the program what the user types

**should** · check: review · standing: decision

`Command.program`, and the name at the start of every message, is the name that the user types: the name of the target.

**Why.** The usage line is there to be copied, and a name at the start of a message says which program of a pipeline
spoke. A few programs name themselves otherwise, with a prefix, a hyphen for an underscore, or one name in their own
messages and another in the parser's. The guide picks the target's name, since that is the file that gets run.
[Fuchsia](https://fuchsia.dev/fuchsia-src/development/api/cli_help#usage_syntax) and
[argparse](https://docs.python.org/3/library/argparse.html#prog) take the name from how the program was called. Here
it is a constant, so that the whole text can be tested. A program that is installed under another name then calls
itself by the old one.

**Do**

```rattle
program: b"wordcount",
help_hint: b"wordcount --help",
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). See also
[SEG-CRATE-PROGRAM-NAME](crates.md#seg-crate-program-name).

## Help and version

<a id="seg-arg-help"></a>
### SEG-ARG-HELP: Print the table's help for `-h, --help`

**must** · check: review · standing: practice

`-h, --help` is the first row, with `stops: true` and `repeats: true`. The program prints `args::help` of its table to
standard output and ends with 0. Help is made from the table and not written by hand.

**Why.** Help that was asked for is a result, so `wordcount --help | less` has to work. clap, Click and Cobra do the
same. All 33 programs have the row, and 32 make the text from the table. `stops` lets `--help` work on a line that
lacks something required. Nothing is read after it, so `repeats` changes nothing there, but all 33 rows are written
the same. `hello-rattle`, the example repository, prints its help to standard error, to keep standard output for its
greeting. The rule for programs is standard output, so don't copy that.
[argparse](https://docs.python.org/3/library/argparse.html#color) colors its help where the terminal allows it. Ours
is plain text: [SEG-CLI-NO-COLOR](programs.md#seg-cli-no-color).

**Do**

```rattle
if m.has(HELP) {
    let n = args::help(&COMMAND, &mut text);
    // Help that can't be written is nobody's loss.
    let _ = write_all(STDOUT, &text[..n]);
    return EXIT_SUCCESS;
}
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8); [clap, the source of its
exits](https://github.com/clap-rs/clap/blob/main/clap_builder/src/error/mod.rs) [[47]](../SOURCES.md#ref-47); [Click,
exceptions](https://github.com/pallets/click/blob/main/docs/exceptions.md) [[51]](../SOURCES.md#ref-51); [Cobra, user
guide](https://github.com/spf13/cobra/blob/main/site/content/user_guide.md) [[50]](../SOURCES.md#ref-50). Also in:
argparse ([add_help](https://docs.python.org/3/library/argparse.html#add-help),
[print_help](https://docs.python.org/3/library/argparse.html#argparse.ArgumentParser.print_help))
[[53]](../SOURCES.md#ref-53); [Fuchsia CLI guidelines, Mutually exclusive option
syntax](https://fuchsia.dev/fuchsia-src/development/api/cli_help#mutually_exclusive_option_syntax)
[[56]](../SOURCES.md#ref-56).

<a id="seg-arg-help-text"></a>
### SEG-ARG-HELP-TEXT: Write a help text as a lower-case fragment

**should** · check: review · standing: decision

A row's `help` is a fragment in lower case with no period at the end. Placeholders are in capitals (`FILE`, `NAME`,
`SECONDS`), and a default is written `(default 53)`. In a program with actions the text starts with the action it is
for. Keep it under about 70 characters.

**Why.** `args::help` puts the texts in a column at 26 and doesn't wrap them, so a long one breaks the column on most
terminals. None of 310 rows ends in a period. Defaults are written four ways: `(default 53)`, `(sha256 if not given)`,
`The default is 3`, and a bare value in parentheses. The guide picks the first, the most common, since it can be
searched for. [Fuchsia](https://fuchsia.dev/fuchsia-src/development/api/cli_help#general_layout_and_style) wraps help
at 80 columns. Since ours isn't wrapped, 70 characters after column 26 reach column 96, and only a text of up to 54
fits in 80. The rule keeps 70, which 109 of 245 rows already exceed (the DNS tools' rows aren't counted). Fuchsia also
writes a value as `<file>`, in [angle
brackets](https://fuchsia.dev/fuchsia-src/development/api/cli_help#argument_syntax). Capitals are argparse's form and
that of Google's documentation style, and a shell doesn't take them for a redirection.

**Do**

```rattle
help: b"how long to wait for each answer (default 3)"
help: b"with fill: the new file"
```

**Don't**

```rattle
// Accepted by the build, but a sentence among fragments, and a default in another form.
help: b"How long to wait for each answer. The default is 3."
```

**Exceptions.** A text that starts with a proper name keeps its capital.

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: Fuchsia CLI guidelines ([General layout and
style](https://fuchsia.dev/fuchsia-src/development/api/cli_help#general_layout_and_style),
[Options](https://fuchsia.dev/fuchsia-src/development/api/cli_help#options)) [[56]](../SOURCES.md#ref-56); argparse
([help](https://docs.python.org/3/library/argparse.html#help), [name or
flags](https://docs.python.org/3/library/argparse.html#name-or-flags)) [[53]](../SOURCES.md#ref-53); [Google
documentation style guide, Placeholder text](https://developers.google.com/style/placeholders#placeholder-text)
[[57]](../SOURCES.md#ref-57).

<a id="seg-arg-help-example"></a>
### SEG-ARG-HELP-EXAMPLE: Show one or two commands that can be copied

**should** · check: review · standing: decision

The `//!` text of a program with more than a few options has one or two whole commands that a reader can copy, each
with a few words on what it does.

**Why.** Most people learn a command from an example and look at the list of options later. Fuchsia ends its help with
such examples. `args::help` has no place for them, so the `//!` text is where they go, and the program's page on
segments.rs shows it. 6 of the 33 programs have a block of commands there. If `args::help` gets a place for examples,
they belong in both.

**Do**

```text
//!     ntpcheck                                        # three public servers
//!     ntpcheck --within 100 time.cloudflare.com       # stricter, and one server
```

**Sources.** [Fuchsia CLI guidelines, Examples](https://fuchsia.dev/fuchsia-src/development/api/cli_help#examples)
[[56]](../SOURCES.md#ref-56); segments-rs practice [[8]](../SOURCES.md#ref-8). See also
[SEG-CLI-DOC](programs.md#seg-cli-doc).

<a id="seg-arg-version"></a>
### SEG-ARG-VERSION: Leave `--version` out until versions mean something

**may** · check: review · standing: plan

No program has `--version` today, and every segment is at version 0.1.0. When versions mean something, the option is
`-V, --version`, with `stops: true`. It prints `NAME VERSION` to standard output and ends with 0.

**Why.** An option that always answers 0.1.0 tells nobody anything. The form is fixed now so that `-V` isn't taken for
something else. clap uses `-V`, Cobra `-v`; the guide takes clap's, because `-v` means verbose in many tools. Fuchsia
takes it for granted that
[`--version`](https://fuchsia.dev/fuchsia-src/development/api/cli_help#what_not_to_include_in_--help_output) exists,
so leaving it out is a stated departure. Its guidelines also want [letters in lower case
only](https://fuchsia.dev/fuchsia-src/development/api/cli#short-aliases). `-V` is a capital because the small letter
is the one that people type for verbose.

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8); [clap,
`Arg`](https://github.com/clap-rs/clap/blob/main/clap_builder/src/builder/arg.rs) [[47]](../SOURCES.md#ref-47);
[Cobra, `command.go`](https://github.com/spf13/cobra/blob/main/command.go) [[50]](../SOURCES.md#ref-50). Also in:
[argparse, action](https://docs.python.org/3/library/argparse.html#action) [[53]](../SOURCES.md#ref-53).

## Names

<a id="seg-arg-long-names"></a>
### SEG-ARG-LONG-NAMES: Give every option a long name

**should** · check: review · standing: decision

Every option has a name of `--` and lower-case words joined by `-`, such as `--dry-run` or `--password-file`. A short
letter is an extra, and comes first in `names`.

**Why.** A long name can be read in a script by somebody who doesn't know the program, and a typo in it gets a
suggestion, which a letter never does. Of 310 rows, 159 have both, 77 only a long name and 31 only a letter. The other
43 are the `+name`, `@` and `-name` forms of the DNS tools. The guide asks for the long one, and kubectl's conventions
keep letters for the options used most. Google's style guide for Go puts
[underscores](https://google.github.io/styleguide/go/decisions#flags) between the words of an option. kubectl's
conventions and Fuchsia have hyphens, and so do all our programs.

**Do**

```rattle
names: &[b"-n", b"--dry-run"]
names: &[b"--password-file"]
```

**Don't**

```rattle
// Accepted by the build. In a script, nobody can tell what -e is.
names: &[b"-e"]
```

**Exceptions.** Programs that stand in for a known tool: see [SEG-CLI-LOOKALIKES](programs.md#seg-cli-lookalikes).

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8); [kubectl
conventions](https://github.com/kubernetes/community/blob/main/contributors/devel/sig-cli/kubectl-conventions.md)
[[55]](../SOURCES.md#ref-55). Also in: Fuchsia CLI guidelines
([Options](https://fuchsia.dev/fuchsia-src/development/api/cli#options), [Short
aliases](https://fuchsia.dev/fuchsia-src/development/api/cli#short-aliases), [Usage
syntax](https://fuchsia.dev/fuchsia-src/development/api/cli_help#usage_syntax)) [[56]](../SOURCES.md#ref-56).

<a id="seg-arg-name-shape"></a>
### SEG-ARG-NAME-SHAPE: Start a long name with a letter, and make it a word

**should** · check: review · standing: practice

A long name has at least three letters, starts with a letter, and is made of whole words. A number is a value and
never a name: write `--repeat 5` and not `-5`.

**Why.** A name of one or two letters says as little as a short letter does, and `-5` can be read as a number below
zero. Fuchsia's guidelines set both limits. Of 233 long names, outside the programs that stand in for a known tool, 6
have two letters, such as `--to` and `--as`, and none starts with a digit. Three programs have a digit as a short
letter. For words, the sources differ: Fuchsia wants them whole, and
[AIP-140](https://google.aip.dev/140#abbreviations) prefers short forms that every developer knows, such as `config`
and `info`. The guide takes whole words, since many who type a command aren't developers, and keeps the short forms
that people know better than the long ones, such as `id`, `pin` and `dpi`.

**Do**

```text
--samples 4    --certificate FILE    --key-id ID
```

**Don't**

```text
-4    --cert-cfg FILE
```

**Exceptions.** Programs that stand in for a known tool, such as `dig -4`: see
[SEG-CLI-LOOKALIKES](programs.md#seg-cli-lookalikes). A published name stays
([SEG-ARG-DEFAULTS-STAY](#seg-arg-defaults-stay)).

**Sources.** Fuchsia CLI guidelines ([Options](https://fuchsia.dev/fuchsia-src/development/api/cli#options),
[Brevity](https://fuchsia.dev/fuchsia-src/development/api/cli#brevity)) [[56]](../SOURCES.md#ref-56); segments-rs
practice [[8]](../SOURCES.md#ref-8). See also [NAME-WORDS](../guide/04-names.md#name-words).

<a id="seg-arg-standard-names"></a>
### SEG-ARG-STANDARD-NAMES: Use the same name for the same thing

**should** · check: review · standing: decision

An option that does one of these things has the name in this table, and its letter keeps that meaning in every
program. A new option that isn't in the table has only a long name.

| Option | Meaning | Today |
|---|---|---|
| `-h, --help` | Show the help | 33 of 33 |
| `-o, --out FILE` | Where to write. A file that is there is never replaced | `--out` in 5, `--output` in 1, only `-o` in 2 |
| `-n, --dry-run` | Say what would be done, and do nothing | `--dry-run` in 2, `--check` in 2. `-n` has ten meanings |
| `-q, --quiet` | Write only what is wrong | `--quiet` in 1. Elsewhere only `-q` |
| `-j, --json` | The report as one JSON object on standard output | `--json` in 5, with `-j` in 3 of them. Also `--format json` and `--output-format json`, 1 each |
| `-f, --format NAME` | The form of the data, with `Check::OneOf` | 2. `-f` also means full, fixed, from and more |
| `-t, --timeout SECONDS` | How long to wait | `--timeout` in 3, with `-t` in 2 of them. `-t` has about ten meanings |
| `--root FILE` | Certificates to trust | 4. In 1 it is a server's address |
| `--key FILE` | A private key's file. Any other key says what it is, as in `--public-key` | `--key` in 6, but a private key's file in only 2 |
| `--X-file FILE` | The secret X is the file's first line | `--password-file` in 5, `--pin-file` and `--token-file` in 1 each |
| `--X-fd N` | X is read from this open descriptor | `--pin-fd` in 3, `--token-fd` in 1 |
| `--X-env NAME` | X is in the environment variable NAME | `--token-env` in 1 |

**Why.** People carry a letter from one program to the next, and `-n` that prints nothing in one and deletes in
another is a trap. Outside conventions don't settle it: `-o` is an output file in `sort` and a format in kubectl. So
the guide takes the house's most common name for each, and fixes it.
[Fuchsia](https://fuchsia.dev/fuchsia-src/development/api/cli#short-aliases) discourages letters altogether, but for a
few that experts use often. The table is such a list of a few, and it meets the reason for the advice, which is that a
letter can mean anything. Google's AIPs name a trial run [`validate_only`](https://google.aip.dev/163#guidance).
`--dry-run` is what people type, and one name on the command line and in the structured form matters more.

**Do**

```rattle
Opt { names: &[b"-n", b"--dry-run"], takes: Takes::Nothing, check: Check::Any, required: false, repeats: true, stops: false, help: b"say what would be done, and do nothing" },
```

**Exceptions.** Programs that stand in for a known tool: see [SEG-CLI-LOOKALIKES](programs.md#seg-cli-lookalikes).

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8); [kubectl
conventions](https://github.com/kubernetes/community/blob/main/contributors/devel/sig-cli/kubectl-conventions.md)
[[55]](../SOURCES.md#ref-55); [BSD manual pages,
sort(1)](https://github.com/openbsd/src/blob/master/usr.bin/sort/sort.1) [[54]](../SOURCES.md#ref-54). Also in:
Fuchsia CLI guidelines ([Short aliases](https://fuchsia.dev/fuchsia-src/development/api/cli#short-aliases), [ffx
subtool design considerations](https://fuchsia.dev/fuchsia-src/development/api/cli#ffx_subtool_design_considerations))
[[56]](../SOURCES.md#ref-56); [Google AIPs, AIP-140: Uniformity](https://google.aip.dev/140#uniformity)
[[61]](../SOURCES.md#ref-61).

<a id="seg-arg-harmful-is-long"></a>
### SEG-ARG-HARMFUL-IS-LONG: Give what can't be undone only a long name

**should** · check: review · standing: practice

An option or action that deletes, replaces, or does something else that can't be undone has only a long name, and
never a letter.

**Why.** A letter is one slip of a finger from its neighbor, and nobody who reads a script notices it. A word has to
be meant. Fuchsia's guidelines give the same reason. The programs do this already, as far as the survey found:
`--delete`, `--overwrite`, `--last-try` (a wrong PIN then locks the token) and `--unchecked` have no letter.

**Do**

```rattle
Opt { names: &[b"--delete"], takes: Takes::Nothing, check: Check::Any, required: false, repeats: true, stops: false, help: b"delete what is only in DST" },
```

**Don't**

```rattle
// Accepted by the build. `-d` for `-s` then costs a folder.
names: &[b"-d", b"--delete"]
```

**Sources.** [Fuchsia CLI guidelines, Short
aliases](https://fuchsia.dev/fuchsia-src/development/api/cli#short-aliases) [[56]](../SOURCES.md#ref-56); segments-rs
practice [[8]](../SOURCES.md#ref-8). See also [SEG-CLI-NEVER-OVERWRITE](programs.md#seg-cli-never-overwrite).

<a id="seg-arg-forms"></a>
### SEG-ARG-FORMS: Show options as `--name VALUE`

**should** · check: review · standing: practice

Documents and examples write an option as `--name VALUE`. The other forms that the parser reads are in
[the table above](#what-the-user-may-type). Don't promise that a value starting with `-` is refused, because it isn't.

**Why.** One form is easier to learn, and this one works for a file name that the shell completes. The parser also
takes `--name=VALUE`, `-n VALUE`, `-nVALUE`, `-n=VALUE`, options after operands, `--` and `-`. It refuses bundled
flags (`-ab`), abbreviated names and another case. clap, Click and docopt read `-ab` as two flags, so say that ours
doesn't where a reader may expect it. A value may start with `-`, so `--port --help` takes `--help` as the port.
argparse also joins [letters after one dash](https://docs.python.org/3/library/argparse.html#option-value-syntax), and
it takes [any clear start of a long
name](https://docs.python.org/3/library/argparse.html#argument-abbreviations-prefix-matching) for the whole. Fuchsia
refuses joined flags, as we do. A shortened name breaks in an old script on the day when a new option starts with the
same letters.

**Do**

```console
$ wordcount --least 4 notes.txt
$ wordcount --least 4 -- -notes.txt
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8); [clap, tutorial on
options](https://github.com/clap-rs/clap/blob/main/examples/tutorial_derive/03_02_option.md)
[[47]](../SOURCES.md#ref-47); [Click, options](https://github.com/pallets/click/blob/main/docs/options.md)
[[51]](../SOURCES.md#ref-51); [docopt, README](https://github.com/docopt/docopt/blob/master/README.rst)
[[52]](../SOURCES.md#ref-52). Also in: Fuchsia CLI guidelines ([What not to include in --help
output](https://fuchsia.dev/fuchsia-src/development/api/cli_help#what_not_to_include_in_--help_output),
[Switches](https://fuchsia.dev/fuchsia-src/development/api/cli#switches),
[Options](https://fuchsia.dev/fuchsia-src/development/api/cli#options)) [[56]](../SOURCES.md#ref-56); argparse
([Option value syntax](https://docs.python.org/3/library/argparse.html#option-value-syntax), [Arguments containing
-](https://docs.python.org/3/library/argparse.html#arguments-containing)) [[53]](../SOURCES.md#ref-53).

## Options, flags and operands

<a id="seg-arg-no-required-option"></a>
### SEG-ARG-NO-REQUIRED-OPTION: Make what is always needed an operand

**should** · check: review · standing: decision

What a program can't work without is an operand. Set `required: true` on an option only where a bare word would leave
open which value it is.

**Why.** People expect an option to be optional, as the documentation of argparse says, and `[OPTIONS]` in the usage
line says so too. Fuchsia's guidelines pull the other way: they prefer [named
options](https://fuchsia.dev/fuchsia-src/development/api/cli#positional_arguments), and at most one operand. The guide
takes operands for the thing that is worked on, since `wordcount notes.txt` is what everybody tries first, and it
takes names for all else. 27 of the 33 programs have no required option, and the other 6 have 9 between them.

**Do**

```text
Usage: wordcount [OPTIONS] FILE
```

**Don't**

```text
Usage: wordcount --file FILE [OPTIONS]
```

**Exceptions.** A second value that is always needed and is another kind of thing, such as the key that a file is
signed with: `sign --key FILE DOCUMENT`.

**Sources.** [argparse, required](https://docs.python.org/3/library/argparse.html#required)
[[53]](../SOURCES.md#ref-53); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: [docopt,
README](https://github.com/docopt/docopt/blob/master/README.rst) [[52]](../SOURCES.md#ref-52).

<a id="seg-arg-operands-alike"></a>
### SEG-ARG-OPERANDS-ALIKE: Take operands of one kind, or a pair with a known order

**should** · check: review · standing: decision

All operands are of one kind, such as files, or they are a pair whose order everybody knows, such as `FROM` and `TO`.
Any other value gets an option with a name.

**Why.** An operand has no name on the command line, so only its place says what it is. With three kinds of thing in a
row, people swap two of them and the program finds out late or not at all. Fuchsia's guidelines allow an order with a
meaning only where it is obvious. Today 11 of the 33 programs take operands of more than one kind, a leading action
not counted, and 4 of those stand in for a known tool.

**Do**

```text
Usage: seg_rsync [OPTIONS] SRC DST
```

**Don't**

```text
Usage: wordcount [OPTIONS] FILE LANGUAGE LEAST
```

**Exceptions.** An action comes before the operands. The thing that is worked on may come first and files that go with
it after, as in `verify SIGNATURE [FILE]...`, if the help says so.

**Sources.** [Fuchsia CLI guidelines, Positional
arguments](https://fuchsia.dev/fuchsia-src/development/api/cli#positional_arguments) [[56]](../SOURCES.md#ref-56);
segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="seg-arg-flag-off"></a>
### SEG-ARG-FLAG-OFF: Let a flag turn something on

**should** · check: review · standing: practice

A flag turns something on, and a flag that isn't given means off. To turn off what is on by default, name the flag
`--no-X`. Don't take `--X=false`, and don't name a flag for the absence of something.

**Why.** The reader of a command then knows that whatever isn't on the line isn't in force. The parser refuses a value
for a flag, so `--X=false` can't work anyway. Fuchsia and argparse have the same opposite, the name after `no-`. All
53 flags besides `--help`, in the programs that don't stand in for another, are off when they aren't given, but for
one that names what its program always does. Two programs have `--no-time`, for a time that is otherwise written.

**Do**

```rattle
Opt { names: &[b"--no-time"], takes: Takes::Nothing, check: Check::Any, required: false, repeats: true, stops: false, help: b"don't say when it was signed" },
```

**Don't**

```text
--time=false    --untimed
```

**Exceptions.** Where the default depends on something else, a flag can't say both. Take a value then, with
`Check::OneOf(&[b"yes", b"no"])`, and say in the help what happens without it.

**Sources.** [Fuchsia CLI guidelines, Switches](https://fuchsia.dev/fuchsia-src/development/api/cli#switches)
[[56]](../SOURCES.md#ref-56); [argparse,
BooleanOptionalAction](https://docs.python.org/3/library/argparse.html#argparse.BooleanOptionalAction)
[[53]](../SOURCES.md#ref-53); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: [Click,
options](https://github.com/pallets/click/blob/main/docs/options.md) [[51]](../SOURCES.md#ref-51).

<a id="seg-arg-units"></a>
### SEG-ARG-UNITS: Show the unit of a quantity

**should** · check: review · standing: practice

An option for a time or a size shows its unit as the placeholder, such as `--timeout SECONDS`. In the structured form
the field has the unit at the end of its name, as in `timeout_seconds`.

**Why.** `--timeout N` leaves a reader to guess between seconds and milliseconds, and both guesses run. The
placeholder stands in the help and in the message for a missing value. A field has no placeholder, so its name has to
say it, as AIP-141 asks. This makes an exception to the rule that a field is named as its option. Of 13 options for a
time or a size, 11 show the unit. AIP-142 ends milliseconds in `_millis`; the guide has `_ms` in both places, as
[NAME-UNITS](../guide/04-names.md#name-units) does.

**Do**

```text
--timeout SECONDS         timeout_seconds
--within MILLISECONDS     within_ms
```

**Don't**

```text
--timeout N
```

**Sources.** Google AIPs ([AIP-141: Guidance](https://google.aip.dev/141#guidance), [AIP-142:
Compatibility](https://google.aip.dev/142#compatibility)) [[61]](../SOURCES.md#ref-61); segments-rs practice
[[8]](../SOURCES.md#ref-8). See also [NAME-UNITS](../guide/04-names.md#name-units).

## Checks

<a id="seg-arg-checks-in-table"></a>
### SEG-ARG-CHECKS-IN-TABLE: Check a value in its row

**should** · check: review · standing: decision

Put a value's check in its row: `Check::Number { least, most }`, `Check::OneOf(..)`, `HostName`, `Ipv4`, `Ipv6` or
`Address`. For a check of your own, use `Check::Custom(tag)` with an `impl Validate`. Don't take `Check::Any` and check
by hand after `parse`.

**Why.** A check in the table gives a message in the parser's form, with the value, the option, what is allowed and the
usage line. Three programs check numbers by hand after `Check::Any`, and their messages have another form and no usage
line.

**Do**

```rattle
const SEPARATOR: u16 = 1;

#[derive(Clone, Copy, Drop)]
struct Checks;

impl Validate for Checks {
    fn check(&self, tag: u16, value: &[u8]) -> Result<(), Reason> {
        if tag == SEPARATOR && value.len() == 1 {
            Ok(())
        } else {
            Err(Reason::Says(b"it must be one character"))
        }
    }
}
```

The row has `check: Check::Custom(SEPARATOR)`, and the call is `args::parse(&COMMAND, given, &Checks)`. A wrong value
then gives:

```text
wordcount: invalid value 'ab' for '--separator': it must be one character
Usage: wordcount [OPTIONS] FILE
Try 'wordcount --help' for more information.
```

**Exceptions.** `Check::Any` is right for a path, and for text that has no wrong values.

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: argparse
([choices](https://docs.python.org/3/library/argparse.html#choices),
[type](https://docs.python.org/3/library/argparse.html#type)) [[53]](../SOURCES.md#ref-53).

<a id="seg-arg-after-parse"></a>
### SEG-ARG-AFTER-PARSE: Know what `parse` proves and what it only tests

**must** · check: review · standing: practice

Don't rely by proof on what `parse` only tests. The code after it still handles the `None` of `positional`, `value` and
`args::number`.

- **Proved:** which argument is an option, which is its value and which is an operand is what `specs.read` says of the
  line. A problem that `parse` reports is true of the arguments.
- **Tested and not proved,** the code's own list of four: that each value was checked, that an option that doesn't repeat
  was given once, that nothing required is missing, and which positional a word went to.

**Why.** The contract gives a caller no fact such as "`FILE` is there", so no proof can use one. Handling `None` costs
a line. An `unwrap` there would be a goal that can't be closed.

**Do**

```rattle
let Some(path) = m.positional(FILE) else { return EXIT_USAGE };
let least = match m.value(LEAST) {
    Some(digits) => match args::number(digits) {
        Some(n) => n,
        None => return EXIT_USAGE,
    },
    None => SHORTEST_WORD,
};
```

**Don't**

```rattle
// Refused by the build under #![never_panics]: nothing proves that the value is there.
let path = m.positional(FILE).unwrap();
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="seg-arg-oneof-case"></a>
### SEG-ARG-ONEOF-CASE: Compare a `OneOf` word without its case

**must** · check: review · standing: decision

`Check::OneOf` accepts a word in any case and hands it over as typed. Compare it with `eq_ignore_ascii_case`, or take
its place in the list from `args::choice`, which ignores case too. Never compare it with `==` or by its first letter.

**Why.** `--unit LINES` passes the check, and `word == b"lines"` is then false, so the program quietly does something
else. Four ways are in use: `eq_ignore_ascii_case`, the first letter with `| 0x20`, the first letter in both cases,
and a plain `==`. The two that look at a first letter break when a second word starts with it. The guide picks the
only one that stays right when the list grows.

**Do**

```rattle
let is_lines = match m.value(UNIT) {
    Some(word) => word.eq_ignore_ascii_case(b"lines"),
    None => false,
};
```

**Don't**

```rattle
// Accepted by the build, and wrong for --unit LINES.
Some(word) => word == b"lines",
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="seg-arg-between-options"></a>
### SEG-ARG-BETWEEN-OPTIONS: Check rules between options right after `parse`

**should** · check: review · standing: practice

A rule between options, such as "`--keys` needs `--store`", is checked right after `parse` and before any file is
opened. Breaking it is a wrong command line: the complaint names both options, and the status is 2.

**Why.** The table describes one option at a time, so it can't say this. A user who learns of it only after a file was
read, or after a password was asked for, has lost that work.

**Do**

```rattle
if m.has(LEAST) && is_lines {
    complain(b"--least is for words; leave it out with --unit lines", b"");
    return EXIT_USAGE;
}
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: [argparse, Mutual
exclusion](https://docs.python.org/3/library/argparse.html#mutual-exclusion) [[53]](../SOURCES.md#ref-53); [Fuchsia
CLI guidelines, State requirements](https://fuchsia.dev/fuchsia-src/development/api/cli#state_requirements)
[[56]](../SOURCES.md#ref-56).

<a id="seg-arg-exclusive-in-help"></a>
### SEG-ARG-EXCLUSIVE-IN-HELP: Say in the help which options exclude each other

**should** · check: review · standing: decision

If an option can't stand with another, or needs another, its help text says so: `(not with --store)`, `with --store:
..`. Every rule that the program checks right after `parse` can be found in the help.

**Why.** Fuchsia, argparse and Google's documentation style show it in the usage line, with a bar between the two.
Ours shows only `[OPTIONS]`, so the row's own text is the one place for it. Otherwise people learn of the rule by
breaking it. The half about needing is common, as in `with --store: whose signatures count`. The other half is
missing: four programs refuse two options that both say whom to trust, and none of their help texts says so.

**Do**

```text
help: b"another trust bundle than the one in this program (not with --store)"
```

**Sources.** [Fuchsia CLI guidelines, Mutually exclusive option
syntax](https://fuchsia.dev/fuchsia-src/development/api/cli_help#mutually_exclusive_option_syntax)
[[56]](../SOURCES.md#ref-56); [argparse, tutorial: Conflicting
options](https://docs.python.org/3/howto/argparse.html#conflicting-options) [[53]](../SOURCES.md#ref-53); [Google
documentation style guide, Mutually exclusive
arguments](https://developers.google.com/style/code-syntax#set-of-two-arguments) [[57]](../SOURCES.md#ref-57). See
also [SEG-ARG-BETWEEN-OPTIONS](#seg-arg-between-options).

<a id="seg-arg-implies"></a>
### SEG-ARG-IMPLIES: Say when an option switches on another

**may** · check: review · standing: decision

An option may switch on another. Its help text then says so, as in `implies --verbose`, and giving both isn't an
error.

**Why.** Somebody who types both has asked for nothing that contradicts itself, so a refusal would only get in the
way. But if the help is silent, the second effect looks like a fault. Fuchsia's help page asks for the same. No help
text says "implies" today, though in `seg_rsync` a dry run also shows what `--verbose` shows.

**Do**

```text
help: b"show what would change, and change nothing (implies --verbose)"
```

**Sources.** [Fuchsia CLI guidelines, Grouping (implied)
options](https://fuchsia.dev/fuchsia-src/development/api/cli_help#grouping_implied_options)
[[56]](../SOURCES.md#ref-56).

<a id="seg-arg-repeats"></a>
### SEG-ARG-REPEATS: Read every value of an option that repeats

**must** · check: review · standing: practice

An option given twice is refused unless its row has `repeats: true`. Where it repeats, read every value with `times`
and `get`: `value` gives only the last.

**Why.** Refusing a second use catches a line that was edited and has the option twice, as clap does. An option that
repeats and is read with `value` drops what the user typed first, without a word.

**Do**

```rattle
for k in 0..m.len() {
    let Some(found) = m.get(k) else { break };
    if let Slot::Option(EXCLUDE) = found.slot {
        if excluded.try_push(found.value).is_err() {
            complain(b"out of memory", b"");
            return EXIT_FAILURE;
        }
    }
}
```

`m.times(Slot::Option(EXCLUDE))` says how many there are. `get` counts over everything that was read, options and
operands, in the order given.

**Exceptions.** A flag may have `repeats: true` and be read with `has`, since a second one says nothing new.

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8); [clap, tutorial on
flags](https://github.com/clap-rs/clap/blob/main/examples/tutorial_derive/03_01_flag_bool.md)
[[47]](../SOURCES.md#ref-47). Also in: [argparse, action](https://docs.python.org/3/library/argparse.html#action)
[[53]](../SOURCES.md#ref-53); [Google documentation style guide, Identify the error's
cause](https://developers.google.com/tech-writing/error-messages/identify-the-cause) [[57]](../SOURCES.md#ref-57).

## Actions

<a id="seg-arg-actions"></a>
### SEG-ARG-ACTIONS: Give actions with their own options a `Verbs` table

**should** · check: review · standing: decision

A program whose actions have different options declares a `Verbs` table. A small program whose actions share all
options may take the action as a first positional named `COMMAND`, with `Check::OneOf`.

**Why.** With `Verbs`, each verb has its own options, help and usage line, so an option of another verb is simply
unknown. With a positional, all options share one table and the program has to refuse the wrong ones by hand. Eight
programs use a positional, named `ACTION` in four and `COMMAND` in four, and one uses `Verbs`. The guide picks `Verbs`
where options differ because the parser then does the refusing. A verb comes first, and is written exactly as
declared. [Fuchsia](https://fuchsia.dev/fuchsia-src/development/api/cli_help#commands) also asks for a `help` command,
so that `tool help grind` works. Here `VERB --help` is the form, and one program has `help` as an action too.

**Do**

```rattle
const VERBS: Verbs = Verbs {
    program: b"wordcount",
    summary: b"Counts words, and compares counts.",
    verbs: &[
        Verb { name: b"count", command: Command { program: b"wordcount count", summary: b"says how many words a file has", options: COUNTING, positionals: ONE_FILE, help_hint: b"wordcount count --help" } },
        Verb { name: b"compare", command: Command { program: b"wordcount compare", summary: b"says which of two files has more", options: COMPARING, positionals: TWO_FILES, help_hint: b"wordcount compare --help" } },
    ],
    help_hint: b"wordcount VERB --help",
};
```

`args::verb` picks the verb, and `parse` reads the rest against that verb's command:

```rattle
let (verb, given) = match args::verb(&VERBS, given) {
    Picked::Verb(verb) => (verb, given.get(1..).unwrap_or(&[])),
    problem => {
        let n = args::explain_verb(&VERBS, problem, &mut text);
        // If standard error can't be written, there is nobody left to tell.
        let _ = write_all(STDERR, &text[..n]);
        return EXIT_USAGE;
    }
};
```

`wordcount --help` with no verb is `Picked::Missing`, so check for it first, and print `args::help_verbs`.

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8); [Cobra, user
guide](https://github.com/spf13/cobra/blob/main/site/content/user_guide.md) [[50]](../SOURCES.md#ref-50). Also in:
[argparse, Subcommands](https://docs.python.org/3/library/argparse.html#subcommands) [[53]](../SOURCES.md#ref-53).

<a id="seg-arg-verb-pairs"></a>
### SEG-ARG-VERB-PAIRS: Name actions by verbs, and opposites by their usual pair

**should** · check: review · standing: decision

Name an action by a verb in the imperative, and its opposite by the usual partner: add and remove, start and stop,
create and delete, enable and disable. Don't mix two pairs, as in add and delete.

**Why.** Somebody who knows one of a pair guesses the other, in this program and in the next. Fuchsia's guidelines ask
for the same few verbs in every tool. The pairs here are whole: `add` and `remove`, `encode` and `decode`, `seal` and
`open`. But several actions are nouns for what is shown, such as `jobs`, `status` and `fields`. The guide picks verbs
for new ones, since `status` doesn't say whether it is read or set.

**Do**

```text
seg add rsa
seg remove rsa
```

**Don't**

```text
seg add rsa
seg delete rsa
```

**Exceptions.** A published action keeps its name.

**Sources.** Fuchsia CLI guidelines ([Consistency](https://fuchsia.dev/fuchsia-src/development/api/cli#consistency),
[Actions](https://fuchsia.dev/fuchsia-src/development/api/cli#actions),
[Naming](https://fuchsia.dev/fuchsia-src/development/api/cli#naming)) [[56]](../SOURCES.md#ref-56); segments-rs
practice [[8]](../SOURCES.md#ref-8).

## What a program does with them

<a id="seg-arg-order-of-work"></a>
### SEG-ARG-ORDER-OF-WORK: Check the cheap things first

**should** · check: review · standing: practice

Do the things that can fail in this order: the command line, then files, then secrets, then the network or a token.

**Why.** A wrong option then never costs a connection, a try at a token's PIN, or a file half written. Each step is
harder to take back than the one before.

**Do**

```text
1. args::parse, and the rules between options   -> status 2
2. read the files that the command line names   -> status 1
3. read the password or PIN
4. connect, or log in to the token
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: [argparse, FileType
objects](https://docs.python.org/3/library/argparse.html#filetype-objects) [[53]](../SOURCES.md#ref-53); [Google
documentation style guide, Raise errors
immediately](https://developers.google.com/tech-writing/error-messages/error-handling#raise_errors_immediately)
[[57]](../SOURCES.md#ref-57).

<a id="seg-arg-stdin"></a>
### SEG-ARG-STDIN: Take `-` as standard input, for one thing only

**should** · check: review · standing: practice

The operand `-` is standard input, read through `files::read_input`. Only one thing may come from standard input in one
run, and the program refuses a second.

**Why.** Standard input can be read once, so a second `-` would be an empty file and the program would give an answer
about nothing. `shares_no_input` in the crate `signing` is the model: it counts the operands and options that name `-`,
and a descriptor option with 0.

**Do**

```rattle
pub fn shares_no_input(program: &[u8], m: &Matches, options: &[usize], descriptor: usize) -> bool
    always io { ⊤ }
    spec { λ run. limited_to (λ _ _ _ _ _. specs.allowed) this-clauses run }
```

```text
sign: only one thing can come from standard input, and here it is wanted for several
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8); [BSD manual pages,
cat(1)](https://github.com/openbsd/src/blob/master/bin/cat/cat.1) [[54]](../SOURCES.md#ref-54); [docopt,
README](https://github.com/docopt/docopt/blob/master/README.rst) [[52]](../SOURCES.md#ref-52). Also in: [argparse,
FileType objects](https://docs.python.org/3/library/argparse.html#filetype-objects) [[53]](../SOURCES.md#ref-53).

<a id="seg-arg-no-environment"></a>
### SEG-ARG-NO-ENVIRONMENT: Take no settings from the environment

**should** · check: review · standing: practice

A program has no environment variable for its settings. What it does is on its command line.

**Why.** A command line can be copied into a report and run again with the same result. A variable set in a profile
long ago can't be seen there. Only 2 of the 33 read a variable at all: one for another tool's socket, and one that the
user names on the command line. Click and clap can fill an option from the environment, and `args` can't. Fuchsia is
of two minds. Its guidelines warn against settings from the environment, and its help page allows [a default from a
variable](https://fuchsia.dev/fuchsia-src/development/api/cli_help#options) that the help names. The guide keeps to
the first.

**Exceptions.** `--X-env NAME`, where the user names the variable that holds a secret:
[SEG-CLI-SECRETS](programs.md#seg-cli-secrets).

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8); [Click,
options](https://github.com/pallets/click/blob/main/docs/options.md) [[51]](../SOURCES.md#ref-51); [clap,
`Arg`](https://github.com/clap-rs/clap/blob/main/clap_builder/src/builder/arg.rs) [[47]](../SOURCES.md#ref-47). Also
in: [Fuchsia CLI guidelines, Reading
information](https://fuchsia.dev/fuchsia-src/development/api/cli#reading_information) [[56]](../SOURCES.md#ref-56);
SEI CERT
([ENV02-J](https://cmu-sei.github.io/secure-coding-standards/sei-cert-oracle-coding-standard-for-java/rules/runtime-environment-env/env02-j))
[[23]](../SOURCES.md#ref-23).

<a id="seg-arg-daemons"></a>
### SEG-ARG-DAEMONS: Let a service take no options

**may** · check: review · standing: practice

A service that the system manager starts may take no options at all. Its sockets and keys are open descriptors, and its
folder is the working directory.

**Why.** The manager opens the sockets and files, so the service needs no right to open them, and its allowlist can
leave those calls out. `ntsked` and `timed` are built so.

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="seg-arg-tested-in-the-library"></a>
### SEG-ARG-TESTED-IN-THE-LIBRARY: Leave the parser's tests to the parser

**should** · check: review · standing: practice

Don't test again in a program how arguments are read. Test what the program decides from them:
[SEG-CLI-DECIDE](programs.md#seg-cli-decide).

**Why.** `args` has those tests: some by hand, and some with expected results from Python's `argparse`, `getopt` and
`ipaddress`, run as separate programs. `args_test` runs them all. What no test of `args` can see is a wrong index, a
rule between options or a wrong status.

**Do**

```sh
bazel test //cli/args:args_test
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8).

## Changing a published command line

<a id="seg-arg-defaults-stay"></a>
### SEG-ARG-DEFAULTS-STAY: Keep defaults, and add nothing required

**must** · check: review · standing: decision

In a published program, changing an option's default, adding a required option or operand, and narrowing a check are
breaking changes, as renaming an option is. Ask the owner first. A new option's default is what the program did before
it.

**Why.** A script that worked yesterday then does something else today, and with a changed default nobody gets a
message. AIP-180 counts both among the changes that break callers. An option's name, default and check are the
interface of a program as `pub` items are that of a library, so [SEG-CRATE-LIVE](crates.md#seg-crate-live) holds for
them.

**Do**

```text
Add --sort, and without it leave the lines in the order that they have now.
```

**Don't**

```text
Change the default of --timeout from 3 to 10, because 3 was too short on one network.
```

**Sources.** Google AIPs ([AIP-180: Default values must not
change](https://google.aip.dev/180#default-values-must-not-change), [AIP-180: Adding
components](https://google.aip.dev/180#adding-components)) [[61]](../SOURCES.md#ref-61). See also
[SEG-CRATE-LIVE](crates.md#seg-crate-live), [API-BREAKING](../guide/06-api.md#api-breaking).

<a id="seg-arg-deprecated"></a>
### SEG-ARG-DEPRECATED: Warn before an option goes

**should** · check: review · standing: plan

An option that is to go keeps working for at least one release. Its use prints a warning to standard error that names
the replacement, and its help text says the same.

**Why.** The owner of a script learns of the change from the script's own output, while it still works. argparse has
such a warning built in, and AIP-185 recommends 180 days between the warning and the end for a beta. One release is
the least here, and the owner may set more. No option has been taken away yet, so nothing does this today. pflag also
hides the option from the help. `args::help` shows every row, so ours says it there.

**Do**

```text
wordcount: warning: --min is going away; use --least
```

**Sources.** [argparse, deprecated](https://docs.python.org/3/library/argparse.html#deprecated)
[[53]](../SOURCES.md#ref-53); [Google AIPs, AIP-185: Deprecating API
functionality](https://google.aip.dev/185#deprecating-api-functionality) [[61]](../SOURCES.md#ref-61). Also in:
[Cobra, README of pflag](https://github.com/spf13/pflag/blob/master/README.md) [[50]](../SOURCES.md#ref-50).

## The structured form

<a id="seg-arg-structured"></a>
### SEG-ARG-STRUCTURED: Keep to the fixed names if you adopt the structured form

**may** · check: review · standing: plan

A program may one day take the same arguments as a protobuf message, the question, and give its result as another, the
answer. A plan and library code exist (`args::wire`, `args::qna`, `args::peel`), and no program uses them yet. One that
does keeps to the names and numbers below.

**Why.** A program that calls another one shouldn't have to build a command line and take apart text. The names are
fixed before the first use because they are hard to change after it. [AIP-141](https://google.aip.dev/141#guidance)
keeps unsigned types out of messages, since many languages handle them badly. Ours are unsigned all the same: a count
or a version is never negative, and the parser's own numbers are `u64`. A caller in Java sees a value from 2^63 up as
a negative one.

These flags take a path:

| Flag | What it names |
|---|---|
| `--input-proto=`, `--input-prototxt=`, `--input-json=` | The question, as binary protobuf, protobuf text or JSON. At most one |
| `--output-answer-proto=`, `--output-answer-prototxt=`, `--output-answer-json=` | Where the answer goes, in that form |

`--output-answer-type=` names the answer's message type, and `--output-answer-version=` its version. Only the three
input flags have code behind them today, in `args::input_wire`.

Every question and every answer has three fields:

| Number | Name | Type |
|---|---|---|
| 42041 | `qed_version` | `uint64` |
| 42042 | `qed_message` | `string`, the message's full name |
| 42043 | `qed_status` | `repeated RpcStatus`: a code of gRPC's and a message |

- Arguments take low field numbers. The generator refuses 42041 to 42043 and the three `qed_` names. Use no other name
  that starts with `qed_`, since the plan keeps them all.
- The option `--dry-run` is the field `dry_run`, and `dryRun` in JSON. Two kinds of option have a longer name as a field:
  a quantity ends in its unit ([SEG-ARG-UNITS](#seg-arg-units)), and one that repeats is plural
  ([SEG-ARG-FIELD-NAMES](#seg-arg-field-names)).
- Once a program takes JSON or text, its option names are a published format, and renaming one is a breaking change.
- A field number is never used again, even after its option is gone.

**Do**

```proto
message WordcountArgs {
  // Not given means 1, so 0 has to look different.
  optional uint64 least = 1;
  // A path is any bytes, and a string would have to be UTF-8.
  bytes file = 2;
  uint64 qed_version = 42041;
  string qed_message = 42042;
  repeated segments.rs.cli.v1.RpcStatus qed_status = 42043;
}
```

These points are open, and the first program to adopt the form has to settle them: what an input flag means after
`--`, what happens when an option is given both in the question and on the command line, and how the new names live
beside the `--input` options that the HTTP tool already has for what to send.

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8); Protocol Buffers ([style
guide](https://github.com/protocolbuffers/protocolbuffers.github.io/blob/main/content/programming-guides/style.md),
[ProtoJSON
format](https://github.com/protocolbuffers/protocolbuffers.github.io/blob/main/content/programming-guides/json.md))
[[60]](../SOURCES.md#ref-60); [gRPC, status codes](https://github.com/grpc/grpc/blob/master/doc/statuscodes.md)
[[58]](../SOURCES.md#ref-58). Also in: Google AIPs ([AIP-140: Case](https://google.aip.dev/140#case), [AIP-180:
Removing or renaming components](https://google.aip.dev/180#removing-or-renaming-components))
[[61]](../SOURCES.md#ref-61); [gRPC guides, Status codes](https://grpc.io/docs/guides/status-codes/#overview)
[[59]](../SOURCES.md#ref-59).

<a id="seg-arg-presence"></a>
### SEG-ARG-PRESENCE: Mark a number `optional` if its default isn't 0

**should** · check: review · standing: plan

In a question, a number whose default isn't 0 is an `optional` field. A number for which "not given" and 0 mean the
same has no `optional`.

**Why.** Without `optional`, a field that wasn't sent and a field that is 0 look alike to the program. `--least` has
the default 1 and refuses 0, so for a plain `uint64 least` the program can't tell whether to take 1 or to complain.
AIP-149 keeps `optional` for just this case.

**Do**

```proto
optional uint64 least = 1;
```

**Don't**

```proto
// Accepted by protoc. A question without it arrives as least = 0.
uint64 least = 1;
```

**Sources.** [Google AIPs, AIP-149: Guidance](https://google.aip.dev/149#guidance) [[61]](../SOURCES.md#ref-61).

<a id="seg-arg-status-codes"></a>
### SEG-ARG-STATUS-CODES: Choose the code in `qed_status` by one table

**should** · check: review · standing: plan

Take the code of each failure in `qed_status` from the table below. Never use UNKNOWN where another code fits.

| What failed | Code | Number |
|---|---|---|
| An option or operand is wrong, or a file that the caller gave isn't in its form, whatever the state of the system | INVALID_ARGUMENT | 3 |
| Time ran out | DEADLINE_EXCEEDED | 4 |
| A file that was named isn't there | NOT_FOUND | 5 |
| The name of a new file is taken | ALREADY_EXISTS | 6 |
| There is no right to open or write it | PERMISSION_DENIED | 7 |
| Memory or disk ran out | RESOURCE_EXHAUSTED | 8 |
| Somebody has to change something first, such as unlock a token | FAILED_PRECONDITION | 9 |
| The network or the server is down | UNAVAILABLE | 14 |
| The program's own stored data is damaged beyond repair, such as its store or its cache | DATA_LOSS | 15 |

**Why.** A caller decides by the code what to do next. UNAVAILABLE says that the same call may work later, and
FAILED_PRECONDITION that it won't until something is changed. INVALID_ARGUMENT says that the call itself has to
change. If each program chose for itself, a caller would have to learn each one. gRPC's own list says when each code
fits, and the table applies it to what goes wrong in a program that reads files.

**Do**

```text
qed_status { code: 5 message: "can't read notes.txt: there is no such file" }
```

**Sources.** [gRPC guides, Status codes](https://grpc.io/docs/guides/status-codes/#the-full-list-of-status-codes)
[[59]](../SOURCES.md#ref-59); [gRPC, status codes](https://github.com/grpc/grpc/blob/master/doc/statuscodes.md)
[[58]](../SOURCES.md#ref-58); Google AIPs ([AIP-193: Permission Denied](https://google.aip.dev/193#permission-denied),
[AIP-194: Guidance](https://google.aip.dev/194#guidance)) [[61]](../SOURCES.md#ref-61). See also
[SEG-CLI-NO-GRPC-STATUS](programs.md#seg-cli-no-grpc-status).

<a id="seg-arg-error-reason"></a>
### SEG-ARG-ERROR-REASON: Give each error a fixed name beside its text

**should** · check: review · standing: plan

In an answer, and in the output of `--json`, an error has a constant `reason` in capitals, and the values that its
message mentions as fields of their own. A reason never changes its meaning.

**Why.** The text is for people and should stay free to improve. A program that has to know what went wrong would
otherwise search the text, and break when a word changes. The code alone is too coarse: NOT_FOUND doesn't say which of
two files. `RpcStatus` has only `code` and `message` today, so the field has to be added before the first program
takes the form.

**Do**

```json
{ "reason": "FILE_NOT_FOUND", "path": "notes.txt", "message": "can't read notes.txt" }
```

**Sources.** Google AIPs ([AIP-193: ErrorInfo](https://google.aip.dev/193#errorinfo), [AIP-193: Changing error
messages](https://google.aip.dev/193#changing-error-messages)) [[61]](../SOURCES.md#ref-61); [Google documentation
style guide, Include an error
identifier](https://developers.google.com/tech-writing/error-messages/back-end#include_an_error_identifier)
[[57]](../SOURCES.md#ref-57). See also [SEG-CLI-JSON](programs.md#seg-cli-json).

<a id="seg-arg-field-names"></a>
### SEG-ARG-FIELD-NAMES: Choose an option's name so that it works as a field

**should** · check: review · standing: plan

Check a new long name as a field name too: no word in it starts with a digit, and it isn't a keyword of a common
language. The field of an option that repeats is plural, even though the option is singular.

**Why.** A digit after an underscore gets lost on the way to JSON's form and back: `line_2` and `line2` both become
`line2`. Generated code has to rename a field that is a keyword, and each language does so in its own way. No long
name has a word that starts with a digit today, but `--from`, `--as`, `--with` and `--is` are keywords in Python. A
list has a plural name since it is read as one, while on the command line each use gives one thing. This is the second
exception to one name for both, beside [SEG-ARG-UNITS](#seg-arg-units).

**Do**

```proto
// --exclude PATTERN, which may be given again
repeated string excludes = 3;
```

**Sources.** Google AIPs ([AIP-140: Case](https://google.aip.dev/140#case), [AIP-140: Repeated
fields](https://google.aip.dev/140#repeated-fields), [AIP-140: Reserved
words](https://google.aip.dev/140#reserved-words)) [[61]](../SOURCES.md#ref-61). Also in: [Protocol Buffers, style
guide](https://github.com/protocolbuffers/protocolbuffers.github.io/blob/main/content/programming-guides/style.md)
[[60]](../SOURCES.md#ref-60).

<a id="seg-arg-field-enum"></a>
### SEG-ARG-FIELD-ENUM: Make a set of words that seldom grows an enum

**should** · check: review · standing: plan

An option with `Check::OneOf` is an enum in the question, whose value 0 is `NAME_UNSPECIFIED` and means "not given". A
comment says whether the set may grow. If its words change often, or are numbers, the field is a string that takes
exactly the words of the table.

**Why.** With an enum, a caller's compiler finds a wrong word. AIP-126 wants it only for a set that seldom grows,
since an old caller doesn't know a new value. The 0 is needed because a field that wasn't sent arrives as 0, which
must not mean one of the real choices. A proto3 enum is open, in protobuf's own word: a reader may meet a number that it
doesn't know, so the code that reads the field has a branch for that. The values are in capitals, with the enum's name in front, as protobuf's own
style has it. That holds for `.proto` files only, and variants in Rattle stay in
[`UpperCamelCase`](../guide/04-names.md#name-case).

**Do**

```proto
// This set won't grow: a printer knows these two.
enum Format {
  FORMAT_UNSPECIFIED = 0;
  FORMAT_PWG = 1;
  FORMAT_URF = 2;
}
```

**Sources.** Google AIPs ([AIP-126: Guidance](https://google.aip.dev/126#guidance), [AIP-126:
Alternatives](https://google.aip.dev/126#alternatives)) [[61]](../SOURCES.md#ref-61). Also in: [Protocol Buffers,
style
guide](https://github.com/protocolbuffers/protocolbuffers.github.io/blob/main/content/programming-guides/style.md)
[[60]](../SOURCES.md#ref-60).

<a id="seg-arg-paths-are-bytes"></a>
### SEG-ARG-PATHS-ARE-BYTES: Carry a path as `bytes`

**should** · check: review · standing: plan

A path is a `bytes` field in a question and in an answer, and never a `string`.

**Why.** A file's name on Linux is any bytes but zero and `/`, and a protobuf `string` holds only UTF-8. With a
`string`, a file that the command line can name couldn't be named in a question. AIP-140 says this of binary data in
general, and the step to paths is this guide's. The price is in JSON, which carries `bytes` as base64, so a path in a
question written by hand is hard to read there. The binary form has no such trouble, and protobuf's text form shows
ordinary names as they are.

**Do**

```proto
bytes file = 2;
```

**Sources.** [Google AIPs, AIP-140: String vs. bytes](https://google.aip.dev/140#string-vs-bytes)
[[61]](../SOURCES.md#ref-61). See also [SEG-ARG-COLLECT](#seg-arg-collect).

<a id="seg-arg-times"></a>
### SEG-ARG-TIMES: Use protobuf's own types for moments and spans

**should** · check: review · standing: plan

In an answer, a moment is a `google.protobuf.Timestamp` in a field that ends in `_time`, such as `expire_time`, and a
span is a `google.protobuf.Duration`. Don't invent a text form for either.

**Why.** Libraries in every language read these two, and JSON has a fixed form for each. A date as text has to be
taken apart again, and says too little if it leaves out the time zone. AIP-142 puts the verb in its base form,
`expire_time` and not `expired_time`, so that a name doesn't change once the moment has passed. A span in a question
is a plain number with its unit in the name ([SEG-ARG-UNITS](#seg-arg-units)), since it stands for a number that
somebody typed.

**Do**

```proto
google.protobuf.Timestamp sign_time = 1;
google.protobuf.Timestamp expire_time = 2;
```

**Sources.** Google AIPs ([AIP-142: Timestamps](https://google.aip.dev/142#timestamps), [AIP-142:
Durations](https://google.aip.dev/142#durations)) [[61]](../SOURCES.md#ref-61).
