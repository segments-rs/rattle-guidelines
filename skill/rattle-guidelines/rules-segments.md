<!-- SPDX-FileCopyrightText: 2026 Andrii Co. -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# The segments-rs house rules, one line each

Written by `tools/index.py`: don't edit. Each line is a rule's name and its title. `!` marks a must, `+` a
should, `-` a may. A page's path is from the guide's root. The rule itself, with its reason, examples and
exceptions, is on that page under its name.

## Arguments: how a program reads its command line (`segments/arguments.md`)

! SEG-ARG-PARSE: Read the command line with `args::parse`
! SEG-ARG-TABLES: Declare the arguments as three constants
- SEG-ARG-ROW-ON-ONE-LINE: Keep a row on one line
+ SEG-ARG-INDEX-NAMES: Name the place of each option and positional
! SEG-ARG-COLLECT: Collect the arguments with the standard block
+ SEG-ARG-PROGRAM-NAME: Call the program what the user types
! SEG-ARG-HELP: Print the table's help for `-h, --help`
+ SEG-ARG-HELP-TEXT: Write a help text as a lower-case fragment
+ SEG-ARG-HELP-EXAMPLE: Show one or two commands that can be copied
- SEG-ARG-VERSION: Leave `--version` out until versions mean something
+ SEG-ARG-LONG-NAMES: Give every option a long name
+ SEG-ARG-NAME-SHAPE: Start a long name with a letter, and make it a word
+ SEG-ARG-STANDARD-NAMES: Use the same name for the same thing
+ SEG-ARG-HARMFUL-IS-LONG: Give what can't be undone only a long name
+ SEG-ARG-FORMS: Show options as `--name VALUE`
+ SEG-ARG-NO-REQUIRED-OPTION: Make what is always needed an operand
+ SEG-ARG-OPERANDS-ALIKE: Take operands of one kind, or a pair with a known order
+ SEG-ARG-FLAG-OFF: Let a flag turn something on
+ SEG-ARG-UNITS: Show the unit of a quantity
+ SEG-ARG-CHECKS-IN-TABLE: Check a value in its row
! SEG-ARG-AFTER-PARSE: Know what `parse` proves and what it only tests
! SEG-ARG-ONEOF-CASE: Compare a `OneOf` word without its case
+ SEG-ARG-BETWEEN-OPTIONS: Check rules between options right after `parse`
+ SEG-ARG-EXCLUSIVE-IN-HELP: Say in the help which options exclude each other
- SEG-ARG-IMPLIES: Say when an option switches on another
! SEG-ARG-REPEATS: Read every value of an option that repeats
+ SEG-ARG-ACTIONS: Give actions with their own options a `Verbs` table
+ SEG-ARG-VERB-PAIRS: Name actions by verbs, and opposites by their usual pair
+ SEG-ARG-ORDER-OF-WORK: Check the cheap things first
+ SEG-ARG-STDIN: Take `-` as standard input, for one thing only
+ SEG-ARG-NO-ENVIRONMENT: Take no settings from the environment
- SEG-ARG-DAEMONS: Let a service take no options
+ SEG-ARG-TESTED-IN-THE-LIBRARY: Leave the parser's tests to the parser
! SEG-ARG-DEFAULTS-STAY: Keep defaults, and add nothing required
+ SEG-ARG-DEPRECATED: Warn before an option goes
- SEG-ARG-STRUCTURED: Keep to the fixed names if you adopt the structured form
+ SEG-ARG-PRESENCE: Mark a number `optional` if its default isn't 0
+ SEG-ARG-STATUS-CODES: Choose the code in `qed_status` by one table
+ SEG-ARG-ERROR-REASON: Give each error a fixed name beside its text
+ SEG-ARG-FIELD-NAMES: Choose an option's name so that it works as a field
+ SEG-ARG-FIELD-ENUM: Make a set of words that seldom grows an enum
+ SEG-ARG-PATHS-ARE-BYTES: Carry a path as `bytes`
+ SEG-ARG-TIMES: Use protobuf's own types for moments and spans

## Changes: building, committing, publishing (`segments/changes.md`)

! SEG-BUILD-LINUX: Build and prove on x86-64 Linux
+ SEG-BUILD-REACH: Find what a change reaches
! SEG-BUILD-CONTRACT-CHANGES: List what happened to the promises
+ SEG-BUILD-MUTATE: Try wrong versions against a new contract
! SEG-BUILD-PROOF-RUN: Call it a proof run only if it covers everything
! SEG-GIT-SHARED: Stage only what is yours
! SEG-GIT-WHEN-ASKED: Commit and publish when the owner asks
+ SEG-GIT-SUBJECT: Write the subject as `area: what is now true`
+ SEG-GIT-SAY-WHAT-RAN: Say in the message what was built and tested
! SEG-GIT-SIGNED: Sign every public commit with the release key
! SEG-GIT-PROTECTED: Give every public repository the two rulesets
! SEG-PUB-FROM-A-COMMIT: Publish from a clean checkout of a commit
! SEG-PUB-CAPTURED: Capture the output that the site shows
! SEG-PUB-NO-DEAD-LINKS: Let no published address die

## Crates as segments (`segments/crates.md`)

! SEG-CRATE-IS-A-SEGMENT: Let the source say everything
! SEG-CRATE-LIBRARY: Make a library total and free of IO
+ SEG-CRATE-IO-CRATES: Keep IO in programs and in few libraries
! SEG-CRATE-NO-HATCHES: Publish nothing that goes around a proof
! SEG-CRATE-LIVE: Keep the interface of a live segment
! SEG-CRATE-NAME: Choose a name that can stay for good
+ SEG-CRATE-FOLDER: Name the folder as the crate
+ SEG-CRATE-PROGRAM-NAME: Name a program as its user types it
- SEG-CRATE-MODEL: Start from a crate with a real contract
! SEG-CRATE-HEADER: Start every file with the two SPDX lines
! SEG-CRATE-BUILD: Write `BUILD.bazel` so that it can be read without running it
! SEG-CRATE-TESTS: Take expected values from outside, and say from where
+ SEG-CRATE-TEST-FILES: Name further test files `TOPIC_tests.rt`
+ SEG-CRATE-GENERATED: Mark a generated file, and keep data apart
! SEG-CRATE-THIRD-PARTY: Carry the licenses of others' work in the crate
! SEG-CRATE-SUMMARY: Write the first sentence as the summary
! SEG-CRATE-SAY-HOW-MUCH: Say when the contracts are only bounds
! SEG-CRATE-EXAMPLE: Give every library an example
! SEG-CRATE-REGISTER: Enter a new crate in the site's lists
+ SEG-CRATE-ERROR-WORDS: Use `Fault` for wrong input and `Trouble` for a system that failed
+ SEG-CRATE-MOST: End the name of a limit in `_MOST`
! SEG-CRATE-SAME: Keep the name `same` for constant-time comparison
+ SEG-CRATE-CONSTANT-TIME-SENTENCE: State constant time in the same words

## gRPC: services, calls and statuses (`segments/grpc.md`)

+ SEG-GRPC-NAMES: Name a service by a noun, and a method by a verb and a noun
! SEG-GRPC-OWN-MESSAGES: Give each method its own request and response
+ SEG-GRPC-UNARY: Make a method unary unless it needs a stream
+ SEG-GRPC-PAGES: Page a list from its first release
+ SEG-GRPC-SAY-REPEAT: Say of each method whether it may be repeated
! SEG-GRPC-CHANGES: Add to a published service, and change nothing in it
+ SEG-GRPC-CLIENT-CRATE: Call with `grpc_call`
! SEG-GRPC-DEADLINE: Set a deadline on every call
! SEG-GRPC-LATE-IS-UNKNOWN: Don't read DEADLINE_EXCEEDED as "nothing happened"
! SEG-GRPC-RETRY: Repeat only what is safe, more slowly each time
! SEG-GRPC-READ-STATUS: Take the outcome from `grpc-status` alone
+ SEG-GRPC-CANCEL: Cancel a call that nobody waits for
! SEG-GRPC-CODES: Take a code by its name, from the crate `grpc`
+ SEG-GRPC-DETAILS: Send a reason that a program can read
+ SEG-GRPC-MESSAGE: Say what is wrong in a few words for a developer
! SEG-GRPC-RIGHTS-FIRST: Check the right before you look for the thing
+ SEG-GRPC-HANDLER: Write a handler as a function from a message to a message
! SEG-GRPC-HANDLER-LIMIT: Keep a handler inside the program's limit
! SEG-GRPC-TRAILERS: End every answer with a status, over HTTP 200
! SEG-GRPC-REFUSALS: Refuse a wrong request with the code that gRPC lays down
+ SEG-GRPC-SERVER-DEADLINE: Stop work when the caller's time is up
! SEG-GRPC-METADATA: Name metadata in lower case, and end a binary one with `-bin`
! SEG-GRPC-PREFIX: Check a message's length before you make room for it
+ SEG-GRPC-SMALL: Keep every message well under 4 MiB
+ SEG-GRPC-COMPRESSION: Send messages as they are
! SEG-GRPC-HEALTH: Answer the health check for every service, and for the server
+ SEG-GRPC-REFLECTION: Serve reflection, and show only what strangers may know
+ SEG-GRPC-STATUS-SERVICE: Say only true and harmless things in `re.qed.status.v1.Status`
+ SEG-GRPC-SHUTDOWN: Take no new calls, let the running ones end, then close
! SEG-GRPC-TLS: Call over TLS
+ SEG-GRPC-ONE-CONNECTION: Use one connection for many calls
! SEG-GRPC-HTTP3: Over HTTP/3, never reset a stream that is finished
+ SEG-GRPC-WEB: Give browsers the same handlers, and know what they can't do
! SEG-GRPC-TESTS: Test against another implementation

## Licenses and other people's work (`segments/licenses.md`)

! SEG-LIC-NEVER-RESTRICTIVE: Build nothing on work under a restrictive license
! SEG-LIC-LOOK-UP: Look up the license at its source, before use
! SEG-LIC-PERMISSIVE-WITH-CREDIT: Credit permissive work in the same change
! SEG-LIC-ASK: Ask the owner about any other license
+ SEG-LIC-STANDARDS: State a standard in your own words, and cite it
- SEG-LIC-MAY-DESCRIBE: Compare with a restrictive program from outside
! SEG-LIC-TOOLS-OUTSIDE: Keep third-party checking tools outside
! SEG-LIC-OURS: Say what our license is before somebody relies on it
! SEG-LIC-AGENTS: Hold a coding agent to the same rules

## Programs: status, output, files and secrets (`segments/programs.md`)

! SEG-CLI-MAIN: Give `main` the usual marks and clauses
! SEG-CLI-ALLOWED: Define the limit as `allowed`, and say it in words
+ SEG-CLI-NARROW: Limit writing to descriptors 1 and 2
+ SEG-CLI-PIN: Pin the guarantee of `main`
! SEG-CLI-WIDER-ASK: Ask before you widen `allowed`
+ SEG-CLI-STATUS: Return 0, 1 or 2
+ SEG-CLI-MORE-STATUSES: Name each further status
+ SEG-CLI-NO-GRPC-STATUS: Don't return a gRPC code as the status
- SEG-CLI-LOOKALIKES: Follow the tool that you stand in for
+ SEG-CLI-NAMED-NUMBERS: Write descriptors and statuses by name
! SEG-CLI-STREAMS: Results to standard output, complaints to standard error
+ SEG-CLI-COMPLAIN: Complain in one line, `program: what is wrong`
+ SEG-CLI-SAY-THE-LIMIT: Give the value and the limit
+ SEG-CLI-CUT-LONG-VALUES: Cut a long value that you quote
+ SEG-CLI-SOME-FAILED: Go on after one input fails, and end with 1
! SEG-CLI-WRONG-COMMAND-LINE: Explain a wrong command line
+ SEG-CLI-VISIBLE: Make other people's text visible
+ SEG-CLI-JSON: Offer `--json` for machines
+ SEG-CLI-QUIET-SUCCESS: Say nothing that the user doesn't need
+ SEG-CLI-DRY-RUN-IS-HONEST: Let a dry run check all that the real run checks
+ SEG-CLI-NO-COLOR: Write no color
+ SEG-CLI-PLAIN-LAYOUT: Lay out text with spaces and lines alone
+ SEG-CLI-WHOLE-LINES: Write a line with one call
+ SEG-CLI-WRITE-FAILS: End with 1 if the result can't be written
- SEG-CLI-TEXT-BUFFER: Keep help well under the buffer
+ SEG-CLI-READ: Read files with `files::read_input`
+ SEG-CLI-NEVER-OVERWRITE: Never write over a file that is there
! SEG-CLI-SECRETS: Never take a secret from the command line
+ SEG-CLI-DECIDE: Decide in a library, act in `main`
! SEG-CLI-DOC: Say what it does, its statuses and its limit
! SEG-CLI-RUNS: Add the program to `runs.py`, and capture what it prints

## Protocol Buffers: schemas, messages and their three forms (`segments/protobuf.md`)

! SEG-PB-PROTO3: Write `syntax = "proto3"`
! SEG-PB-PACKAGE: Let the folder be the package, and end it in a version
! SEG-PB-API-NAME: Name the owner, the API and the version in a package
+ SEG-PB-FILE-NAME: Name the file for what it defines
+ SEG-PB-FILE-ORDER: Keep the parts of a file in one order
! SEG-PB-ONE-HOME: Define a message in one file
+ SEG-PB-COMMENTS: Put a comment above every message and field
! SEG-PB-NAMES: Use protobuf's own case
+ SEG-PB-PLURAL: Give a repeated field a plural name
+ SEG-PB-ENUM-PREFIX: Start each enum value with the enum's name
! SEG-PB-ZERO-VALUE: Let an enum's 0 mean "not given"
+ SEG-PB-NUMBERS: Give 1 to 15 to the fields that are nearly always set
! SEG-PB-RESERVE: Never use a number or a name again
+ SEG-PB-PRESENCE: Mark a scalar `optional` if "not given" isn't zero
+ SEG-PB-SCALAR-TYPES: Choose the scalar type by what the number is
! SEG-PB-BYTES: Use `bytes` for what may not be UTF-8
+ SEG-PB-WELL-KNOWN: Take protobuf's type for a moment, a span or a mask
+ SEG-PB-NO-ANY: Avoid `Any` and `Struct` where a schema exists
! SEG-PB-CHANGES: Change a published message only in the ways that old readers survive
+ SEG-PB-READERS-FIRST: Update the readers before the writers
! SEG-PB-GENERATED: Never edit a generated crate
+ SEG-PB-ONE-PROTOC: Pin one version of `protoc`
+ SEG-PB-USE-GENERATED: Use the generated type
! SEG-PB-BUDGET: Decode against a budget that you chose
+ SEG-PB-DEPTH: Design messages that nest far less than 63 deep
! SEG-PB-PASS-ON-BYTES: Pass a message on as the bytes that came
! SEG-PB-READER: Accept all that a reader has to accept
! SEG-PB-WRONG-WIRE-TYPE: Skip a known field that has another wire type
! SEG-PB-NOT-CANONICAL: Don't use a message's bytes as its identity
! SEG-PB-OPEN-ENUMS: Have a branch for an enum number that you don't know
! SEG-PB-UTF8: Check a string before you put it into a message
+ SEG-PB-TEXT-FOR-PEOPLE: Keep the text format for people and tests
! SEG-PB-JSON-MAPPING: Write a message's JSON by ProtoJSON
+ SEG-PB-JSON-UNKNOWN: Refuse unknown fields from people, omit them from services
! SEG-PB-TESTS: Compare with another implementation, and say which
+ SEG-PB-CONFORMANCE: Run protobuf's conformance tests on the crates

## Words (`segments/words.md`)

+ SEG-WORDS-PLAIN: Use common words and short sentences
+ SEG-WORDS-WRITE-OUT: Write abbreviations out
+ SEG-WORDS-CONTRACTIONS: Write "can't", "doesn't" and "isn't"
+ SEG-WORDS-SPELLING: Spell the American way
+ SEG-WORDS-TERMS: Use the house terms
+ SEG-WORDS-NEUTRAL: Use neutral words
+ SEG-WORDS-NAMES-OF-THINGS: Give things their exact names
+ SEG-WORDS-NUMBERS: Write numbers, sizes and dates in one form
+ SEG-WORDS-CLAIMS: Praise nothing, and say what isn't done
+ SEG-WORDS-MESSAGES: Write a program's messages by the same rules
+ SEG-WORDS-NO-BLAME: Speak of the thing and not of the person
