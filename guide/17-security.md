<!-- SPDX-FileCopyrightText: 2026 Andrii Co. -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Untrusted input and secrets

A verdict rules out undefined behavior for every input, and panics too where the contract says so. It says nothing of
time, memory use or side channels, nothing of the stack, and nothing of whether a parser accepts exactly the language
of the standard. The rules here cover that ground: what to prove beyond safety, what to limit, and what to say plainly
because no proof reaches it.

## Input that somebody else chose

<a id="sec-parsers-are-total"></a>
### SEC-PARSERS-ARE-TOTAL: Make every parser total

**must** · check: build · standing: practice

A parser of outside data is total: for any bytes at all it ends, never panics, and gives a value or a refusal. Put
`#![total]` at the top of its crate, and don't rule out bad bytes by a `requires`.

**Why.** With the mark this is a theorem about every input and not a hope that tests support. A `requires` on the
bytes' content only moves the problem, since a caller that has just read them from a socket can't prove it. Every
parser in the house code is total.

Two guides see it otherwise. [Wuffs](https://github.com/google/wuffs/blob/main/doc/note/hermeticity.md#halting)
doesn't promise that a decoder ends, since one that ends in 99 years is no better: that is what
[SEC-LIMIT-EVERYTHING](#sec-limit-everything) is for, and the proof of an end is cheap here. [Effective
Go](https://go.dev/doc/effective_go#recover) lets a deep parser panic if the panic is caught before it leaves the
package. A panic can't be caught in Rattle, so it would end the program.

**Do**

```rattle
#![total]

/// The first field and what follows it. The field's first byte is its length. None if the bytes end
/// too early.
pub fn field(bytes: &[u8]) -> Option<(&[u8], &[u8])> {
    let &length = bytes.get(0)?;
    bytes.get(1..)?.split_at_checked(length as usize)
}
```

**Don't**

```rattle
// Accepted, but no caller that reads from outside can prove the `requires`.
pub fn field(bytes: &[u8]) -> (&[u8], &[u8])
    requires { get_or bytes.now 0 0 < length bytes.now }
```

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); [Wuffs, Hermeticity: In-Process
Sandboxing](https://github.com/google/wuffs/blob/main/doc/note/hermeticity.md#in-process-sandboxing)
[[18]](../SOURCES.md#ref-18); Microsoft Rust Guidelines
([M-PANIC-ON-BUG](https://github.com/microsoft/rust-guidelines/blob/main/src/guidelines/correctness/M-PANIC-ON-BUG.md))
[[14]](../SOURCES.md#ref-14); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: SEI CERT
([INT05-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/integers-int/int05-c))
[[23]](../SOURCES.md#ref-23). See also [API-NO-REQUIRES-ON-INPUT](06-api.md#api-no-requires-on-input).

<a id="sec-limit-everything"></a>
### SEC-LIMIT-EVERYTHING: Put a limit on everything that input chooses

**must** · check: review · standing: practice

Check every size, count and depth that comes from input before you allocate or loop by it. Compare it with a named
constant, or with a limit that the caller passes. Say in the constant's text why it has that value.

**Why.** `#![total]` promises an end, not a soon one, and no verdict bounds memory. Four bytes of input can ask for
four gigabytes. A limit from the caller is best where programs differ in what they can afford.

**Do**

```rattle
/// The most entries that a table may have, about ten times what real files have.
const ENTRIES_MOST: usize = 1000;

if count > ENTRIES_MOST {
    return Err(Fault::TooMany);
}
let mut entries = Vec::new();
if entries.try_reserve(count).is_err() {
    return Err(Fault::NoMemory);
}
```

**Don't**

```rattle
// Accepted by the prover, and one short message can take all the memory.
let mut entries = Vec::new();
if entries.try_reserve(count).is_err() {
    return Err(Fault::NoMemory);
}
```

**Sources.** [TigerStyle, Safety](https://github.com/tigerbeetle/tigerbeetle/blob/main/docs/TIGER_STYLE.md#safety)
[[15]](../SOURCES.md#ref-15); [Wuffs, Memory-Safety: Allocation-Free
APIs](https://github.com/google/wuffs/blob/main/doc/note/memory-safety.md#allocation-free-apis)
[[18]](../SOURCES.md#ref-18); Rattle threat model [[3]](../SOURCES.md#ref-3); segments-rs practice
[[8]](../SOURCES.md#ref-8). Also in: SEI CERT
([INT04-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/integers-int/int04-c),
[IDS04-J](https://cmu-sei.github.io/secure-coding-standards/sei-cert-oracle-coding-standard-for-java/rules/input-validation-and-data-sanitization-ids/ids04-j),
[MSC05-J](https://cmu-sei.github.io/secure-coding-standards/sei-cert-oracle-coding-standard-for-java/rules/miscellaneous-msc/msc05-j))
[[23]](../SOURCES.md#ref-23). See also [MEM-BOUND-BEFORE-ALLOC](11-memory.md#mem-bound-before-alloc) and
[NAME-LIMITS](04-names.md#name-limits).

<a id="sec-count-what-comes-out"></a>
### SEC-COUNT-WHAT-COMES-OUT: When you unpack, count what comes out

**should** · check: review · standing: decision

When you decompress or unpack, limit the bytes that really come out, for each entry and in all, and limit the number
of entries. Count as they come. Don't rely on a size that the input states about itself.

**Why.** A few kilobytes can unpack to many gigabytes, and the size in an archive's header is written by whoever made
the archive. A check of the stated size alone lets a liar through. A total decompressor does end, but no verdict says
that it ends before the disk or the memory is full.

**Do**

```rattle
/// The most bytes that one archive may unpack to.
const OUT_MOST: usize = 1 << 30;

/// The count after `more` bytes came out. None if that is over the limit.
fn counted(so_far: usize, more: usize) -> Option<usize>
    ensures { elim result [ Some n ↦ (n ≡ so_far + more) × (n ≤ types.OUT_MOST) | None ↦ ⊤ ] }
{
    let total = so_far.checked_add(more)?;
    if total > OUT_MOST { None } else { Some(total) }
}
```

**Exceptions.** A command that unpacks to a stream for a user who can stop it, if its text says that it has no limit.

**Sources.** SEI CERT
([IDS04-J](https://cmu-sei.github.io/secure-coding-standards/sei-cert-oracle-coding-standard-for-java/rules/input-validation-and-data-sanitization-ids/ids04-j))
[[23]](../SOURCES.md#ref-23). See also [SEC-LIMIT-EVERYTHING](#sec-limit-everything).

<a id="sec-no-recursion-on-input"></a>
### SEC-NO-RECURSION-ON-INPUT: Don't let input choose the depth of recursion

**must** · check: review · standing: practice

Walk nested input with a loop, an explicit stack and a named limit on the depth. Refuse what is nested deeper.
[FLOW-NO-INPUT-RECURSION](09-flow.md#flow-no-input-recursion) has the rule in full.

**Why.** No contract rules out running out of stack, so a total, proved parser can still be killed by a message that
is nothing but opening brackets. The process then dies without a word. How deep it gets depends on the build: at `o3`
some short programs overflow at a depth of about 100.

**Do**

```rattle
/// The deepest nesting that is read.
const DEPTH_MOST: usize = 64;

if depth == DEPTH_MOST {
    return Err(Fault::TooDeep);
}
depth += 1;
```

**Exceptions.** Recursion whose depth has a small bound that input can't move, such as the digits of a `u64`.

**Sources.** Rattle threat model [[3]](../SOURCES.md#ref-3); [TigerStyle,
Safety](https://github.com/tigerbeetle/tigerbeetle/blob/main/docs/TIGER_STYLE.md#safety) [[15]](../SOURCES.md#ref-15);
segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: SEI CERT
([MEM05-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/memory-management-mem/mem05-c))
[[23]](../SOURCES.md#ref-23).

<a id="sec-one-reading"></a>
### SEC-ONE-READING: Promise one encoding where the format has one

**should** · check: review · standing: practice

Where a standard allows one encoding only for each value, say so in the contract, by two clauses. One says that what
was accepted is the canonical form of the result. The other says that the canonical form of a value is read back as
that value.

**Why.** If two texts give the same value, a signature or a hash over the one says nothing of the other, and two
programs can read one message in two ways. The first clause rules that out. The second stops a decoder that refuses
everything from meeting the first.

**Do**

```rattle
pub fn unsigned<'a>(contents: &'a [u8]) -> Option<&'a [u8]>
    ensures one_encoding {
        elim result [
          | Some m ↦ (contents.now ≡ specs.unsigned m.now) × (specs.is_minimal m.now ≡ true)
          | None ↦ ⊤
        ]
    }
    ensures reads_back {
        (m : List ℕ) → specs.is_minimal m ≡ true → contents.now ≡ specs.unsigned m
            → result ≡ Some (record { now = m })
    }
```

**Exceptions.** A format that has several encodings by design, such as JSON. State only the second clause there.

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: SEI CERT
([MSC10-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/miscellaneous-msc/msc10-c))
[[23]](../SOURCES.md#ref-23). See also [CON-BOTH-WAYS](12-contracts.md#con-both-ways).

<a id="sec-refuse"></a>
### SEC-REFUSE: Refuse what the standard doesn't allow

**should** · check: review · standing: practice

Refuse input that the standard doesn't allow. Don't repair it and don't guess what was meant. Say in the error what
was wrong, as [the chapter on errors](07-errors.md) describes.

**Why.** Two programs that repair the same message in different ways disagree about what it says, and an attacker can
use the difference to get past the one that checks. A strict parser is also easier to specify, since each text has one
meaning or none.

**Do**

```rattle
// Bits at the end that no byte uses have to be zero.
if rest % 16 != 0 {
    return Err(Fault::LooseBits);
}
```

**Don't**

```rattle
// Unwise: many texts now decode to the same bytes.
let _ignored = rest % 16;
```

**Exceptions.** Formats whose real messages break the rules all the time, such as mail. Then the crate's text says how
faults are read.

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8); s2n [[20]](../SOURCES.md#ref-20). Also in: SEI CERT
([MSC10-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/miscellaneous-msc/msc10-c),
[ERR34-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/rules/error-handling-err/err34-c))
[[23]](../SOURCES.md#ref-23); [Rust API Guidelines,
C-VALIDATE](https://rust-lang.github.io/api-guidelines/dependability.html#c-validate) [[10]](../SOURCES.md#ref-10).

<a id="sec-check-last-form"></a>
### SEC-CHECK-LAST-FORM: Check input in the form in which it is used

**should** · check: review · standing: decision

Decode, unescape and normalize first, and check last. After the check, don't change the text again. Where you can, let
the check return the checked value, so that nothing else is at hand to use.

**Why.** A check speaks of the text that it saw. If `%2e%2e` is decoded after the check for `..`, the check has passed
a path that it was written to stop. A contract has the same limit: it says that this list of bytes is safe, and says
nothing of another list that is made from it later.

**Do**

```text
bytes from the request, then percent-decoding, then the check of the path, then the open
```

**Don't**

```text
bytes from the request, then the check of the path, then percent-decoding, then the open
```

**Sources.** SEI CERT
([IDS01-J](https://cmu-sei.github.io/secure-coding-standards/sei-cert-oracle-coding-standard-for-java/rules/input-validation-and-data-sanitization-ids/ids01-j),
[IDS11-J](https://cmu-sei.github.io/secure-coding-standards/sei-cert-oracle-coding-standard-for-java/rules/input-validation-and-data-sanitization-ids/ids11-j),
[MSC10-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/miscellaneous-msc/msc10-c))
[[23]](../SOURCES.md#ref-23). See also [API-INVARIANT-IN-TYPE](06-api.md#api-invariant-in-type).

<a id="sec-paths"></a>
### SEC-PATHS: Check a path before you open it

**should** · check: review · standing: practice

Before a program opens a path that came from input, check that it stays inside the folder that it is meant for. Do it
in a function with a contract that says which paths pass.

**Why.** A path that was parsed without a fault is still untrusted: `..`, a leading `/` or an empty segment can lead
out of the folder. The check is on text only. A link inside the folder can still lead out of it, so where links may
occur, the program also has to open the file in a way that doesn't follow them out. Linux's `openat2` with
`RESOLVE_BENEATH` does that, and Rattle's library has the call. SEI CERT
([FIO02-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/input-output-fio/fio02-c),
[FIO16-J](https://cmu-sei.github.io/secure-coding-standards/sei-cert-oracle-coding-standard-for-java/rules/input-output-fio/fio16-j))
goes another way: turn the path into its canonical form with the file system's help, and judge that. This guide
refuses instead, because a check on text can be proved, and because the file system can change between the two steps.

**Do**

```rattle
/// Whether the path is one or more safe segments with a `/` between each two.
pub fn is_safe_rel(path: &[u8]) -> bool
    ensures { result ≡ specs.safe_from 0 0 path.now }
```

```rattle
if !is_safe_rel(name) {
    return Err(Fault::Outside);
}
```

**Sources.** Rattle threat model [[3]](../SOURCES.md#ref-3); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in:
SEI CERT
([IDS04-J](https://cmu-sei.github.io/secure-coding-standards/sei-cert-oracle-coding-standard-for-java/rules/input-validation-and-data-sanitization-ids/ids04-j),
[POS01-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/posix-pos/pos01-c))
[[23]](../SOURCES.md#ref-23).

<a id="sec-terminal"></a>
### SEC-TERMINAL: Make foreign text harmless before a terminal shows it

**should** · check: review · standing: practice

Text that somebody else chose, such as a file's name or a field of a certificate, goes to a terminal only after the
bytes that a terminal would obey are shown as numbers. That holds for error messages too.

**Why.** An escape sequence can clear the screen, change what earlier lines say or set the window's title. Characters
that turn or hide other text can make a name look like another. A user then decides on what the attacker wrote and not
on what the program said.

**Do**

```rattle
const DIGITS: &[u8; 16] = b"0123456789abcdef";

/// Adds text that somebody else chose. All but printable ASCII is shown as `\x` and two digits, and
/// so is `\` itself.
fn push_visible(out: &mut Vec<u8>, text: &[u8]) -> Result<(), Fault> {
    for &byte in text {
        let shown = [b'\\', b'x', DIGITS[(byte >> 4) as usize], DIGITS[(byte & 15) as usize]];
        let is_plain = byte >= 32 && byte < 127 && byte != b'\\';
        let added = if is_plain {
            out.try_extend_from_copies(&[byte])
        } else {
            out.try_extend_from_copies(&shown)
        };
        if added.is_err() {
            return Err(Fault::NoMemory);
        }
    }
    Ok(())
}
```

**Exceptions.** Output that was asked for as raw bytes, such as that of a decoder which writes to a file or a pipe.

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: [Google style guides, Go Decisions: Use
%q](https://google.github.io/styleguide/go/decisions#use-percent-q) [[41]](../SOURCES.md#ref-41).

<a id="sec-one-log-line"></a>
### SEC-ONE-LOG-LINE: Let foreign text never end a line of a log

**should** · check: review · standing: decision

Show line ends and other control bytes as numbers when text from outside goes into a log file, not only when it goes
to a terminal.

**Why.** A log is read a line at a time, by people and by programs. A user whose name contains a line end can write a
second line in the log, with any time and any event in it, and nobody can tell it from a true one. The function that
[SEC-TERMINAL](#sec-terminal) asks for does this too, so one function serves both.

**Do**

```text
login refused for bob\x0a2026-12-27 login accepted for admin
```

**Don't**

```text
login refused for bob
2026-12-27 login accepted for admin
```

**Sources.** SEI CERT
([IDS03-J](https://cmu-sei.github.io/secure-coding-standards/sei-cert-oracle-coding-standard-for-java/rules/input-validation-and-data-sanitization-ids/ids03-j))
[[23]](../SOURCES.md#ref-23).

<a id="sec-escape-for-reader"></a>
### SEC-ESCAPE-FOR-READER: Escape foreign text for the language that it goes into

**should** · check: review · standing: decision

Where text from outside is written into HTML, SQL, a header or any other language, escape it at that place, by that
language's own rules, in one total function. Its contract, or its text and tests, say that the result can't end the
text around it.

**Why.** Text is harmless until something interprets it, and each interpreter has its own characters that matter. So
there is no cleaning once for all: what is safe in a page isn't safe in a query. Escaping at the point of writing also
keeps the stored text as it came. [SEC-TERMINAL](#sec-terminal) is the same rule for a terminal.

**Do**

```rattle
/// Adds text to a page of HTML, between two tags or inside a quoted attribute.
fn push_html(out: &mut Vec<u8>, text: &[u8]) -> Result<(), Fault> {
    for &byte in text {
        let added = match byte {
            b'&' => out.try_extend_from_copies(b"&amp;"),
            b'<' => out.try_extend_from_copies(b"&lt;"),
            b'>' => out.try_extend_from_copies(b"&gt;"),
            b'"' => out.try_extend_from_copies(b"&quot;"),
            b'\'' => out.try_extend_from_copies(b"&#39;"),
            _ => out.try_extend_from_copies(&[byte]),
        };
        if added.is_err() {
            return Err(Fault::NoMemory);
        }
    }
    Ok(())
}
```

**Exceptions.** An interface that takes the values apart from the text, such as a query with parameters, is better
than any escaping.

**Sources.** SEI CERT
([STR02-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/characters-and-strings-str/str02-c),
[IDS51-J](https://cmu-sei.github.io/secure-coding-standards/sei-cert-oracle-coding-standard-for-java/recommendations/input-validation-and-data-sanitization-ids/ids51-j))
[[23]](../SOURCES.md#ref-23).

## Files and rights

<a id="sec-open-once"></a>
### SEC-OPEN-ONCE: Act on a path by one call, then ask the open file

**should** · check: review · standing: decision

Don't test a path and then open, make or remove it by a second call. Make the one call that fails if the state is
wrong, and handle its error. Ask everything else, such as the kind, the size and the owner, of the open descriptor.

**Why.** A path is looked up anew by each call, and between two calls another process can put something else there,
such as a link to a file that the attacker can't write but the program can. So the answer to the first call says
nothing of what the second one meets. A proof doesn't close the gap: it speaks of the path's text and of the calls,
and no contract says what a name points to. An open descriptor stays on one file.

**Do**

```rattle
// O_WRONLY, O_CREAT, O_EXCL, O_NOFOLLOW, O_NOCTTY and O_CLOEXEC. It fails if the name is taken.
let fd = sys::openat(AT_FDCWD, b"key.new\0", 0xa01c1, 0o600);
```

**Don't**

```text
stat the name; if there is nothing, open it to write
```

With `std::fs`, `create_new` of `OpenOptions` is that call. `File::metadata` asks the open file, and `fs::metadata`
looks the path up again.

**Sources.** SEI CERT
([FIO45-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/rules/input-output-fio/fio45-c),
[FIO01-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/input-output-fio/fio01-c),
[POS35-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/rules/posix-pos/pos35-c),
[FIO24-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/input-output-fio/fio24-c))
[[23]](../SOURCES.md#ref-23); [Ruby Style Guide, Atomic File
Operations](https://rubystyle.guide/#atomic-file-operations) [[40]](../SOURCES.md#ref-40). See also
[SEC-PATHS](#sec-paths).

<a id="sec-regular-file"></a>
### SEC-REGULAR-FILE: Check that a file from outside is a regular file

**should** · check: review · standing: decision

If a path came from outside and a file is expected, open it with `O_NONBLOCK`, ask the descriptor for its kind by
`fstat`, and refuse anything but a regular file.

**Why.** A name can stand for a pipe or a device. To open a pipe for reading waits until somebody writes to it, which
may be never, and to open some devices does something by itself. In Rattle there is one more reason: the machine model
takes it that a program opens no special file, and nothing checks that
([EFF-STD-DESCRIPTORS](15-effects.md#eff-std-descriptors)). The check comes after the open, so it stops what a program
would read or write, and not what the open itself does. For names from strangers keep the folder free of such files
too.

**Do**

```rattle
/// Whether the descriptor is open on a regular file.
fn is_regular(fd: u32) -> bool
    always io { ⊤ }
{
    let mut status = [0u8; 144];
    if sys::fstat(fd, &mut status) != 0 {
        return false;
    }
    // The mode is at 24. Its top four bits are the kind, and 8 is a regular file.
    let mode = u32::from_le_bytes([status[24], status[25], status[26], status[27]]);
    mode >> 12 & 15 == 8
}
```

**Exceptions.** A path that the user typed for a program with the user's own rights. `/dev/stdin` and a named pipe are
fair there.

**Sources.** SEI CERT
([FIO32-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/rules/input-output-fio/fio32-c))
[[23]](../SOURCES.md#ref-23).

<a id="sec-shared-folders"></a>
### SEC-SHARED-FOLDERS: Keep temporary files where nobody else can write

**should** · check: review · standing: decision

Put a temporary file in a folder that only its user can write to, best beside the file that it will replace. If it has
to be in a shared folder such as `/tmp`, create it with a random name, exclusively and with the mode 0600, and remove
it at the end.

**Why.** Where others may write, they can guess a name and take it first, put a link in its place, or remove or swap
the file while you use it. Beside its target, the file can also be put in place by one `rename`, which doesn't work
across file systems. A panic runs no destructor, so a file may be left behind after a crash, and the next run has to
cope with it.

**Sources.** SEI CERT
([FIO21-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/input-output-fio/fio21-c),
[FIO15-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/input-output-fio/fio15-c),
[FIO00-J](https://cmu-sei.github.io/secure-coding-standards/sei-cert-oracle-coding-standard-for-java/rules/input-output-fio/fio00-j),
[FIO03-J](https://cmu-sei.github.io/secure-coding-standards/sei-cert-oracle-coding-standard-for-java/rules/input-output-fio/fio03-j))
[[23]](../SOURCES.md#ref-23). See also [SEC-OPEN-ONCE](#sec-open-once).

<a id="sec-file-mode"></a>
### SEC-FILE-MODE: Give a new file its mode in the call that makes it

**should** · check: review · standing: decision

Pass the permissions in the call that creates a file: 0600 for a file with a secret in it. Never create it open to
others and narrow it afterwards.

**Why.** Between the two calls others can open the file, and a descriptor that is open then stays open after the mode
has changed. The library's default for a new file is 0666 less the user's umask, which often lets everybody read it.

**Do**

```rattle
options.write(true).create_new(true).mode(0o600);
```

Here `options` is an `OpenOptions` of `std::fs`, and `mode` comes from `std::os::unix::fs::OpenOptionsExt`.

**Exceptions.** To widen the mode later is fine, such as giving a new file the mode of the one that it replaces.

**Sources.** SEI CERT
([FIO06-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/input-output-fio/fio06-c),
[FIO01-J](https://cmu-sei.github.io/secure-coding-standards/sei-cert-oracle-coding-standard-for-java/rules/input-output-fio/fio01-j))
[[23]](../SOURCES.md#ref-23).

<a id="sec-drop-rights"></a>
### SEC-DROP-RIGHTS: Run with few rights, and give up the rest early

**should** · check: review · standing: decision

Have a program started with only the rights that it needs. If it holds more than that, let it give them up before it
reads any input, check the result of each such call, and end if one fails.

**Why.** A mistake in a program can do as much harm as its rights allow. A limit on system calls doesn't replace this,
since an allowed `openat` opens whatever the user may open. SEI CERT describes how a program that starts as root
changes to another user: first the extra groups, then the group, then the user, since the last step takes away the
right to the others, and then a check that the way back is closed. Rattle's library leaves those calls out on purpose,
so a program without foreign code can't change its user. That is the job of what starts it: a service manager that
sets the user and hands over the open port. What the program can do for itself is in `std::os::linux`: `capset` gives
up capabilities, `prctl_set_no_new_privs` rules out new ones, and the `landlock_` calls close off files and ports.
Make them before you start threads, since a thread's rights are its own.

**Exceptions.** A tool that people run for themselves, with their own rights and on their own files.

**Sources.** SEI CERT
([POS36-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/rules/posix-pos/pos36-c),
[POS37-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/rules/posix-pos/pos37-c),
[POS02-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/posix-pos/pos02-c))
[[23]](../SOURCES.md#ref-23). See also [EFF-LIMIT-ON-MAIN](15-effects.md#eff-limit-on-main).

## Secrets

<a id="sec-constant-time"></a>
### SEC-CONSTANT-TIME: Let no time depend on a secret

**must** · check: review · standing: practice

In code that handles a secret, no branch, no memory address and no operation of variable time depends on it. Division,
remainder and a shift by a secret amount count as such operations. The crate's `//!` text says so in one sentence,
names the exceptions, and says that this is measured and not proved.

**Why.** Rattle has no notion of time, so no verdict covers this, and the optimizer may turn a mask back into a
branch. What can be done is to write the code so, review it, and measure the build that is shipped. Of 67 house crates
for cryptography, 53 have the sentence.

**Do**

```rattle
//! No branch or memory address depends on a private key. That is by construction and measured, not
//! proved.

/// `a` where the mask is all ones, `b` where it is zero.
fn select(mask: u64, a: u64, b: u64) -> u64 {
    (a & mask) | (b & !mask)
}
```

**Don't**

```rattle
// Accepted, and proved to give the right number. The time tells what the bit was.
fn select(bit: u64, a: u64, b: u64) -> u64 {
    if bit == 1 { a } else { b }
}
```

**Exceptions.** Branches on public values, such as the length of a message or the bits of a public exponent. Name them
in the text.

**Sources.** Rattle threat model [[3]](../SOURCES.md#ref-3); [BoringSSL,
`crypto/internal.h`](https://github.com/google/boringssl/blob/main/crypto/internal.h) [[19]](../SOURCES.md#ref-19);
segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="sec-compare-secrets"></a>
### SEC-COMPARE-SECRETS: Compare secrets in a time that doesn't tell

**must** · check: review · standing: decision

Compare secrets, tags and MACs with a function whose time depends on the lengths alone. Give that function a name that
no comparison with an early end has, anywhere in the project.

**Why.** A comparison that stops at the first difference tells an attacker how many bytes were right, and a tag can
then be guessed byte by byte. The name matters because a reader checks the call and not the body. House code shows the
trap: `same` doesn't stop early in 11 places and does, or is `==`, in 39. The guide asks for one name with one
meaning.

**Do**

```rattle
/// Whether two tags are equal, in a time that doesn't depend on where they differ.
pub fn same(a: &[u8; 16], b: &[u8; 16]) -> bool
    ensures equal { result ≡ true → a.now ≡ b.now }
    ensures other { result ≡ false → a.now ≢ b.now }
{
    let mut diff = 0u8;
    for i in 0..16usize {
        diff |= a[i] ^ b[i];
    }
    diff == 0
}
```

**Don't**

```rattle
// Accepted, and it meets the same contract. It stops at the first byte that differs.
if tag == expected {
```

**Sources.** [BoringSSL, `crypto/internal.h`](https://github.com/google/boringssl/blob/main/crypto/internal.h)
[[19]](../SOURCES.md#ref-19); segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="sec-no-assert-on-secrets"></a>
### SEC-NO-ASSERT-ON-SECRETS: Fold a check on a secret into the result

**should** · check: review · standing: practice

Don't leave a function early because a secret value is wrong. Gather all such faults in one value without branching,
and decide once, at the end, where the answer is public.

**Why.** An early return is a branch, and which check failed is often what an attacker needs to know, as with the
padding of a decrypted message. One answer for all faults also gives away less than a precise one. Elsewhere this
guide asks for precise errors, and here it asks for the opposite.

**Do**

```rattle
/// Zero if every byte of the padding is zero. It reads them all.
fn padding_faults(padding: &[u8]) -> u8 {
    let mut faults = 0;
    for &byte in padding {
        faults |= byte;
    }
    faults
}
```

**Don't**

```rattle
// Unwise: the time says where the first wrong byte is.
for &byte in padding {
    if byte != 0 {
        return Err(Fault::Padding);
    }
}
```

**Sources.** [BoringSSL, `crypto/internal.h`](https://github.com/google/boringssl/blob/main/crypto/internal.h)
[[19]](../SOURCES.md#ref-19); segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="sec-secret-types"></a>
### SEC-SECRET-TYPES: Give secrets a type that isn't `Copy`

**should** · check: review · standing: plan

A type that holds a secret doesn't derive `Copy`, so that each copy is visible in the code. Where a secret is done
with and its memory lives on, clear it, as [SEC-CLEAR-BY-CALL](#sec-clear-by-call) says.

**Why.** A `Copy` type is duplicated by any use, without a trace, and it can't have a destructor. No verdict covers
what stays in memory, and an optimizer may remove a write that nothing reads later, so clearing is a second line of
defense and not a promise. House code doesn't follow this yet: its private key types are `Copy` and aren't cleared.

**Do**

```rattle
/// A private key. It isn't `Copy`, so a second one has to be asked for. It isn't `Drop` either, so
/// the build refuses code that forgets it.
pub struct PrivateKey {
    bytes: Box<[u8; 32]>,
}
```

**Don't**

```rattle
// Accepted, but every use may leave another copy behind.
#[derive(Clone, Copy, Drop)]
pub struct PrivateKey {
    bytes: [u8; 32],
}
```

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); Rattle threat model [[3]](../SOURCES.md#ref-3); [s2n,
s2n_stuffer](https://github.com/aws/s2n-tls/blob/main/docs/DEVELOPMENT-GUIDE.md#s2n_stuffer-a-streaming-buffer)
[[20]](../SOURCES.md#ref-20); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: SEI CERT
([MEM03-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/memory-management-mem/mem03-c),
[MSC06-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/miscellaneous-msc/msc06-c),
[OBJ07-J](https://cmu-sei.github.io/secure-coding-standards/sei-cert-oracle-coding-standard-for-java/rules/object-orientation-obj/obj07-j))
[[23]](../SOURCES.md#ref-23); [Comprehensive Rust,
Copy](https://google.github.io/comprehensive-rust/idiomatic/foundations-api-design/predictable-api/common-traits/copy.html)
[[16]](../SOURCES.md#ref-16); [Arti, Zeroize
strategy](https://gitlab.torproject.org/tpo/core/arti/-/blob/main/doc/dev/ZeroizeStrategy.md)
[[22]](../SOURCES.md#ref-22); [RustCrypto, zeroize](https://github.com/RustCrypto/utils/tree/master/zeroize)
[[21]](../SOURCES.md#ref-21).

<a id="sec-clear-by-call"></a>
### SEC-CLEAR-BY-CALL: Clear a secret by a call that can't be forgotten

**should** · check: review · standing: decision

Don't leave a step that security needs, such as clearing a key, to an `impl Drop` alone. Leave the type linear,
without `Drop`, and give it a method that takes `self`, does the step and ends the value.

**Why.** A destructor is easily skipped, and nothing shows it: `exit` runs none, and a value in a static or an `Rc`
cycle never gets one. With a linear type the build refuses each path that forgets the call, an early `?` included. Two
limits stay. A panic or a stack overflow ends the process without the call, which is one reason for
[SEC-CORE-DUMPS](#sec-core-dumps). And as [SEC-SECRET-TYPES](#sec-secret-types) says, no verdict covers what stays in
memory: the build shows that `clear` is called, and not that no copy is left. Keep the bytes in a `Box`, so that
moving the key moves a pointer, and pass them to `black_box` after the write, so that the optimizer has a reason to
keep it.

**Do**

```rattle
impl PrivateKey {
    /// Overwrites the key and gives its memory back. Nothing proves that the write reaches memory.
    pub fn clear(self) {
        let PrivateKey { mut bytes } = self;
        *bytes = [0; 32];
        black_box(&*bytes);
    }
}
```

**Don't**

```rattle
// Refused: if the message is empty, the `?` leaves without a word about the key.
fn sign(key: PrivateKey, message: &[u8]) -> Option<u8> {
    let first = *message.get(0)?;
    key.clear();
    Some(first)
}
```

**Sources.** [ANSSI Rust guide, LANG-DROP-SEC](https://anssi-fr.github.io/rust-guide/standard.html#LANG-DROP-SEC)
[[24]](../SOURCES.md#ref-24); [Comprehensive Rust, Drop can be
skipped](https://google.github.io/comprehensive-rust/idiomatic/leveraging-the-type-system/raii/drop_skipped.html)
[[16]](../SOURCES.md#ref-16); Rattle guide [[1]](../SOURCES.md#ref-1). See also
[TYPE-LINEAR-ON-PURPOSE](10-types.md#type-linear-on-purpose).

<a id="sec-core-dumps"></a>
### SEC-CORE-DUMPS: Keep a crash from writing keys to disk

**should** · check: review · standing: decision

A program that holds keys or passwords turns off its memory image before it reads the first one, by
`prctl_set_dumpable(4, 0)`, and ends if that fails. Whoever starts it sets the limit for core files to 0 as well.

**Why.** In Rattle a panic ends the process by `SIGILL` and a stack overflow by `SIGTRAP`, and upstream says that
either may leave a core file. That file has all of the program's memory in it, keys included, and it may go to a disk
or to a service that collects crashes. Many systems turn it off, but the program can't know that. SEI CERT advises to
set the limit for core files to 0 and to lock the pages of a secret in memory. Rattle's library can't do either: its
`prlimit64` only reads a limit, and it has no `mlock`, so a secret can still reach the disk through swap. It does let
a process mark itself as not dumpable. Linux then writes no core file for it, and other processes of the user can't
attach to it without special rights. No proof covers any of this.

**Do**

```rattle
/// The request of `prctl` that says whether the process may leave a core file, and its value for "no".
const PR_SET_DUMPABLE: u32 = 4;
const NOT_DUMPABLE: usize = 0;

if sys::prctl_set_dumpable(PR_SET_DUMPABLE, NOT_DUMPABLE) != 0 {
    return EXIT_FAILURE;
}
```

Here `sys` is `std::os::linux`, and the program's limit has `call_named "prctl_set_dumpable"`.

**Exceptions.** A program that can't panic still needs it, since a stack overflow can come at any call.

**Sources.** SEI CERT
([MEM06-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/memory-management-mem/mem06-c),
[MSC18-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/miscellaneous-msc/msc18-c))
[[23]](../SOURCES.md#ref-23); Rattle guide [[1]](../SOURCES.md#ref-1); Rattle threat model [[3]](../SOURCES.md#ref-3).
See also [ERR-PANIC-IS-A-GOAL](07-errors.md#err-panic-is-a-goal).

<a id="sec-secret-no-way-out"></a>
### SEC-SECRET-NO-WAY-OUT: Give a secret no way into a message

**should** · check: review · standing: practice

Wrap a secret that a program carries, such as a password or a token, in a type with a private field. No function gives
its bytes back. The module offers only the one use that the secret has, such as writing it into a request.

**Why.** Secrets reach logs by accident: somebody prints a whole request to look for a fault. If there is no function
that returns the bytes, the build refuses the accident. A contract on the one use can also say where the bytes go.

**Do**

```rattle
/// A secret. Nothing gives its text back. It can only be written into a request, by `put_field`.
pub struct Secret<'a> {
    text: &'a [u8],
}
```

**Don't**

```rattle
// Unwise: the bytes can go anywhere from here.
impl<'a> Secret<'a> {
    pub fn text(&self) -> &'a [u8] {
        self.text
    }
}
```

**Sources.** Microsoft Rust Guidelines
([M-PUBLIC-DEBUG](https://github.com/microsoft/rust-guidelines/blob/main/src/guidelines/universal/M-PUBLIC-DEBUG.md))
[[14]](../SOURCES.md#ref-14); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: SEI CERT
([FIO13-J](https://cmu-sei.github.io/secure-coding-standards/sei-cert-oracle-coding-standard-for-java/rules/input-output-fio/fio13-j))
[[23]](../SOURCES.md#ref-23); [Comprehensive Rust,
Debug](https://google.github.io/comprehensive-rust/idiomatic/foundations-api-design/predictable-api/common-traits/debug.html)
[[16]](../SOURCES.md#ref-16); [Google style guides, Go Best Practices: Logging
errors](https://google.github.io/styleguide/go/best-practices#error-logging) [[41]](../SOURCES.md#ref-41); [Arti,
Safelogging](https://gitlab.torproject.org/tpo/core/arti/-/blob/main/doc/dev/Safelogging.md)
[[22]](../SOURCES.md#ref-22).

<a id="sec-no-secret-in-source"></a>
### SEC-NO-SECRET-IN-SOURCE: Keep keys out of the source

**should** · check: review · standing: decision

No key, password or token stands in the source, and none in a test's data, unless it is a published test value. Then a
comment names where it was published. A program reads its secrets when it runs.

**Why.** What is in the source is in the executable, in the repository's history and in every copy of both, and it can
be changed only by a new release. Here it goes further still: the proofs see a constant's value, so it can be in files
that a build writes too. A test key without a source looks like a leaked one, and somebody will have to find out.

**Do**

```rattle
/// The private key of RFC 8032 section 7.1, test 1. It is public and protects nothing.
```

**Sources.** SEI CERT
([MSC41-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/rules/miscellaneous-msc/msc41-c),
[MSC03-J](https://cmu-sei.github.io/secure-coding-standards/sei-cert-oracle-coding-standard-for-java/rules/miscellaneous-msc/msc03-j))
[[23]](../SOURCES.md#ref-23). See also [TEST-INDEPENDENT-VALUES](16-tests.md#test-independent-values).

<a id="sec-random"></a>
### SEC-RANDOM: Get random bytes from the system, in the program

**must** · check: review · standing: practice

The program asks the system for random bytes with `getrandom`, checks that it got as many as it asked for, and passes
them to the library. A library never makes its own, and never falls back to the time or a counter.

**Why.** A key is as strong as its random bytes, and a contract can't say that bytes are random. So the one place that
gets them has to be easy to find and to review. As arguments they also let tests use the standard's own values.

**Do**

```rattle
let mut seed = [0u8; 32];
if sys::getrandom(&mut seed, 0) != 32 {
    return EXIT_FAILURE;
}
let key = PrivateKey::new(&seed);
```

Here `sys` is `std::os::linux`, and the program's limit has `call_named "getrandom"`.

**Don't**

```rattle
// Unwise: if the call fails, the seed is all zeros, and everybody knows the key.
let _ = sys::getrandom(&mut seed, 0);
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: SEI CERT
([MSC30-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/rules/miscellaneous-msc/msc30-c),
[MSC32-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/rules/miscellaneous-msc/msc32-c),
[MSC02-J](https://cmu-sei.github.io/secure-coding-standards/sei-cert-oracle-coding-standard-for-java/rules/miscellaneous-msc/msc02-j))
[[23]](../SOURCES.md#ref-23); [Google style guides, Go Decisions:
crypto/rand](https://google.github.io/styleguide/go/decisions#crypto-rand) [[41]](../SOURCES.md#ref-41). See also
[EFF-TIME-AND-RANDOM-ARE-ARGUMENTS](15-effects.md#eff-time-and-random-are-arguments).

<a id="sec-nonce-once"></a>
### SEC-NONCE-ONCE: Make a value for one use a type that can be used once

**should** · check: review · standing: decision

Give a nonce, or any value that is good for one use, a type of its own without `Copy`, `Clone` or a public
constructor, and take it by value where it is used up. Leave it linear, without `Drop`, if it must not be lost either.
Say in the `//!` text why two runs don't make the same one.

**Why.** Many ciphers lose their protection altogether if a nonce is used twice with one key. An array of bytes can be
passed twice and nothing complains. A value that is moved can't be, so the build refuses the second use. That holds
for one value in one run. A counter that starts at zero in each run makes the same nonces again under the same key,
and no type shows that.

**Do**

```rattle
/// A number that is good for one message. Only `Nonces::take` makes one.
pub struct Nonce {
    number: u64,
}

impl Nonces {
    /// The next nonce. None when the numbers have run out.
    pub fn take(&mut self) -> Option<Nonce>
        ensures {
            elim result [
              | Some n ↦ (n.number ≡ self.old.next) × (n.number < self.new.next)
              | None ↦ ⊤
            ]
        }
    {
        let number = self.next;
        self.next = number.checked_add(1)?;
        Some(Nonce { number })
    }
}

/// Seals `text` in place. The nonce is used up.
pub fn seal(key: &[u8; 32], nonce: Nonce, text: &mut [u8])
```

**Don't**

```rattle
// Refused: the first call has taken the nonce.
seal(&key, nonce, first);
seal(&key, nonce, second);
```

**Exceptions.** A crate that is only the cipher takes the nonce as bytes, since the standard's tests choose it. Its
text then says that the caller must not repeat one.

**Sources.** [Comprehensive Rust, Single-use
values](https://google.github.io/comprehensive-rust/idiomatic/leveraging-the-type-system/borrow-checker-invariants/single-use-values.html)
[[16]](../SOURCES.md#ref-16). See also [TYPE-LINEAR-ON-PURPOSE](10-types.md#type-linear-on-purpose).

## What strangers and callers get

<a id="sec-error-tells-little"></a>
### SEC-ERROR-TELLS-LITTLE: Tell a stranger little about a failure

**should** · check: review · standing: decision

Keep two texts for a failure that a stranger can cause: the full reason for the operator's log, and for the stranger
one that names nothing of the inside. That means no path, no version, and no difference between "there is none" and
"you may not see it".

**Why.** The words of an error, and even which error it is, tell an attacker which files and users exist and what runs
there. The chapter on errors asks for precise reasons, and that still holds inside the program: a precise variant goes
to the log, and the place that answers the stranger turns it into a plain one.

**Do**

```text
log:     request 8842: can't read /srv/keys/client.pem: permission denied
answer:  404 not found
```

**Exceptions.** What is wrong with the stranger's own message, such as a missing field, is theirs to know, unless it
comes from a check on a secret: see [SEC-NO-ASSERT-ON-SECRETS](#sec-no-assert-on-secrets).

**Sources.** SEI CERT
([ERR01-J](https://cmu-sei.github.io/secure-coding-standards/sei-cert-oracle-coding-standard-for-java/rules/exceptional-behavior-err/err01-j))
[[23]](../SOURCES.md#ref-23).

<a id="sec-safe-defaults"></a>
### SEC-SAFE-DEFAULTS: Make the safe choice the one that needs no words

**should** · check: review · standing: decision

What a caller gets by saying nothing is the safe choice: certificates checked, old versions off. A weaker mode has to
be asked for, by a name that says what is lost.

**Why.** Most callers take what `new` gives them and never read on. If that is the weak mode, most programs have it. A
name such as `without_certificate_check` also shows up in a review and in a search, and an argument `false` doesn't.

**Do**

```rattle
impl Settings {
    pub fn new() -> Settings
        ensures { result.checks_certificate ≡ true }
    {
        Settings { checks_certificate: true }
    }

    /// Anybody on the way can then pose as the server.
    pub fn without_certificate_check(self) -> Settings {
        Settings { checks_certificate: false }
    }
}
```

**Sources.** SEI CERT
([API10-C](https://cmu-sei.github.io/secure-coding-standards/sei-cert-c-coding-standard/recommendations/application-programming-interfaces-api/api10-c))
[[23]](../SOURCES.md#ref-23). See also [TYPE-ENUM-NOT-BOOL](10-types.md#type-enum-not-bool).

## Saying what isn't covered

<a id="sec-say-what-is-missing"></a>
### SEC-SAY-WHAT-IS-MISSING: Say what a security crate doesn't do

**must** · check: review · standing: practice

The `//!` text of a crate that others rely on for security says what it leaves out: which modes or checks are missing,
whether its time depends on secrets, and which properties are only tested.

**Why.** "Proved" on a page about cryptography is easily read as "secure". Most readers never open the contracts, so
the limits have to stand where they look first. A missing check that is written down is a task. One that isn't is a
hole.

**Do**

```rattle
//! Opens and seals messages with a key that both sides have.
//!
//! Proved: it is total and never panics, and a message that isn't authentic gives no bytes. Only
//! tested: that the
//! cipher is the standard's. Neither: that its time doesn't depend on the key, which is measured.
//! It doesn't notice a
//! message that is sent twice: the caller has to count them.
```

**Don't**

```rattle
//! Formally verified, secure encryption.
```

**Sources.** Rattle threat model [[3]](../SOURCES.md#ref-3); segments skill [[7]](../SOURCES.md#ref-7); segments-rs
practice [[8]](../SOURCES.md#ref-8). See also [DOC-PROVED-TESTED](05-docs.md#doc-proved-tested) and
[TRUST-NOT-COVERED](19-trust.md#trust-not-covered).
