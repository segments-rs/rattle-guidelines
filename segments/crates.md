<!-- SPDX-FileCopyrightText: 2026 Andrii Co. -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Crates as segments

A crate of this project is published on https://segments.rs as a segment, and its source is all that the site knows of
it. So these rules are about names that can't be taken back, text that strangers read first, and files that a tool reads.
They come on top of [the language's rules on crates](../guide/02-crates.md).

Counts are of the 478 crates in the repository in December 2026: 374 libraries, of which 296 are neither generated nor
part of the documents or tools, and 104 programs.

## What a segment is

<a id="seg-crate-is-a-segment"></a>
### SEG-CRATE-IS-A-SEGMENT: Let the source say everything

**must** · check: review · standing: practice

Treat every `rattle_library` and `rattle_binary` as published, unless it is in a folder that the site skips: `tools`,
`site`, `docs`, `examples`, `protobuf/gentest` and a few others (`SKIP_TOP` in `tools/segments/site.py`). Write in the
source, or in the few files below, all that a reader of its page needs.

**Why.** There is no manifest. The site's tool, `tools/segments/site.py`, reads the crate and makes the page from it:

| On the page | Where it comes from |
|---|---|
| Name | `name` in `BUILD.bazel` |
| Summary, and the text under it | The first sentence of the root's `//!` text, and the rest of it |
| Example, for a library | `examples/NAME.rt`, up to its first test |
| API pages | The `pub` items with their `///` text and their clauses |
| Title | `tools/segments/titles.json` |
| Category | The folder, by `CATEGORY_RULES` in `site.py` |
| Verdict and tests | The results of a proof run of the same commit, never the source |
| Capabilities | `#![total]`, or the calls in a program's limit |
| Commands to try, for a program | `PROGRAMS` in `tools/segments/runs.py`, with captured output |

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="seg-crate-library"></a>
### SEG-CRATE-LIBRARY: Make a library total and free of IO

**must** · check: review · standing: practice

A library starts with `#![targets("x86_64-linux")]` and `#![total]`, does no IO, and has `specs/Lib.antt`,
`specs/Allows.antt` and `proofs/Lib.antt`. In `Allows.antt`, write `no_more` if nothing in the crate allocates, and
`fallible_allocations` if it allocates by the `try_` methods.

**Why.** Everybody who calls the library builds on this. A total function without IO can be used in any program, and a
program with a system-call limit owes nothing for calling it. All 354 libraries outside `docs/` have the three files. Of
the 296 main ones, 195 say `no_more`, 99 `fallible_allocations` and 2 `allocations`.

**Do**

```antt
-- Nothing in this crate does IO, spawns or waits. It may allocate, never aborting for lack of
-- memory.

from Prim.Native.String use String
from RattleDescriptions.Mode use Allowance, fallible_allocations
from std.List use List, [], ◌∷◌

abbrev pub allowances {𝓁} : List (String × Allowance {𝓁})
allowances = [
  ("", fallible_allocations),
]
```

**Exceptions.** The few libraries whose job is IO: [SEG-CRATE-IO-CRATES](#seg-crate-io-crates).

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2); segments skill [[7]](../SOURCES.md#ref-7); segments-rs
practice [[8]](../SOURCES.md#ref-8).

<a id="seg-crate-io-crates"></a>
### SEG-CRATE-IO-CRATES: Keep IO in programs and in few libraries

**should** · check: review · standing: decision

Put IO in programs. A library may do it only if that is its job, such as reading files or asking a DNS server. Its first
sentence then says so, and its `specs/` lists exactly the calls that it makes: as rows of `Allows.antt`, or as `allowed`
in `specs/Lib.antt` with `limited_to` on each function that does IO. Ask the owner before you add such a library.

**Why.** Each program that uses the library has to allow its calls, so one careless library widens many programs. The
project's own instructions say that libraries do no IO, and 8 do: `files`, `keep`, `pkcs11`, `signing`, `zonetool`,
`dnsclient`, `ntpclient` and `file_source`. This rule keeps them, and keeps their number small. Seven of them are
`#![never_panics]` and not `#![total]`, since a system call may wait for ever.

**Do**

```rattle
//! The IO that dig and nslookup share: UDP and TCP exchanges with a DNS server.
```

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2); segments-rs practice [[8]](../SOURCES.md#ref-8). See also
[EFF-LIBRARIES-DO-NOTHING](../guide/15-effects.md#eff-libraries-do-nothing).

<a id="seg-crate-no-hatches"></a>
### SEG-CRATE-NO-HATCHES: Publish nothing that goes around a proof

**must** · check: tool · standing: practice

No published crate has `proved = False`, `unproved` or `axioms` in its rule, and none calls foreign code. The commands
below may print only test tools under `tools/`, and examples under `docs/` of what is refused.

**Why.** One such crate makes the verdict of each program above it conditional, or takes it away. Two test tools have
`proved = False` today, and no published crate has any of these. What each does is in
[TRUST-NO-HATCHES](../guide/19-trust.md#trust-no-hatches).

**Do**

```sh
git grep -nE 'proved *= *False|proves_on_build|unproved|axioms *=' -- '*.bazel' '*.bzl' '.bazelrc'
git grep -nE 'extern "C"|cc_deps' -- '*.rt' '*.bazel'
```

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2); Rattle threat model [[3]](../SOURCES.md#ref-3); segments
skill [[7]](../SOURCES.md#ref-7); segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="seg-crate-live"></a>
### SEG-CRATE-LIVE: Keep the interface of a live segment

**must** · check: review · standing: practice

Once a segment is on the site, keep its interface. [API-BREAKING](../guide/06-api.md#api-breaking) lists what counts as a
change that breaks a caller. If one can't be avoided, ask the owner first.

**Why.** Every segment is at version 0.1.0 for now, so a breaking change has no new number that would warn anybody. In
Rattle a contract is part of the interface: a clause that is renamed breaks the proofs of callers whose code still fits.

**Do**

```text
Add `encode_padded` beside `encode`, and leave `encode` and its clauses as they are.
```

**Don't**

```text
Rename the clause `reads` to `reads_back` in a live segment, because the new name is nicer.
```

**Sources.** [Cargo SemVer chapter](https://doc.rust-lang.org/cargo/reference/semver.html)
[[12]](../SOURCES.md#ref-12); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: [Google AIPs, AIP-180:
Removing or renaming components](https://google.aip.dev/180#removing-or-renaming-components)
[[61]](../SOURCES.md#ref-61).

## Names and folders

<a id="seg-crate-name"></a>
### SEG-CRATE-NAME: Choose a name that can stay for good

**must** · check: review · standing: practice

Give a crate a name that no other crate of the repository has, in lower case with `_` between words. It has to say what
the crate is without its folder. Don't take a general word that later crates would need too.

**Why.** The name is the segment's address, its Bazel module (`segments.NAME`) and the path in everybody's `use`
lines, so it can't be changed after the first release. Two crates of one name can't be in one program. General words
such as `text`, `files` and `store` are taken already by crates that do one special thing, and nobody can guess that
from the name. In Go [two packages may share a name](https://go.dev/doc/effective_go#package-names), since an import
can rename one. Here the name is also in the paths that proofs use.

**Do**

```text
quoted_printable    path_check    byte_source
```

**Don't**

```text
utils    data    parser
```

**Sources.** Rattle reference [[2]](../SOURCES.md#ref-2); segments-rs practice [[8]](../SOURCES.md#ref-8). See also
[NAME-CRATE](../guide/04-names.md#name-crate).

<a id="seg-crate-folder"></a>
### SEG-CRATE-FOLDER: Name the folder as the crate

**should** · check: review · standing: decision

Give the folder the crate's name. Where that name alone would say too little, put the parent folder in front of it in the
crate's name: `dtls/record` is `dtls_record`. A folder's name is in lower case with `_` between words. Don't use `-`, and
don't run words together.

**Why.** A reader who has one of the two names should be able to find the other. 315 of 478 crates are named as their
folder and 163 aren't: about 90 of those have the parent in front, and others differ altogether, as `http/path`, which is
`static_path`. 7 folders have a `-`, and 77 a `_`.

**Do**

```text
codec/archive_names    crate archive_names
quic/packet            crate quic_packet
```

**Don't**

```text
algo/unionfind         crate union_find
```

**Exceptions.** A folder that exists keeps its name, since links lead there.

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: [Effective Go, Package
names](https://go.dev/doc/effective_go#package-names) [[43]](../SOURCES.md#ref-43).

<a id="seg-crate-program-name"></a>
### SEG-CRATE-PROGRAM-NAME: Name a program as its user types it

**should** · check: review · standing: decision

Give a program the name that its user types, with no project prefix. A server that stays running ends in `d`.

**Why.** The name is in every command and every message that the program prints, so a prefix is typed and read each time.
Most programs do this already: `dig`, `keyinfo`, `imapd`. Seven have a project's prefix, as `rattle_web_tls`, and a few
servers lack the `d`.

**Do**

```text
filehash    zonefetch    authd
```

**Exceptions.** A program that would hide a well-known one of the same name, and isn't meant to stand in for it, gets a
prefix.

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). See also
[SEG-ARG-PROGRAM-NAME](arguments.md#seg-arg-program-name).

## The files of a crate

<a id="seg-crate-model"></a>
### SEG-CRATE-MODEL: Start from a crate with a real contract

**may** · check: review · standing: decision

To start a crate, copy the shape of a small one whose contract says what the result is: `crc32` (`codec/crc32`) or
`static_path` (`http/path`).

**Why.** The crate that you copy decides what you think of as finished. The project's instructions named `base64` as the
model for its layout, and its contracts are bounds only. In `crc32`, the spec computes the checksum bit by bit as the
standard does, the code takes sixteen bytes at a time, and the contract says that both give the same.

**Do**

```rattle
/// The CRC-32 of `data`, as gzip, ZIP, PNG and Ethernet use it.
pub fn crc32(data: &[u8]) -> u32
    ensures { result ≡ specs.crc32 data.now }
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="seg-crate-header"></a>
### SEG-CRATE-HEADER: Start every file with the two SPDX lines

**must** · check: tool · standing: practice

Start each file with these two lines in the file's own comment syntax, and then a blank line. In Markdown they stand in an
HTML comment. The command below lists the files that lack them.

```sh
git grep -L 'SPDX-License-Identifier' -- '*.rt' '*.antt' '*BUILD.bazel' '*.md'
```

**Why.** Files get copied one at a time, away from the `LICENSE` beside them. 94% of `.rt` files, 87% of `.antt` files and
90% of `BUILD.bazel` files have both lines, and most of the others are generated. In Markdown it was 39 of 218 files, so
there this rule is a decision.

**Do**

```antt
-- SPDX-FileCopyrightText: 2026 Andrii Co.
-- SPDX-License-Identifier: PolyForm-Small-Business-1.0.0
```

**Exceptions.** A file that comes from somebody else keeps its own header:
[SEG-LIC-PERMISSIVE-WITH-CREDIT](licenses.md#seg-lic-permissive-with-credit). A file of ours that is under Apache-2.0 says
so in the second line.

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: Google style guides ([C++: File
Comments](https://google.github.io/styleguide/cppguide.html#File_Comments), [Python:
Modules](https://google.github.io/styleguide/pyguide.html#s3.8.2-comments-in-modules)) [[41]](../SOURCES.md#ref-41).

<a id="seg-crate-build"></a>
### SEG-CRATE-BUILD: Write `BUILD.bazel` so that it can be read without running it

**must** · check: review · standing: practice

Write `name`, `deps` and `visibility` as literals. A library has `visibility = ["//visibility:public"]`, and a program
leaves it out. A comment above the rule says what the crate is. Each dependency has to be a segment too, or the standard
library.

**Why.** The site's tool parses the file and doesn't run it, so it can't see what a variable or a loop would give. All 478
crates keep to this. A dependency that isn't published stops the site's build. For the order of the attributes see
[CRATE-BUILD-FILE](../guide/02-crates.md#crate-build-file).

**Do**

```starlark
load("@rattle//bazel:rules.bzl", "rattle_library", "rattle_test")

# Session tokens: 32 bytes as base64url text.
rattle_library(
    name = "token",
    visibility = ["//visibility:public"],
    deps = [
        "//codec/base64",
        "@rattle//library/std",
    ],
)
```

**Don't**

```starlark
# Bazel takes this, and the site's tool can't read it.
rattle_library(
    name = "token",
    visibility = PUBLIC,
    deps = COMMON + ["//codec/base64"],
)
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="seg-crate-tests"></a>
### SEG-CRATE-TESTS: Take expected values from outside, and say from where

**must** · check: review · standing: practice

Put a library's tests in `src/tests.rt`, with a `rattle_test` named `NAME_test`. Take expected values from the standard's
own vectors or from an independent implementation, and never from the code under test. The script that makes them goes in
`tools/vectors/`, and the test file names it and its source.

**Why.** A value that the code itself gave only shows that the code hasn't changed. 276 of the 296 main libraries have a
test rule, and 286 of 320 test files name their source.

**Do**

```rattle
// Written by tools/vectors/token_tests.py. Expected values: Python's base64.

use crate::write;

#[test]
fn takes_43_characters()
    panics_only_if { ⊤ }
{
    let mut out = [0u8; 64];
    assert!(write(&[7u8; 32], &mut out) == Some(43));
}
```

**Sources.** segments skill [[7]](../SOURCES.md#ref-7); segments-rs practice [[8]](../SOURCES.md#ref-8). See also
[TEST-INDEPENDENT-VALUES](../guide/16-tests.md#test-independent-values).

<a id="seg-crate-test-files"></a>
### SEG-CRATE-TEST-FILES: Name further test files `TOPIC_tests.rt`

**should** · check: review · standing: decision

If one test file isn't enough, name the others `src/TOPIC_tests.rt`. Tests import what they test with `use crate::..`.

**Why.** With one form, a search for `_tests.rt` finds them all, and each stands beside the module that it tests. The code
has three forms today: `X_tests.rt`, `tests_X.rt` and `X/tests.rt`. `use crate::..` is in 266 test files and
`use super::..` in 50, and it still holds when a file moves.

**Do**

```text
src/address.rt
src/address_tests.rt
src/tests.rt
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="seg-crate-generated"></a>
### SEG-CRATE-GENERATED: Mark a generated file, and keep data apart

**should** · check: review · standing: decision

A generated file has the SPDX lines first, and then a line that names the tool that wrote it and says that it isn't edited
by hand. Put generated data in a file of its own, `tables.rt`.

**Why.** An edit by hand is lost when the tool runs again. Both orders exist: generated tests have the SPDX lines first,
and the crates that `protoc-gen-rattle` writes have their note first. The license comes first here since it does in every
other file. Tables in a file of their own don't stand between a reader and the code; the name was `table.rt` in 6 crates
and `tables.rt` in 6.

**Do**

```rattle
// SPDX-FileCopyrightText: 2026 Andrii Co.
// SPDX-License-Identifier: PolyForm-Small-Business-1.0.0

// Written by tools/vectors/width_tables.py. Don't edit it: change the script and run it again.
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). See also
[DOC-GENERATED](../guide/05-docs.md#doc-generated).

<a id="seg-crate-third-party"></a>
### SEG-CRATE-THIRD-PARTY: Carry the licenses of others' work in the crate

**must** · check: review · standing: practice

If a crate has work from others in it, put the full text of each license in `LICENSES.txt` in the crate's folder. It
starts with a list of what came from whom. The credit also goes in the file, in `NOTICE` and on the site's licenses page.

**Why.** A segment's archive holds the crate's folder, `LICENSE` and `NOTICE`, and nothing else. A license text that is
only elsewhere in the repository doesn't reach those who download the segment. What may be used at all is in
[licenses.md](licenses.md).

**Do**

```text
What token has from others
==========================

The table in src/tables.rt was read from Example Project's widths.c.
Copyright (c) 2020 The Example Project. MIT License.

Everything else here is under the repository's LICENSE.
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8).

## What the page says

<a id="seg-crate-summary"></a>
### SEG-CRATE-SUMMARY: Write the first sentence as the summary

**must** · check: review · standing: practice

Make the first sentence of the `//!` text a noun phrase that names the thing and its standard. Keep it to about 25 words,
and end it with a period. A program's starts with the program's name in backquotes and a colon.

**Why.** The site shows this sentence alone in lists and search results, away from the crate's name and folder. The median
is 21 words. The longest is 66, which no list can show.

**Do**

```rattle
//! X25519 (RFC 7748): Diffie-Hellman on Curve25519, by the Montgomery ladder.
```

**Don't**

```rattle
//! This crate implements various helpers for key exchange
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). See also [DOC-CRATE](../guide/05-docs.md#doc-crate).

<a id="seg-crate-say-how-much"></a>
### SEG-CRATE-SAY-HOW-MUCH: Say when the contracts are only bounds

**must** · check: review · standing: practice

If a crate's contracts promise only bounds, say so in its `//!` text with the house sentence, and name what the tests
compare it with.

**Why.** The page says "proved" beside the crate's name, and a reader takes that for "correct". About 100 crates have the
sentence today, but nearly all of them in `specs/Lib.antt`, where few users of the crate look. In the `//!` text it is on
the segment's page.

**Do**

```rattle
//! X448 (RFC 7748): Diffie-Hellman on Curve448.
//!
//! Its contracts are bounds; tests check it against OpenSSL.
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). See also
[DOC-PROVED-TESTED](../guide/05-docs.md#doc-proved-tested).

<a id="seg-crate-example"></a>
### SEG-CRATE-EXAMPLE: Give every library an example

**must** · check: review · standing: practice

Write `examples/NAME.rt` for each library, and add its line to `examples/BUILD.bazel`. The file has a `//!` sentence that
says what the example does, one to three short functions with `///` text for a caller, then the tests, and long constants
last. If the default tactic doesn't prove it, put its proof in `examples/NAME/proofs/Lib.antt`. When you change an API,
change the example that calls it.

**Why.** The segment's page shows everything before the first `#[test]`, and people and agents copy it. The example is a
crate of its own, so the build proves it and its test runs: it can't go stale without somebody noticing.

**Do**

```rattle
//! Checks that a message was signed with a known RSA key.

#![targets("x86_64-linux")]
#![total]

use rsa::Hash;

/// Whether `signature` is a PKCS#1 v1.5 signature of `message` with SHA-256.
pub fn signed(message: &[u8], signature: &[u8], modulus: &[u8], exponent: &[u8]) -> bool {
    rsa::verify_pkcs1(modulus, exponent, Hash::Sha256, message, signature)
}
```

```starlark
example("rsa", ["//crypto/rsa"])
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). See also [API-EXAMPLE](../guide/06-api.md#api-example).

<a id="seg-crate-register"></a>
### SEG-CRATE-REGISTER: Enter a new crate in the site's lists

**must** · check: review · standing: practice

For a new crate, add a few words to `tools/segments/titles.json`. For a new top folder, add a line to `CATEGORY_RULES` in
`tools/segments/site.py`. For a new program, add its commands to `PROGRAMS` in `tools/segments/runs.py`.

**Why.** These three things can't be read from the source. Without them the page has no title of its own, stands in no
category that fits, or shows no commands to try.

**Do**

```text
"crc32": "the checksum of gzip, ZIP and PNG",
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8).

## Names inside the code

<a id="seg-crate-error-words"></a>
### SEG-CRATE-ERROR-WORDS: Use `Fault` for wrong input and `Trouble` for a system that failed

**should** · check: review · standing: decision

Name a new crate's error type `Fault`, unless one of these fits better. Don't use `Error` or a name such as `ParseError`.

| Word | Use it for |
|---|---|
| `Fault` | The input is wrong, or can't be used for what was asked |
| `Trouble` | The system failed: a file, the network, a device |
| `Refusal` | A key, a certificate or a signature is refused: use the one in the crate `refusals` where it fits |
| `Problem` | A list of things to tell a person who typed or wrote something, such as a command line |

Call a variant `Malformed` if the input isn't in its form, and `NoMemory` if memory ran out. The method that gives the
words for a person is `text(self) -> &'static [u8]`.

**Why.** One word for one kind of failure lets a reader know the kind from the name. The code doesn't do that yet. `Fault`
has 33 definitions, mostly for refused input, but one is a source that couldn't be read and one a printer's state.
`Trouble` has 9, of which 5 are failures of files, sockets or tokens and most others documents that can't be read.
`Refusal` has 15, and the shared one covers malformed input as well as wrong passwords. `Error` has 11, and ten names in
`..Error` have one each. Among variants, `Malformed` stands 29 times against 13 `Invalid`, and `NoMemory` 30 times against
20 `Memory`.

**Do**

```rattle
/// Why a token is refused.
#[derive(Clone, Copy, PartialEq, Eq, Drop)]
pub enum Fault {
    /// It isn't base64url.
    Malformed,
    /// There is no memory for it.
    NoMemory,
}
```

**Exceptions.** A live segment keeps the names that it has ([SEG-CRATE-LIVE](#seg-crate-live)).

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). See also [ERR-NAMES](../guide/07-errors.md#err-names).

<a id="seg-crate-most"></a>
### SEG-CRATE-MOST: End the name of a limit in `_MOST`

**should** · check: review · standing: practice

End the name of a constant that holds the largest allowed value in `_MOST`: `ARGS_MOST`, `DEPTH_MOST`. The doc comment
says what is counted and what happens beyond it.

**Why.** 451 constants have the form, against 70 with `MAX`, some of which are names from a protocol. Limits on depth have
several spellings today (`DEPTH`, `DEEPEST`, `DEEP`, `DEPTH_MOST`), so a search for one misses the rest.

**Do**

```rattle
/// How many levels of parts in parts are read. A message with more is refused.
pub const DEPTH_MOST: usize = 100;
```

**Exceptions.** A name that a standard gives, such as QUIC's `MAX_DATA`, stays as the standard has it.

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). See also
[NAME-LIMITS](../guide/04-names.md#name-limits).

<a id="seg-crate-same"></a>
### SEG-CRATE-SAME: Keep the name `same` for constant-time comparison

**must** · check: review · standing: decision

Call a comparison `same` only if its time doesn't depend on where its inputs differ. One that may stop early is written
`==`, or is called `equal`.

**Why.** Somebody who compares a tag has to see from the name whether the function is fit for that. Today 11 functions
named `same` take constant time, and 39 others with that name stop at the first difference, so the name says nothing.

**Do**

```rattle
/// Whether two byte strings are equal, in a time that depends on their lengths alone.
pub fn same(a: &[u8], b: &[u8]) -> bool
    ensures equal { result ≡ true → a.now ≡ b.now }
    ensures other { result ≡ false → a.now ≢ b.now }
```

**Don't**

```rattle
/// Whether two host names are the same.    (It stops at the first difference: call it `equal`.)
fn same(a: &[u8], b: &[u8]) -> bool
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). See also
[SEC-COMPARE-SECRETS](../guide/17-security.md#sec-compare-secrets).

<a id="seg-crate-constant-time-sentence"></a>
### SEG-CRATE-CONSTANT-TIME-SENTENCE: State constant time in the same words

**should** · check: review · standing: decision

If a crate handles secrets, write in its `//!` text: "No branch or memory address depends on a secret. This is measured,
not proved." Then name the exceptions, such as lengths. Write the second sentence only once the code has been measured
with `tools/ctime`.

**Why.** Rattle has no notion of time, so no contract can state this, and a reader of a proved crate may think that one
does. 53 of the 67 crates under `crypto/` state the first half, in three wordings ("branch or memory address", "branch or
index", "branch and no index"), and none of them says that it is only measured. One wording can be searched for.

**Do**

```rattle
//! No branch or memory address depends on a secret. This is measured, not proved. The lengths are
//! public.
```

**Sources.** Rattle threat model [[3]](../SOURCES.md#ref-3); segments-rs practice [[8]](../SOURCES.md#ref-8). See also
[SEC-CONSTANT-TIME](../guide/17-security.md#sec-constant-time).
