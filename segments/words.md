<!-- SPDX-FileCopyrightText: 2026 Andrii Co. -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Words

Our text is read by people who decide whether to trust a crate, and many of them read English as a second language. So
it uses common words, one word for one thing, and no claim that isn't backed. The rules are drawn from the project's
comments, documents and messages; where those disagree, the rule says which side it takes. They hold for `//!` and `///`
text, documents, pages, commit messages and what programs print. The words for errors in code are in
[SEG-CRATE-ERROR-WORDS](crates.md#seg-crate-error-words).

Counts are of the comments in `.rt` files and the Markdown files of the repository in December 2026, by a search for the
word, so they are close and not exact.

## Sentences

<a id="seg-words-plain"></a>
### SEG-WORDS-PLAIN: Use common words and short sentences

**should** · check: review · standing: practice

Write so that somebody who learned English later follows at once. Put one idea in a sentence. Say the thing first, and
then the reason. Explain a term where it first appears, or use a plainer one.

**Why.** Each rare word and each nested clause costs the reader a second look, and a contract is hard enough. The text
does this already: "in order to", "utilize", "furthermore" and "leverage" don't occur in it at all, and "i.e." doesn't
either.

**Do**

```text
A CRC finds accidental changes, such as a bad cable or disk. It doesn't stop deliberate ones, since anybody can work out
what to change so that it stays the same: use a hash or a signature for that.
```

**Don't**

```text
While CRCs provide robust integrity checking, they are not cryptographically suitable in adversarial contexts.
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: [Google AIPs, AIP-190:
Guidance](https://google.aip.dev/190#guidance) [[61]](../SOURCES.md#ref-61). See also
[DOC-TEXT-STYLE](../guide/05-docs.md#doc-text-style).

<a id="seg-words-write-out"></a>
### SEG-WORDS-WRITE-OUT: Write abbreviations out

**should** · check: review · standing: practice

Write "for example" and "that is", and not their Latin short forms. Write an acronym out where a file first uses it,
unless it is the name by which everybody knows the thing, such as PDF or TLS.

**Why.** Many readers don't know what "i.e." stands for, or mix it up with "e.g.". An acronym of one field means
nothing, or something else, to people from another. Effective Dart gives the same advice for the same reason. A search
of the comments and documents finds "e.g." once and "i.e." never, against 27 lines with "for example". Acronyms aren't
always written out yet.

**Do**

```text
An online status answer (OCSP) says whether a certificate was taken back.
```

**Don't**

```text
An OCSP resp. says whether a cert was revoked, i.e. taken back.
```

**Sources.** [Effective Dart, Documentation: abbreviations and
acronyms](https://dart.dev/effective-dart/documentation#avoid-abbreviations-and-acronyms-unless-they-are-obvious)
[[42]](../SOURCES.md#ref-42); segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="seg-words-contractions"></a>
### SEG-WORDS-CONTRACTIONS: Write "can't", "doesn't" and "isn't"

**should** · check: review · standing: practice

Use the short forms of "not" in text and in messages: "can't", "doesn't", "isn't", "won't". Write "not" out where it
carries the weight of the sentence.

**Why.** It is how people speak, and one form everywhere lets a search find a message. The short forms stand about 3,700
times in comments and documents, against about 330 long ones. In the messages of programs, "can't" stands in about 170
lines and "cannot" in none.

**Do**

```text
can't read notes.txt
```

**Don't**

```text
cannot read notes.txt
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: [Google documentation style guide, Be
concise](https://developers.google.com/tech-writing/error-messages/be-concise) [[57]](../SOURCES.md#ref-57).

<a id="seg-words-spelling"></a>
### SEG-WORDS-SPELLING: Spell the American way

**should** · check: review · standing: decision

Use American spelling: "behavior", "color", "center", "recognize", "gray", "license".

**Why.** Names in code are American, as Rust's are, and a word that is spelled in two ways is found by half of the
searches. The text is mixed. By a count of 14 common words, "license" left out, comments have 35 American spellings and 25
British ones, and documents have 28 and 74.

**Do**

```text
The behavior at the end of the input is the same.
```

**Don't**

```text
The behaviour at the end of the input is the same.
```

**Exceptions.** A name or a quotation keeps its own spelling.

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). See also
[NAME-SPELLING](../guide/04-names.md#name-spelling).

## One word for one thing

<a id="seg-words-terms"></a>
### SEG-WORDS-TERMS: Use the house terms

**should** · check: review · standing: decision

Use the word on the left for its meaning, and none of those on the right.

| Write | For | Not |
|---|---|---|
| proved | A clause states it, and the build checked it | verified, validated, proven |
| tested | Tests check it, and no clause states it | verified, proved |
| verdict | What a proving build says about a program | result, approval |
| segment | A crate that is published on segments.rs | package |
| program | What a person runs | binary |
| executable | The file that a build makes of a program | binary |
| folder | A folder on a disk | directory |
| standard input, standard output, standard error | The three open descriptors | stdin, stdout, stderr |
| system call | A request to Linux | syscall |
| allowlist, limit | The system calls that `allowed` lists | whitelist, sandbox |
| exit status | The number that a program ends with | exit code |
| refuses | What code does with input that it doesn't take | rejects |
| takes, gives | What goes into a function and what comes out | accepts, yields |
| the owner | Who decides for the project | the user, the maintainer |
| the user | Who runs the program or calls the crate | the owner |

**Why.** A reader who meets two words looks for two things. With "proved" and "tested" the difference is the point: a word
such as "verified" leaves open which one is meant. Most rows are what the text does already: "refuse" stands about 1,540
times and "reject" 60, "takes" 1,260 and "accepts" 100, "system call" 136 and "syscall" 6. Four are choices. "Folder"
stands 505 times and "directory" 177. "Package" stands 350 times, on the site too, where "segment" is meant. "Exit code"
stands 90 times and "exit status" 30, but the system's own name is status, and the skills say it. The project's
instructions for agents say "the user" for the person who decides, which a program's text needs for somebody else.

**Do**

```text
`main` is proved to make no system call outside its allowlist. That the report is right is tested.
```

**Don't**

```text
The binary is fully verified and sandboxed.
```

**Exceptions.** A name that is fixed elsewhere stays: ACME's directory, Bazel's packages, `verify` in the name of a
function that checks a signature, `/dev/stdin`.

**Sources.** Rattle threat model [[3]](../SOURCES.md#ref-3); segments skill [[7]](../SOURCES.md#ref-7); segments-rs
practice [[8]](../SOURCES.md#ref-8). Also in: [Google documentation style guide, Use terminology
consistently](https://developers.google.com/tech-writing/error-messages/use-terminology-consistently)
[[57]](../SOURCES.md#ref-57).

<a id="seg-words-neutral"></a>
### SEG-WORDS-NEUTRAL: Use neutral words

**should** · check: review · standing: practice

Use words that put nobody down, in names as well as in text: `allowlist`, `primary`, `secondary`. Write "they" for a
person whose gender isn't known, and "it" for a program.

**Why.** A word that stings some readers costs their attention, and the neutral one is mostly clearer too: "allowlist"
says what the list does. Google's guides for C++ and Python have this rule. "Whitelist" and "blacklist" don't occur in
our comments and documents, and "allowlist" stands there in about 150 lines.

**Do**

```text
A secondary fetches the zone from its primary.
```

**Exceptions.** A word that a standard has fixed stays where the text is about that standard, as in the master secret
of TLS 1.2.

**Sources.** Google style guides ([C++: Inclusive
Language](https://google.github.io/styleguide/cppguide.html#Inclusive_Language), [Python: Names to
Avoid](https://google.github.io/styleguide/pyguide.html#s3.16.1-names-to-avoid)) [[41]](../SOURCES.md#ref-41);
segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="seg-words-names-of-things"></a>
### SEG-WORDS-NAMES-OF-THINGS: Give things their exact names

**should** · check: review · standing: practice

Put names from code, commands and files in backquotes. Call a crate by its name, `base64`, and add its folder only where
the reader has to find it: `base64` (`codec/base64`). Cite a standard as `RFC 9110 section 5.1`.

**Why.** Backquotes show where a name begins and ends, which matters for crates called `text` or `store`. Users of a
segment never see our folders. The form of the citation stands about 690 times in comments, against about 25 with a comma
before "section".

**Do**

```text
`static_path` decodes a target as RFC 3986 section 2.1 says. The code is in `http/path`.
```

**Don't**

```text
The //http/path crate decodes a target (RFC 3986, §2.1).
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). See also [DOC-CITE](../guide/05-docs.md#doc-cite).

## Numbers and claims

<a id="seg-words-numbers"></a>
### SEG-WORDS-NUMBERS: Write numbers, sizes and dates in one form

**should** · check: review · standing: decision

Write a number with commas from 10,000, a size in KiB, MiB or GiB when it is a power of two, and a date as
`2026-12-27` in data and in the repository's documents.

- Put commas in a number from 10,000 in text: `25,484 archives`. From 1,000 to 9,999 a comma is usual too. Keep to one
  form on a page.
- Write KiB, MiB and GiB for powers of two, which most limits and buffers are, and KB, MB and GB for powers of ten, such
  as speeds and downloads.
- Write a date as `2026-12-27` in data, code and documents of the repository, and as 27 December 2026 on pages for
  visitors.

**Why.** Of the numbers from 10,000 that count something, 97 have commas and 2 don't. From 1,000 to 9,999 it is 167
against 64. Sizes are mixed: documents write "KB" also for 1,024 bytes, while the messages of programs say MiB and GiB.
A reader who sets a limit has to know which is meant. The year first sorts right and can't be misread. Documents use it
nearly always, and the site's pages mostly write the month out.

**Do**

```text
The archive is larger than 64 MiB.
Measured on 2026-12-24: 200 MB/s, over 10,000 files.
```

**Don't**

```text
The archive is larger than 64MB.
Measured on 12/24/26: 200 MiB/s, over 10000 files.
```

**Exceptions.** Numbers in code and in the output of a program that stands in for another follow that place's own rules.

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). For numbers in code see
[FMT-NUMBERS](../guide/03-format.md#fmt-numbers).

<a id="seg-words-claims"></a>
### SEG-WORDS-CLAIMS: Praise nothing, and say what isn't done

**should** · check: review · standing: practice

Don't praise our work. Say that something is fast or small only with a number and what it was measured on. Say what a
crate doesn't do, and what isn't proved, as plainly as what it does.

**Why.** A reader can't check "fast", and can check "200 MB/s". One claim that turns out to be too large makes the proved
ones doubtful too. "Robust", "powerful" and "seamless" don't occur in our comments or documents, and passages on what a
crate doesn't do are common.

**Do**

```text
Dictionaries aren't read. How small it makes a file is only measured.
```

**Don't**

```text
A blazing fast, fully verified decoder.
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). See also
[DOC-PROVED-TESTED](../guide/05-docs.md#doc-proved-tested).

<a id="seg-words-messages"></a>
### SEG-WORDS-MESSAGES: Write a program's messages by the same rules

**should** · check: review · standing: practice

Use these words in what a program prints too. The form of a message, one line that starts with the program's name, is in
[SEG-CLI-COMPLAIN](programs.md#seg-cli-complain).

**Why.** Messages are the text that most people see, often while something is going wrong. They follow these rules more
closely than the comments do: of about 2,200 pieces of text in programs, 29 name standard input or output, and none says
"stdin" or "stdout".

**Do**

```text
sign: only one thing can come from standard input, and here it is wanted for several
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="seg-words-no-blame"></a>
### SEG-WORDS-NO-BLAME: Speak of the thing and not of the person

**should** · check: review · standing: practice

A message says what is wrong with the file or the option, and not what "you" did. It has no apology, no "please" and
no joke, and at most one "not".

**Why.** The person has a problem already, and often didn't cause it. "You" also guesses who that is, where a script
may have made the call. A joke is read a hundred times by somebody in a hurry, and two negatives have to be worked
out. Google's course on error messages gives each of these. Of about 1,600 pieces of text in the programs, help left
out, 10 say "you" or "your", and none of them blames. Two say "please", and ask for a report of a fault of our own.

**Do**

```text
wordcount: this isn't a text file: photo.jpg
```

**Don't**

```text
wordcount: Sorry, you gave the wrong file! Please don't use one that isn't text.
```

**Exceptions.** "You" is right where the person has to decide something, as in "look at the printer before you send it
again".

**Sources.** Google documentation style guide ([Don't blame the
user](https://developers.google.com/tech-writing/error-messages/set-tone#dont_blame_the_user), [Don't be overly
apologetic](https://developers.google.com/tech-writing/error-messages/set-tone#dont_be_overly_apologetic), [Avoid
humor](https://developers.google.com/tech-writing/error-messages/set-tone#avoid_humor), [Avoid double
negatives](https://developers.google.com/tech-writing/error-messages/avoid-double-negatives))
[[57]](../SOURCES.md#ref-57); segments-rs practice [[8]](../SOURCES.md#ref-8).
