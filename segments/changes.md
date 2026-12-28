<!-- SPDX-FileCopyrightText: 2026 Andrii Co. -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Changes: building, committing, publishing

A change to this project goes through three gates: the build proves it, a person agrees to it, and only then does the
public see it. Several people and agents work on the same files at once, so most rules here keep one person's work from
spoiling another's, and keep a claim no larger than what was run.

## Building and proving

<a id="seg-build-linux"></a>
### SEG-BUILD-LINUX: Build and prove on x86-64 Linux

**must** · check: review · standing: practice

Edit on any machine, and build and prove on x86-64 Linux: on a build host, or in the release's container. While you edit,
get the open goals from `.dev`. Take the verdict from `bazel build` and `bazel test`.

**Why.** Rattle builds and proves nowhere else. `.dev` rechecks only what changed and is fast, but it gives no verdict and
leaves out the tests. See [TRUST-VERDICT](../guide/19-trust.md#trust-verdict).

**Do**

```sh
bazel run //http/path:static_path.dev      # while editing: open goals, no verdict
bazel build //http/path:static_path        # its proofs
bazel test //http/path/...                 # its proofs and its tests
```

**Sources.** Rattle guide [[1]](../SOURCES.md#ref-1); segments skill [[7]](../SOURCES.md#ref-7); segments-rs practice
[[8]](../SOURCES.md#ref-8).

<a id="seg-build-reach"></a>
### SEG-BUILD-REACH: Find what a change reaches

**should** · check: tool · standing: practice

After you change a contract or a spec, list the crates that depend on it with the command below, and prove and test those
too.

**Why.** A caller's proof rests on the contracts that it calls, so a changed one can break a proof in a crate that nobody
touched. A build of the changed crate alone doesn't show it.

**Do**

```sh
bazel query 'rdeps(//..., //http/path:static_path)'
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="seg-build-contract-changes"></a>
### SEG-BUILD-CONTRACT-CHANGES: List what happened to the promises

**must** · check: tool · standing: practice

Run `tools/contracts/changes.py` before a proof run, before you say what a range of commits changed, and after a merge,
there against each parent. Tell the owner of each promise that got weaker or went away.

**Why.** A build passes just as well when a clause is gone, so it can't report a lost promise. The script compares commits
in about 20 seconds and proves nothing. After a merge it finds what the merge dropped: one merge lost 2,979 lines of a
crate before this was done.

**Do**

```sh
tools/contracts/changes.py $(curl -s https://segments.rs/COMMIT)   # since the live release
tools/contracts/changes.py MERGE^1 MERGE                           # what a merge did to one side
tools/contracts/changes.py MERGE^2 MERGE                           # and to the other
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). See also [TRUST-DIFF](../guide/19-trust.md#trust-diff).

<a id="seg-build-mutate"></a>
### SEG-BUILD-MUTATE: Try wrong versions against a new contract

**should** · check: tool · standing: practice

After you change a public function or its contract, and once the crate proves, run `tools/contracts/mutate.py` on that
function. Judge each change that survives as `tools/contracts/README.md` says: the same behavior, left open on purpose, or
a gap in the contract.

**Why.** The script makes small changes to the code and asks whether the contract still allows it. A survivor is something
to read, and not a failure. A gap that is found this way gets a stronger clause, and one that was left open on purpose
needs a test.

**Do**

```sh
tools/contracts/mutate.py http/visitor --function append
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). See also
[TEST-BREAK-IT](../guide/16-tests.md#test-break-it).

<a id="seg-build-proof-run"></a>
### SEG-BUILD-PROOF-RUN: Call it a proof run only if it covers everything

**must** · check: review · standing: practice

A proof run is of one commit, in a clean workspace, over `//...`. Report how many tests passed of how many, and each
target that didn't build. After a run of some crates, say which targets you ran, and don't call it a proof run.

**Why.** The verdicts on the site come from such a run, and each names a commit. With uncommitted edits in the workspace,
or crates left out, nobody can say later what was proved.

**Do**

```text
Proof run of COMMIT: 381 of 381 tests pass, and every target built.
```

```text
Ran `bazel test //codec/csv/... //examples:csv_example_test`: 2 of 2 tests pass. Nothing else was built.
```

**Don't**

```text
All proofs pass.
```

**Sources.** segments skill [[7]](../SOURCES.md#ref-7); segments-rs practice [[8]](../SOURCES.md#ref-8). See also
[TRUST-SAY-WHAT](../guide/19-trust.md#trust-say-what).

## Committing

<a id="seg-git-shared"></a>
### SEG-GIT-SHARED: Stage only what is yours

**must** · check: review · standing: practice

Run `git status --short` before you stage. Stage only your own files, and in a file that others edit too, only your own
hunks. Leave everything else as it is.

**Why.** Several people and agents work in one checkout. `git add -A` takes in a half-done proof of somebody else, and
`git checkout` or `git stash` takes their work away.

**Do**

```sh
git status --short
git add codec/csv/src/lib.rt codec/csv/specs/Lib.antt
git diff --cached --stat
```

**Don't**

```sh
git add -A
git stash
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="seg-git-when-asked"></a>
### SEG-GIT-WHEN-ASKED: Commit and publish when the owner asks

**must** · check: review · standing: practice

Commit, push, stage a release, sign and publish only when the owner asks for that step. A request for one of them isn't a
request for the next.

**Why.** A push or a release can't be taken back once somebody has fetched it. Which changes go out together, and when, is
the owner's decision. An agent that finished its work says so and stops.

**Do**

```text
Done, proved and tested, not committed. Shall I commit it?
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). See also [AGENT-ASK](../guide/20-agents.md#agent-ask).

<a id="seg-git-subject"></a>
### SEG-GIT-SUBJECT: Write the subject as `area: what is now true`

**should** · check: review · standing: practice

Start a commit's subject with the crate or folder and a colon. Then say in plain words what has changed for somebody who
uses the code, and end without a period. "Fix", "update" or "refactor" alone say nothing.

**Why.** The log is read by people who look for when something began to hold. What you did is in the diff. Of the last 200
commits that aren't merges, 178 begin with an area and a colon, and 11 end with a period.

**Do**

```text
dist: every package states all the licenses it carries
mail/mime: whole mail messages read, with quoted-printable and base64 for mail
protoc-gen-rattle: types from other files, and Timestamp, Duration and Any
ZIP: Zip64, and switches for what a written file may have
```

**Don't**

```text
Fix bug.
Update proofs
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="seg-git-say-what-ran"></a>
### SEG-GIT-SAY-WHAT-RAN: Say in the message what was built and tested

**should** · check: review · standing: practice

In the message of a change to code, say which targets were built and tested, and that they passed. If something wasn't
run, say that too.

**Why.** The message stays with the change after the logs are gone. A reader who hunts for a broken proof can then tell
what was checked at that commit and what was assumed. Not every message in the log does this yet.

**Do**

```text
Proved and tested: codec/csv, its example, and the 3 crates that depend on it. No whole proof run.
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="seg-git-signed"></a>
### SEG-GIT-SIGNED: Sign every public commit with the release key

**must** · check: tool · standing: practice

In a public repository, sign every commit and tag with the release key. Before a push, the command below has to show `G`
for each commit. If the key isn't at hand, stop and ask.

**Why.** Anybody can write any name into a commit, and only the signature shows that the project made it. The public
repositories refuse unsigned commits. Never ask for that rule to be lifted so that a push gets through, since that is the
one time when it matters.

**Do**

```sh
git log --format='%h %G?' origin/main..
```

**Exceptions.** For the first push of a repository there is no `origin/main` yet: leave out the range.

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). See also [SEG-GIT-PROTECTED](#seg-git-protected).

<a id="seg-git-protected"></a>
### SEG-GIT-PROTECTED: Give every public repository the two rulesets

**must** · check: tool · standing: practice

Every public repository of the project has two rulesets, both active, and nobody may bypass them. "Default branch"
refuses the deletion of the default branch and forced pushes to it. "Signed commits" refuses, on every branch, a commit
without a valid signature. A new repository gets both on the day of its first push.

**Why.** [SEG-GIT-SIGNED](#seg-git-signed) is a rule for whoever commits, and such a rule is broken on the day when
somebody forgets it. With the rulesets, GitHub refuses the push. The first of them keeps a commit from vanishing that a
proof run's results or a release name. A new repository starts with no ruleset at all: on 27 December 2026 six of the
project's seven public repositories had both, and the seventh, this guide's, got them that day. For others this is a
choice, [TRUST-SIGNED-HISTORY](../guide/19-trust.md#trust-signed-history), and for the project it isn't.

**Do**

```console
$ gh api repos/segments-rs/NAME/rulesets --jq '.[] | "\(.name): \(.enforcement)"'
Default branch: active
Signed commits: active
```

**Exceptions.** None for a push. If history has to be rewritten because something in it must not stay public, the
owner takes the ruleset off for that push and sets it again the same day.

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8); GitHub Docs ([Available rules for rulesets: Require
signed
commits](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets#require-signed-commits),
[Block force
pushes](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets#block-force-pushes),
[Restrict
deletions](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets#restrict-deletions))
[[65]](../SOURCES.md#ref-65). Also in: [OpenSSF Scorecard,
Branch-Protection](https://github.com/ossf/scorecard/blob/main/docs/checks.md#branch-protection)
[[66]](../SOURCES.md#ref-66).

## Publishing

<a id="seg-pub-from-a-commit"></a>
### SEG-PUB-FROM-A-COMMIT: Publish from a clean checkout of a commit

**must** · check: review · standing: practice

Build what is published from a clean checkout of one commit, never from a working tree. Its verdicts come from a proof run
of that same commit.

**Why.** A working tree holds what others left unfinished. And a verdict is about one exact text: beside code of another
commit it is a false claim, even if only a comment differs.

**Do**

```sh
mkdir ../publish && git archive COMMIT | tar -x -C ../publish
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="seg-pub-captured"></a>
### SEG-PUB-CAPTURED: Capture the output that the site shows

**must** · check: review · standing: practice

Output of a program that the site shows is captured by running the program. Nobody types it, and nobody corrects it by
hand.

**Why.** Typed output is what somebody expects the program to print. The two differ after the first change of a message,
and a reader who compares them loses trust in the rest of the page. For a program, add the commands to
`tools/segments/runs.py`, and `runs/capture.py` runs them.

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). See also [SEG-CLI-RUNS](programs.md#seg-cli-runs).

<a id="seg-pub-no-dead-links"></a>
### SEG-PUB-NO-DEAD-LINKS: Let no published address die

**must** · check: review · standing: practice

Keep every address that was ever published. If a page moves or goes away, leave a redirect in its place, to the page that
now has the answer.

**Why.** Others link to these pages from code, posts and lock files that we can't change. The page of one function is an
address too, so an item that is no longer `pub` needs a redirect: `tools/segments/moved.json` has them, each with the
reason.

**Do**

```text
"s/NAME/0.1.0/docs/fn.old": {
 "name": "old",
 "to": "s/NAME/0.1.0/docs",
 "why": "old is no longer public in NAME."
}
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8).
