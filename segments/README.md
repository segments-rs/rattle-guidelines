<!-- SPDX-FileCopyrightText: 2026 Andrii Co. -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# The house rules of segments-rs

segments-rs is a project that writes proved Rattle crates and publishes them on https://segments.rs. A published crate
is called a segment. Most segments are under the PolyForm Small Business License 1.0.0, which isn't an open-source
license.

The pages here add the project's own rules to those of [the guide](../guide/01-principles.md), which are for anyone who
writes Rattle. Both apply to a change in this project. A house rule may be stricter than a language rule, and is never
looser. If you write Rattle elsewhere, take from these pages what suits you: they name our crates, folders and tools.

| Page | What it covers |
|---|---|
| [arguments.md](arguments.md) | How a program declares and reads its command line, with the crate `args` |
| [programs.md](programs.md) | What a program promises, prints and returns, and how it treats files and secrets |
| [protobuf.md](protobuf.md) | Protocol Buffers: how to write a schema, generate its code, and read and write messages, with recipes |
| [grpc.md](grpc.md) | gRPC: how to define a service, call it and answer it, with recipes, statuses and deadlines |
| [crates.md](crates.md) | What a crate needs so that it can be published as a segment |
| [licenses.md](licenses.md) | Whose work may be used, and how it is credited |
| [changes.md](changes.md) | Building, proving, committing and publishing |
| [words.md](words.md) | The words and forms that our text uses |

## How to read "standing" here

- `practice` is what the code does already, or nearly all of it.
- `decision` means that the code is mixed and this guide picks one way. So some existing code doesn't follow the rule
  yet. It is brought in line when it is next changed for another reason, and not in one sweep.
- `plan` means that nothing does it yet.

New code follows all three. Where a rule gives counts, they are of the project's repository in December 2026.
