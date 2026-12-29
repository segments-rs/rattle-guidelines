<!-- SPDX-FileCopyrightText: 2026 Andrii Co. -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Protocol Buffers: schemas, messages and their three forms

A protobuf message has a schema, a `.proto` file, and three forms: bytes for programs, text for people, and JSON for
services that ask for it. The project has a crate for each part. `protobuf` reads and writes the bytes field by field,
`protoc_gen_rattle` turns a `.proto` file into a crate of Rattle types, `protobuf_text` and `protobuf_json` read and
write the other two forms by a schema, and `txtpb` does so on the command line. That these crates never panic and
never read outside their input is proved. That their bytes mean what protobuf says is mostly tested, against `protoc`
and Go: [the table near the end](#what-is-proved-and-what-isnt) says which is which.

The page starts with recipes, and the rules follow. Services, calls and statuses are in [gRPC](grpc.md). The counts
are from a survey of the project's own 13 `.proto` files on 27 December 2026, without the ones copied from Google. On
that day `protobuf_json` and the Google types other than `Timestamp`, `Duration` and `Any` were in the project's
repository and not yet on https://segments.rs.

## Getting it done

All recipes use one message, a till's settings. Its file is `proto/shop/v1/till.proto`:

```proto
// SPDX-FileCopyrightText: 2026 Example Co.
// SPDX-License-Identifier: Apache-2.0

// How a till in the shop is set up.
syntax = "proto3";

package shop.v1;

// One till.
message Till {
  // The name that the staff sees.
  string name = 1;
  // The port that it listens on. Default: 8080.
  optional uint32 port = 2;
  // The hosts that it answers for, such as "a.example".
  repeated string hosts = 3;
  // What it does with a sale.
  Mode mode = 4;
}

// What a till does with a sale. More may come.
enum Mode {
  // Not given.
  MODE_UNSPECIFIED = 0;
  // It takes the money.
  MODE_SALE = 1;
  // It only shows what would happen.
  MODE_TRAINING = 2;
}
```

#### Define a message and generate its Rattle crate

One `.proto` file becomes one crate, named after the file: `till.proto` gives `till_pb`. There are two ways to run the
generator. The project commits the generated crates. The public demo,
[hello-rattle](https://github.com/segments-rs/hello-rattle), generates them during the build. No published Bazel
module has a rule for `.proto` files yet, so for the second way you copy the demo's.

**In the project's repository**, on Linux:

1. Write the file in the folder of its package, `proto/shop/v1/till.proto`.
2. Run the script with the output folder, the folder that imports start from, and the file:

   ```sh
   tools/protoc/generate.sh gen proto shop/v1/till.proto
   ```

3. The crate is in `gen/shop/v1/till_pb`, with its code, `BUILD.bazel`, `specs/` and `proofs/`. Commit all of it with
   the `.proto` file, and edit none of it ([SEG-PB-GENERATED](#seg-pb-generated)).
4. Name it where it is used:

   ```starlark
   deps = [
       "//gen/shop/v1/till_pb",
       "//protobuf",
       "@rattle//library/std",
   ],
   ```

**In a project of your own**, as the demo does it:

1. Copy [`bazel/rattle_proto.bzl`](https://github.com/segments-rs/hello-rattle/blob/main/bazel/rattle_proto.bzl) with
   the `BUILD.bazel` beside it, and the folder
   [`protoc_gen_rattle`](https://github.com/segments-rs/hello-rattle/tree/main/protoc_gen_rattle). They are under the
   project's license, the PolyForm Small Business License 1.0.0.
2. Take over from its [`MODULE.bazel`](https://github.com/segments-rs/hello-rattle/blob/main/MODULE.bazel) the archive
   `protoc_linux_x86_64`, which is `protoc` 29.3 with its hash, and these segments. Its `.bazelrc` names the registry
   that they come from.

   ```starlark
   bazel_dep(name = "segments.protobuf", version = "0.1.0", repo_name = "protobuf")
   bazel_dep(name = "segments.protobuf_text", version = "0.1.0", repo_name = "protobuf_text")
   bazel_dep(name = "segments.protoc_gen", version = "0.1.0", repo_name = "protoc_gen")
   ```

3. Give the file to Bazel in `proto/shop/v1/BUILD.bazel`:

   ```starlark
   exports_files(["till.proto"])
   ```

4. Name the crate in `till_pb/BUILD.bazel`. The name has to be the file's with `_pb`.

   ```starlark
   load("//bazel:rattle_proto.bzl", "rattle_proto_library")

   rattle_proto_library(
       name = "till_pb",
       proto = "//proto/shop/v1:till.proto",
       visibility = ["//visibility:public"],
   )
   ```

5. Build it with `bazel build //till_pb`.

The demo's rule takes one file that imports nothing. For a file with imports, run `protoc` yourself. The plugin is a
segment, [protoc_gen_rattle](https://segments.rs/s/protoc_gen_rattle), whose page says how to build it. `root=` is the
Bazel package of the output folder:

```sh
protoc -I proto --plugin=protoc-gen-rattle=./protoc_gen_rattle \
  --rattle_opt=protobuf=@protobuf//:protobuf,root=//gen --rattle_out=gen shop/v1/till.proto
```

The generated crate has two types for the message. `Till` owns its fields, and `TillView<'a>` reads them in place:

| In the `.proto` file | In `Till` | In `TillView` |
|---|---|---|
| `string name` | `name: Vec<u8>` | `name() -> &'a [u8]` |
| `optional uint32 port` | `port: Option<u32>` | `port: Option<u32>` |
| `repeated string hosts` | `hosts: Vec<Vec<u8>>` | `hosts() -> protobuf::Ranges<'a>` |
| `Mode mode` | `mode: i32` | `mode: i32` |
| `MODE_SALE` | the constant `till_pb::Mode_MODE_SALE: i32` | the same |

#### Build a message and write it as bytes

1. Start from `Till::new()`, in which every field has its default.
2. Fill the fields. `protobuf::heap::copy_of` copies bytes and takes their number from a budget.
3. Call `to_vec`. It gives `None` if memory runs out. To write into a buffer that you have, use `encode(out, at)`, and
   `encoded_len()` for the room that it needs.

```rattle
use protobuf::Refusal;
use till_pb::Till;

pub fn made(name: &str, port: u32, hosts: &[&str]) -> Result<Vec<u8>, Refusal> {
    // At most 64 KiB of the heap for the copies.
    let mut budget = 1 << 16;
    let mut till = Till::new();
    till.name = protobuf::heap::copy_of(name.as_bytes(), &mut budget)?;
    till.port = Some(port);
    till.mode = till_pb::Mode_MODE_SALE;
    for host in hosts {
        let host = protobuf::heap::copy_of(host.as_bytes(), &mut budget)?;
        if till.hosts.try_push(host).is_err() {
            return Err(Refusal::NoMemory);
        }
    }
    match till.to_vec() {
        Some(bytes) => Ok(bytes),
        None => Err(Refusal::NoMemory),
    }
}
```

#### Read bytes into a message

1. Decide between the two types. Take the view to look at a message and let it go: it copies nothing and allocates
   nothing. Take the owned type to keep a message longer than its bytes, to change it, or when a view refuses with
   `NeedsMerge`.
2. For the owned type, set a budget: the most bytes of the heap that the message may take. `from_bytes` lowers it by
   what it uses, so one budget can serve several messages ([SEG-PB-BUDGET](#seg-pb-budget)).
3. Handle the `Refusal`. All six cases are below.

```rattle
use protobuf::Refusal;
use till_pb::{Till, TillView};

/// The port of a till that names none, as `till.proto` says.
const DEFAULT_PORT: u32 = 8080;

/// The till, to keep. It may take up to 64 KiB of the heap.
pub fn kept(message: &[u8]) -> Result<Till, &'static str> {
    let mut budget = 1 << 16;
    match Till::from_bytes(message, &mut budget) {
        Ok(till) => Ok(till),
        Err(refusal) => Err(why(refusal)),
    }
}

/// The till's port, and how many hosts it has. Nothing is copied.
pub fn glance(message: &[u8]) -> Result<(u32, usize), Refusal> {
    let till = TillView::parse(message)?;
    let port = match till.port {
        Some(port) => port,
        // Not given.
        None => DEFAULT_PORT,
    };
    Ok((port, till.hosts().count()))
}
```

```rattle
/// What to tell the sender about a message that can't be taken.
pub fn why(refusal: Refusal) -> &'static str {
    match refusal {
        Refusal::Malformed => "these bytes are no protobuf message",
        Refusal::NotUtf8 => "a string is not UTF-8",
        Refusal::TooDeep => "messages nest too deep",
        Refusal::OverBudget => "the message is too large",
        Refusal::NoMemory => "no memory is left",
        Refusal::NeedsMerge => "a message is there twice",
    }
}
```

Only a view's `parse` gives `NeedsMerge`, and only decoding into the owned type gives `OverBudget` and `NoMemory`.

#### Print a message as text and as JSON, and read them back

The generated types have no text or JSON of their own. Both crates go from bytes to text and back by a schema, which
is read when the program runs.

1. Make the schema, a descriptor set, from the `.proto` file:

   ```sh
   protoc -I proto --include_imports --descriptor_set_out=shop.pb shop/v1/till.proto
   ```

2. Read the set with `Schema::read(descriptors)`, and find the message by its full name:
   `schema.message("shop.v1.Till")`. Both come from `protobuf_text`, for JSON too.
3. Convert. Say what happens to a field that the schema lacks ([SEG-PB-JSON-UNKNOWN](#seg-pb-json-unknown)), and for
   text how long it may get.

```rattle
use protobuf_text::{Message, Schema, Unknown, read, write};

/// The message as text, of at most 1 MiB.
pub fn shown(schema: &Schema, till: Message, bytes: &[u8]) -> Option<Vec<u8>> {
    write(schema, till, bytes, Unknown::Refuse, 1 << 20).ok()
}

/// The bytes that a text says.
pub fn from_text(schema: &Schema, till: Message, text: &[u8]) -> Option<Vec<u8>> {
    read(schema, till, text).ok()
}

pub fn to_json(schema: &Schema, till: Message, bytes: &[u8]) -> Option<Vec<u8>> {
    protobuf_json::write(schema, till, bytes, protobuf_json::Unknown::Refuse).ok()
}

pub fn from_json(schema: &Schema, till: Message, json: &[u8]) -> Option<Vec<u8>> {
    protobuf_json::read(schema, till, json, protobuf_json::Unknown::Omit).ok()
}
```

For `made("front door", 8080, &["a.example", "b.example"])` they give this text and this JSON, and both read back to
the same bytes:

```textproto
name: "front door"
port: 8080
hosts: "a.example"
hosts: "b.example"
mode: MODE_SALE
```

```json
{"name":"front door","port":8080,"hosts":["a.example","b.example"],"mode":"MODE_SALE"}
```

`.ok()` drops the reason to keep the example short. A program for people keeps the `Fault`: most cases have the place
in the text, and `protobuf_text::line(text, at)` gives its line. The guide [Configuration files with a
schema](https://segments.rs/learn/text-format) shows that in full.

#### Read or write a field by hand

This is for the rare case without a generated type, such as one field out of a message that you otherwise pass on. It
uses only the crate `protobuf`.

1. To read, walk the message with a `Reader`. Compare the number and the wire type of each field, and skip the others.
2. To write, call `put_varint_field`, `put_bytes_field`, `put_fixed32_field` or `put_fixed64_field`. Each takes the
   place to write at, the field's number and its value, and gives the place where the field ends, or `None` if there
   is no room.

```rattle
use protobuf::{Next, Reader};

/// The port alone, read by hand.
pub fn port(message: &[u8]) -> Option<u32> {
    let mut reader = Reader::new(message, 0, message.len())?;
    let mut port = DEFAULT_PORT;
    // Each field takes a byte or more, and then the end comes.
    for _ in 0..message.len() + 1 {
        match reader.next(message) {
            Next::Field(field) => {
                if field.number == 2 && field.wire == protobuf::VARINT {
                    port = protobuf::to_u32(field.value);
                }
            }
            Next::End => return Some(port),
            Next::Malformed => return None,
        }
    }
    None
}

/// Writes a till with these two fields at the start of `out`, and says where it ends.
pub fn put(name: &str, port: u32, out: &mut [u8]) -> Option<usize> {
    let at = protobuf::put_bytes_field(out, 0, 1, name.as_bytes())?;
    protobuf::put_varint_field(out, at, 2, port as u64)
}
```

A string's or a nested message's bytes are `message.get(field.start..field.end)`. The reader doesn't check that a
string is UTF-8, so call `protobuf::utf8` on it.

#### Look at a message on the command line

[txtpb](https://segments.rs/s/txtpb) checks and converts files by a schema, here the `shop.pb` from above.

1. Name the type at the top of a text file, `till.txtpb`:

   ```textproto
   # proto-file: shop/v1/till.proto
   # proto-message: shop.v1.Till
   name: "front door"
   port: 8080
   hosts: "a.example"
   hosts: "b.example"
   mode: MODE_SALE
   ```

2. Check it. A right file gives no output and status 0. In `wrong.txtpb` the port is `"http"`, and the status is 1:

   ```console
   $ txtpb check -s shop.pb till.txtpb wrong.txtpb
   wrong.txtpb:4:7: the field can't have this value
       port: "http"
   ```

3. Turn it into bytes, and bytes into text. Bytes don't name their type, so `decode` needs `-m`:

   ```console
   $ txtpb encode -s shop.pb till.txtpb > till.bin
   $ txtpb decode -s shop.pb -m shop.v1.Till till.bin
   name: "front door"
   port: 8080
   hosts: "a.example"
   hosts: "b.example"
   mode: MODE_SALE
   ```

`decode` refuses a field that the schema lacks. `--unknown show` prints its number and value, and `--unknown omit`
leaves it out. The version in the repository also takes the `.proto` file itself (`-s proto/shop/v1/till.proto -I
proto`), and `--json`. Version 0.1.0, as published on 26 December 2026, has neither.

#### Check your bytes against `protoc`

`protoc` is run as a separate program, and its source isn't needed.

1. Let it encode the same message from text:

   ```sh
   protoc -I proto --encode=shop.v1.Till shop/v1/till.proto < till.txtpb > theirs.bin
   ```

2. Compare what the message says, which has to agree always:

   ```sh
   protoc -I proto --decode=shop.v1.Till shop/v1/till.proto < till.bin
   ```

3. Then compare the bytes with `cmp till.bin theirs.bin`. For this message they are the same. If they differ in
   another one, that alone is no fault, since the order of fields is free
   ([SEG-PB-NOT-CANONICAL](#seg-pb-not-canonical)).
4. For bytes whose schema you don't have, `protoc --decode_raw < till.bin` prints numbers for names. It guesses which
   bytes are nested messages, and guesses wrong at times: it shows the first host above as one.
5. Put the bytes into a test, with the command that made them ([SEG-PB-TESTS](#seg-pb-tests)).

## Files

<a id="seg-pb-proto3"></a>
### SEG-PB-PROTO3: Write `syntax = "proto3"`

**must** · check: tool · standing: practice

Every `.proto` file of ours says `syntax = "proto3";`. Don't write proto2 or an edition, and don't leave the line out.

**Why.** The generator takes nothing else. Running it on another file stops `protoc` with `only proto3 is supported,
not proto2 or editions`, so [the command that generates the crate](#define-a-message-and-generate-its-rattle-crate)
finds a breach. All 13 files are proto3. Protobuf itself now leads with editions, which replace the line, and says
that proto3 stays supported. AIP-191 asks for proto3. The crates `protobuf_text` and `protobuf_json` do read schemas
in proto2 and in editions, so other people's files can still be shown.

**Do**

```proto
syntax = "proto3";
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8); [Google AIPs, AIP-191:
Syntax](https://google.aip.dev/191#syntax) [[61]](../SOURCES.md#ref-61); [Protocol Buffers, Editions
Overview](https://protobuf.dev/editions/overview/) [[60]](../SOURCES.md#ref-60). Also in: [Buf,
SYNTAX_SPECIFIED](https://github.com/bufbuild/buf/blob/main/private/bufpkg/bufcheck/bufcheckserver/internal/bufcheckserverbuild/bufcheckserverbuild.go)
[[64]](../SOURCES.md#ref-64).

<a id="seg-pb-package"></a>
### SEG-PB-PACKAGE: Let the folder be the package, and end it in a version

**must** · check: review · standing: practice

Every file has a `package`. It is the file's folder below `proto/`, with dots, in lower case, and its last part is the
major version: `v1`, or `v1alpha` for one that isn't settled.

**Why.** The package is part of every full name, and those stand in gRPC paths, in an `Any` and in text files. A break
that can't be avoided then gets a new package, `v2`, beside the old one. If folder and package agree, a name leads to
its file. All 13 files do this. AIP-191 and Buf ask for both. Protobuf's style guide says nothing of versions and
would rather not tie the package to the folder. The public demo and the examples in the documents use short packages
without a version, such as `hello`. That is fine for a page to read, not for a message that others will send.

**Do**

```proto
// proto/re/qed/regex/v1/regex.proto
package re.qed.regex.v1;
```

**Don't**

```proto
// Accepted by protoc. The second version has no name to go to.
package status;
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8); Google AIPs ([AIP-191: Single
package](https://google.aip.dev/191#single-package), [AIP-185: Guidance](https://google.aip.dev/185#guidance))
[[61]](../SOURCES.md#ref-61). Also in: [Buf, PACKAGE_DIRECTORY_MATCH and
PACKAGE_VERSION_SUFFIX](https://github.com/bufbuild/buf/blob/main/private/bufpkg/bufcheck/bufcheckserver/internal/bufcheckserverbuild/bufcheckserverbuild.go)
[[64]](../SOURCES.md#ref-64); [Protocol Buffers, Packages](https://protobuf.dev/programming-guides/proto3/#packages)
[[60]](../SOURCES.md#ref-60).

<a id="seg-pb-api-name"></a>
### SEG-PB-API-NAME: Name the owner, the API and the version in a package

**must** · check: review · standing: decision

A package has three parts in this order: whose it is, which API it is, and the version. Each API has a package of its
own, so no package is an owner and a version alone.

**Why.** The version in a package is the version of one API. If two services share `owner.v1`, a break in one of them
needs `owner.v2`, and the other moves with it though nothing in it changed. Their messages also share one set of
names. gRPC asks for none of this: to it a path is `/package.Service/Method`, and the package may even be missing.
Its own services are named this way all the same (`grpc.health.v1.Health`), and so are Google's
(`google.pubsub.v1.Publisher`). The API's name and the service's name are one word where an API has one service, and
they differ where it has several. What Google calls a service name is something else, the DNS name that a service is
reached at, and it is no part of a package.

Of the project's seven packages of its own, five had all three parts on 27 December 2026. `segments.rs.v1`, of the
status service, had no API, and `rexec.v1` had no owner. The owner decided that day that all of them have the three
parts, with `rs.qed` for the owner, and on 29 December that it is `re.qed`. So the status service's package is
`re.qed.status.v1`. The public server takes the new names with its next release. `re.qed` is a domain name written
backwards. Protobuf's style guide keeps that form for `java_package`, and starts a package with the project's name as a
plain word.

The first part of a package is also a folder, and `protoc` makes Python's module names from the folders. Python has a
module `re` of its own, so the code that `protoc --python_out` writes for these files can't be imported. The owner
took that into account. A Python client can load the messages at run time, from the server's reflection or from what
`protoc --descriptor_set_out` writes.

**Do**

```proto
package re.qed.status.v1;

service Status {
  rpc Get(StatusRequest) returns (StatusResponse);
}
```

**Don't**

```proto
// Accepted by protoc and by gRPC. The next service has to share this package and its version.
package re.qed.v1;
```

**Exceptions.** An example on a page belongs to nobody and may leave the owner out, as `shop.v1` does here. A copy of
a standard's file keeps its package.

**Sources.** Google AIPs ([AIP-191: Single package](https://google.aip.dev/191#single-package), [AIP-215:
Guidance](https://google.aip.dev/215#guidance), [AIP-9: API service name](https://google.aip.dev/9#api-service-name))
[[61]](../SOURCES.md#ref-61); gRPC ([PROTOCOL-HTTP2: Appendix
A](https://github.com/grpc/grpc/blob/master/doc/PROTOCOL-HTTP2.md#appendix-a---grpc-for-protobuf), [health checking:
Service Definition](https://github.com/grpc/grpc/blob/master/doc/health-checking.md#service-definition))
[[58]](../SOURCES.md#ref-58); compare [Protocol Buffers, style guide:
Packages](https://protobuf.dev/programming-guides/style/#packages). See also [SEG-PB-PACKAGE](#seg-pb-package) and
[SEG-GRPC-NAMES](grpc.md#seg-grpc-names).

<a id="seg-pb-file-name"></a>
### SEG-PB-FILE-NAME: Name the file for what it defines

**should** · check: review · standing: practice

A file has a short name in `lower_snake_case`, such as `status.proto`. Don't name it after its version or after a
keyword. Before you pick a name, look whether another crate has it with `_pb` at the end.

**Why.** The name becomes the crate's, `status_pb`, and Rattle takes no two crates of one name into a build. That is
why Google's `google/rpc/status.proto` is `google_rpc_status_pb` in the project. The generator's option `names=full`
gives such long names, and an `M` option names one file's crate. All own files are in this case. One has its version
in its name, only to keep two crates apart.

**Do**

```text
proto/re/qed/status/v1/status.proto   status_pb
```

**Don't**

```text
proto/re/qed/status/v1/v1.proto       v1_pb
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8); [Protocol Buffers, File
Structure](https://protobuf.dev/programming-guides/style/#file-structure) [[60]](../SOURCES.md#ref-60); [Google AIPs,
AIP-191: File names](https://google.aip.dev/191#file-names) [[61]](../SOURCES.md#ref-61).

<a id="seg-pb-file-order"></a>
### SEG-PB-FILE-ORDER: Keep the parts of a file in one order

**should** · check: review · standing: decision

A file has the two SPDX lines, a comment that says what the file is for, `syntax`, `package`, the imports in
alphabetical order, and then its definitions.

**Why.** The order is that of protobuf's style guide. All 13 files have the license, the comment and `syntax` in this
order. Of the three that import, one has the import after `package`, and two have it before. The first part matters to
more than the eye: the generator copies the comments that stand before `syntax` to the top of the Rattle code, so a
license that stands lower is lost there.

**Do**

```proto
// SPDX-FileCopyrightText: 2026 Example Co.
// SPDX-License-Identifier: Apache-2.0

// What a sale is, and when it was made.
syntax = "proto3";

package shop.v1;

import "google/protobuf/timestamp.proto";
```

**Sources.** [Protocol Buffers, File Structure](https://protobuf.dev/programming-guides/style/#file-structure)
[[60]](../SOURCES.md#ref-60); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: [Google AIPs, AIP-191: File
layout](https://google.aip.dev/191#file-layout) [[61]](../SOURCES.md#ref-61).

<a id="seg-pb-one-home"></a>
### SEG-PB-ONE-HOME: Define a message in one file

**must** · check: review · standing: decision

A message, an enum or a service is defined in one file, and other files import that one. No full name is defined
twice, even in files that are never compiled together today.

**Why.** `protoc` refuses two files of one set that define the same full name, so the day comes when they are needed
together and can't be. Two copies also drift apart. The generator handles imports: the field gets the type of the
other file's crate. Files are still kept small. Protobuf advises one exported type for each file, and AIP-191 one file
for a service with its messages. Here 10 of the 13 files hold several messages that belong together, and that stays.

**Do**

```proto
import "re/qed/cli/v1/rpc_status.proto";
```

**Exceptions.** A copy of another project's file keeps that project's package and is changed in nothing. A new major
version of a package has its own copies, as AIP-215 asks.

**Sources.** Protocol Buffers ([Packages](https://protobuf.dev/programming-guides/proto3/#packages), [1-1-1:
Rationale](https://protobuf.dev/best-practices/1-1-1/#rationale)) [[60]](../SOURCES.md#ref-60); Google AIPs ([AIP-191:
File names](https://google.aip.dev/191#file-names), [AIP-215: Guidance](https://google.aip.dev/215#guidance))
[[61]](../SOURCES.md#ref-61).

<a id="seg-pb-comments"></a>
### SEG-PB-COMMENTS: Put a comment above every message and field

**should** · check: review · standing: decision

Every message, field, enum and enum value has a `//` comment on the lines above it. It says what the name doesn't: the
unit, the range, the default, the format of a string, and what it means if the field isn't there.

**Why.** Whoever sends the message reads the `.proto` file and not our code. Of about 240 fields, two in five have a
comment above, some 17 have one behind on the same line, and the rest have none. AIP-192 asks for one on everything. A
comment that only repeats the name helps nobody, and a withdrawn page of protobuf's advised against that kind: find
the fact that is missing instead. Comments don't reach the Rattle code, apart from those before `syntax`.

**Do**

```proto
// With CONNECTION: how many at one time. Default: 1024
optional uint32 most_connections = 13;
```

**Don't**

```proto
uint32 most = 13;  // the most
```

**Sources.** Google AIPs ([AIP-192: Guidance](https://google.aip.dev/192#guidance), [AIP-192:
Descriptions](https://google.aip.dev/192#descriptions)) [[61]](../SOURCES.md#ref-61); segments-rs practice
[[8]](../SOURCES.md#ref-8). Also in: [Protocol Buffers, Adding
Comments](https://protobuf.dev/programming-guides/proto3/#adding-comments) [[60]](../SOURCES.md#ref-60).

## Names

<a id="seg-pb-names"></a>
### SEG-PB-NAMES: Use protobuf's own case

**must** · check: review · standing: practice

Messages, enums, services and methods are in `UpperCamelCase`, fields and oneofs in `lower_snake_case`, and enum
values in `UPPER_SNAKE_CASE`. In a field's name a letter follows each underscore. A field's name doesn't start with
`has_`, `get_`, `set_` or `clear_`.

**Why.** Every language's generator starts from these forms, and JSON makes `openedAt` of `opened_at`. A digit after
an underscore gets lost on that way. The four prefixes clash with the accessors that generators for other languages
write. All 13 files keep the case. In Rattle a name that is one of the language's words gets an underscore at its end,
so the field `type` is `type_`. [SEG-ARG-FIELD-NAMES](arguments.md#seg-arg-field-names) applies this rule to the names
of options.

**Do**

```proto
message StatusResponse {
  uint64 connection_age_ms = 4;
}
```

**Don't**

```proto
message Status_Response {
  uint64 connectionAge_2 = 4;
}
```

**Sources.** Protocol Buffers ([Identifier naming styles](https://protobuf.dev/programming-guides/style/#identifier),
[Underscores in Identifiers](https://protobuf.dev/programming-guides/style/#underscores), [Field Names that Could
Cause Collisions](https://protobuf.dev/programming-guides/style/#collisions)) [[60]](../SOURCES.md#ref-60);
segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: [Google AIPs, AIP-140:
Case](https://google.aip.dev/140#case) [[61]](../SOURCES.md#ref-61). See also
[NAME-CASE](../guide/04-names.md#name-case).

<a id="seg-pb-plural"></a>
### SEG-PB-PLURAL: Give a repeated field a plural name

**should** · check: review · standing: decision

A `repeated` field and a map have a plural name: `hosts`, `prices`.

**Why.** The name is read where the list is used, as in `for host in &till.hosts`. Protobuf's style guide and AIP-144
both ask for it. About half of the 36 repeated fields in our files have such a name. The others are verbs such as
`notify`, words without a plural, or names that gRPC gave. A published field isn't renamed for this
([SEG-PB-CHANGES](#seg-pb-changes)).

**Do**

```proto
repeated string hosts = 3;
```

**Sources.** [Protocol Buffers, Field Names](https://protobuf.dev/programming-guides/style/#field-names)
[[60]](../SOURCES.md#ref-60); [Google AIPs, AIP-144: Guidance](https://google.aip.dev/144#guidance)
[[61]](../SOURCES.md#ref-61).

<a id="seg-pb-enum-prefix"></a>
### SEG-PB-ENUM-PREFIX: Start each enum value with the enum's name

**should** · check: review · standing: decision

In a new enum each value starts with the enum's name: `MODE_SALE` in `Mode`. What follows the prefix starts with a
letter.

**Why.** The values of an enum belong to the scope around it, so two enums side by side can't both have `NONE`. Of our
7 enums one has the prefix. The others avoid the clash by standing inside a message. AIP-126 would leave the prefix
off there, while protobuf's style guide and Buf want it on every value. One rule for all is easier to keep, and an
enum can then move. The price is a long name in Rattle, where the generator adds the enum's name once more:
`Mode_MODE_SALE`.

**Do**

```proto
enum Dialect {
  DIALECT_UNSPECIFIED = 0;
  DIALECT_OURS = 1;
}
```

**Exceptions.** Enums that are in use keep their names ([SEG-PB-CHANGES](#seg-pb-changes)).

**Sources.** Protocol Buffers ([Prefix Every Value](https://protobuf.dev/programming-guides/style/#prefix-value),
[Enum Value Prefixing](https://protobuf.dev/programming-guides/style/#enum-value-prefixing))
[[60]](../SOURCES.md#ref-60). Also in: [Buf,
ENUM_VALUE_PREFIX](https://github.com/bufbuild/buf/blob/main/private/bufpkg/bufcheck/bufcheckserver/internal/bufcheckserverbuild/bufcheckserverbuild.go)
[[64]](../SOURCES.md#ref-64).

<a id="seg-pb-zero-value"></a>
### SEG-PB-ZERO-VALUE: Let an enum's 0 mean "not given"

**must** · check: review · standing: decision

The first value of a new enum is `PREFIX_UNSPECIFIED = 0`, and it means only that the sender said nothing. The code
that reads it applies the documented default or refuses it.

**Why.** A field that wasn't sent arrives as 0. If 0 is a real choice, nobody can tell that choice from an old sender
that has never heard of the field. Of our 7 enums one follows this. One has `UNKNOWN`, which gRPC gave, and in five
the 0 is the default itself. Enums that are in use keep their names, though: bytes carry only the number, but text and
JSON carry the name, and a file with the old one would no longer be read.
[SEG-ARG-FIELD-ENUM](arguments.md#seg-arg-field-enum) is this rule's use for options.

**Do**

```proto
enum Mode {
  // Not given.
  MODE_UNSPECIFIED = 0;
  MODE_SALE = 1;
}
```

**Don't**

```proto
enum Mode {
  // Accepted by protoc. An old sender that knows no modes seems to ask for a sale.
  MODE_SALE = 0;
}
```

**Sources.** Protocol Buffers ([Enum Default Value](https://protobuf.dev/programming-guides/proto3/#enum-default),
[Include an Unspecified Value](https://protobuf.dev/best-practices/dos-donts/#unspecified-enum))
[[60]](../SOURCES.md#ref-60); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: [Google AIPs, AIP-126:
Guidance](https://google.aip.dev/126#guidance) [[61]](../SOURCES.md#ref-61); [Buf,
ENUM_ZERO_VALUE_SUFFIX](https://github.com/bufbuild/buf/blob/main/private/bufpkg/bufcheck/bufcheckserver/internal/bufcheckserverbuild/bufcheckserverbuild.go)
[[64]](../SOURCES.md#ref-64).

## Numbers and types

<a id="seg-pb-numbers"></a>
### SEG-PB-NUMBERS: Give 1 to 15 to the fields that are nearly always set

**should** · check: review · standing: practice

Number a new message's fields from 1 without gaps. The fields that nearly every message has come first, within 1 to
15. Stay out of 19,000 to 19,999, which protobuf keeps for itself.

**Why.** The number stands in front of each value. From 1 to 15 it takes one byte together with the wire type, and
from 16 to 2,047 two. That counts for an element of a long list and hardly elsewhere. `protoc` refuses the reserved
range, 0, and anything past 536,870,911. Our own messages are numbered this way. The numbers 42,041 to 42,043 are set
apart for the messages of command lines ([SEG-ARG-STRUCTURED](arguments.md#seg-arg-structured)).

**Do**

```proto
string name = 1;
// Rarely set.
string note = 16;
```

**Sources.** Protocol Buffers ([Assigning Field Numbers](https://protobuf.dev/programming-guides/proto3/#assigning),
[Proto Limits: Field Numbers](https://protobuf.dev/programming-guides/proto-limits/#field-numbers))
[[60]](../SOURCES.md#ref-60); segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="seg-pb-reserve"></a>
### SEG-PB-RESERVE: Never use a number or a name again

**must** · check: review · standing: plan

Once a message has been sent or stored, a field's number stays with that field for good, and so does an enum value's.
When a field or a value goes, write `reserved` for its number and a second `reserved` for its name.

**Why.** Old bytes in a file, or an old program, still carry the number. A new field with that number would read them
as something else, and nothing in the format shows it. With `reserved`, `protoc` refuses the reuse years later, when
nobody remembers. The name counts too, since text and JSON go by it: `protobuf_text` passes over a reserved name in an
old file, where it refuses one that it doesn't know. No file of ours has a `reserved` yet, and one says in a comment
that numbers are never used again. Tidying the numbers into a nicer order is the same mistake.

**Do**

```proto
message Shift {
  reserved 2, 5 to 7;
  reserved "cashier";
  uint64 sold = 1;
}
```

**Don't**

```proto
message Shift {
  uint64 sold = 1;
  // Accepted by protoc. 2 was the cashier's name.
  string drawer = 2;
}
```

**Sources.** Protocol Buffers ([Consequences of Reusing Field
Numbers](https://protobuf.dev/programming-guides/proto3/#consequences), [Reserved Field
Numbers](https://protobuf.dev/programming-guides/proto3/#reserved-field-numbers), [Reserved Field
Names](https://protobuf.dev/programming-guides/proto3/#reserved-field-names), [Reserve Numbers for Deleted Enum
Values](https://protobuf.dev/best-practices/dos-donts/#reserve-deleted-numbers)) [[60]](../SOURCES.md#ref-60). Also
in: [Buf, FIELD_NO_DELETE_UNLESS_NUMBER_RESERVED and
FIELD_NO_DELETE_UNLESS_NAME_RESERVED](https://github.com/bufbuild/buf/blob/main/private/bufpkg/bufcheck/bufcheckserver/internal/bufcheckserverbuild/bufcheckserverbuild.go)
[[64]](../SOURCES.md#ref-64).

<a id="seg-pb-presence"></a>
### SEG-PB-PRESENCE: Mark a scalar `optional` if "not given" isn't zero

**should** · check: review · standing: decision

Mark a number, a boolean, a string or an enum `optional` whenever a reader has to tell "not given" from zero or empty.
When in doubt, mark it. A comment says what a missing field means.

**Why.** Without the word, 0 isn't sent at all, and the reader can't know whether the sender meant it. With it, the
generated field is an `Option`, such as `Option<u32>`, and `Some(0)` is sent. The sources disagree. Protobuf's own
pages now advise `optional` for every scalar in proto3, and say that its authors regret the other way. AIP-149 wants
it only where the two cases differ. This rule starts from AIP-149, since an `Option` is one more case for each reader
to handle, and takes protobuf's side when in doubt, since adding the word later changes the generated type. In our
files 19 fields have it, nearly all of them numbers whose default isn't 0.
[SEG-ARG-PRESENCE](arguments.md#seg-arg-presence) is this rule's use for arguments. Messages and members of a `oneof`
always have presence, and lists and maps never do.

**Do**

```proto
// The port that it listens on. Default: 8080.
optional uint32 port = 2;
```

**Sources.** Protocol Buffers ([Specifying Field
Cardinality](https://protobuf.dev/programming-guides/proto3/#field-labels), [Presence in Proto3
APIs](https://protobuf.dev/programming-guides/field_presence/#presence-proto3), [Implicit
Presence](https://protobuf.dev/design-decisions/implicit-presence/)) [[60]](../SOURCES.md#ref-60); [Google AIPs,
AIP-149: Guidance](https://google.aip.dev/149#guidance) [[61]](../SOURCES.md#ref-61); segments-rs practice
[[8]](../SOURCES.md#ref-8).

<a id="seg-pb-scalar-types"></a>
### SEG-PB-SCALAR-TYPES: Choose the scalar type by what the number is

**should** · check: review · standing: decision

A number that can't be negative is `uint32` or `uint64`. One that often is negative is `sint32` or `sint64`, and one
that seldom is, `int32` or `int64`. A number of fixed size whose values are spread over the whole range, such as a
checksum or a random identifier, is `fixed32` or `fixed64`. No amount of money and no exact count is a `float` or a
`double`.

**Why.** The generated field has the matching Rattle type, so a count can't be negative from the start. A negative
`int32` takes ten bytes, and `sint32` a few. A `fixed64` always takes eight bytes, and a `uint64` more than that from
2^56 up. A binary float can't hold most decimal fractions. AIP-141 keeps unsigned types out of messages, since Java
shows the upper half as negative numbers. The project uses them all the same, as
[SEG-ARG-STRUCTURED](arguments.md#seg-arg-structured) explains: 43 fields are unsigned and 8 signed, and most of the
signed ones are given by gRPC. No own file has a float yet, nor a fixed width.

**Do**

```proto
uint64 connection_age_ms = 4;
sint32 offset_seconds = 5;
fixed64 trace_id = 6;
```

**Exceptions.** A field that another protocol defines keeps that protocol's type, as the `int32 code` of a status
does.

**Sources.** Protocol Buffers ([Scalar Value Types](https://protobuf.dev/programming-guides/proto3/#scalar), [Signed
Integers](https://protobuf.dev/programming-guides/encoding/#signed-ints)) [[60]](../SOURCES.md#ref-60); segments-rs
practice [[8]](../SOURCES.md#ref-8). See also [NUM-TYPES](../guide/08-numbers.md#num-types),
[NUM-NO-FLOATS](../guide/08-numbers.md#num-no-floats), [NAME-UNITS](../guide/04-names.md#name-units).

<a id="seg-pb-bytes"></a>
### SEG-PB-BYTES: Use `bytes` for what may not be UTF-8

**must** · check: review · standing: practice

A field is a `string` only if its value is always valid UTF-8. Hashes, keys, paths, patterns and other people's data
are `bytes`. Don't put base64 or hexadecimal into a `string` to avoid it.

**Why.** A conforming reader may refuse a `string` that isn't UTF-8, and ours does, together with the whole message.
The choice is final once JSON is in use: the bytes of the two types look alike, but JSON has base64 for one and plain
text for the other. JSON does that by itself for `bytes`, so nobody needs to do it by hand. 17 fields in our files are
`bytes`. [SEG-ARG-PATHS-ARE-BYTES](arguments.md#seg-arg-paths-are-bytes) is this rule's use for paths.

**Do**

```proto
// The pattern that it was read from. It needn't be UTF-8.
optional bytes source = 3;
```

**Sources.** [Protocol Buffers, Scalar Value Types](https://protobuf.dev/programming-guides/proto3/#scalar)
[[60]](../SOURCES.md#ref-60); [Google AIPs, AIP-140: String vs. bytes](https://google.aip.dev/140#string-vs-bytes)
[[61]](../SOURCES.md#ref-61); segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="seg-pb-well-known"></a>
### SEG-PB-WELL-KNOWN: Take protobuf's type for a moment, a span or a mask

**should** · check: review · standing: decision

In a new message a moment is a `google.protobuf.Timestamp`, a span is a `google.protobuf.Duration`, and a list of the
fields to change is a `google.protobuf.FieldMask`. For a number that may be missing use `optional`, and not a wrapper
such as `UInt32Value`.

**Why.** Every language has these types, JSON has a readable form for them, and their unit needs no guess. The project
has a generated crate for each: `timestamp_pb`, `duration_pb`, `any_pb`, `empty_pb`, `field_mask_pb`, `struct_pb` and
`wrappers_pb`. `protobuf_known` turns a `Timestamp` or a `Duration` into nanoseconds and back, which is proved exact,
and says whether one is valid. A mask, a `Struct` or a wrapper has a meaning only in `protobuf_json`; elsewhere it is
a plain message. Our own files don't use the time types so far: they have integers with the unit in the name, such as
`now_unix_ms`. Those stay. The wrappers are from before `optional`, and protobuf's own file advises against them.

**Do**

```proto
// When the sale was made.
google.protobuf.Timestamp create_time = 1;
```

**Exceptions.** A setting that people write by hand in a text file may stay a number with its unit
([NAME-UNITS](../guide/04-names.md#name-units)): `within_ms: 500` is easier to write than a message of seconds and
nanoseconds.

**Sources.** Protocol Buffers ([Use Well-Known Types and Common
Types](https://protobuf.dev/best-practices/dos-donts/#well-known-common), [Field Masks in Update
Operations](https://protobuf.dev/reference/protobuf/google.protobuf/#field-masks-updates),
[wrappers.proto](https://github.com/protocolbuffers/protobuf/blob/14eca558b963896b809ba6a5e2f3f65a4c8e8428/src/google/protobuf/wrappers.proto))
[[60]](../SOURCES.md#ref-60); Google AIPs ([AIP-142: Timestamps](https://google.aip.dev/142#timestamps), [AIP-142:
Durations](https://google.aip.dev/142#durations)) [[61]](../SOURCES.md#ref-61). See also
[SEG-ARG-TIMES](arguments.md#seg-arg-times).

<a id="seg-pb-no-any"></a>
### SEG-PB-NO-ANY: Avoid `Any` and `Struct` where a schema exists

**should** · check: review · standing: decision

If you know the kinds of thing that a field can hold, make it a `oneof`. Use `Any` only for a message whose type
somebody else adds, and `Struct` only for JSON whose shape nobody knows beforehand.

**Why.** An `Any` carries the full name of its type, which then can't be renamed or moved, and a reader without that
type can do nothing with it. In a `Struct` every number is a double, and nothing checks a field's name. A `oneof`
becomes a Rattle enum with an arm for each member and `Unset`, so a `match` handles them all. Our files have 11
`oneof`s and one `Any`, for the settings of a program that the file's author can't know. `protobuf_known` packs an
`Any` and tells its type (`pack`, `type_name`, `is`).

**Do**

```proto
oneof payment {
  Cash cash = 1;
  Card card = 2;
}
```

**Don't**

```proto
// Accepted by protoc. Nothing says what may be in it.
google.protobuf.Any payment = 1;
```

**Sources.** Google AIPs ([AIP-146: Guidance](https://google.aip.dev/146#guidance), [AIP-146:
Struct](https://google.aip.dev/146#struct)) [[61]](../SOURCES.md#ref-61); Protocol Buffers ([Prefer extensions over
Any](https://protobuf.dev/best-practices/dos-donts/#avoid-any), [Type Names on the Binary
Wire](https://protobuf.dev/design-decisions/extensions-over-any/#type-url-lock-in)) [[60]](../SOURCES.md#ref-60);
segments-rs practice [[8]](../SOURCES.md#ref-8).

## Changing a published message

<a id="seg-pb-changes"></a>
### SEG-PB-CHANGES: Change a published message only in the ways that old readers survive

**must** · check: review · standing: decision

You may add fields, enum values and messages. You may take a field away if you reserve it. Never change a field's
number, type or meaning, never rename one, and never move one into a `oneof` that exists. What needs more than that
goes into a new package version.

**Why.** Sender and reader are never updated at the same moment, and stored messages aren't updated at all. A rename
is the change that surprises people: the bytes carry only numbers and stay readable, but text and JSON carry the name,
and so does all the code that uses the generated type. Protobuf allows a few more changes than this table does, where
all readers are in one hand. A published message has readers that we don't know.

| Change | Old and new bytes | Text and JSON | Here |
|---|---|---|---|
| Add a field | Read; an old reader ignores it | An old reader refuses it, unless told to leave it out | Yes, [readers first](#seg-pb-readers-first) |
| Add an enum value | Read; an old reader sees an unknown number | An old reader refuses the name | Yes, readers first |
| Take a field away and reserve it | Read | Old text is still read, old JSON is refused | Yes |
| Take a field away without `reserved` | Read, until the number is used again | Refused | Never |
| Rename a field or an enum value | Read | Broken | Never |
| Rename a message or its package | Read, but an `Any` and a gRPC path break | The same | Never: a new version |
| Change a field's number | Broken, and nothing shows it | Read | Never |
| Add or remove `optional` | Read, but a 0 that was set may get lost | Much the same | Not in one version: the type in code changes |
| `uint32` to `uint64`, and the like | Read, but an old reader cuts large values | A 64-bit number becomes a string | Never |
| `int32` to `sint32` | Broken, and nothing shows it | Read | Never |
| `string` to `bytes` | Read if it is UTF-8 | Broken | Never |
| One value to a list | Works for strings, bytes and messages only | Text is read, JSON is broken | Never: add a second field |
| Move a field into an existing `oneof` | Values may get lost | A message that sets two members is refused | Never |
| Change what a missing field means | Read, with another meaning | The same | Never |

**Exceptions.** A message that no release has contained and nobody has stored may be changed in any way.

**Sources.** Protocol Buffers ([Wire-unsafe
Changes](https://protobuf.dev/programming-guides/proto3/#wire-unsafe-changes), [Wire-safe
Changes](https://protobuf.dev/programming-guides/proto3/#wire-safe-changes), [Wire-compatible
Changes](https://protobuf.dev/programming-guides/proto3/#conditionally-safe-changes), [JSON Wire-unsafe
Changes](https://protobuf.dev/programming-guides/json/#wire-unsafe), [Considerations for
change-compatibility](https://protobuf.dev/programming-guides/field_presence/#change-compatibility))
[[60]](../SOURCES.md#ref-60); Google AIPs ([AIP-180: Removing or renaming
components](https://google.aip.dev/180#removing-or-renaming-components), [AIP-180: Changing the type of
fields](https://google.aip.dev/180#changing-the-type-of-fields)) [[61]](../SOURCES.md#ref-61). See also
[SEG-CRATE-LIVE](crates.md#seg-crate-live), [SEG-ARG-DEFAULTS-STAY](arguments.md#seg-arg-defaults-stay).

<a id="seg-pb-readers-first"></a>
### SEG-PB-READERS-FIRST: Update the readers before the writers

**should** · check: review · standing: decision

When a message gets a field or an enum value and it travels as JSON or text, bring out the programs that read it
first, and those that write it after them.

**Why.** An old reader of bytes skips what it doesn't know. An old reader of JSON refuses an unknown key unless it was
told not to, and an unknown name of an enum value too, so the first new message stops it. ProtoJSON's own page gives
this order. It also helps with bytes, where the old reader takes the message and acts as if the new field weren't
there.

**Do**

```text
1. Release the server that knows `color`.
2. Then release the client that sends it.
```

**Sources.** Protocol Buffers ([ProtoJSON: compatible
changes](https://protobuf.dev/programming-guides/json/#compatible-ish), [JSON
Options](https://protobuf.dev/programming-guides/json/#json-options)) [[60]](../SOURCES.md#ref-60).

## Generated code

<a id="seg-pb-generated"></a>
### SEG-PB-GENERATED: Never edit a generated crate

**must** · check: review · standing: practice

Change the `.proto` file and run the generator again. In the project the generated crate is committed under `gen/`, in
the same change as its `.proto` file. A project that generates in its build, as the public demo does, commits only the
`.proto` file.

**Why.** An edit by hand is gone after the next run, and until then the code says something else than the schema. Each
generated file says so in its first line. The project commits its 49 crates because a reader, a proof run and the site
then see the same code without `protoc`. The demo shows that the other way works too, and has nothing that can go
stale. Nothing checks yet that `gen/` is up to date, so a review looks for a `.proto` file that changed without its
crate.

**Do**

```sh
tools/protoc/generate.sh gen proto re/qed/status/v1/status.proto
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). See also
[DOC-GENERATED](../guide/05-docs.md#doc-generated), [SEG-CRATE-GENERATED](crates.md#seg-crate-generated).

<a id="seg-pb-one-protoc"></a>
### SEG-PB-ONE-PROTOC: Pin one version of `protoc`

**should** · check: review · standing: plan

A repository names one version of `protoc`, with the hash of its archive, and generates everything with it. Tests name
the version that made their expected bytes.

**Why.** `protoc` hands the generator a description of the file, and refuses or accepts syntax by its version. With a
different one on each machine, a crate that is made again may differ for no visible reason. Three are in use today:
3.21 generates the committed crates and judges the text format, 29.3 builds the demo, and 36.2 is the measure for the
crate that reads `.proto` files. The demo is the model for pinning: its `MODULE.bazel` has the archive's address and
hash. The project hasn't chosen its one version.

**Do**

```starlark
http_archive(
    name = "protoc_linux_x86_64",
    build_file_content = """
package(default_visibility = ["//visibility:public"])
exports_files(["bin/protoc"])
""",
    sha256 = "3e866620c5be27664f3d2fa2d656b5f3e09b5152b42f1bedbf427b333e90021a",
    urls = ["https://github.com/protocolbuffers/protobuf/releases/download/v29.3/protoc-29.3-linux-x86_64.zip"],
)
```

**Exceptions.** A test may run a second version to compare with, if it says which.

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8); [Protocol Buffers, Supported
Editions](https://protobuf.dev/support/version-support/#supported-editions) [[60]](../SOURCES.md#ref-60).

## Messages in code

<a id="seg-pb-use-generated"></a>
### SEG-PB-USE-GENERATED: Use the generated type

**should** · check: review · standing: decision

Read and write a message through its generated type. Walk its fields by hand, with the crate `protobuf`, only if the
program may not use the heap, or if it needs one field of a message that it passes on.

**Why.** Code by hand repeats the numbers and types of the schema, and nothing checks that they agree. It also has to
follow [the rules for readers](#seg-pb-reader) by itself, which the generator does and is tested for. Practice is
mixed: 5 of the 13 files have a generated crate, and some programs still read theirs by hand. A view allocates
nothing, so a program without a heap can often read with one.

**Do**

```rattle
let till = TillView::parse(message)?;
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="seg-pb-budget"></a>
### SEG-PB-BUDGET: Decode against a budget that you chose

**must** · check: review · standing: practice

Give `from_bytes` a budget that fits the message, as a named constant or with a comment on why. Don't pass
`usize::MAX`. Refuse input that is too long before you decode it at all.

**Why.** Small input can ask for much memory: each empty string in a list takes two bytes on the wire and a whole
`Vec` in memory. The budget is charged for each copy and each element before it is made, so a hostile message ends in
`Refusal::OverBudget` and not in a machine without memory. `from_bytes` lowers the budget by what it took, so one
budget can bound a whole connection. A view needs none, since it keeps nothing.

**Do**

```rattle
// A till's settings are a few hundred bytes. This leaves room for many hosts.
let mut budget = 1 << 16;
let till = Till::from_bytes(message, &mut budget)?;
```

**Don't**

```rattle
// Accepted by the build. The sender decides how much memory this takes.
let mut budget = usize::MAX;
let till = Till::from_bytes(message, &mut budget)?;
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8); [Protocol Buffers, Proto Limits: Total
Size](https://protobuf.dev/programming-guides/proto-limits/#total) [[60]](../SOURCES.md#ref-60). See also
[SEC-LIMIT-EVERYTHING](../guide/17-security.md#sec-limit-everything),
[MEM-BOUND-BEFORE-ALLOC](../guide/11-memory.md#mem-bound-before-alloc).

<a id="seg-pb-depth"></a>
### SEG-PB-DEPTH: Design messages that nest far less than 63 deep

**should** · check: review · standing: decision

Keep a message's nesting well under 63 levels. The limit is 100 messages for bytes and text, and 63 objects and lists
for JSON, so the smaller one decides for every message that may ever be shown as JSON. Hold a deep tree as a list of
nodes that name their parents.

**Why.** Generated code and `protobuf_text` stop at 100, as protobuf's readers in C++ and Java do. `protobuf_json`
stops at 63, which is the limit of the project's `json` crate, and there a list counts as a level too. So a message
can be decoded and still have no JSON. An encoder has no limit: it will write a tree of 150 levels that no reader of
ours takes back. Only recursive messages come near any of this.

**Do**

```proto
message Tree {
  repeated Node nodes = 1;
}

message Node {
  string name = 1;
  // The place of the parent in `nodes`. Not given for the root.
  optional uint32 parent = 2;
}
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8); [Protocol Buffers, Proto Limits: Depth
Limit](https://protobuf.dev/programming-guides/proto-limits/#depth) [[60]](../SOURCES.md#ref-60). See also
[SEC-NO-RECURSION-ON-INPUT](../guide/17-security.md#sec-no-recursion-on-input).

<a id="seg-pb-pass-on-bytes"></a>
### SEG-PB-PASS-ON-BYTES: Pass a message on as the bytes that came

**must** · check: review · standing: decision

A program that hands a message on, stores it, or checks its signature keeps the received bytes. It doesn't decode the
message and encode it again.

**Why.** Generated code skips the fields that it doesn't know, and doesn't keep them. Whatever a newer sender added is
lost after one decode and encode, and nobody gets a message. This is a known departure: protobuf's documents have a
reader keep unknown fields and write them again, and its conformance tests require it. A fixed set of fields makes the
types simple and the budget honest, at this price. A program that changes one field of a stored message has the same
problem, so it has to be updated before the ones that write new fields.

**Do**

```rattle
let till = TillView::parse(message)?;
// Look at `till`, then send `message` itself.
```

**Don't**

```rattle
// Accepted by the build. Fields of a newer sender are gone.
let till = Till::from_bytes(message, &mut budget)?;
let onward = till.to_vec();
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8); Protocol Buffers ([Unknown
Fields](https://protobuf.dev/programming-guides/proto3/#unknowns), [Retaining Unknown
Fields](https://protobuf.dev/programming-guides/proto3/#retaining)) [[60]](../SOURCES.md#ref-60).

<a id="seg-pb-reader"></a>
### SEG-PB-READER: Accept all that a reader has to accept

**must** · check: review · standing: practice

A reader of bytes takes fields in any order, skips unknown ones, takes repeated numbers packed and unpacked, lets the
last of several values win for a single field, and merges a single message that comes twice.

**Why.** Other writers do all of this, and two encodings put one after the other are by definition one message. The
generated types follow it, and tests compare them with Go's. Two points are left to the caller. A view can't merge in
place, so `parse` gives `NeedsMerge`, and the caller then uses `from_bytes`. A map is a list of entries, and both
types keep two entries with one key, so code that looks up a key takes the last one. For `oneof` the last member wins,
and the same message member twice is merged.

**Do**

```rattle
// `map<string, double> prices`: a later entry replaces an earlier one with the same key.
let mut found = None;
for price in &list.prices {
    if price.key.as_slice() == key {
        found = Some(price.value);
    }
}
```

**Sources.** Protocol Buffers ([Last One Wins](https://protobuf.dev/programming-guides/encoding/#last-one-wins),
[Repeated Elements](https://protobuf.dev/programming-guides/encoding/#repeated), [Field
Order](https://protobuf.dev/programming-guides/encoding/#order), [Maps
Features](https://protobuf.dev/programming-guides/proto3/#maps-features), [Oneof
Features](https://protobuf.dev/programming-guides/proto3/#oneof-features)) [[60]](../SOURCES.md#ref-60); segments-rs
practice [[8]](../SOURCES.md#ref-8).

<a id="seg-pb-wrong-wire-type"></a>
### SEG-PB-WRONG-WIRE-TYPE: Skip a known field that has another wire type

**must** · check: review · standing: decision

If a field has a number that you know and a wire type that its type doesn't have, treat it as an unknown field and
skip it. Never read its bytes as a value. Packed and unpacked numbers are both right for a repeated number.

**Why.** Protobuf's pages don't say what a reader does here. Its conformance tests, as far as they look at it, take
either a refusal or skipping, and only a wrong value fails. The generated code skips such a field, and so does the
project's example for the wire format, while some code by hand calls the message malformed. The generated code's way
is the rule, so that one message gets one answer from every program. A field that must be there is then missing, and
the check for that finds it.

**Do**

```rattle
if field.number == 2 && field.wire == protobuf::VARINT {
    port = protobuf::to_u32(field.value);
}
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8); [Protocol Buffers,
TestMapEntryWireTypeMismatch](https://github.com/protocolbuffers/protobuf/blob/14eca558b963896b809ba6a5e2f3f65a4c8e8428/conformance/binary_json_conformance_suite.cc#L1926)
[[60]](../SOURCES.md#ref-60).

<a id="seg-pb-not-canonical"></a>
### SEG-PB-NOT-CANONICAL: Don't use a message's bytes as its identity

**must** · check: review · standing: decision

Don't hash, sign or compare serialized bytes to decide whether two messages are the same. Compare the decoded values,
or write a function that puts the fields in a form that you define. To sign, sign the bytes that you send, and check
the signature on the bytes that came.

**Why.** One message has many encodings: fields in another order, numbers packed or not, a default written out.
Protobuf promises no stable bytes, not even from its own option for deterministic output, and a reader with unknown
fields can't make them. Our encoder writes the same bytes for the same values today, which is tested against Go and is
no promise for the next version.

**Do**

```rattle
let same = ours.name == theirs.name && ours.port == theirs.port;
```

**Don't**

```rattle
// Accepted by the build. Another encoder's bytes may differ for the same till.
let same = our_bytes == their_bytes;
```

**Exceptions.** A test may compare bytes with those of a named version of `protoc` or Go, since it then checks the
encoder itself.

**Sources.** Protocol Buffers ([Implications on
Fingerprinting](https://protobuf.dev/programming-guides/serialization-not-canonical/#implications), [Deterministic is
not Canonical](https://protobuf.dev/programming-guides/serialization-not-canonical/#deterministic-is-not-canonical))
[[60]](../SOURCES.md#ref-60). See also [TEST-NOT-ANOTHERS-BYTES](../guide/16-tests.md#test-not-anothers-bytes).

<a id="seg-pb-open-enums"></a>
### SEG-PB-OPEN-ENUMS: Have a branch for an enum number that you don't know

**must** · check: review · standing: practice

An enum field is an `i32` in Rattle, and its values are constants. Every `match` on one has a last arm for all other
numbers, which refuses the message or does something harmless.

**Why.** In proto3 a reader keeps a number that it doesn't know as the field's value, so any `i32` can arrive: from a
newer sender, or from a hostile one. A Rattle enum would have to refuse the message or lose the number. That is the
exception that [TYPE-ENUM-NOT-BOOL](../guide/10-types.md#type-enum-not-bool) names for protocols. Turn the number into
an enum of your own right after you have read it, and the rest of the program can match without a last arm.

**Do**

```rattle
/// Whether the till takes money, or None for a mode that this program doesn't know.
pub fn takes_money(mode: i32) -> Option<bool> {
    match mode {
        till_pb::Mode_MODE_SALE => Some(true),
        till_pb::Mode_MODE_TRAINING => Some(false),
        // MODE_UNSPECIFIED, and whatever a newer program sends.
        _ => None,
    }
}
```

**Sources.** Protocol Buffers ([Enum Behavior:
Definitions](https://protobuf.dev/programming-guides/enum/#definitions),
[Enumerations](https://protobuf.dev/programming-guides/proto3/#enum)) [[60]](../SOURCES.md#ref-60); segments-rs
practice [[8]](../SOURCES.md#ref-8).

<a id="seg-pb-utf8"></a>
### SEG-PB-UTF8: Check a string before you put it into a message

**must** · check: review · standing: practice

A `string` field is a `Vec<u8>` or a `&[u8]` in Rattle. Reading checks that it is UTF-8, and writing doesn't. So fill
it from a `&str`, or call `protobuf::utf8` on the bytes first.

**Why.** `from_bytes` and `parse` refuse a message with a wrong string (`Refusal::NotUtf8`), so what you have read is
safe to show as text. `encode` writes what is there. A string that isn't UTF-8 goes out without a word, and the other
side refuses the whole message. The type can't help, since `string` and `bytes` are the same one in Rattle. The reader
of the crate `protobuf` checks neither: there it is the caller's part.

**Do**

```rattle
if !protobuf::utf8(name) {
    return Err(Refusal::NotUtf8);
}
till.name = protobuf::heap::copy_of(name, &mut budget)?;
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8); [Protocol Buffers, Scalar Value
Types](https://protobuf.dev/programming-guides/proto3/#scalar) [[60]](../SOURCES.md#ref-60). See also
[API-BYTES](../guide/06-api.md#api-bytes).

## Text and JSON

<a id="seg-pb-text-for-people"></a>
### SEG-PB-TEXT-FOR-PEOPLE: Keep the text format for people and tests

**should** · check: review · standing: practice

Use the text format for configuration files, for tests, and to show a message. Between programs send bytes, or JSON
where the other side asks for it. A text file ends in `.txtpb` and names its type at its top.

**Why.** Text carries the names of fields, so a reader without a new field refuses the whole file, and an unknown
field can be shown but not read back. Protobuf has no canonical text either: how `protoc` writes a float or a string
differs from ours. For a file that a person writes, the same strictness is what you want, since a misspelt name is
found with its line. The two comments let `txtpb` and editors find the schema.

**Do**

```textproto
# proto-file: shop/v1/till.proto
# proto-message: shop.v1.Till
name: "front door"
```

**Sources.** Protocol Buffers ([Don't use Text Format for
Interchange](https://protobuf.dev/best-practices/dos-donts/#text-format-interchange), [Text Format
Files](https://protobuf.dev/reference/protobuf/textformat-spec/#text-format-files),
[Header](https://protobuf.dev/reference/protobuf/textformat-spec/#header)) [[60]](../SOURCES.md#ref-60); segments-rs
practice [[8]](../SOURCES.md#ref-8).

<a id="seg-pb-json-mapping"></a>
### SEG-PB-JSON-MAPPING: Write a message's JSON by ProtoJSON

**must** · check: review · standing: practice

The JSON of a protobuf message follows ProtoJSON, and `protobuf_json` writes and reads it. Don't make up another
mapping, and don't put the JSON together by hand.

**Why.** Other people's libraries expect this form. Its surprises have reasons: a 64-bit number is a string because
JavaScript would round it, `bytes` are base64 because JSON has only text, and a key is `drawerId` for `drawer_id`. An
enum value goes by its name. A field without `optional` that is zero is left out. A reader also takes the name from
the `.proto` file, a 64-bit number without quotes, and an enum value by its number. That what the crate writes is JSON
is proved. That it is the right JSON for the message is tested, against Go.

**Do**

```json
{"sold":"9007199254740993","token":"/wA=","drawerId":4}
```

**Don't**

```json
{"sold":9007199254740993,"token":"ff00","drawer_id":4}
```

**Sources.** Protocol Buffers ([Representation of each
type](https://protobuf.dev/programming-guides/json/#field-representation), [Strings for
int64](https://protobuf.dev/programming-guides/json/#int64-strings), [Field names as JSON
keys](https://protobuf.dev/programming-guides/json/#field-names), [Presence and
default-values](https://protobuf.dev/programming-guides/json/#presence)) [[60]](../SOURCES.md#ref-60); segments-rs
practice [[8]](../SOURCES.md#ref-8).

<a id="seg-pb-json-unknown"></a>
### SEG-PB-JSON-UNKNOWN: Refuse unknown fields from people, omit them from services

**should** · check: review · standing: practice

`protobuf_json` and `protobuf_text::write` have the caller say what happens to a field that the schema lacks. Pass
`Unknown::Refuse` where a person wrote the input, or where a loss would matter. Pass `Unknown::Omit` for the answers
of a service that may add fields.

**Why.** ProtoJSON refuses an unknown key by default and lets a reader offer to skip it. A misspelt key in a file is a
mistake that the person wants to hear of. A service adds fields when it likes, and a program that refuses them breaks
on that day. With `Omit` nothing shows that something was left out, so don't use it on a message that you store or
pass on ([SEG-PB-PASS-ON-BYTES](#seg-pb-pass-on-bytes)). `protobuf_text::read` has no choice and always refuses.
`protobuf_text::write` has a third one, `Unknown::Show`, which prints the number, for people only: `read` refuses that
text.

**Do**

```rattle
// The service may have added fields since this program was built.
let answer = protobuf_json::read(schema, till, json, protobuf_json::Unknown::Omit);
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8); [Protocol Buffers, JSON
Options](https://protobuf.dev/programming-guides/json/#json-options) [[60]](../SOURCES.md#ref-60).

## Tests

<a id="seg-pb-tests"></a>
### SEG-PB-TESTS: Compare with another implementation, and say which

**must** · check: review · standing: practice

Test a message's code against `protoc`, or against protobuf's Go or Python module, run as a separate program. Next to
the expected bytes write the command or the text that they came from. Test refusals too: a message cut short, and a
string that isn't UTF-8.

**Why.** Code that encodes and decodes with the same mistake passes every round trip. No contract says that the
generated code fits its `.proto` file, so a comparison is all that shows it. The project's tests of the generator, the
text and the JSON all have their expected values from `protoc` or Go. This is the use for protobuf of
[TEST-INDEPENDENT-VALUES](../guide/16-tests.md#test-independent-values).

**Do**

```rattle
#[test]
fn agrees_with_protoc()
    panics_only_if { ⊤ }
{
    // `protoc --encode=Person` of `name: "Ada" id: 300`.
    let message = b"\x0a\x03Ada\x10\xac\x02";
    let mut out = [0u8; 64];
    assert!(write("Ada", 300, &mut out) == Some(8));
    assert!(&out[..8] == message);
}
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). See also [SEG-CRATE-TESTS](crates.md#seg-crate-tests).

<a id="seg-pb-conformance"></a>
### SEG-PB-CONFORMANCE: Run protobuf's conformance tests on the crates

**should** · check: review · standing: plan

A change to the wire, text or JSON crates is to be run against protobuf's own conformance tests, as a separate
program, with a list of the cases that fail on purpose.

**Why.** The JSON page says that this suite, and not the page, settles the finer cases, and every other implementation
is measured by it. The project doesn't run it yet. Its tests of the text format take over the subjects of many of the
suite's cases, with `protoc` and Go as judges. The known departure, dropping unknown fields
([SEG-PB-PASS-ON-BYTES](#seg-pb-pass-on-bytes)), would be on the list from the start.

**Sources.** Protocol Buffers ([conformance
tests](https://github.com/protocolbuffers/protobuf/blob/14eca558b963896b809ba6a5e2f3f65a4c8e8428/conformance/README.md),
[ProtoJSON Format](https://protobuf.dev/programming-guides/json/)) [[60]](../SOURCES.md#ref-60).

## What is proved, and what isn't

"Proved" holds for every input. "Tested" holds for the cases that were run. "Neither" means that nothing but reading
speaks for it.

| Part | Claim | Status |
|---|---|---|
| Bytes (`protobuf`) | It ends, never panics, and reads and writes only within its buffers | proved |
| | The bytes mean what protobuf says | tested, against Go |
| Generated code | It ends, never panics, stays within its buffers, and running out of memory is a refusal, for recursive messages too | proved |
| | Its fields and bytes are those of Go, and it merges as Go does | tested, against Go |
| | Decoding undoes encoding for every message, and the code always fits its `.proto` file | neither |
| | The committed crates under `gen/` are up to date | neither |
| Text (`protobuf_text`) | It ends, never panics, and a text stays within the length that the caller gave | proved |
| | A message of numbers, booleans, strings, bytes and other such messages reads back to the same bytes, unless memory runs out | proved, for a schema that has a message's fields in order |
| | `Schema::read` gives such a schema | tested |
| | The same with an enum, a map, a packed list, a group, an extension, an `Any` or an unknown field | tested, against `protoc` and Go |
| | It reads exactly the language of the specification | neither |
| JSON (`protobuf_json`) | It ends, never panics, and what it writes is JSON | proved |
| | The JSON says what the message says | tested, against Go |
| `Timestamp`, `Duration`, `Any` (`protobuf_known`) | The conversions are exact, and the ranges are those of protobuf | proved |
| `txtpb` | It never panics, makes no system call outside its list, and shows no ASCII control character of a wrong line | proved |
| | Its answers are those of `protoc` | tested, against `protoc` |
| All of it | Protobuf's own conformance tests pass | neither |

## Read more

| For | Open |
|---|---|
| The language of `.proto` files | [Language Guide (proto 3)](https://protobuf.dev/programming-guides/proto3/) |
| Names, order and layout of a file | [Style Guide](https://protobuf.dev/programming-guides/style/) |
| Mistakes that others have made | [Proto Best Practices](https://protobuf.dev/best-practices/dos-donts/) |
| What is on the wire, byte by byte | [Encoding](https://protobuf.dev/programming-guides/encoding/) |
| When a field is there and when it isn't | [Field Presence](https://protobuf.dev/programming-guides/field_presence/) |
| The JSON form, and which changes it survives | [ProtoJSON Format](https://protobuf.dev/programming-guides/json/) |
| The text form | [Text Format Language Specification](https://protobuf.dev/reference/protobuf/textformat-spec/) |
| Why the bytes aren't canonical | [Proto Serialization Is Not Canonical](https://protobuf.dev/programming-guides/serialization-not-canonical/) |
| `Timestamp`, `Duration`, `FieldMask` and the others | [Well-Known Types](https://protobuf.dev/reference/protobuf/google.protobuf/) |
| Names of fields | [AIP-140](https://google.aip.dev/140), and [AIP-148](https://google.aip.dev/148) for the standard ones |
| Units, times and ranges | [AIP-141](https://google.aip.dev/141), [AIP-142](https://google.aip.dev/142), [AIP-145](https://google.aip.dev/145) |
| Enums, and when a string is better | [AIP-126](https://google.aip.dev/126) |
| What counts as a breaking change | [AIP-180](https://google.aip.dev/180) |
| The text format from Rattle, in three programs | [Configuration files with a schema](https://segments.rs/learn/text-format) |
| Services, calls and statuses | [gRPC](grpc.md) |
