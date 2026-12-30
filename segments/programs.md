<!-- SPDX-FileCopyrightText: 2026 Andrii Co. -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Programs: status, output, files and secrets

This chapter is about what a segments-rs program does after it has read its command line, which is in
[Arguments](arguments.md). A program is a thin shell: it reads, calls libraries that do no IO, writes, and returns a
status. Its verdict says which system calls it can make. Everything else that a caller relies on, such as the statuses
and where the output goes, is a convention, and these rules keep it the same from one program to the next.

The counts are from a survey of the 33 programs that called `args::parse` on 27 December 2026. `wordcount` in the
examples is the made-up program of [the shape in one page](arguments.md#the-shape-in-one-page).

## `main` and its limit

<a id="seg-cli-main"></a>
### SEG-CLI-MAIN: Give `main` the usual marks and clauses

**must** · check: review · standing: practice

A program's crate is `#![targets("x86_64-linux")]` and `#![never_panics]`. `fn main() -> u8` carries `always io { ⊤ }`
and a `limited_to` with `specs.allowed`. No function is `#[unconfined]`. `main` returns the status and never passes it
to `exit`.

**Why.** This is what puts two promises in the verdict: the program doesn't panic, and it makes no system call outside
its list, apart from the runtime's own. An `#[unconfined]` function may exit and do any IO, and `main` could then
promise little. All 33 programs have this shape.

**Do**

```rattle
fn main() -> u8
    always io { ⊤ }
    spec { λ run. limited_to (λ _. specs.allowed) this-clauses run }
{
    EXIT_SUCCESS
}
```

**Exceptions.** Servers with threads are `#[unconfined]` today and carry no limit: see
[EFF-THREADS](../guide/15-effects.md#eff-threads). A program with a stronger claim replaces `always io { ⊤ }` with it.

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8); Rattle reference [[2]](../SOURCES.md#ref-2).

<a id="seg-cli-allowed"></a>
### SEG-CLI-ALLOWED: Define the limit as `allowed`, and say it in words

**must** · check: review · standing: practice

The limit is `allowed` in `specs/Lib.antt`, a union of calls. A comment above it says in words what the program may do.

**Why.** The limit is part of what a person reads to decide whether to run the program, and the names of system calls
don't tell most people much. The list below is the usual one for a tool that reads files and writes text. It has both
`openat2` and `openat` because the crate `files` falls back to `openat` where the kernel answers `ENOSYS`: Rosetta has
no `openat2`, and systemd hides it from a service with `DynamicUser=`. The last four rows are for the heap.

**Do**

```antt
-- What wordcount may do: open files, read them and standard input, write to descriptors, close what
-- it opened, and grow
-- the heap (reading argv, and the Vec that holds the file).

abbrev pub allowed {𝓁} : Effects {𝓁}
allowed =
    call_named "openat2" ∪ call_named "openat" ∪ call_named "read" ∪ call_named "close"
      ∪ call_named "write" ∪ maps_pages ∪ unmaps_pages ∪ futexes ∪ runs_out_of_heap
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). See also
[EFF-LIMIT-ON-MAIN](../guide/15-effects.md#eff-limit-on-main).

<a id="seg-cli-narrow"></a>
### SEG-CLI-NARROW: Limit writing to descriptors 1 and 2

**should** · check: review · standing: decision

A new program limits `write` to standard output and standard error with `call_on`, where its libraries allow it. See
[EFF-NARROW-CALLS](../guide/15-effects.md#eff-narrow-calls).

**Why.** `call_named "write"` says nothing of where the program writes. The programs under `cli/` use it, and services
such as `ntsked` name the descriptors. The guide picks the narrow form because it promises more for the same proof.

**Do**

```antt
from RattleDescriptions.Mode use Effects, ◌∪◌
from RattleGenerated.Prelude.Allowed use call_named, call_on

abbrev pub allowed {𝓁} : Effects {𝓁}
allowed = call_named "read" ∪ call_on "write" 1 ∪ call_on "write" 2
```

**Exceptions.** A program that calls the crate `files`. Each of its functions carries that crate's whole limit, which
has `call_named "write"`, so a caller's limit has to have it too. A program that writes files needs it anyway.

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8); segments skill [[7]](../SOURCES.md#ref-7).

<a id="seg-cli-pin"></a>
### SEG-CLI-PIN: Pin the guarantee of `main`

**should** · check: review · standing: decision

A program has `proofs/Guarantee.antt`, which states what `main` promises, and `mod Guarantee` in `proofs/Lib.antt`. See
[EFF-PIN-THE-GUARANTEE](../guide/15-effects.md#eff-pin-the-guarantee).

**Why.** If an edit drops a clause or a mark from `main`, the build still passes and the verdict says less. With this
file, the build fails. 6 of the 33 have it. The guide asks for it in all, since it costs a few lines and no upkeep.

**Do**

```antt
-- What the verdict claims. This fails to check if `main` loses its allowlist or starts to allow
-- panics.
from RattleGenerated.Prelude use ThisTarget
mod Guarantee ⦃this_target : ThisTarget⦄ where

from Rattle.wordcount.contracts use main-guarantee
from Rattle.wordcount.specs use allowed
from RattleLinuxInputs.Inputs use Inputs
from std.Bool use false
from std.Option use some
from std.Path use refl, ◌≡◌

limit_is {𝓁} : (inputs : Inputs) → (main-guarantee {𝓁} inputs).limit ≡ some allowed
limit_is _ = refl

never_panics {𝓁} : (inputs : Inputs) → (main-guarantee {𝓁} inputs).may_panic ≡ false
never_panics _ = refl
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8); segments skill [[7]](../SOURCES.md#ref-7).

<a id="seg-cli-wider-ask"></a>
### SEG-CLI-WIDER-ASK: Ask before you widen `allowed`

**must** · check: review · standing: practice

A wider `allowed` is a decision for the owner, and never a repair of a failing build. Say which call is new, what needs
it, and what the program could then do.

**Why.** An open goal that ends in `-allowed` means that the program makes a call that it promised not to make. Adding
the call closes the goal and weakens the promise to everybody who relies on it.

**Do**

```text
wordcount needs clock_gettime, for the new --since. With it, the program can also read the clock. May I add it?
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8); segments skill [[7]](../SOURCES.md#ref-7). See also
[EFF-WIDER-IS-WEAKER](../guide/15-effects.md#eff-wider-is-weaker).

## Exit status

<a id="seg-cli-status"></a>
### SEG-CLI-STATUS: Return 0, 1 or 2

**should** · check: review · standing: decision

A program ends with 0 when it did what was asked or the answer is yes, with 1 when the answer is no or something
failed, and with 2 when the command line is wrong.

Return 0 if the program did what was asked, 1 if the answer is no or something failed, and 2 if the command line is
wrong.

| Status | Meaning |
|---|---|
| 0 | It did what was asked, or the answer is yes. Also after `--help` |
| 1 | The answer is no, something was refused, or a file couldn't be read or written |
| 2 | The command line is wrong |

**Why.** A script has to tell "no" from "you called me wrongly". 22 of the 33 programs use 2 for a wrong command line,
8 use 1 and 3 use 3. Outside, clap, Go's `flag` and Click use 2, and the BSD tools use 1. `sysexits` has 64, which
OpenBSD and FreeBSD now advise against. The guide picks 2, which most of the code and most parsers use. [Fuchsia's
guidelines](https://fuchsia.dev/fuchsia-src/development/api/cli#exit_code) tell callers to rely on no number but 0. A
script here may rely on all three, since telling a "no" from a failure to ask is what it needs them for.

**Do**

```rattle
let Ok(file) = read_input(path) else {
    complain(b"can't read ", path);
    return EXIT_FAILURE;
};
```

**Exceptions.** Programs that stand in for a known tool: see [SEG-CLI-LOOKALIKES](#seg-cli-lookalikes).

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8); [clap, the source of its
exits](https://github.com/clap-rs/clap/blob/main/clap_builder/src/error/mod.rs) [[47]](../SOURCES.md#ref-47); [Go
flag, `flag.go`](https://github.com/golang/go/blob/master/src/flag/flag.go) [[49]](../SOURCES.md#ref-49); [Click,
exceptions](https://github.com/pallets/click/blob/main/docs/exceptions.md) [[51]](../SOURCES.md#ref-51); BSD manual
pages ([style(9)](https://github.com/openbsd/src/blob/master/share/man/man9/style.9),
[sysexits(3)](https://github.com/openbsd/src/blob/master/share/man/man3/sysexits.3)) [[54]](../SOURCES.md#ref-54).
Also in: [argparse, exit_on_error](https://docs.python.org/3/library/argparse.html#exit-on-error)
[[53]](../SOURCES.md#ref-53).

<a id="seg-cli-more-statuses"></a>
### SEG-CLI-MORE-STATUSES: Name each further status

**should** · check: review · standing: practice

A program that needs more statuses names each as a constant, gives it one meaning, and lists them all in its `//!`
text. They start at 3 and stay at 125 or below.

**Why.** A bare `return 3` in the middle of `main` tells a reader nothing, and `--help` doesn't show statuses, so the
text is where a caller finds them. A shell uses 126, 127 and the numbers from 128 for things of its own. [Fuchsia's
help page](https://fuchsia.dev/fuchsia-src/development/api/cli_help#errorcodes) wants every status besides 0 and 1
listed in `--help`, which serves the author of a script better. `args::help` has no place for such a list today, so
the guide asks for the `//!` text, which the program's page shows.

**Do**

```rattle
/// Something may have been printed, so a person has to look before this is run again.
const PERHAPS: u8 = 3;
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8); [BSD manual pages,
sh(1)](https://github.com/openbsd/src/blob/master/bin/ksh/sh.1) [[54]](../SOURCES.md#ref-54). Also in: [Fuchsia CLI
guidelines, Error codes](https://fuchsia.dev/fuchsia-src/development/api/cli_help#errorcodes)
[[56]](../SOURCES.md#ref-56).

<a id="seg-cli-no-grpc-status"></a>
### SEG-CLI-NO-GRPC-STATUS: Don't return a gRPC code as the status

**should** · check: review · standing: practice

A gRPC code is never an exit status. In the structured form it goes in `qed_status` of the answer: see
[SEG-ARG-STRUCTURED](arguments.md#seg-arg-structured).

**Why.** The numbers mean other things: 1 is CANCELLED and 2 is UNKNOWN in gRPC. No standard maps one to the other.
Two tools that do it, grpcurl and `buf curl`, use different formulas, and each runs into numbers that already mean
something else. The answer carries the code without loss.

**Do**

```text
INVALID_ARGUMENT for the arguments themselves: status 2, and code 3 in qed_status
NOT_FOUND for a file:                          status 1, and code 5 in qed_status
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8); [gRPC, status
codes](https://github.com/grpc/grpc/blob/master/doc/statuscodes.md) [[58]](../SOURCES.md#ref-58). Also in: [Fuchsia
CLI guidelines, Exit code](https://fuchsia.dev/fuchsia-src/development/api/cli#exit_code)
[[56]](../SOURCES.md#ref-56).

<a id="seg-cli-lookalikes"></a>
### SEG-CLI-LOOKALIKES: Follow the tool that you stand in for

**may** · check: review · standing: practice

A program that stands in for a known tool follows that tool in its options, its statuses and where it writes, and says
so in its `//!` text.

**Why.** Its users have scripts and habits for the other tool, and those are worth more than the house's conventions.
`dig`, `nslookup`, `checkzone` and `compilezone` follow BIND's tools, and the statuses of the HTTP tool `logios`
follow curl's numbers. This is the one exception to the rules of this chapter and of [Arguments](arguments.md). What
the other tool doesn't settle is done as here.

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="seg-cli-named-numbers"></a>
### SEG-CLI-NAMED-NUMBERS: Write descriptors and statuses by name

**should** · check: review · standing: decision

A program writes `STDIN`, `STDOUT` and `STDERR` for the descriptors 0, 1 and 2, and `EXIT_SUCCESS`, `EXIT_FAILURE` and
`EXIT_USAGE` for the statuses 0, 1 and 2. It takes these names from the crate `program` (`cli/program`) and doesn't
define them itself.

**Why.** This is [NAME-NUMBERS](../guide/04-names.md#name-numbers) for the two kinds of number that every program
has. `write_all(2, text)` and `return 2` use one number for two different things. On 27 December 2026 nothing shared
such names. Of the project's 104 programs, 36 wrote to standard error as `write_all(2, text)` or the like. Their
`main.rt` files had `return 1` 289 times, `return 2` 159 times and `return 0` 120 times. One library, `dnsclient`, had
`STDOUT` and `STDERR` for itself.

The crate [`program`](https://segments.rs/s/program) has the six names and nothing else: the descriptors as `u32`,
which `write_all` takes, and the statuses as `u8`, which `main` returns. So each number is written once for all
programs. The first two names of the statuses are C's. `USAGE` is the word of BSD's `sysexits` for a wrong command
line, though not its number, which is 64 ([SEG-CLI-STATUS](#seg-cli-status)). The crate has no further statuses, so a
program with more of them names those itself ([SEG-CLI-MORE-STATUSES](#seg-cli-more-statuses)).

**Do**

```rattle
use program::{EXIT_USAGE, STDERR};

let _ = write_all(STDERR, &line.bytes);
return EXIT_USAGE;
```

In the project's repository the crate is `//cli/program` in the `deps` of the rule. Elsewhere it is
`@program//:program`, with this line in `MODULE.bazel`:

```starlark
bazel_dep(name = "segments.program", version = "0.1.0", repo_name = "program")
```

**Don't**

```rattle
let _ = write_all(2, &line.bytes);
return 2;
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8); [BSD manual pages,
sysexits(3)](https://github.com/openbsd/src/blob/master/share/man/man3/sysexits.3) [[54]](../SOURCES.md#ref-54). See
also [NUM-READABLE](../guide/08-numbers.md#num-readable).

## Output and messages

<a id="seg-cli-streams"></a>
### SEG-CLI-STREAMS: Results to standard output, complaints to standard error

**must** · check: review · standing: practice

Results go to standard output, and complaints, warnings and notes to standard error. When standard output carries the
document itself, the report moves to standard error.

**Why.** `wordcount notes.txt > count.txt` has to leave only the count in the file, and still show what went wrong. 30
of the 33 programs do it. The Rust CLI book and kubectl's conventions ask for the same.

**Do**

```rattle
// If standard error can't be written, there is nobody left to tell.
let _ = write_all(STDERR, b"wordcount: note: the file is empty\n");
if write_all(STDOUT, &line.bytes) { EXIT_SUCCESS } else { EXIT_FAILURE }
```

**Exceptions.** Programs that stand in for a known tool: see [SEG-CLI-LOOKALIKES](#seg-cli-lookalikes).

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8); [Rust CLI book,
output](https://github.com/rust-cli/book/blob/master/src/tutorial/output.md) [[48]](../SOURCES.md#ref-48); [kubectl
conventions](https://github.com/kubernetes/community/blob/main/contributors/devel/sig-cli/kubectl-conventions.md)
[[55]](../SOURCES.md#ref-55). Also in: [Fuchsia CLI guidelines,
Stderr](https://fuchsia.dev/fuchsia-src/development/api/cli#stderr) [[56]](../SOURCES.md#ref-56); [argparse,
ArgumentParser.error](https://docs.python.org/3/library/argparse.html#argparse.ArgumentParser.error)
[[53]](../SOURCES.md#ref-53); [Google style guides, Shell: STDOUT vs
STDERR](https://google.github.io/styleguide/shellguide.html#s3.1-stdout-vs-stderr) [[41]](../SOURCES.md#ref-41).

<a id="seg-cli-complain"></a>
### SEG-CLI-COMPLAIN: Complain in one line, `program: what is wrong`

**should** · check: review · standing: decision

A complaint is one line: the program's name, a colon, and what is wrong, in lower case and without a period. The file
or value comes at the end. Where it helps, say after a colon or semicolon what to do next. Write `can't read PATH` and
`out of memory` in exactly these words. Say what was tested and no more: after `n < 1` failed, don't write "not a
number". A warning or a note has `warning: ` or `note: ` after the name.

**Why.** The same words for the same thing can be searched for and tested. About 444 messages follow the pattern, with
18 that start with a capital and 8 that end in a period. But "can't read" has four forms and "out of memory" three,
and the guide picks the most common of each. rustc asks for the same shape of a diagnostic: a lower-case start and no
period. A message that claims more than the test showed sends its reader to the wrong place, as Google's guide for
Python warns. The model messages of
[Fuchsia](https://fuchsia.dev/fuchsia-src/development/api/cli#identify_cause_and_suggest_solutions) and of [Google's
course on error messages](https://developers.google.com/tech-writing/error-messages/provide-examples) are full
sentences with a capital and a period, and some are several sentences long or [link to a
page](https://developers.google.com/tech-writing/error-messages/format-for-readability#link_to_more_detailed_documentation)
that says more. Go agrees with one plain line, which can stand after a program's name. But Google's guide for Go
leaves out words such as ["can't" and "failed
to"](https://google.github.io/styleguide/go/best-practices#error-extra-info), since they pile up when errors are
wrapped. Here a complaint is the last message and wraps nothing.

**Do**

```text
verify: can't read contract.p7s
pwfile: --encrypt is with AES-256 always; leave out --cipher
trust: --bundle and --store both say which bundle, so give one of them
pdfedit: there is a file of this name already, and it stays as it is: form-filled.pdf
ntpcheck: no root certificates to trust: --root names a PEM file that has some
```

**Don't**

```text
Error: Unable to read file.
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8); [Rust documentation, the compiler's guide on
diagnostics](https://rustc-dev-guide.rust-lang.org/diagnostics.html) [[11]](../SOURCES.md#ref-11); Google style guides
([Python: Error messages](https://google.github.io/styleguide/pyguide.html#s3.10.2-error-messages), [Go: Adding
information to errors](https://google.github.io/styleguide/go/best-practices#error-extra-info))
[[41]](../SOURCES.md#ref-41). Also in: Effective Go ([Errors](https://go.dev/doc/effective_go#errors), [Code Review
Comments: Error Strings](https://go.dev/wiki/CodeReviewComments#error-strings)) [[43]](../SOURCES.md#ref-43); Fuchsia
CLI guidelines ([Be specific](https://fuchsia.dev/fuchsia-src/development/api/cli#be_specific), [Identify cause and
suggest solutions](https://fuchsia.dev/fuchsia-src/development/api/cli#identify_cause_and_suggest_solutions))
[[56]](../SOURCES.md#ref-56); Google documentation style guide ([Explain how to fix the
problem](https://developers.google.com/tech-writing/error-messages/show-fix), [Be
concise](https://developers.google.com/tech-writing/error-messages/be-concise)) [[57]](../SOURCES.md#ref-57);
[argparse, deprecated](https://docs.python.org/3/library/argparse.html#deprecated) [[53]](../SOURCES.md#ref-53). See
also [SEG-WORDS-MESSAGES](words.md#seg-words-messages).

<a id="seg-cli-say-the-limit"></a>
### SEG-CLI-SAY-THE-LIMIT: Give the value and the limit

**should** · check: review · standing: decision

A complaint about a limit gives both numbers, what was found and what is allowed. A complaint about a form says what
the form is.

**Why.** With both numbers a person knows how far off the input is, and whether to split it or to look for another
program. "Too large" leaves them to try. The parser does it for a number in an option's row: it shows the value and
the range. The programs' own messages often name only the limit, as in "larger than 64 MiB", or neither. Google's
course on error messages and Fuchsia's guidelines ask for the requirement and for the value that broke it.

**Do**

```text
wordcount: the archive is 90 MiB, and the most is 64 MiB: old.tar
wordcount: line 3 isn't a date, such as 2026-12-31: 31.12.2026
```

**Don't**

```text
wordcount: the archive is too large: old.tar
```

**Sources.** Google documentation style guide ([Specify requirements and
constraints](https://developers.google.com/tech-writing/error-messages/specify-requirements), [Identify the user's
invalid inputs](https://developers.google.com/tech-writing/error-messages/invalid-inputs))
[[57]](../SOURCES.md#ref-57); [Fuchsia CLI guidelines, State
requirements](https://fuchsia.dev/fuchsia-src/development/api/cli#state_requirements) [[56]](../SOURCES.md#ref-56).

<a id="seg-cli-cut-long-values"></a>
### SEG-CLI-CUT-LONG-VALUES: Cut a long value that you quote

**should** · check: review · standing: plan

A complaint quotes at most a fixed number of bytes of somebody else's text, and shows that it was cut. The number is a
constant.

**Why.** One argument on Linux can be 128 KiB long. Quoted whole, it pushes the rest of the message off the screen,
and in a fixed buffer it takes the room of the words that say what is wrong. Google's course and Fuchsia's guidelines
both cut such a value to the part that tells something. Nothing does it yet: `Text::visible` and `args::explain` write
all that they are given, as far as there is room.

**Do**

```text
wordcount: invalid value '1000000000000000...' for '--least': it must be a whole number from 1 to 1000
```

**Exceptions.** A path is shown whole, since a cut one can't be used.

**Sources.** [Google documentation style guide, Identify the user's invalid
inputs](https://developers.google.com/tech-writing/error-messages/invalid-inputs) [[57]](../SOURCES.md#ref-57);
[Fuchsia CLI guidelines, Be specific](https://fuchsia.dev/fuchsia-src/development/api/cli#be_specific)
[[56]](../SOURCES.md#ref-56). See also [SEG-CLI-VISIBLE](#seg-cli-visible),
[SEG-CLI-TEXT-BUFFER](#seg-cli-text-buffer).

<a id="seg-cli-some-failed"></a>
### SEG-CLI-SOME-FAILED: Go on after one input fails, and end with 1

**should** · check: review · standing: practice

With several inputs that don't depend on each other, one that fails gets its own complaint, the rest are still done,
and the status is 1 if any failed. In the structured form each failure is an entry of its own in `qed_status`.

**Why.** Whoever checks a hundred files wants to know of all the bad ones in one run. The status still tells a script
that not all went well. `filehash` and `txtpb` are built so. AIP-193 would rather have no answer that is partly an
error, and asks for the full status of each failure where bulk work needs one. Going on is this guide's choice.

**Do**

```console
$ filehash --hash sha256 a.txt missing.txt b.txt
```

It prints the hashes of `a.txt` and `b.txt`, complains about `missing.txt`, and ends with 1.

**Exceptions.** Inputs that are judged together, such as the certificates of one chain. If one can't be read, stop: an
answer without it could be wrong.

**Sources.** [Google AIPs, AIP-193: Partial errors](https://google.aip.dev/193#partial-errors)
[[61]](../SOURCES.md#ref-61); segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="seg-cli-wrong-command-line"></a>
### SEG-CLI-WRONG-COMMAND-LINE: Explain a wrong command line

**must** · check: review · standing: practice

A problem that `parse` reports is printed with `args::explain` to standard error, and the program ends with 2. A
program never ends in silence after a wrong command line.

**Why.** `explain` writes the message, the usage line and where to find more, and suggests the nearest name for a
typo. A program that ends without a word leaves a person nothing to go on, and a script that ignores the status goes
on as if all were well. [argparse](https://docs.python.org/3/library/argparse.html#invalid-arguments) puts the usage
line first and the error after it. Here the error comes first, since it is the line that says what to change.

**Do**

```rattle
let n = args::explain(&COMMAND, problem, &mut text);
// If standard error can't be written, there is nobody left to tell.
let _ = write_all(STDERR, &text[..n]);
return EXIT_USAGE;
```

For `wordcount --lest 4 notes.txt` that writes:

```text
wordcount: unknown option '--lest'; did you mean '--least'?
Usage: wordcount [OPTIONS] FILE
Try 'wordcount --help' for more information.
```

**Exceptions.** The `None` that `parse` has tested for but not proved
([SEG-ARG-AFTER-PARSE](arguments.md#seg-arg-after-parse)) may return 2 without a message. A problem that the program
finds itself is a complaint of its own: [SEG-ARG-BETWEEN-OPTIONS](arguments.md#seg-arg-between-options).

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8); [clap, tutorial on
options](https://github.com/clap-rs/clap/blob/main/examples/tutorial_derive/03_02_option.md)
[[47]](../SOURCES.md#ref-47). Also in: argparse ([Invalid
arguments](https://docs.python.org/3/library/argparse.html#invalid-arguments),
[suggest_on_error](https://docs.python.org/3/library/argparse.html#suggest-on-error)) [[53]](../SOURCES.md#ref-53);
[Google documentation style guide, Don't fail
silently](https://developers.google.com/tech-writing/error-messages/error-handling#dont_fail_silently)
[[57]](../SOURCES.md#ref-57).

<a id="seg-cli-visible"></a>
### SEG-CLI-VISIBLE: Make other people's text visible

**should** · check: review · standing: decision

Text that somebody else chose goes through `Text::visible` of the crate `text` before it is printed: a path, a name
from a certificate, an argument that is quoted back.

**Why.** A terminal obeys some bytes. A file name can hold a sequence that clears the screen or rewrites the line
above, such as one that said a signature is wrong. `visible` shows as numbers what a terminal would obey, and what
hides or turns other text around. 10 programs use it and the rest print such text raw. The guide picks `visible` for
all, since a reader of the code can't tell which names are harmless.

**Do**

```rattle
let mut line = Text::new();
line.add(b"wordcount: can't read ");
line.visible(path);
line.add(b"\n");
// If standard error can't be written, there is nobody left to tell.
let _ = write_all(STDERR, &line.bytes);
```

**Don't**

```rattle
// Accepted by the build. The terminal obeys whatever is in the path.
let _ = write_all(STDERR, path);
```

**Exceptions.** A document that the user asked for goes to standard output byte for byte. `args::explain` quotes
arguments as they were typed.

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: SEI CERT
([IDS03-J](https://cmu-sei.github.io/secure-coding-standards/sei-cert-oracle-coding-standard-for-java/rules/input-validation-and-data-sanitization-ids/ids03-j))
[[23]](../SOURCES.md#ref-23); [Google style guides, Go: Use
%q](https://google.github.io/styleguide/go/decisions#use-percent-q) [[41]](../SOURCES.md#ref-41). See also
[SEC-TERMINAL](../guide/17-security.md#sec-terminal).

<a id="seg-cli-json"></a>
### SEG-CLI-JSON: Offer `--json` for machines

**should** · check: review · standing: decision

Machine-readable output is `--json`: one JSON object on standard output, made with the crate `json`, with the same
facts as the text. The option's name and letter are in [SEG-ARG-STANDARD-NAMES](arguments.md#seg-arg-standard-names).

**Why.** A script that takes text apart breaks when a word changes. The `json` crate's writer has contracts for what
it writes and does the quoting, which JSON put together by hand often gets wrong. Five programs have `--json`, and two
others spell it `--format json` or `--output-format json`. The guide picks the most common, which ripgrep has too.
Fuchsia names the option [`--machine`](https://fuchsia.dev/fuchsia-src/development/api/cli#automation). `--json` says
which form comes out, and is what people already try.

**Do**

```rattle
let mut json = Writer::new();
json.begin_object();
json.key("words");
json.unsigned(count);
json.end_object();
let Ok(mut out) = json.finish() else { return EXIT_FAILURE };
if out.try_push(b'\n').is_err() || !write_all(STDOUT, &out) {
    return EXIT_FAILURE;
}
```

**Exceptions.** Where the data itself has several forms, that is `--format NAME`, and JSON is one of them.

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8); [Rust CLI book, talking to
machines](https://github.com/rust-cli/book/blob/master/src/in-depth/machine-communication.md)
[[48]](../SOURCES.md#ref-48). Also in: Fuchsia CLI guidelines
([Automation](https://fuchsia.dev/fuchsia-src/development/api/cli#automation), [User vs. programmatic
interaction](https://fuchsia.dev/fuchsia-src/development/api/cli#user_vs_programmatic_interaction))
[[56]](../SOURCES.md#ref-56).

<a id="seg-cli-quiet-success"></a>
### SEG-CLI-QUIET-SUCCESS: Say nothing that the user doesn't need

**should** · check: review · standing: practice

A program whose work is an action prints nothing when it succeeds, unless the user needs a fact from it, such as the
name of a file that it chose. It never prints only "done".

**Why.** The status already says that it went well, and a line that always comes hides the one that matters. Fuchsia's
guidelines ask for the same. `seg_rsync` is silent without `--verbose`. The programs that make a signed or filled file
print its name, since they often chose it.

**Do**

```console
$ seg_rsync photos/ backup/
$ sign --key me.p12 --password-file pw.txt notes.txt
notes.txt.p7s: signed by ..
```

**Don't**

```text
Copying files...
Done!
```

**Sources.** [Fuchsia CLI guidelines, Exit code](https://fuchsia.dev/fuchsia-src/development/api/cli#exit_code)
[[56]](../SOURCES.md#ref-56); segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="seg-cli-dry-run-is-honest"></a>
### SEG-CLI-DRY-RUN-IS-HONEST: Let a dry run check all that the real run checks

**should** · check: review · standing: practice

With `--dry-run`, a program does all the reading and checking of the real run and returns the status that the real run
would return, as far as that can be known. It leaves out only the changes, and says what it couldn't check.

**Why.** People ask for a dry run to learn whether the real one will work. One that skips a check says yes where the
real run says no. AIP-163 asks the same of a request that is only validated. Four programs have such an option. In
each, one function does the work for both runs, and only the writing is left out. That is the easy way to keep the two
alike. None of them says yet what it left unchecked, such as whether the new file can be written.

**Do**

```text
wordcount: note: whether counts.txt can be written wasn't tried
```

**Sources.** [Google AIPs, AIP-163: Guidance](https://google.aip.dev/163#guidance) [[61]](../SOURCES.md#ref-61);
segments-rs practice [[8]](../SOURCES.md#ref-8). The option's name is in
[SEG-ARG-STANDARD-NAMES](arguments.md#seg-arg-standard-names).

<a id="seg-cli-no-color"></a>
### SEG-CLI-NO-COLOR: Write no color

**should** · check: review · standing: practice

Programs write no color and no other codes for a terminal. One that has a reason to does so only when its output is a
terminal, has `--no-color`, and says everything in words too.

**Why.** Codes end up in files and in other programs, where they are rubbish, and some readers can't see the colors.
Fuchsia's guidelines and Google's course let color only add to what the words say. A search of the 33 programs finds
none that writes such a code. Fuchsia also honors a variable that turns color off. With no color there is nothing to
turn off, and [SEG-ARG-NO-ENVIRONMENT](arguments.md#seg-arg-no-environment) holds without an exception.

**Do**

```text
wordcount: warning: the file ends in the middle of a character
```

**Sources.** [Fuchsia CLI guidelines, Color](https://fuchsia.dev/fuchsia-src/development/api/cli#color)
[[56]](../SOURCES.md#ref-56); [Google documentation style guide, Handle font colors
carefully](https://developers.google.com/tech-writing/error-messages/format-for-readability#handle_font_colors_carefully)
[[57]](../SOURCES.md#ref-57); segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="seg-cli-plain-layout"></a>
### SEG-CLI-PLAIN-LAYOUT: Lay out text with spaces and lines alone

**should** · check: review · standing: practice

Output has no frames, rules or drawings made of characters, and no program sends its own output through a pager. Put
spaces between columns, and one record on a line.

**Why.** A screen reader speaks every bar and dash of a frame, and a script has to strip them. `less` is one word away
for those who want it, and a program that starts it would have to be allowed to start programs. Fuchsia's guidelines
and its help page say both. The programs have no frames today.

**Do**

```text
sha256    9f86d081..
sha512    ee26b0dd..
```

**Don't**

```text
+--------+------------+
| sha256 | 9f86d081.. |
+--------+------------+
```

**Exceptions.** Marks that are part of a format, such as the lines of a PEM file.

**Sources.** Fuchsia CLI guidelines ([ASCII art](https://fuchsia.dev/fuchsia-src/development/api/cli#ascii_art), [What
not to include in --help
output](https://fuchsia.dev/fuchsia-src/development/api/cli_help#what_not_to_include_in_--help_output))
[[56]](../SOURCES.md#ref-56); segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="seg-cli-whole-lines"></a>
### SEG-CLI-WHOLE-LINES: Write a line with one call

**should** · check: review · standing: decision

Build a complaint or a log line whole, with its newline, and write it with one call. A line of a service's log names
its severity.

**Why.** Two processes often write to one log. If a line goes out in three pieces, the other's line can land between
them, and then neither can be read. Linux doesn't split a write of up to 4,096 bytes to a pipe. Fuchsia's guidelines
make a line the least that is written, and give each a severity. Many programs here build the line in a `Text` first.
Others write the name, the text and the newline with a call each, and the services' lines name no severity.

**Do**

```rattle
let mut line = Text::new();
line.add(b"wordcount: can't read ");
line.visible(path);
line.add(b"\n");
// If standard error can't be written, there is nobody left to tell.
let _ = write_all(STDERR, &line.bytes);
```

**Sources.** [Fuchsia CLI guidelines, Logging](https://fuchsia.dev/fuchsia-src/development/api/cli#logging)
[[56]](../SOURCES.md#ref-56); segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="seg-cli-write-fails"></a>
### SEG-CLI-WRITE-FAILS: End with 1 if the result can't be written

**should** · check: review · standing: decision

If standard output can't be written, the program ends with 1. A failed write of a complaint or of help is ignored, with
`let _ =` and a comment.

**Why.** On a full disk, a program that ignores the failure ends with 0 and leaves half a result, and the next step
uses it. The programs differ today: some return 1 and some ignore it. The guide picks 1, since a lost result is a
failure. A complaint that can't be written can't be reported anywhere either.

**Do**

```rattle
if line.is_whole && write_all(STDOUT, &line.bytes) { EXIT_SUCCESS } else { EXIT_FAILURE }
```

**Don't**

```rattle
// Accepted by the build. The program says that all went well after losing its output.
let _ = write_all(STDOUT, &line.bytes);
0
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: SEI CERT
([FIO23-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/input-output-fio/fio23-c))
[[23]](../SOURCES.md#ref-23); [Google documentation style guide, Don't fail
silently](https://developers.google.com/tech-writing/error-messages/error-handling#dont_fail_silently)
[[57]](../SOURCES.md#ref-57). See also [ERR-NO-IGNORE](../guide/07-errors.md#err-no-ignore).

<a id="seg-cli-text-buffer"></a>
### SEG-CLI-TEXT-BUFFER: Keep help well under the buffer

**may** · check: review · standing: practice

The parser's messages and help are written into a fixed buffer, 8,192 bytes in most programs. Text that doesn't fit is
cut without a word, so keep help well under that.

**Why.** `args` doesn't allocate, so the caller gives it room. Its functions return how much they wrote, at most the
buffer's length, and a full buffer looks like text that just ended there. 28 of the 33 programs have 8,192 bytes, and
the longest help is estimated at under 3,200.

**Do**

```rattle
let mut text = [0u8; 8192];
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8).

## Files

<a id="seg-cli-read"></a>
### SEG-CLI-READ: Read files with `files::read_input`

**should** · check: review · standing: practice

Read a file with `files::read_input`, which takes `-` as standard input and gives up at more than 4 GiB. A program
with a reader of its own names each limit in a constant that ends in `_MOST`.

**Why.** `read_input` has the fallback for `openat2`, handles short reads, and gives an error and no abort when memory
runs out. An input with no limit lets whoever made the file decide how much memory the program takes. 19 of the 33
programs use the crate directly.

**Do**

```rattle
/// The largest project file that is read.
const PROJECT_MOST: usize = 1 << 26;
```

```rattle
pub fn read_input(path: &[u8]) -> Result<Vec<u8>, Trouble>
    always io { ⊤ }
    spec { λ run. limited_to (λ _ _. specs.allowed) this-clauses run }
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: SEI CERT
([FIO10-J](https://cmu-sei.github.io/secure-coding-standards/sei-cert-oracle-coding-standard-for-java/rules/input-output-fio/fio10-j))
[[23]](../SOURCES.md#ref-23). See also [SEG-CRATE-MOST](crates.md#seg-crate-most).

<a id="seg-cli-never-overwrite"></a>
### SEG-CLI-NEVER-OVERWRITE: Never write over a file that is there

**should** · check: review · standing: practice

Make new files with `files::write_new`, which fails if the name is taken. A file that has to be replaced goes through a
new file beside it and a rename, as `Lock::take` and `replace` of the crate `keep` do it. The complaint says that the
file stays as it is.

**Why.** A mistyped name then costs a message and not a document. Writing in place has a moment when the old content
is gone and the new isn't whole, and a power cut then leaves neither. `keep` renames only after the new file is on the
disk, and its lock keeps a second run out.

**Do**

```rattle
match files::write_new(path, &bytes) {
    Ok(()) => EXIT_SUCCESS,
    Err(NotWritten::IsThere) => {
        complain(b"there is a file of this name already, and it stays as it is: ", path);
        EXIT_FAILURE
    }
    Err(_) => {
        complain(b"can't write ", path);
        EXIT_FAILURE
    }
}
```

**Exceptions.** A program whose task is to replace files, such as `seg_rsync`, and one that follows a known tool:
[SEG-CLI-LOOKALIKES](#seg-cli-lookalikes).

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: SEI CERT
([FIO03-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/input-output-fio/fio03-c),
[FIO45-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/rules/input-output-fio/fio45-c),
[FIO10-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/input-output-fio/fio10-c))
[[23]](../SOURCES.md#ref-23).

## Secrets

<a id="seg-cli-secrets"></a>
### SEG-CLI-SECRETS: Never take a secret from the command line

**must** · check: review · standing: practice

A password, PIN or token comes from a file whose first line it is, from an open descriptor, or from an environment
variable that the user names. It never comes from the command line. No program prompts.

**Why.** Other users of the computer can see a command line, and shells keep it in their history. A prompt would need
the terminal, and a program that waits for one hangs in a script. The variable is the weakest of the three ways, since
every program that this one starts inherits it, and CERT counts [the
environment](https://cmu-sei.github.io/secure-coding-standards/sei-cert-oracle-coding-standard-for-java/recommendations/miscellaneous-msc/msc59-j)
among the places where secrets leak. Take the file or the descriptor where you can. CERT would also let the system's
own dialog ask, which a program in a script can't use.

**Do**

```rattle
Opt { names: &[b"--password-file"], takes: Takes::Value(b"FILE"), check: Check::Any, required: false, repeats: false, stops: false, help: b"the file whose first line is the password" },
```

**Don't**

```rattle
// Accepted by the build. `ps` shows the password to everybody.
Opt { names: &[b"--password"], takes: Takes::Value(b"PASSWORD"), check: Check::Any, required: false, repeats: false, stops: false, help: b"the password" },
```

**Exceptions.** `dig -y` takes a key on the command line, as BIND's `dig` does, and its help warns that others can see
it. The SNMP community that `printers` takes isn't treated as a secret: it is sent in clear anyway.

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). The options' names are in
[SEG-ARG-STANDARD-NAMES](arguments.md#seg-arg-standard-names).

## Deciding and acting

<a id="seg-cli-decide"></a>
### SEG-CLI-DECIDE: Decide in a library, act in `main`

**should** · check: review · standing: decision

Put what a program decides, which text and which status, in a pure and total library function. `main` only acts on the
answer.

**Why.** `main`'s limit says which calls it may make, and nothing of what it prints. A function that returns the
decision can have a real contract, and tests that need no process. `hello-rattle` is built so: its crate `greeting`
returns a `Reply`, with a contract for what it says. No program under `cli/` is built so yet, and none of them has a
`rattle_test`. The guide picks the split for new programs.

**Do**

In the library:

```rattle
/// What to print, and where.
#[derive(Drop)]
pub enum Reply {
    /// The answer, for standard output.
    Line(Vec<u8>),
    /// The help that was asked for, for standard output.
    Help(Vec<u8>),
    /// What is wrong with the command line, for standard error.
    Problem(Vec<u8>),
}
```

In `main`:

```rattle
match greeting::reply(given) {
    Reply::Line(text) => if write_all(STDOUT, &text) { EXIT_SUCCESS } else { EXIT_FAILURE },
    Reply::Help(text) => {
        // Help that can't be written has nobody to tell.
        let _ = write_all(STDOUT, &text);
        EXIT_SUCCESS
    }
    Reply::Problem(text) => {
        // If standard error can't be written, there is nobody left to tell.
        let _ = write_all(STDERR, &text);
        EXIT_USAGE
    }
}
```

**Exceptions.** A program that has to read a file between two decisions calls the library twice, once for what to read
and once for what to say.

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). See also
[EFF-DECIDE-THEN-ACT](../guide/15-effects.md#eff-decide-then-act).

## Documentation and the site

<a id="seg-cli-doc"></a>
### SEG-CLI-DOC: Say what it does, its statuses and its limit

**must** · check: review · standing: practice

The `//!` text of `src/main.rt` starts with `` `name`: `` and says in one sentence what the program does. It lists the
exit statuses, and ends with what the limit allows.

**Why.** The first sentence is the program's summary on segments.rs, and the rest is its About section. The statuses
aren't in `--help`, so this is the only place that has them. The last paragraph tells a person who can't read AnTT what
the verdict holds the program to.

**Do**

```rattle
//! `wordcount`: says how many words a file has.
//!
//! It exits with 0 if all went well, 1 if the file can't be read or the answer can't be written,
//! and 2 if the command
//! line is wrong.
//!
//! `main` carries a whole-program allowlist (`specs.allowed`): open and read files and standard
//! input, write to
//! descriptors, close what it opened, and grow the heap. It never panics, whatever is in the file.
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: [Fuchsia CLI guidelines,
Documentation](https://fuchsia.dev/fuchsia-src/development/api/cli#documentation) [[56]](../SOURCES.md#ref-56);
[Google style guides, Go: Package comments](https://google.github.io/styleguide/go/decisions#package-comments)
[[41]](../SOURCES.md#ref-41). See also [SEG-CRATE-SUMMARY](crates.md#seg-crate-summary).

<a id="seg-cli-runs"></a>
### SEG-CLI-RUNS: Add the program to `runs.py`, and capture what it prints

**must** · check: review · standing: practice

A new program gets an entry in `PROGRAMS` in `tools/segments/runs.py`, with `help=True` if it has options. What its
page shows as output is captured by running the program, and never typed.

**Why.** The page tells a newcomer what to type and what comes back. Output typed by hand is wrong after the first
change of a message. The site's build stops if a page would show a command that has no captured output. A program that
isn't in `PROGRAMS` gets only the steps to build and run it.

**Do**

```text
"wordcount": Program(
    setup=[("A file with six words:", "echo 'one two three four five six' > six.txt")],
    runs=[("How many words it has:", "./wordcount six.txt")],
    help=True),
```

Then `tools/segments/runs/capture.py` runs those commands with the programs of one proof run, and writes
`runs/runs.json`.

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). See also
[SEG-PUB-CAPTURED](changes.md#seg-pub-captured).
