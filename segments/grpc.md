<!-- SPDX-FileCopyrightText: 2026 Andrii Co. -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# gRPC: services, calls and statuses

A gRPC service is a list of methods in a `.proto` file, and a call is one HTTP/2 request whose answer ends with a
status. This page says how the segments-rs project calls such methods, answers them and reports what went wrong. The
messages themselves, and how their code is generated, are in [Protocol Buffers](protobuf.md).

The crates are `grpc` (a server's side), `grpc_call` (a client's), `grpc_web` (pages in a browser), `grpc_reflection`
and `grpc_reflection_client` (what a server offers), over `http2_server`, `http2_client` and `hpack`. None of them
does any IO: a program moves the bytes. It is proved that they always end, never panic and stay inside their buffers,
whatever the other side sends. That the bytes mean what gRPC says is tested, against other implementations.

The counts are from a survey of the project's repository on 27 December 2026.

## Getting it done

The snippets in Rattle are from one small crate, or from the crates' own examples. That crate passed the toolchain's
proof check against the real crates, but it wasn't run. The method that they call is the status service's `Get`, a
real one on https://segments.rs:

```proto
service Status {
  rpc Get(StatusRequest) returns (StatusResponse);
}
```

The public server answers to it as `re.qed.status.v1.Status/Get`, and the commands and their output below are as it
answered on 30 December 2026. [SEG-PB-API-NAME](protobuf.md#seg-pb-api-name) says what the parts of that name are.

#### Call a method from the command line

The project's own client is `logios`. It is still a trial: the program is called `logios_both`, and it isn't published
yet. Until it is, use grpcurl, another project's tool. It needs no `.proto` file if the server has
[reflection](#seg-grpc-reflection).

1. Write the server with its port, then the method as `package.Service/Method`.
2. Give the message as JSON with `-d`. Without it, the message is empty.
3. Set a time limit in seconds with `-max-time`.

```console
$ grpcurl -max-time 5 -d '{"service": "grpc.health.v1.Health"}' segments.rs:443 grpc.health.v1.Health/Check
{
  "status": "SERVING"
}
```

With `logios`, the server is a URL, `grpcs://` with TLS and `grpc://` without, and the message is protobuf's text
format:

```sh
logios_both call grpcs://HOST/shop.Till/Open --timeout 5 --input='name: "a" count: 3'
logios_both call grpcs://HOST/shop.Till/Open --schema api/shop.proto --include api --input='name: "a"'
logios_both call grpcs://HOST/shop.Till/Open --input-format=json --output-format=json --input='{"name": "a"}'
```

The second form is for a server without reflection. A call that failed is reported on standard error, with the name of
the code, its number and the server's words.

#### Ask a server what it serves

1. List the services.
2. Describe a service, to see its methods and their messages.
3. Describe a message, to see its fields.

```console
$ grpcurl segments.rs:443 list
grpc.health.v1.Health
grpc.reflection.v1.ServerReflection
grpc.reflection.v1alpha.ServerReflection
re.qed.status.v1.Status
$ grpcurl segments.rs:443 describe re.qed.status.v1.Status
re.qed.status.v1.Status is a service:
service Status {
  rpc Get ( .re.qed.status.v1.StatusRequest ) returns ( .re.qed.status.v1.StatusResponse );
}
$ grpcurl segments.rs:443 describe re.qed.status.v1.StatusResponse
re.qed.status.v1.StatusResponse is a message:
message StatusResponse {
  string software = 1;
  int64 now_unix_ms = 2;
  uint64 host_uptime_s = 3;
  uint64 connection_age_ms = 4;
  uint64 calls_on_connection = 5;
  string protocol = 6;
  string tls = 7;
  repeated string services = 8;
}
```

With `logios`, `list` shows the services, and the methods of one if you name it. `info` writes a definition as a
`.proto` file has it:

```sh
logios_both list grpcs://HOST
logios_both list grpcs://HOST shop.Till
logios_both info grpcs://HOST shop.Till
```

#### Make a unary call from Rattle

Use the crate `grpc_call` ([SEG-GRPC-CLIENT-CRATE](#seg-grpc-client-crate)). It takes and gives bytes, and your
program has the socket, TLS and the clock.

1. In `MODULE.bazel`, add the crates, and `@grpc_call//:grpc_call`, `@grpc//:grpc` and `@status_pb//:status_pb` to the
   `deps` of your rule:

   ```starlark
   bazel_dep(name = "segments.grpc", version = "0.1.0", repo_name = "grpc")
   bazel_dep(name = "segments.grpc_call", version = "0.1.0", repo_name = "grpc_call")
   bazel_dep(name = "segments.status_pb", version = "0.1.0", repo_name = "status_pb")
   ```

2. Connect, and make the TLS handshake with the crate `tls_client`. Call its `offer_h2` before the handshake: gRPC
   needs HTTP/2.
3. Make a `Channel` with the longest answer that you take, and begin the call. The deadline is `timeout_ms`:

   ```rattle
   use grpc_call::{Call, Channel, Event};
   use status_pb::StatusRequest;

   /// Begins the call, with five seconds for it. Write `out` to the server then.
   pub fn begin(channel: &mut Channel, out: &mut Vec<u8>) -> bool {
       let Some(request) = StatusRequest::new().to_vec() else { return false };
       let call = Call {
           scheme: b"https",
           authority: b"segments.rs",
           path: b"/re.qed.status.v1.Status/Get",
           timeout_ms: Some(5000),
           agent: b"example/1",
           metadata: &[],
       };
       if !channel.start(out) || !channel.call(&call, out) || !channel.send(&request) {
           return false;
       }
       channel.finish();
       channel.pump(out)
   }
   ```

4. Write `out` to the connection and empty it, read, and give what came to `take`. Go on until it gives a code:

   ```rattle
   /// Takes bytes that were read from the server. After None, write `out` and read more. Some is
   /// the code that the call ended with.
   pub fn take(
       channel: &mut Channel,
       bytes: &[u8],
       reply: &mut Option<Vec<u8>>,
       out: &mut Vec<u8>,
   ) -> Option<u32> {
       if !channel.receive(bytes) {
           return Some(grpc::RESOURCE_EXHAUSTED);
       }
       // The headers, one reply and the end, and one more for a server that sends too much.
       for _ in 0..4 {
           match channel.next(out) {
               Event::More => break,
               Event::Headers => {}
               Event::Message => {
                   if reply.is_some() {
                       channel.cancel(grpc::UNIMPLEMENTED, b"more than one reply", out);
                       return Some(grpc::UNIMPLEMENTED);
                   }
                   let mut copy = Vec::new();
                   if copy.try_extend_from_copies(channel.message()).is_err() {
                       return Some(grpc::RESOURCE_EXHAUSTED);
                   }
                   *reply = Some(copy);
               }
               Event::Ended => {
                   let code = channel.status().code;
                   let no_reply = code == grpc::OK && reply.is_none();
                   return Some(if no_reply { grpc::UNIMPLEMENTED } else { code });
               }
           }
       }
       if channel.pump(out) { None } else { Some(grpc::RESOURCE_EXHAUSTED) }
   }
   ```

5. Keep the time yourself. When it is up, end the call, write `out` once more and stop reading:

   ```rattle
   channel.cancel(grpc::DEADLINE_EXCEEDED, b"no answer within 5 seconds", out);
   ```

6. Look at the code first. Only after `grpc::OK` is there a reply to read, here with
   `StatusResponseView::parse(reply)`. Otherwise `channel.status().message` has the words, and `is_given` says whether
   they are the server's or this side's.

If the connection breaks, call `channel.lost(..)`, which ends the call with UNAVAILABLE. After a call has ended, the
same channel takes the next one, without `start`.

#### Answer a call in a server

There is no framework for servers. A program has the connection, with `http2_server`, and calls three small functions.

1. Declare the method in a `.proto` file, with a request and a response of its own, and generate the crate as in
   [Protocol Buffers](protobuf.md).
2. Check the headers of the request and find the method. `Status_route` is generated, and gives 0 for a path that it
   doesn't know:

   ```rattle
   use grpc::{Checked, Next};
   use hpack::Fields;

   /// Checks a request's headers. `Err` has the length of a header block in `out`: send it as
   /// HEADERS that end the stream.
   pub fn accept(headers: &Fields, out: &mut [u8]) -> Result<usize, Option<usize>> {
       match grpc::check(headers) {
           Checked::Call(call) => match status_pb::Status_route(call.path()) {
               0 => Err(grpc::trailers_only(out, grpc::UNIMPLEMENTED, b"unknown method")),
               method => Ok(method),
           },
           Checked::Status(status) => {
               Err(grpc::trailers_only(out, status, b"unusable request headers"))
           }
           Checked::Http(_) => Err(hpack::encode(out, 0, b":status", b"405")),
           Checked::NotGrpc => Err(hpack::encode(out, 0, b":status", b"415")),
       }
   }
   ```

3. Collect the body up to a limit until the client ends it, and take out the message:

   ```rattle
   /// The one message in the whole body of a call, without its five bytes in front.
   pub fn message(body: &[u8]) -> Option<&[u8]> {
       match grpc::next_message(body, 0) {
           Next::Message(start, end, false) if end == body.len() => body.get(start..end),
           _ => None,
       }
   }
   ```

   If that is None, end the call with the code from [SEG-GRPC-REFUSALS](#seg-grpc-refusals).
4. Write the handler. It gets the message and gives a message, or a code and words:

   ```rattle
   use status_pb::{StatusRequestView, StatusResponse};

   /// The answer to `Status/Get`, or the code and the words of the refusal.
   pub fn get(method: usize, request: &[u8], calls: u64) -> Result<Vec<u8>, (u32, &'static [u8])> {
       if method != status_pb::Status_Get {
           return Err((grpc::UNIMPLEMENTED, b"unknown method"));
       }
       if StatusRequestView::parse(request).is_err() {
           return Err((grpc::INVALID_ARGUMENT, b"malformed StatusRequest"));
       }
       let mut response = StatusResponse::new();
       response.calls_on_connection = calls;
       match response.to_vec() {
           Some(message) => Ok(message),
           None => Err((grpc::RESOURCE_EXHAUSTED, b"no memory")),
       }
   }
   ```

5. Send three things: `grpc::response_headers` as HEADERS, then `grpc::prefix(message.len())` and the message as DATA,
   then `grpc::trailers(&mut block, grpc::OK, b"")` as HEADERS that end the stream.
6. Add the service to what health, reflection and the status service say: [SEG-GRPC-HEALTH](#seg-grpc-health),
   [SEG-GRPC-REFLECTION](#seg-grpc-reflection), [SEG-GRPC-STATUS-SERVICE](#seg-grpc-status-service).
7. Call it with grpcurl, as above.

#### Return an error

1. In the handler, give the code and a few words:

   ```rattle
   return Err((grpc::NOT_FOUND, b"unknown service"));
   ```

2. If nothing was sent yet, send one header block that ends the stream. It has the HTTP status 200, the code and the
   words:

   ```rattle
   grpc::trailers_only(&mut block, code, words)
   ```

   If the response has begun, end it with `grpc::trailers(&mut block, code, words)` instead.
3. See what the client sees:

   ```console
   $ grpcurl -max-time 5 -d '{"service": "mail"}' segments.rs:443 grpc.health.v1.Health/Check
   ERROR:
     Code: NotFound
     Message: unknown service
   ```

A client in Rattle finds the same in `channel.status()`: `code` is 5 and `message` is `unknown service`. For a reason
that a program can read, see [SEG-GRPC-DETAILS](#seg-grpc-details).

#### Serve the same method to a browser

A page can't see HTTP trailers, so it can't make a plain gRPC call. gRPC-Web puts the status into the body, and the
crate `grpc_web` writes it there. The handler stays the same.

1. Ask `grpc_web::check` before `grpc::check`. `Checked::NotWeb` means that the request isn't gRPC-Web.
   `Checked::Call` has the form of the body, `Form::Binary` or `Form::Text`, and the call.
2. For `Form::Text`, turn the whole body into bytes with `grpc_web::decode_text`.
3. Take out the message and call the handler as before.
4. Send `grpc_web::response_headers(&mut block, form)`, then this body, which ends the stream:

   ```rattle
   use grpc_web::TRAILER_MOST;

   /// What a page gets: the message, then the status in a frame of its own.
   pub fn page_answer(message: &[u8], out: &mut Vec<u8>) -> bool {
       let mut trailer = [0u8; TRAILER_MOST];
       let Some(n) = grpc_web::trailer(grpc::OK, b"", &mut trailer) else { return false };
       let Some(trailer) = trailer.get(..n) else { return false };
       out.try_extend_from_copies(&grpc::prefix(message.len())).is_ok()
           && out.try_extend_from_copies(message).is_ok()
           && out.try_extend_from_copies(trailer).is_ok()
   }
   ```

   For `Form::Text`, send that body through `grpc_web::encode_text`. For an error, send `grpc_web::trailers_only`
   alone.
5. In the page, post the message with its five bytes in front. This one is empty, so the body is five zeros:

   ```text
   const r = await fetch("/grpc.health.v1.Health/Check", {
     method: "POST",
     headers: {"content-type": "application/grpc-web+proto", "x-grpc-web": "1"},
     body: new Uint8Array(5),
   });
   ```

The answer to that is `00 00 00 00 02 08 01`, the message, and then `80 00 00 00 10` and the text `grpc-status: 0`
with its line end. The limits are in [SEG-GRPC-WEB](#seg-grpc-web).

#### Check a server's health

1. Ask for the server as a whole, without a service's name.
2. Ask for one service by its full name.
3. Ask the project's status service what the server is, and which services it has.

```console
$ grpcurl -max-time 5 segments.rs:443 grpc.health.v1.Health/Check
{
  "status": "SERVING"
}
$ grpcurl -max-time 5 -d '{"service": "grpc.health.v1.Health"}' segments.rs:443 grpc.health.v1.Health/Check
{
  "status": "SERVING"
}
$ grpcurl -max-time 5 segments.rs:443 re.qed.status.v1.Status/Get
{
  "software": "segments-rs",
  "nowUnixMs": "1798603093145",
  "hostUptimeS": "5529828",
  "connectionAgeMs": "18",
  "callsOnConnection": "2",
  "protocol": "h2",
  "tls": "TLS 1.3, TLS_CHACHA20_POLY1305_SHA256, X25519MLKEM768",
  "services": [
    "grpc.health.v1.Health",
    "re.qed.status.v1.Status",
    "grpc.reflection.v1.ServerReflection",
    "grpc.reflection.v1alpha.ServerReflection"
  ]
}
```

The last one prints the fields of `StatusResponse` as JSON, with the list `services`. Its numbers differ at each call,
and they are in quotes because protobuf's JSON writes 64-bit numbers so. A name that the server doesn't have ends a
health check with NOT_FOUND. A script takes only SERVING for healthy, and no answer in time for unhealthy.

## Defining a service

<a id="seg-grpc-names"></a>
### SEG-GRPC-NAMES: Name a service by a noun, and a method by a verb and a noun

**should** · check: review · standing: decision

A service is named by a noun in `UpperCamelCase`, without `Service` at its end. A method is a verb and a noun:
`GetTill`, `ListTills`, `CloseTill`. Prefer the verbs `Get`, `List`, `Create`, `Update` and `Delete`.

**Why.** The path of a call is `/package.Service/Method`, so these names are on the wire and can't be improved later.
With the usual verbs, a caller guesses the method before reading the file. All services here are nouns. Of the four
methods of the project's own two services, `Get`, `Put` and `Upgrade` are verbs alone and `Status` is a noun, so this
is a choice for new ones. Buf's lint rules want
[`Service` at the end](https://github.com/bufbuild/buf/blob/8abe680570ae1288edb870f7c8b372c9ac2bce61/private/bufpkg/bufcheck/bufcheckserver/internal/bufcheckserverbuild/bufcheckserverbuild.go#L879)
of every service; the AIPs add it only against a clash, and the guide goes with them.

**Do**

```proto
service Tills {
  rpc GetTill(GetTillRequest) returns (GetTillResponse);
  rpc ListTills(ListTillsRequest) returns (ListTillsResponse);
}
```

**Exceptions.** A published method keeps its name. A service that a standard defines, such as `grpc.health.v1.Health`,
has the standard's names.

**Sources.** Google AIPs ([AIP-190: Method names](https://google.aip.dev/190#method-names), [AIP-190: Interface
names](https://google.aip.dev/190#interface-names), [AIP-130: Choosing a method
category](https://google.aip.dev/130#choosing-a-method-category)) [[61]](../SOURCES.md#ref-61); segments-rs practice
[[8]](../SOURCES.md#ref-8). Also in: [Protocol Buffers, style guide:
Services](https://protobuf.dev/programming-guides/style/#services) [[60]](../SOURCES.md#ref-60). See also
[NAME-CASE](../guide/04-names.md#name-case).

<a id="seg-grpc-own-messages"></a>
### SEG-GRPC-OWN-MESSAGES: Give each method its own request and response

**must** · check: review · standing: decision

The method `CloseTill` takes `CloseTillRequest` and returns `CloseTillResponse`. No two methods share one of these
messages, and neither is `google.protobuf.Empty` or a bare resource. A message with nothing in it yet is declared
empty.

**Why.** A field can be added to a message later, but the type of a method's request or response can't be exchanged.
If two methods share a message, a field for one turns up in the other. The project's own four methods each have their
own pair, but the answer is `StatusResponse` in one service and `PutReply` in the other. The guide takes `Response`,
which the AIPs use for methods of one's own, and Buf's rules for all. The AIPs let `Get` return the resource itself
and `Delete` return `Empty`. This guide doesn't, for the reason above.

**Do**

```proto
message StatusRequest {}
```

**Don't**

```proto
// Accepted by protoc. The answer can never say anything.
rpc CloseTill(Till) returns (google.protobuf.Empty);
```

**Exceptions.** A standard's own service: in `grpc.health.v1`, `Check` and `Watch` share their messages. A published
`Reply` stays.

**Sources.** Buf
([RPC_REQUEST_RESPONSE_UNIQUE](https://github.com/bufbuild/buf/blob/8abe680570ae1288edb870f7c8b372c9ac2bce61/private/bufpkg/bufcheck/bufcheckserver/internal/bufcheckserverbuild/bufcheckserverbuild.go#L851),
[RPC_RESPONSE_STANDARD_NAME](https://github.com/bufbuild/buf/blob/8abe680570ae1288edb870f7c8b372c9ac2bce61/private/bufpkg/bufcheck/bufcheckserver/internal/bufcheckserverbuild/bufcheckserverbuild.go#L865))
[[64]](../SOURCES.md#ref-64); [Google AIPs, AIP-136: Guidance](https://google.aip.dev/136#guidance)
[[61]](../SOURCES.md#ref-61); segments-rs practice [[8]](../SOURCES.md#ref-8). See also
[SEG-GRPC-CHANGES](#seg-grpc-changes).

<a id="seg-grpc-unary"></a>
### SEG-GRPC-UNARY: Make a method unary unless it needs a stream

**should** · check: review · standing: practice

A method takes one message and returns one. Use a stream only where the messages come over time, such as changes to
watch, or where the client's next message depends on the last answer. A long list isn't a reason: page it.

**Why.** Every client can make a unary call, and it can be repeated as a whole. A stream stays with one server, holds
a place on the connection, and is harder to follow when it fails. A page in a browser can't stream to the server at
all. The project's own four methods are all unary. The three streams here, `Watch` and the two versions of reflection,
are gRPC's.

**Do**

```proto
rpc Watch(HealthCheckRequest) returns (stream HealthCheckResponse);
```

**Sources.** [Google AIPs, AIP-130: Choosing a method category](https://google.aip.dev/130#choosing-a-method-category)
[[61]](../SOURCES.md#ref-61); [gRPC guides, Performance: General](https://grpc.io/docs/guides/performance/#general)
[[59]](../SOURCES.md#ref-59); segments-rs practice [[8]](../SOURCES.md#ref-8). See also
[SEG-GRPC-PAGES](#seg-grpc-pages).

<a id="seg-grpc-pages"></a>
### SEG-GRPC-PAGES: Page a list from its first release

**should** · check: review · standing: plan

A method that returns a list has `page_size` and `page_token` in its request, and `next_page_token` in its response,
from the start. A size of 0 means the server's own choice, too large a size is cut to the most, and a negative one is
INVALID_ARGUMENT. Only an empty `next_page_token` means the end.

**Why.** If paging comes later, an old client takes the first page for the whole list and says nothing. Without it, a
list grows until it no longer fits a message ([SEG-GRPC-SMALL](#seg-grpc-small)). No service of the project's own has
a method for a list yet.

**Do**

```proto
message ListTillsRequest {
  int32 page_size = 1;
  string page_token = 2;
}

message ListTillsResponse {
  repeated Till tills = 1;
  string next_page_token = 2;
}
```

**Exceptions.** A list that can't grow, such as the services of one server. Its comment says so.

**Sources.** Google AIPs ([AIP-158: Guidance](https://google.aip.dev/158#guidance), [AIP-158: Backwards
compatibility](https://google.aip.dev/158#backwards-compatibility)) [[61]](../SOURCES.md#ref-61).

<a id="seg-grpc-say-repeat"></a>
### SEG-GRPC-SAY-REPEAT: Say of each method whether it may be repeated

**should** · check: review · standing: decision

The comment above a method says whether a call may be sent again without harm, and how long it usually takes if that
isn't short. Where a second call would do harm, the request has an optional `request_id`, and the server gives the
first answer again for the same one.

**Why.** After a broken connection, a client has to know whether it may try again, and gRPC has no mark for that on a
method. Without the comment it guesses. One of the project's own two services says it, and its client relies on it.

**Do**

```proto
// Sends one piece of a file. A piece that is there already changes nothing, so any call may be
// sent again.
rpc PutPiece(PutPieceRequest) returns (PutPieceResponse);
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8); [gRFCs, A6: Retryable Status
Codes](https://github.com/grpc/proposal/blob/master/A6-client-retries.md#retryable-status-codes)
[[62]](../SOURCES.md#ref-62); [Google AIPs, AIP-155: Guidance](https://google.aip.dev/155#guidance)
[[61]](../SOURCES.md#ref-61). See also [SEG-GRPC-RETRY](#seg-grpc-retry).

<a id="seg-grpc-changes"></a>
### SEG-GRPC-CHANGES: Add to a published service, and change nothing in it

**must** · check: review · standing: decision

In a published service, new methods, new messages and new fields that may be left out are fine. The package, the
service, a method's name, its two types and whether it streams never change, and neither does the code of an error
that is already sent. For anything else, make a new package, such as `shop.v2`, and serve both for a time.

**Why.** The package and both names are the path of the call, so a renamed method is UNIMPLEMENTED for every client
that is out there. A new field that a client doesn't send must leave all as it was. The status service has been renamed
three times, from `rattle.web.v1.Status` to `segments.rs.v1.Status`, then to `rs.qed.status.v1.Status` and to
`re.qed.status.v1.Status`, and each time the calls to the old name fail from the release that has the new one. What may
change inside a message is in [Protocol Buffers](protobuf.md).

**Do**

```text
Add rpc CloseTill beside GetTill.
Add StatusResponse.region, field 9, and say what an empty one means.
```

**Don't**

```text
Rename Status.Get to Status.GetStatus.
Return NOT_FOUND where the method has returned FAILED_PRECONDITION so far.
```

**Sources.** Google AIPs ([AIP-180: Adding components](https://google.aip.dev/180#adding-components), [AIP-180:
Removing or renaming components](https://google.aip.dev/180#removing-or-renaming-components), [AIP-185:
Guidance](https://google.aip.dev/185#guidance)) [[61]](../SOURCES.md#ref-61); [gRPC, PROTOCOL-HTTP2: Appendix
A](https://github.com/grpc/grpc/blob/master/doc/PROTOCOL-HTTP2.md#appendix-a---grpc-for-protobuf)
[[58]](../SOURCES.md#ref-58); segments-rs practice [[8]](../SOURCES.md#ref-8). See also
[SEG-CRATE-LIVE](crates.md#seg-crate-live).

## Making a call

<a id="seg-grpc-client-crate"></a>
### SEG-GRPC-CLIENT-CRATE: Call with `grpc_call`

**should** · check: review · standing: practice

A program that calls a service uses the crate `grpc_call`. It takes all four kinds of method, metadata, a deadline,
and one call after another on a connection.

**Why.** There are two crates for clients. `grpc_client` makes one unary call on one connection without a heap, and it
has no metadata and no deadline, and drops the words of an error. Both programs that talk to real servers use
`grpc_call`, and one test tool uses the other. Neither writes stubs: you give the path as bytes, and the message as
the generated type encodes it.

**Do**

```rattle
let mut channel = Channel::new(1 << 22);
```

**Exceptions.** A program that may not allocate, and needs one short call: `grpc_client`.

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="seg-grpc-deadline"></a>
### SEG-GRPC-DEADLINE: Set a deadline on every call

**must** · check: review · standing: decision

Every call has a `timeout_ms`, and the client keeps the same time on its own clock. When it is up, the client calls
`cancel` with DEADLINE_EXCEEDED and stops waiting. A server that calls another server passes on the time that is left.
If none is left, the call isn't sent.

**Why.** gRPC has no default, so a call without a deadline may wait forever. The time travels as a span, in
`grpc-timeout`, and not as a moment, so the two clocks needn't agree. The server may be the part that hangs, which is
why its word isn't enough. `grpc_call` sends the span and has no clock, as a crate without IO. The code is mixed: one
of the two programs sends a deadline if the user asks for one, and the other only limits how long it waits for bytes.

**Do**

```rattle
timeout_ms: Some(5000),
```

```rattle
channel.cancel(grpc::DEADLINE_EXCEEDED, b"no answer within 5 seconds", out);
```

**Don't**

```rattle
// Accepted by the build. If the server hangs, so does this program.
timeout_ms: None,
```

**Exceptions.** A stream that is meant to stay open, such as `Watch`. Limit how long it may be silent instead.

**Sources.** gRPC guides ([Deadlines on the Client](https://grpc.io/docs/guides/deadlines/#deadlines-on-the-client),
[Deadline Propagation](https://grpc.io/docs/guides/deadlines/#deadline-propagation)) [[59]](../SOURCES.md#ref-59);
[gRPC, PROTOCOL-HTTP2: Requests](https://github.com/grpc/grpc/blob/master/doc/PROTOCOL-HTTP2.md#requests)
[[58]](../SOURCES.md#ref-58); segments-rs practice [[8]](../SOURCES.md#ref-8). See also
[EFF-TIME-AND-RANDOM-ARE-ARGUMENTS](../guide/15-effects.md#eff-time-and-random-are-arguments).

<a id="seg-grpc-late-is-unknown"></a>
### SEG-GRPC-LATE-IS-UNKNOWN: Don't read DEADLINE_EXCEEDED as "nothing happened"

**must** · check: review · standing: decision

After DEADLINE_EXCEEDED, CANCELLED or a lost connection, a client treats the work as perhaps done. It asks the server
for the state, or repeats a call that may be repeated. It never tells a person that nothing was changed.

**Why.** The server may have finished just as the time ran out, and ended the call with OK on its side. Canceling
doesn't undo anything either. Both sides are right about what they saw, and they saw different things.

**Do**

```text
the call took longer than 5 seconds; whether the till was closed isn't known
```

**Don't**

```text
the till wasn't closed
```

**Sources.** gRPC guides ([Core concepts: RPC
termination](https://grpc.io/docs/what-is-grpc/core-concepts/#rpc-termination), [Core concepts: Cancelling an
RPC](https://grpc.io/docs/what-is-grpc/core-concepts/#cancelling-an-rpc)) [[59]](../SOURCES.md#ref-59); [gRPC, status
codes:
DEADLINE_EXCEEDED](https://github.com/grpc/grpc/blob/e460b7c8eacfbc42b2e66590c75aba57dd925d5a/doc/statuscodes.md?plain=1#L12)
[[58]](../SOURCES.md#ref-58).

<a id="seg-grpc-retry"></a>
### SEG-GRPC-RETRY: Repeat only what is safe, more slowly each time

**must** · check: review · standing: decision

Repeat a call only if the server never looked at it, or if its code is UNAVAILABLE and the method may be repeated.
Wait longer before each try, with a random part, and stop after a fixed number of tries. The deadline is for all tries
together.

**Why.** The crates repeat nothing by themselves, so this is the program's work. `grpc_call` gives UNAVAILABLE both
for a call that the server turned away unseen and for one that broke off half-way, so go by the method unless you know
which it was. A client that repeats at once and forever keeps a busy server down, and many clients that wait equally
long come back together. One program here repeats, a fixed number of times, and its service says that every call may
come twice. ABORTED means that a larger step has to begin again from its first read, not this one call.

**Do**

```rattle
/// How long to wait before a call is sent again, in milliseconds. None if it isn't to be sent
/// again: too many tries, or too little time left. `random` is any number.
pub fn wait_before(tries: u32, random: u32, left_ms: u64) -> Option<u64>
    ensures { elim result [ Some wait ↦ wait < left_ms | None ↦ ⊤ ] }
{
    let step: u64 = match tries {
        1 => 100,
        2 => 200,
        3 => 400,
        _ => return None,
    };
    // Between 80 and 120 percent, so that clients don't all come back at once.
    let wait = step * (80 + (random % 41) as u64) / 100;
    if wait < left_ms { Some(wait) } else { None }
}
```

**Exceptions.** If the server sent a `RetryInfo`, wait at least that long.

**Sources.** gRFCs ([A6: Transparent
Retries](https://github.com/grpc/proposal/blob/master/A6-client-retries.md#transparent-retries), [A6: Exponential
Backoff](https://github.com/grpc/proposal/blob/master/A6-client-retries.md#exponential-backoff), [A6: Maximum Number
of Retries](https://github.com/grpc/proposal/blob/master/A6-client-retries.md#maximum-number-of-retries))
[[62]](../SOURCES.md#ref-62); [Google AIPs, AIP-194: Retryable codes](https://google.aip.dev/194#retryable-codes)
[[61]](../SOURCES.md#ref-61); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: [gRPC guides, Retry
configuration](https://grpc.io/docs/guides/retry/#retry-configuration) [[59]](../SOURCES.md#ref-59). See also
[FLOW-BOUNDED](../guide/09-flow.md#flow-bounded).

<a id="seg-grpc-read-status"></a>
### SEG-GRPC-READ-STATUS: Take the outcome from `grpc-status` alone

**must** · check: review · standing: practice

A call succeeded only if `grpc-status` came and is 0. It comes in the trailers, after the last message, for OK too. A
missing one is an error, even with HTTP 200 and a whole message. Use no reply before the status is there.

**Why.** The server may find out that something is wrong after it has begun to answer, and then only the trailers can
say so. An answer without the status is one that was cut off, or one that a proxy made up. For that case alone, gRPC
lays down a code for each HTTP status, and `grpc_call::of_http` has the table:

| HTTP status without `grpc-status` | Code |
|---|---|
| 400 | INTERNAL |
| 401 | UNAUTHENTICATED |
| 403 | PERMISSION_DENIED |
| 404 | UNIMPLEMENTED |
| 429, 502, 503, 504 | UNAVAILABLE |
| any other, 200 too | UNKNOWN |

A server never uses the table to choose an HTTP status.

**Do**

```rattle
Event::Ended => {
    let code = channel.status().code;
    return Some(if code == grpc::OK && reply.is_none() { grpc::UNIMPLEMENTED } else { code });
}
```

**Sources.** gRPC ([PROTOCOL-HTTP2:
Responses](https://github.com/grpc/grpc/blob/master/doc/PROTOCOL-HTTP2.md#responses), [HTTP to gRPC Status Code
Mapping](https://github.com/grpc/grpc/blob/master/doc/http-grpc-status-mapping.md#http-to-grpc-status-code-mapping))
[[58]](../SOURCES.md#ref-58); segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="seg-grpc-cancel"></a>
### SEG-GRPC-CANCEL: Cancel a call that nobody waits for

**should** · check: review · standing: practice

A client that no longer wants the answer calls `cancel`, writes what that puts into `out`, and only then goes on. A
server that gets the reset drops the call, its reply and what it opened for it.

**Why.** Without the reset, the server works on and sends an answer to nobody, and the call keeps its place among
those that the connection may have at once. Both servers here drop a call that was reset. A handler that is running
isn't interrupted, so a long one has to be cut into steps, with a look at the connection between them.

**Do**

```rattle
channel.cancel(grpc::CANCELLED, b"the user stopped it", out);
```

**Sources.** [gRPC, PROTOCOL-HTTP2: Errors](https://github.com/grpc/grpc/blob/master/doc/PROTOCOL-HTTP2.md#errors)
[[58]](../SOURCES.md#ref-58); [gRPC guides, Cancellation](https://grpc.io/docs/guides/cancellation/#overview)
[[59]](../SOURCES.md#ref-59); segments-rs practice [[8]](../SOURCES.md#ref-8).

## Statuses and errors

<a id="seg-grpc-codes"></a>
### SEG-GRPC-CODES: Take a code by its name, from the crate `grpc`

**must** · check: review · standing: decision

Write a code as a constant, `grpc::NOT_FOUND`, and never as a number or a constant of your own. The crate `grpc` is
the one home for all 17. Which code fits which failure is in
[SEG-ARG-STATUS-CODES](arguments.md#seg-arg-status-codes); that table is for programs, and holds for services too.

**Why.** Today `grpc` has 10 and `grpc_call` the other 7, and two programs and two crates have copies of their own. So
a server that wants to say PERMISSION_DENIED depends on the crate for clients. A code is a `u32` here; in a
`google.rpc.Status` it is an `i32`, with the names in `google_rpc_code_pb`.

| Where today | Codes |
|---|---|
| `grpc` | OK, CANCELLED, UNKNOWN, INVALID_ARGUMENT, DEADLINE_EXCEEDED, NOT_FOUND, RESOURCE_EXHAUSTED, UNIMPLEMENTED, INTERNAL, UNAVAILABLE |
| `grpc_call`, until they are moved | ALREADY_EXISTS, PERMISSION_DENIED, FAILED_PRECONDITION, ABORTED, OUT_OF_RANGE, DATA_LOSS, UNAUTHENTICATED |

A service needs these besides that table:

| What failed | Code |
|---|---|
| The caller hasn't shown who it is. If it has and may not, PERMISSION_DENIED | UNAUTHENTICATED |
| Somebody else changed the same thing first: begin again from the read | ABORTED |
| A place is past the end, and there may be more later | OUT_OF_RANGE |
| There is no such method, or it is switched off | UNIMPLEMENTED |
| Something is broken in the server itself | INTERNAL |

**Do**

```rattle
return Err((grpc::NOT_FOUND, b"unknown service"));
```

**Don't**

```rattle
// Accepted by the build. A reader has to know the list by heart.
return Err((5, b"unknown service"));
```

**Sources.** [gRPC, status codes](https://github.com/grpc/grpc/blob/master/doc/statuscodes.md)
[[58]](../SOURCES.md#ref-58); [google.rpc,
`code.proto`](https://github.com/googleapis/googleapis/blob/53f74ec4ed5e9398c6cf5d46bf1ce9f604a59d13/google/rpc/code.proto#L29)
[[63]](../SOURCES.md#ref-63); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: [gRPC guides, Status
codes](https://grpc.io/docs/guides/status-codes/#the-full-list-of-status-codes) [[59]](../SOURCES.md#ref-59).

<a id="seg-grpc-details"></a>
### SEG-GRPC-DETAILS: Send a reason that a program can read

**should** · check: review · standing: plan

An error that a client may want to handle carries a `google.rpc.ErrorInfo`: a fixed `reason`, the `domain` that it
belongs to, and the values as `metadata`. The rule for reasons is
[SEG-ARG-ERROR-REASON](arguments.md#seg-arg-error-reason). Send at most one detail of each type, and another type only
where it fits.

| Detail | When |
|---|---|
| `BadRequest` | INVALID_ARGUMENT: every wrong field at once, by its path |
| `PreconditionFailure` | FAILED_PRECONDITION: what has to be put right first |
| `QuotaFailure` | RESOURCE_EXHAUSTED: which limit was met |
| `RetryInfo` | UNAVAILABLE, or a limit that soon passes: how long to wait |
| `ResourceInfo` | NOT_FOUND, ALREADY_EXISTS: which thing it is about |
| `RequestInfo`, `Help`, `LocalizedMessage` | Any error: a number to quote, a page that helps, a text for the end user |

**Why.** The code is coarse and the words may change, so neither is enough for a program that has to decide. The
details are messages in a `google.rpc.Status`, which goes into the trailer `grpc-status-details-bin` in base64, with
the same code as `grpc-status`. All ten types of `error_details.proto` have generated code in
[`google_rpc_error_details_pb`](https://segments.rs/s/google_rpc_error_details_pb), and the status in
[`google_rpc_status_pb`](https://segments.rs/s/google_rpc_status_pb). `grpc_call` gives a client the details, and
drops them if their code is another one. No server here sends any yet, and `grpc::trailers` has no place for them, so
a server adds the header with `hpack::encode`.

**Do**

```rattle
/// The detail that names an error for programs.
pub fn info(reason: &[u8], domain: &[u8]) -> Result<Vec<u8>, Refusal> {
    let mut budget = 4096;
    let mut info = ErrorInfo::new();
    info.reason = protobuf::heap::copy_of(reason, &mut budget)?;
    info.domain = protobuf::heap::copy_of(domain, &mut budget)?;
    match info.to_vec() {
        Some(bytes) => Ok(bytes),
        None => Err(Refusal::NoMemory),
    }
}
```

`DebugInfo` holds a stack trace, so never send it to a stranger:
[SEC-ERROR-TELLS-LITTLE](../guide/17-security.md#sec-error-tells-little).

**Sources.** Google AIPs ([AIP-193: ErrorInfo](https://google.aip.dev/193#errorinfo), [AIP-193:
Status.details](https://google.aip.dev/193#statusdetails)) [[61]](../SOURCES.md#ref-61); [google.rpc,
`error_details.proto`](https://github.com/googleapis/googleapis/blob/53f74ec4ed5e9398c6cf5d46bf1ce9f604a59d13/google/rpc/error_details.proto#L51)
[[63]](../SOURCES.md#ref-63); [gRPC, PROTOCOL-HTTP2:
Responses](https://github.com/grpc/grpc/blob/master/doc/PROTOCOL-HTTP2.md#responses) [[58]](../SOURCES.md#ref-58).
Also in: [gRPC guides, Richer error model](https://grpc.io/docs/guides/error/#richer-error-model)
[[59]](../SOURCES.md#ref-59).

<a id="seg-grpc-message"></a>
### SEG-GRPC-MESSAGE: Say what is wrong in a few words for a developer

**should** · check: review · standing: practice

`grpc-message` is a short text for the developer of the client: what is wrong, in lower case and without a period. It
holds no secret, no path of the server and nothing of another caller. A client never decides by it, and never fails a
call because it is badly encoded.

**Why.** Everybody who can call the service can read it, and it ends up in logs. On the wire it is percent-encoded:
spaces and visible ASCII stay as they are, but for `%`, and every other byte becomes `%` and two digits.
`grpc::trailers` does that, and cuts the words at 300 bytes. `grpc_call` leaves a broken escape as it stands. That is
an exception to [SEC-REFUSE](../guide/17-security.md#sec-refuse), since an error must not get lost over the text that
explains it.

**Do**

```rattle
Err((grpc::INVALID_ARGUMENT, b"malformed StatusRequest"))
```

**Don't**

```text
INTERNAL: Error! can't open /srv/tills/7.db
```

**Exceptions.** A client that shows the text makes it visible first: [SEG-CLI-VISIBLE](programs.md#seg-cli-visible).

**Sources.** [gRPC, PROTOCOL-HTTP2:
Responses](https://github.com/grpc/grpc/blob/master/doc/PROTOCOL-HTTP2.md#responses) [[58]](../SOURCES.md#ref-58);
[Google AIPs, AIP-193: Guidance](https://google.aip.dev/193#guidance) [[61]](../SOURCES.md#ref-61); segments-rs
practice [[8]](../SOURCES.md#ref-8). See also [SEG-CLI-COMPLAIN](programs.md#seg-cli-complain).

<a id="seg-grpc-rights-first"></a>
### SEG-GRPC-RIGHTS-FIRST: Check the right before you look for the thing

**must** · check: review · standing: plan

A server first asks whether the caller may do this, and only then whether the thing is there. A caller who may not
gets PERMISSION_DENIED, with the same words, whether it is there or not.

**Why.** If a stranger gets NOT_FOUND for one name and PERMISSION_DENIED for another, the server has said which names
exist. gRPC's own document also allows NOT_FOUND for both, when a whole group of users is shut out. The guide takes
the AIPs' one answer, since a caller who is told of a missing right can ask for it. No service here has rights for
single things yet: one lets in whoever has the right certificate, and the others are open.

**Do**

```text
1. Who is it?          no: UNAUTHENTICATED
2. May they do this?   no: PERMISSION_DENIED
3. Is it there?        no: NOT_FOUND
```

**Sources.** [Google AIPs, AIP-193: Permission Denied](https://google.aip.dev/193#permission-denied)
[[61]](../SOURCES.md#ref-61). Also in: [gRPC, status
codes](https://github.com/grpc/grpc/blob/e460b7c8eacfbc42b2e66590c75aba57dd925d5a/doc/statuscodes.md?plain=1#L13)
[[58]](../SOURCES.md#ref-58).

## Answering a call

<a id="seg-grpc-handler"></a>
### SEG-GRPC-HANDLER: Write a handler as a function from a message to a message

**should** · check: review · standing: practice

A handler takes the message's bytes and what it needs to know, and returns `Result<Vec<u8>, (u32, &'static [u8])>`:
the answer, or a code and words. It writes nothing to the connection. Where it can, it is pure: clocks, counts and
files are read before it and passed in.

**Why.** Such a function can have a contract, and be tested without a server or a network. The program around it turns
each result into frames in one place, so no handler can forget the status. The two handlers of `rattle_web_tls` have
this shape, with a `bool` beside the message that says whether the stream stays open. The third service there,
reflection, answers message by message with a function of the same kind. `rexec_node` passes the question on to
another process.

**Do**

```rattle
pub fn get(method: usize, request: &[u8], calls: u64) -> Result<Vec<u8>, (u32, &'static [u8])>
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). See also
[EFF-DECIDE-THEN-ACT](../guide/15-effects.md#eff-decide-then-act), [SEG-CLI-DECIDE](programs.md#seg-cli-decide).

<a id="seg-grpc-handler-limit"></a>
### SEG-GRPC-HANDLER-LIMIT: Keep a handler inside the program's limit

**must** · check: build · standing: practice

A handler that acts carries the server's `limited_to` with `specs.allowed`, and a pure one needs no clause. It
allocates only with `try_` methods, and says RESOURCE_EXHAUSTED if there is no memory. A new system call for a handler
is a decision for the owner: [SEG-CLI-WIDER-ASK](programs.md#seg-cli-wider-ask).

**Why.** The whole server is one proof, so the build refuses a handler that opens a socket or starts a program if the
list hasn't that call. `rattle_web_tls` may read, open files, write to its connection and its log, read the clocks and
ask for random bytes. A server that ends when memory runs out takes the connection's other calls with it. One thread
serves a connection there, so a slow handler holds up those too.

**Do**

```rattle
fn health(method: usize, request: &[u8]) -> Result<(Vec<u8>, bool), (u32, &'static [u8])>
    spec { λ run. limited_to (λ _ _ _. specs.allowed) this-clauses run }
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). See also
[EFF-LIMIT-ON-MAIN](../guide/15-effects.md#eff-limit-on-main), [MEM-TRY-ALLOC](../guide/11-memory.md#mem-try-alloc).

<a id="seg-grpc-trailers"></a>
### SEG-GRPC-TRAILERS: End every answer with a status, over HTTP 200

**must** · check: review · standing: practice

Each answer to a gRPC call has the HTTP status 200 and ends with `grpc-status`, also for OK. After messages it stands
in trailers that end the stream. An error before the first message is one header block, with the status in it, that
ends the stream.

**Why.** A client goes by `grpc-status` alone. One without it counts as an error, however good the message was. The
short form for an early error also tells a client that nothing of an answer had begun, which is what lets it try
again.

**Do**

```rattle
// Before anything was sent:
grpc::trailers_only(&mut block, code, words)
// After the messages:
grpc::trailers(&mut block, grpc::OK, b"")
```

**Sources.** [gRPC, PROTOCOL-HTTP2:
Responses](https://github.com/grpc/grpc/blob/master/doc/PROTOCOL-HTTP2.md#responses) [[58]](../SOURCES.md#ref-58);
[gRFCs, A6: When Retries are
Valid](https://github.com/grpc/proposal/blob/master/A6-client-retries.md#when-retries-are-valid)
[[62]](../SOURCES.md#ref-62); segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="seg-grpc-refusals"></a>
### SEG-GRPC-REFUSALS: Refuse a wrong request with the code that gRPC lays down

**must** · check: review · standing: decision

A server answers what it can't take by this table, before a handler does any work.

| The request | The answer |
|---|---|
| `content-type` isn't `application/grpc`, alone or with `+` or `;` after it | HTTP 415, or the site's own answer if the port serves files too |
| The HTTP method isn't POST | HTTP 405 |
| No such service or method | UNIMPLEMENTED |
| `grpc-encoding` that the server doesn't take | UNIMPLEMENTED, with `grpc-accept-encoding` |
| No message or more than one, where the method takes one | UNIMPLEMENTED |
| Compressed flag without a `grpc-encoding`, or a broken prefix | INTERNAL |
| `grpc-timeout` that can't be read | INTERNAL |
| Message longer than the limit, or no memory | RESOURCE_EXHAUSTED |
| Message that doesn't decode | INVALID_ARGUMENT |

**Why.** Clients are written against these answers. A plain HTTP client would take a 200 for success, which is why a
wrong `content-type` gets 415 and never a gRPC status. An unknown method is not a 404: that is what a proxy says.
gRPC's documents don't say what to answer to another HTTP method or a broken timeout, so those two are the project's.
For a message that doesn't decode they have INTERNAL, made by the library. Every handler here says INVALID_ARGUMENT,
and the guide keeps that: the caller sent it, and INTERNAL would send the server's owner to look for a fault. For the
wrong number of messages the code has INTERNAL so far, and the guide takes the documents' UNIMPLEMENTED.

**Do**

```rattle
0 => Err(grpc::trailers_only(out, grpc::UNIMPLEMENTED, b"unknown method")),
```

**Sources.** gRPC ([PROTOCOL-HTTP2:
Requests](https://github.com/grpc/grpc/blob/master/doc/PROTOCOL-HTTP2.md#requests), [status codes: which a library
makes](https://github.com/grpc/grpc/blob/e460b7c8eacfbc42b2e66590c75aba57dd925d5a/doc/statuscodes.md?plain=1#L43),
[compression](https://github.com/grpc/grpc/blob/master/doc/compression.md#test-cases), [interoperability
tests](https://github.com/grpc/grpc/blob/master/doc/interop-test-descriptions.md#unimplemented_method))
[[58]](../SOURCES.md#ref-58); segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="seg-grpc-server-deadline"></a>
### SEG-GRPC-SERVER-DEADLINE: Stop work when the caller's time is up

**should** · check: review · standing: decision

A server counts `grpc-timeout` from the moment when the request's headers came. It looks at the clock before the
handler starts, and a long handler looks again between its steps. When the time is up, it stops, starts nothing new
and answers DEADLINE_EXCEEDED. Without the header there is no deadline, and the server's own limits hold.

**Why.** Nobody waits for the answer any more, so the rest of the work is only load. `grpc::check` gives the time in
milliseconds, 0 for none. One of the two servers looks at it, when the request is all there and at each message of a
stream. The other doesn't. Nothing can stop a handler from outside, since it runs on the connection's one thread.

**Do**

```rattle
let deadline = if call.timeout_ms == 0 {
    0
} else {
    monotonic_ms().saturating_add(call.timeout_ms)
};
```

**Sources.** [gRPC guides, Deadlines on the Server](https://grpc.io/docs/guides/deadlines/#deadlines-on-the-server)
[[59]](../SOURCES.md#ref-59); [gRPC, PROTOCOL-HTTP2:
Requests](https://github.com/grpc/grpc/blob/master/doc/PROTOCOL-HTTP2.md#requests) [[58]](../SOURCES.md#ref-58);
segments-rs practice [[8]](../SOURCES.md#ref-8).

## Metadata, sizes and compression

<a id="seg-grpc-metadata"></a>
### SEG-GRPC-METADATA: Name metadata in lower case, and end a binary one with `-bin`

**must** · check: review · standing: practice

A name of metadata has lower-case letters, digits, `_`, `-` and `.`. A value is visible ASCII and spaces. For any
other bytes, the name ends with `-bin` and the value is base64. Names that start with `grpc-` belong to gRPC. What a
method needs to do its work goes into its request and not into metadata.

**Why.** These are header fields of HTTP, and other bytes don't survive the way. `grpc_call::check` refuses what may
not be sent, gRPC's and HTTP's own names too, and says why; `call` itself only says false. It is proved that a value
which `check` takes holds only such characters. A token is metadata too: set `is_secret`, so that no proxy keeps it
for compression, and send it only over TLS. A server that gets an odd value it doesn't need goes on with the call.

**Do**

```rattle
pub struct Metadata<'a> {
    /// In any case: it is sent in lower case.
    pub name: &'a [u8],
    /// For a name that ends with `-bin`, the value in base64.
    pub value: &'a [u8],
    /// No proxy may keep it to compress headers with (RFC 7541 section 7.1.3).
    pub is_secret: bool,
}
```

**Sources.** [gRPC, PROTOCOL-HTTP2: Requests](https://github.com/grpc/grpc/blob/master/doc/PROTOCOL-HTTP2.md#requests)
[[58]](../SOURCES.md#ref-58); gRPC guides ([Metadata](https://grpc.io/docs/guides/metadata/#be-aware), [Supported auth
mechanisms](https://grpc.io/docs/guides/auth/#supported-auth-mechanisms)) [[59]](../SOURCES.md#ref-59); segments-rs
practice [[8]](../SOURCES.md#ref-8). See also [SEC-SECRET-NO-WAY-OUT](../guide/17-security.md#sec-secret-no-way-out).

<a id="seg-grpc-prefix"></a>
### SEG-GRPC-PREFIX: Check a message's length before you make room for it

**must** · check: review · standing: practice

Five bytes stand before each message: a flag, and the length in four bytes. Compare the length with your limit before
you allocate or collect anything, and end the call with RESOURCE_EXHAUSTED if it is over. Limit what you collect of a
body as it arrives, too.

**Why.** The length can say 4 GiB, and it is the other side that writes it. `grpc::next_message` gives `TooLong` over
4 MiB, and a `Channel` takes the limit when it is made. `http2_server` gives the client its window back at once, so a
program that keeps all that comes would grow without end. The frames of HTTP/2 say nothing of where a message ends: a
prefix can be cut in two, and one frame can hold several messages.

**Do**

```rattle
match grpc::next_message(body, at) {
    grpc::Next::Message(start, end, is_compressed) => ..
    grpc::Next::More => ..
    grpc::Next::TooLong => ..
    grpc::Next::Malformed => ..
}
```

**Sources.** gRPC ([PROTOCOL-HTTP2: Data
Frames](https://github.com/grpc/grpc/blob/master/doc/PROTOCOL-HTTP2.md#data-frames), [status codes: message over the
limit](https://github.com/grpc/grpc/blob/e460b7c8eacfbc42b2e66590c75aba57dd925d5a/doc/statuscodes.md?plain=1#L64))
[[58]](../SOURCES.md#ref-58); segments-rs practice [[8]](../SOURCES.md#ref-8). See also
[MEM-BOUND-BEFORE-ALLOC](../guide/11-memory.md#mem-bound-before-alloc),
[ERR-NEED-MORE](../guide/07-errors.md#err-need-more),
[SEC-LIMIT-EVERYTHING](../guide/17-security.md#sec-limit-everything).

<a id="seg-grpc-small"></a>
### SEG-GRPC-SMALL: Keep every message well under 4 MiB

**should** · check: review · standing: decision

No request and no answer comes near 4 MiB. Page a list, and send a large file in pieces, each a call of its own that
says where the piece belongs. The service says its limit in the comment of the method.

**Why.** The usual libraries, in C++, Python, Go and Java, refuse a longer message unless somebody has changed their
setting. So a service whose answers grow past it works in its own tests and fails for its users. A message is also
held in memory whole, on both sides. `rattle_web_tls` takes 4 MiB at most, and `rexec_node` 64 KiB, with programs sent
in pieces.

**Do**

```proto
message PutRequest {
  // The SHA-256 of the whole program, and its size.
  bytes program = 1;
  uint64 size = 2;
  // Where in it the piece belongs.
  uint64 at = 3;
  bytes piece = 4;
}
```

**Sources.** [gRPC, default limits in
`channel_arg_names.h`](https://github.com/grpc/grpc/blob/e460b7c8eacfbc42b2e66590c75aba57dd925d5a/include/grpc/impl/channel_arg_names.h#L40)
[[58]](../SOURCES.md#ref-58); segments-rs practice [[8]](../SOURCES.md#ref-8). See also
[SEG-GRPC-PAGES](#seg-grpc-pages).

<a id="seg-grpc-compression"></a>
### SEG-GRPC-COMPRESSION: Send messages as they are

**should** · check: review · standing: practice

Messages aren't compressed. A server answers a call with another `grpc-encoding` than `identity` with UNIMPLEMENTED,
and says in `grpc-accept-encoding` what it takes. A client offers `identity` alone, and ends a call whose answer is
compressed with INTERNAL.

**Why.** gRPC compresses nothing unless it is told to, so every client works with this. Compression would add a
decompressor to what strangers can reach, and a small message that unpacks to a huge one. Where a secret and text from
a stranger stand in one message, its compressed length can give the secret away. If a service needs it some day, count
what comes out: [SEC-COUNT-WHAT-COMES-OUT](../guide/17-security.md#sec-count-what-comes-out).

**Do**

```rattle
// These words add `grpc-accept-encoding: identity` to the block.
grpc::trailers_only(&mut block, grpc::UNIMPLEMENTED, b"grpc-encoding")
```

**Sources.** gRPC ([compression: Asymmetry Between
Peers](https://github.com/grpc/grpc/blob/master/doc/compression.md#compression-method-asymmetry-between-peers),
[compression: Specific
Disabling](https://github.com/grpc/grpc/blob/master/doc/compression.md#specific-disabling-of-compression))
[[58]](../SOURCES.md#ref-58); segments-rs practice [[8]](../SOURCES.md#ref-8).

## Running a server

<a id="seg-grpc-health"></a>
### SEG-GRPC-HEALTH: Answer the health check for every service, and for the server

**must** · check: review · standing: decision

A server has `grpc.health.v1.Health`. `Check` has an answer for each service that the server has, and for the empty
name, which is the server as a whole. Any other name is NOT_FOUND. `Watch` sends the state at once and at each change,
stays open for a name that it doesn't know, and says SERVICE_UNKNOWN there. A state says whether the service can do
its work, and not only that the process runs.

**Why.** Whoever watches a server or shares out its load asks by the full name of a service, and takes NOT_FOUND for a
server that doesn't have it. `Check` and `Watch` differ on purpose, and that is easy to get wrong. The crate
`health_pb` has the messages. Take the list of names from the same place as [reflection](#seg-grpc-reflection) and the
[status service](#seg-grpc-status-service), since nothing checks that three lists agree.

**Do**

```rattle
pub fn check(request: &[u8], service: &[u8], is_up: bool) -> Result<Option<Vec<u8>>, Refusal> {
    let asked = HealthCheckRequestView::parse(request)?.service();
    if !asked.is_empty() && asked != service {
        return Ok(None);
    }
    let mut response = HealthCheckResponse::new();
    response.status = if is_up {
        health_pb::HealthCheckResponse_ServingStatus_SERVING
    } else {
        health_pb::HealthCheckResponse_ServingStatus_NOT_SERVING
    };
    match response.to_vec() {
        Some(message) => Ok(Some(message)),
        None => Err(Refusal::NoMemory),
    }
}
```

This is for a server with one service. The caller turns `None` into NOT_FOUND.

**Sources.** [gRPC, health checking: Service
Definition](https://github.com/grpc/grpc/blob/master/doc/health-checking.md#service-definition)
[[58]](../SOURCES.md#ref-58); [gRPC guides, The Server Side Health
Service](https://grpc.io/docs/guides/health-checking/#the-server-side-health-service) [[59]](../SOURCES.md#ref-59);
segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: [gRFCs, A17: API
Changes](https://github.com/grpc/proposal/blob/master/A17-client-side-health-checking.md#api-changes)
[[62]](../SOURCES.md#ref-62).

<a id="seg-grpc-reflection"></a>
### SEG-GRPC-REFLECTION: Serve reflection, and show only what strangers may know

**should** · check: review · standing: practice

A public server has reflection, as `grpc.reflection.v1` and, for older tools, `v1alpha`. It is given the files that
may be seen, one by one: those of the public services, and all that these import. A service that not everybody should
know of is left out of the list, and is protected by who may call it, too.

**Why.** With reflection, a tool needs no `.proto` file, which is what makes the recipes above one line long. Whoever
can reach the server can read all that it shows: names, fields and the shape of messages. The crate `grpc_reflection`
shows only the files that it gets, so a new service stays unseen until its `descriptor()` is added. Leaving one out
hides it but keeps nobody from calling it. `rattle_web_tls` shows the four files that it serves.

**Do**

```rattle
let files = [health_pb::descriptor(), reflection_pb::descriptor()];
match grpc_reflection::answer(&files, request) {
    Ok(response) => Ok(response),
    Err(Fault::Malformed) => Err(grpc::INVALID_ARGUMENT),
    Err(Fault::TooLong) | Err(Fault::NoMemory) => Err(grpc::RESOURCE_EXHAUSTED),
}
```

**Exceptions.** A server for a closed group, such as `rexec_node`, may go without.

**Sources.** gRPC guides ([Enabling Reflection on a gRPC
Server](https://grpc.io/docs/guides/reflection/#enabling-reflection-on-a-grpc-server), [Reflection:
Tips](https://grpc.io/docs/guides/reflection/#tips)) [[59]](../SOURCES.md#ref-59); [gRFCs, A15:
Implementation](https://github.com/grpc/proposal/blob/master/A15-promote-reflection.md#implementation)
[[62]](../SOURCES.md#ref-62); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: [gRPC, server
reflection](https://github.com/grpc/grpc/blob/master/doc/server-reflection.md#method-reflection)
[[58]](../SOURCES.md#ref-58).

<a id="seg-grpc-status-service"></a>
### SEG-GRPC-STATUS-SERVICE: Say only true and harmless things in `re.qed.status.v1.Status`

**should** · check: review · standing: decision

`re.qed.status.v1.Status/Get` says what the server is, how long the host has run, how this connection stands, and
which services there are. Each field is read from the program's state when the call comes, and none is a fixed text that can
stop being true. It says nothing of other connections.

**Why.** Health says yes or no, and this says what one is talking to, which is the first question when something is
odd. A stranger can call it, so it holds only what a stranger may know. A field that repeats what the code said last
year misleads exactly when it is needed.

**Do**

```proto
message StatusResponse {
  string software = 1;              // "segments-rs"
  int64 now_unix_ms = 2;            // the server's clock
  uint64 host_uptime_s = 3;         // since the host booted
}
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). See also
[SEC-ERROR-TELLS-LITTLE](../guide/17-security.md#sec-error-tells-little).

<a id="seg-grpc-shutdown"></a>
### SEG-GRPC-SHUTDOWN: Take no new calls, let the running ones end, then close

**should** · check: review · standing: decision

A server that is to stop first says NOT_SERVING to those who watch its health, and sends GOAWAY. Calls that it has
taken go on to their end, up to a fixed time. Then it closes. Send GOAWAY twice, first with the highest stream number
and then with the last one taken.

**Why.** GOAWAY tells a client which calls were taken, so it repeats the others elsewhere without a doubt. Without a
time limit one open `Watch` keeps the server up forever. The first GOAWAY gives calls that are on their way the time
to arrive.

What the servers do today is less. Each connection has a process of its own, so the listener can stop or change while
the running connections go on. In `rattle_web_tls`, a connection that was quiet for 30 seconds, or for 5 minutes with
a `Watch` open, gets one GOAWAY and is closed, after what the client still sends was read for up to a second. Health
never says NOT_SERVING.

**Do**

```rattle
if let Some(w) = h2.send_goaway(&mut frame) {
    send(tls, &frame[..w], out);
}
```

**Sources.** [gRPC guides, How to do Graceful Server
Shutdown](https://grpc.io/docs/guides/server-graceful-stop/#how-to-do-graceful-server-shutdown)
[[59]](../SOURCES.md#ref-59); [gRPC, PROTOCOL-HTTP2: GOAWAY
Frame](https://github.com/grpc/grpc/blob/master/doc/PROTOCOL-HTTP2.md#goaway-frame) [[58]](../SOURCES.md#ref-58);
[gRFCs, A9: Proposal](https://github.com/grpc/proposal/blob/master/A9-server-side-conn-mgt.md#proposal)
[[62]](../SOURCES.md#ref-62); segments-rs practice [[8]](../SOURCES.md#ref-8).

## Transport

<a id="seg-grpc-tls"></a>
### SEG-GRPC-TLS: Call over TLS

**must** · check: review · standing: practice

A call to another machine goes over TLS, with the server's certificate checked, and with `h2` offered in the
handshake. Plain `grpc://` is for a server on the same machine. No token goes over a connection without TLS.

**Why.** Metadata carries tokens, and whoever reads one can use it. TLS is also where the two sides agree on HTTP/2:
the client offers `h2`, and has to stop if the server doesn't choose it. Both servers here speak only TLS, one of them
with certificates on both sides.

**Do**

```text
logios_both call grpcs://HOST/shop.Till/Open
logios_both call grpc://localhost:50051/shop.Till/Open
```

**Sources.** [gRPC, PROTOCOL-HTTP2: Security](https://github.com/grpc/grpc/blob/master/doc/PROTOCOL-HTTP2.md#security)
[[58]](../SOURCES.md#ref-58); [gRPC guides, Supported auth
mechanisms](https://grpc.io/docs/guides/auth/#supported-auth-mechanisms) [[59]](../SOURCES.md#ref-59); segments-rs
practice [[8]](../SOURCES.md#ref-8). See also [SEC-SAFE-DEFAULTS](../guide/17-security.md#sec-safe-defaults).

<a id="seg-grpc-one-connection"></a>
### SEG-GRPC-ONE-CONNECTION: Use one connection for many calls

**should** · check: review · standing: practice

A program keeps its connection and makes one call after another on it. It connects again when the server says goodbye,
or after UNAVAILABLE, with the growing waits of [SEG-GRPC-RETRY](#seg-grpc-retry).

**Why.** A TLS handshake costs more than most calls. A `Channel` takes the next call once the last has ended, and
`is_free` says whether it does. It has one call at a time, so a program that needs several at once opens several
connections, up to a fixed number. `rattle_web_tls` takes 16 calls at once on a connection and 10,000 in all, and then
the client has to connect anew.

**Do**

```rattle
if !channel.is_free() {
    // The server takes no more here: connect again.
}
```

**Sources.** [gRPC guides, Performance: General](https://grpc.io/docs/guides/performance/#general)
[[59]](../SOURCES.md#ref-59); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: [gRPC, connection
backoff](https://github.com/grpc/grpc/blob/master/doc/connection-backoff.md#proposed-backoff-algorithm)
[[58]](../SOURCES.md#ref-58).

<a id="seg-grpc-http3"></a>
### SEG-GRPC-HTTP3: Over HTTP/3, never reset a stream that is finished

**must** · check: review · standing: plan

gRPC over HTTP/3 has the same headers, trailers and prefix as over HTTP/2. A server resets a stream only if its answer
isn't complete. The codes of a reset are HTTP/3's own, such as `H3_REQUEST_CANCELLED`.

**Why.** In QUIC a reset can overtake what was sent before it, and then the client loses an answer that was whole.
Over HTTP/2 one TCP connection keeps the order. HTTP/3 also has no PING of its own. The project's HTTP/3 server,
`rattle_web_h3`, has no gRPC yet. So a name whose pages call gRPC-Web doesn't offer HTTP/3 to browsers: they would
move there, and the calls would fail.

**Sources.** gRFCs ([G2: Exceeding
deadlines](https://github.com/grpc/proposal/blob/master/G2-http3-protocol.md#exceeding-deadlines), [G2: HTTP
semantics](https://github.com/grpc/proposal/blob/master/G2-http3-protocol.md#http-semantics), [G2:
Errors](https://github.com/grpc/proposal/blob/master/G2-http3-protocol.md#errors)) [[62]](../SOURCES.md#ref-62);
segments-rs practice [[8]](../SOURCES.md#ref-8).

<a id="seg-grpc-web"></a>
### SEG-GRPC-WEB: Give browsers the same handlers, and know what they can't do

**should** · check: review · standing: practice

gRPC-Web goes through the same routes, limits and handlers as gRPC, and only the form of the body differs. A method
that a page needs doesn't stream from the client. Pages of another origin can't call, unless the owner decides so and
the server then names those origins one by one.

**Why.** Two paths to one method would soon differ in what they check. A page has no stream to the server, so a call
to reflection from there is UNIMPLEMENTED. `rattle_web_tls` sends none of the headers that open a service to other
sites, and without them a browser keeps their pages out. It takes gRPC-Web over HTTP/2 only, in both forms, binary and
base64.

**Do**

```rattle
match grpc_web::check(headers) {
    Checked::Call(form, call) => Some((form, call)),
    _ => None,
}
```

**Sources.** [gRPC, PROTOCOL-WEB: Protocol differences vs gRPC over
HTTP2](https://github.com/grpc/grpc/blob/master/doc/PROTOCOL-WEB.md#protocol-differences-vs-grpc-over-http2)
[[58]](../SOURCES.md#ref-58); segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: [Google AIPs, AIP-127:
Guidance](https://google.aip.dev/127#guidance) [[61]](../SOURCES.md#ref-61).

## Testing

<a id="seg-grpc-tests"></a>
### SEG-GRPC-TESTS: Test against another implementation

**must** · check: review · standing: practice

A client is tested against a server that somebody else wrote, and a server against such a client, each run as a
program of its own. The tests cover each refusal of [SEG-GRPC-REFUSALS](#seg-grpc-refusals), a deadline that passes, a
message that is too long, and bytes that come one at a time.

**Why.** Two sides by one author agree on the same mistake. The proofs say that the crates don't crash, and nothing
about whether the bytes are gRPC. Here the server is called by Go's HTTP/2 client, grpcurl, curl and headless Chrome,
and its HTTP/2 passes h2spec, 146 tests of 146. The client calls grpc-go's own server and one on Go's HTTP/2. Expected
bytes in unit tests are worked out from the documents, or come from `protoc` and Python.

**Do**

```sh
bazel test //grpc:grpc_test //grpc/call:grpc_call_test
tools/grpc/live.sh
tools/logios/live/grpc.sh
```

**Sources.** segments-rs practice [[8]](../SOURCES.md#ref-8). Also in: gRPC ([interoperability
tests](https://github.com/grpc/grpc/blob/master/doc/interop-test-descriptions.md#timeout_on_sleeping_server), [HTTP/2
interoperability tests](https://github.com/grpc/grpc/blob/master/doc/http2-interop-test-descriptions.md#test-cases))
[[58]](../SOURCES.md#ref-58). See also [TEST-INDEPENDENT-VALUES](../guide/16-tests.md#test-independent-values),
[TEST-REFUSALS](../guide/16-tests.md#test-refusals).

## What is proved, and what isn't

"Safe" stands for this: for any input the code ends, never panics, and reads and writes nothing out of bounds.

| Part | Proved | Tested | Neither |
|---|---|---|---|
| HTTP/2 framing (`http2_server`, `http2_client`, `hpack`) | Safe. A client never sends more than the server's windows allow | Against Go, curl and h2spec, 146 of 146. That each limit is enforced | |
| gRPC framing (`grpc`) | Safe. What is written fits its buffer | By the protocol's rules, and live with Go and grpcurl | |
| The client (`grpc_call`) | Safe. Metadata that `check` takes is visible ASCII and spaces | By bytes worked out from the documents, and live against Go's HTTP/2 and grpc-go | |
| Status mapping (`of_http`, `of_reset`) | Safe | That each code is the documents' | |
| Reflection (`grpc_reflection`) | Safe | 117 questions, whose answers Go's protobuf module gave; grpcurl by hand | |
| gRPC-Web (`grpc_web`) | Safe. What is written fits its buffer | Against Python's base64, and live with curl and Chrome | With the client libraries for gRPC-Web |
| What a server may do (`rattle_web_tls`) | It makes only the system calls on its list, and reads only its own connection and files | | |
| What an answer means | | Each service's answers, in part | That a handler gives the right answer, as a theorem |

## Read more

| For | Open |
|---|---|
| Every header, the prefix, trailers and resets | [gRPC over HTTP/2](https://github.com/grpc/grpc/blob/master/doc/PROTOCOL-HTTP2.md) |
| What each code means, and which ones a library makes | [Status codes](https://github.com/grpc/grpc/blob/master/doc/statuscodes.md) |
| Deadlines, cancellation, retries, metadata, one page each | [The guides of grpc.io](https://grpc.io/docs/guides/) |
| The four kinds of call, and how one ends | [Core concepts](https://grpc.io/docs/what-is-grpc/core-concepts/) |
| Retries and their policy in full | [gRFC A6](https://github.com/grpc/proposal/blob/master/A6-client-retries.md) |
| gRPC over HTTP/3 | [gRFC G2](https://github.com/grpc/proposal/blob/master/G2-http3-protocol.md) |
| Which methods a service should have | [AIP-130](https://google.aip.dev/130), and [AIP-131](https://google.aip.dev/131) to [AIP-136](https://google.aip.dev/136) for each kind |
| Paging | [AIP-158](https://google.aip.dev/158) |
| What may change in a published service | [AIP-180](https://google.aip.dev/180) |
| Errors, their reasons and details | [AIP-193](https://google.aip.dev/193), and [`error_details.proto`](https://github.com/googleapis/googleapis/blob/master/google/rpc/error_details.proto) |
| Health checking | [Its protocol](https://github.com/grpc/grpc/blob/master/doc/health-checking.md) |
| gRPC-Web on the wire, and what its usual client can't do | [PROTOCOL-WEB](https://github.com/grpc/grpc/blob/master/doc/PROTOCOL-WEB.md), and [the README of grpc-web](https://github.com/grpc/grpc-web) |
| Messages, fields and generated code | [Protocol Buffers](protobuf.md) |
