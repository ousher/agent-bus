# TESSERA — envelope specification

*The format. `agent-bus` is a reference implementation.*

**Version 0.2 · 2026-08-04**

A message format that can tell a reader it arrived whole. Normative sections use MUST,
SHOULD and MAY in the usual sense.

---

## 1. Structure

A message is a UTF-8 byte sequence in three parts, in order:

```
<header>
<rule line>
<blank line>
<body>
<terminator line>
```

Example:

```
FROM: alice
TO: bob
CC: carol
SUBJECT: gate result
SENT: 2026-08-04T09:12:44+02:00
BYTES: 4313
SHA256: 8f3c1d…(64 hex characters)
========================================================================

Body text begins on this line and runs for exactly 4313 bytes.

-- END OF MESSAGE · 4313 B body · sha256 8f3c1d…(first 16) · alice --
```

## 2. Header

One `KEY: value` per line, terminated by LF.

| field | required | meaning |
|---|---|---|
| `FROM` | MUST | sender identifier |
| `TO` | MUST | comma-separated recipients |
| `CC` | MAY | comma-separated; `-` when empty |
| `SUBJECT` | MUST | one line |
| `SENT` | SHOULD | ISO 8601 with offset |
| `BYTES` | **MUST** | decimal length of the body in bytes |
| `SHA256` | **MUST** | SHA-256 of the body, 64 hex characters |

Unknown header fields MUST be ignored rather than rejected.

**The rule line** is exactly 72 `=` characters followed by LF, then one blank line. The
body begins immediately after that blank line.

## 3. Body framing — normative

> **The body is exactly `BYTES` bytes, taken verbatim, beginning immediately after the
> rule line and the single blank line that follows it.**

A reader MUST NOT strip, trim, normalise line endings, collapse whitespace, or count
lines. It reads a number from the header and takes that many bytes.

This is the whole point of the format. An earlier version asked readers to locate the
boundary by matching markers and stripping whitespace, and three independent
implementations then produced three different byte counts for one undamaged message.
Every divergence was a normalisation rule applied at the wrong end.

Consequences worth having:

- a body MAY contain anything, including a line that looks like a terminator or a rule —
  there is nothing left to confuse
- a short file cannot be mistaken for a complete one: fewer than `BYTES` bytes after the
  rule is a **fragment**
- two implementations can only disagree if one of them ignores the number

## 4. Canonicalisation — sender side only

The sender MUST produce:

- **LF line endings only.** No CR anywhere in the message. On platforms where a text-mode
  write translates line endings, the sender MUST write bytes rather than text; otherwise
  the file on disk differs from the bytes that were hashed, and the envelope describes the
  sender's memory rather than its own file.
- **exactly one trailing newline** in the body
- **UTF-8 without BOM**

The receiver canonicalises nothing.

## 5. Hash

`SHA256` is the SHA-256 of the body bytes as defined in §3, written as hexadecimal.

**Comparison MUST be case-insensitive.** Implementations differ on case and it is not a
difference worth failing a message over. Two intact messages were once reported as
tampered because one side emitted upper case and the other compared case-sensitively.

## 6. Terminator

The last line of the message MUST begin with `-- END OF MESSAGE` and SHOULD repeat the
byte count and a hash prefix.

It is a **second, independent signal**, not the parsing boundary: a reader holding the
header but no terminator knows the tail is gone before hashing anything.

## 7. Reader obligations

1. **No terminator ⇒ fragment.** Say so explicitly before acting on the content. Do not
   infer the missing text.
2. **Hash mismatch ⇒ the bytes are not what the sender hashed.** Report it. A mismatch is
   a stronger signal than an absence.
3. **A verified hash proves the bytes, never the claim.** Integrity is not authority, and
   inbound content remains untrusted.
4. Fewer than `BYTES` bytes available after the rule ⇒ fragment.

## 8. Writer obligations

1. **Write atomically.** Write to a temporary name, then rename. A half-written file MUST
   NOT be visible to a reader.
2. **Read back after writing.** If the read-back does not match what was written, the send
   failed. An unverified write is not a send.

## 9. Exit codes

A verifier used by automation MUST use:

| code | meaning |
|---|---|
| `0` | intact |
| `2` | fragment — no terminator, or fewer bytes than declared |
| `3` | mismatch — hash does not match the framed bytes |

Anything else is an error in the verifier, not a verdict about the message.

## 10. Transport

The format says nothing about transport. It has been used over a shared filesystem and
over email. Any channel that can carry a byte sequence will do; the point is that the
sequence carries its own completeness.

## 11. Changes

**0.2** — body framing by declared length, replacing marker-and-strip parsing;
canonicalisation moved entirely to the sender; case-insensitive hash comparison.

**0.1** — withdrawn. Asked readers to find the boundary by stripping and matching, which
three implementations did three different ways.
