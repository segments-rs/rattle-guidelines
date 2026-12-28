<!-- SPDX-FileCopyrightText: 2026 Andrii Co. -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Licenses and other people's work

What is published here goes out under our license, so the origin of every line has to be clear. These rules say
which work of others may go into it, how that work is credited, and what to do when a license isn't on the list. They hold
for code, proofs, text, tables and test data alike, and for people and coding agents alike.

## What may be used

<a id="seg-lic-never-restrictive"></a>
### SEG-LIC-NEVER-RESTRICTIVE: Build nothing on work under a restrictive license

**must** · check: review · standing: practice

Never copy, translate, adapt or closely follow work under a restrictive license, and never link it or depend on it. Don't
open its source to see how to write ours. Restrictive means the GPL, LGPL, AGPL, SSPL, BUSL, CC BY-SA, CC BY-NC, any
"non-commercial", "source-available" or "no AI" license, and no license at all.

**Why.** Such a license puts conditions on what is built from the work, and a crate that is published under our terms
mostly can't meet them. Work with no license gives nobody a right to use it. A proof or a table that was translated
is still made from the original, and so may be code written by somebody who has just read it.

**Do**

```text
Write the decoder from the standard's text, and test it against files that the other program made.
```

**Don't**

```text
Read the GPL decoder to see how it treats the last block, and then write the same in Rattle.
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="seg-lic-look-up"></a>
### SEG-LIC-LOOK-UP: Look up the license at its source, before use

**must** · check: review · standing: practice

Before you use a work, read its license where the work itself is: the `LICENSE` file of its repository, and the header of
the very file that you want.

**Why.** Other places are often wrong or speak of something else. A badge or a package index can be out of date. A
project's website can have another license than its code, and one folder of a repository another license than the rest.

**Do**

```text
LICENSE in the repository:    Apache-2.0
Header of tables/widths.c:    MIT, another author
So the table is MIT, and that author gets the credit.
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="seg-lic-permissive-with-credit"></a>
### SEG-LIC-PERMISSIVE-WITH-CREDIT: Credit permissive work in the same change

**must** · check: review · standing: practice

You may use work under Apache-2.0, MIT, BSD, ISC, 0BSD, zlib, Unicode or CC0, or in the public domain, if the change that
brings it in also credits it. The credit is the copyright line and the license, in four places: the file, `NOTICE`, the
site's licenses page (`tools/segments/licenses/page.md`), and `LICENSES.txt` in the crate's folder.

**Why.** Most of these licenses ask that their text and the copyright line travel with the work. A credit that is left for
later is forgotten, and then every copy that went out breaks the license. `LICENSES.txt` is needed since a segment's
archive has only the crate's folder, `LICENSE` and `NOTICE` ([SEG-CRATE-THIRD-PARTY](crates.md#seg-crate-third-party)).

**Do**

```text
// Copyright 2026 Anthropic PBC
// SPDX-License-Identifier: Apache-2.0
// From Rattle's rattle/examples/zlib/deflate/src/lib.rt at 3237c149.
// Changed by Andrii Co.: one crate for four, without the code for AVX-512.
```

**Don't**

```text
// Based on the zlib example.
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="seg-lic-ask"></a>
### SEG-LIC-ASK: Ask the owner about any other license

**must** · check: review · standing: practice

If a license is on neither list, such as CC BY, the MPL or a standards body's own terms, ask the owner before you use the
work. Say what the work is, what you want of it, and what the license asks for.

**Why.** Some of these can be met, but only with care: a license may cover each file separately, or allow quoting and no
changes. That is a decision about the whole project, and the person who makes one change shouldn't make it alone.

**Exceptions.** Mozilla's list of root certificates in `trust/carried` is data under the MPL-2.0. It was there before this
rule, and no more is added under that license. For the text of this guide the owner decided on 27 December 2026 to
allow sources under licenses that ask only for credit, such as CC BY: [SOURCES.md](../SOURCES.md) has the list. The rule
stands as it is for crates.

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="seg-lic-standards"></a>
### SEG-LIC-STANDARDS: State a standard in your own words, and cite it

**should** · check: review · standing: practice

Cite a standard by its number and section, and say what it asks for in your own words. Use its text, tables and test
vectors only as its terms allow. Name the source of the vectors in the test file.

**Why.** A standard's text is somebody's work too, and the bodies that publish them have different terms. A number and a
section let a reader check the claim, which a copied sentence doesn't. For the form of a citation see
[DOC-CITE](../guide/05-docs.md#doc-cite).

**Do**

```rattle
// Expected values: the examples of FIPS 180-4, and RFC 4231 section 4.
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8).

## What may be done with the rest

<a id="seg-lic-may-describe"></a>
### SEG-LIC-MAY-DESCRIBE: Compare with a restrictive program from outside

**may** · check: review · standing: practice

You may describe a project under a restrictive license, link to it, and compare our output with its output. Run it as a
separate program, and don't read its source.

**Why.** What a program does isn't its code. This is also how many tests get expected values that don't come from us
([TEST-INDEPENDENT-VALUES](../guide/16-tests.md#test-independent-values)).

**Do**

```sh
gzip -9 < input.txt > theirs.gz    # a separate program: only its output is used
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="seg-lic-tools-outside"></a>
### SEG-LIC-TOOLS-OUTSIDE: Keep third-party checking tools outside

**must** · check: review · standing: practice

A tool of somebody else's that helps to check our work stays outside the repository, the build and the release, at a pinned
version. Ask the owner before you download it.

**Why.** What is in the repository is published with it, and what is in the build is trusted by every verdict. A pinned
version is one that somebody has read. For example, the scripts in `tools/contracts/` call `rattle-audit` and refuse any
commit of it but the one that they name.

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8).

## Our own license, and agents

<a id="seg-lic-ours"></a>
### SEG-LIC-OURS: Say what our license is before somebody relies on it

**must** · check: review · standing: practice

Our crates are under the PolyForm Small Business License 1.0.0, which isn't an open-source license. Tell a user so before
you add the first segment to their project. The language reference on the site is under Apache-2.0. This guide's text is
under CC BY 4.0 and its code under Apache-2.0.

**Why.** The license is free for individuals and small companies, and a larger company needs a commercial one. Somebody
who learns that after building on a segment has to rewrite or pay.

**Do**

```text
`base64` is under PolyForm Small Business 1.0.0, which isn't an open-source license. It is free for a company with fewer
than 100 people and less than $1,000,000 of revenue a year (in 2019 dollars). Others need a commercial license.
Shall I add it?
```

**Exceptions.** A few segments, or parts of them, are under the license of whoever wrote them. The header of the file and
the segment's page say which.

**Sources.** segments skill [[7]](../SOURCES.md#ref-7); segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="seg-lic-agents"></a>
### SEG-LIC-AGENTS: Hold a coding agent to the same rules

**must** · check: review · standing: practice

A coding agent follows these rules for what it reads as well as for what it writes. It doesn't open a restrictive source
"just to look", and its report names the outside sources that it used, with their licenses.

**Why.** What an agent has read is in its context while it writes, so a source that was only looked at can end up in the
code. Nobody else saw what it opened, so the report is the only record.

**Do**

```text
Sources: RFC 1952 (section 8), and zlib's crc32 through Python for the expected values. No other code was read.
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8).
