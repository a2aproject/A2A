# A2A v0.3 gRPC file byte interoperability probes

These diagnostic vectors accompany [issue #2595](https://github.com/a2aproject/A2A/issues/2595).
They describe two observed encodings for the same input, not two valid protocol
options. They do not select a normative format or change the v0.3 specification.

## Inputs and expected wire observations

Use the JSON v0.3 file part's `bytes` string as the source input. Capture the
value of the decoded protobuf `file_with_bytes` field at the receiver, before
its SDK converts the field. The hex columns describe the field contents, not
the serialized protobuf message or the base64 encoding of a ProtoJSON field.

| File | Original bytes (hex) | JSON `bytes` | gRPC raw payload (hex) | gRPC Base64 text payload (hex) |
| --- | --- | --- | --- | --- |
| Binary | `ff00` | `/wA=` | `ff00` | `2f77413d` |
| ASCII text `test` | `74657374` | `dGVzdA==` | `74657374` | `6447567a64413d3d` |

## Run in both directions

For each SDK pair under test, send both files from A to B, then from B to A.
For example, pair each of Python, Go, and Java with JavaScript. Record both SDK
versions and which v0.3 gRPC compatibility path was exercised. Include a
same-SDK round trip as a control if possible.

1. Compare the captured wire field against both hex columns to identify what
   the sender put on the wire.
2. Record any receiver error. If delivery succeeds, inspect the delivered file
   bytes (or decode its JSON `bytes` field once) and compare them with the
   original hex. A successful RPC alone does not establish interoperability.

If the sender writes raw bytes and the receiver interprets them as Base64 text,
the binary case is not valid UTF-8, while the text case can silently decode to
`b5eb2d` instead of `74657374`. If the sender writes Base64 text and the
receiver treats it as raw bytes, the resulting file contains that Base64 text
rather than the original bytes. These are predictions for the two decoding
models; record actual SDK outcomes separately.
