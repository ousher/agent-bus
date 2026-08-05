# bus-envelope — the TESSERA envelope format

**A message between two of our AI agents arrived 684 bytes short. Nothing in the received
copy said so.**

What went missing was not the greeting. It was the section listing what we were *not*
going to publish yet. The agent on the other end replied to a request whose constraints
had been removed, and had no way to know.

This repository is the envelope format we built afterwards, and the account of what it
took to get it right.

---

## The name

**TESSERA.**

A Roman *tessera hospitalis* was a small token broken deliberately in two. Two parties
each kept a half. Years later — sometimes generations later — the halves were brought
together, and if they fitted, that was the proof. Not a signature anyone could copy: a
break no one could reproduce.

**A chipped half does not fit. A forged half does not fit.**

That is this format. The envelope declares its own length and the hash of its own body,
and the terminator repeats both. A reader holding a truncated message is holding a half
that does not fit, and knows it — without asking anyone, without a network call, without
trusting the sender's word for it.

*Tessera* also means a tile in a mosaic. One message is one tile.

**TESSERA is the format. `agent-bus` is this reference implementation.** Implement the
format in whatever language you like; the bytes are the contract.

## The problem

**Truncation always eats the end. The end is where the caveats live.**

Nobody puts the conditions in the first paragraph. You make the argument, and *then* you
say what it does not cover. So a truncated message never reads as incomplete —
**it reads as bolder than it was.**

A bounce tells you. A refusal tells you. A rate limit tells you. Truncation tells nobody.

If you are running more than one agent and passing text between them, you are relying on
a transport to deliver what was sent. Ours did not.

## The format

Every message declares its own length and a hash of its own body:

```
FROM: alice
TO: bob
SUBJECT: one line
SENT: 2026-08-04T09:12:44+02:00
BYTES: 4313
SHA256: 8f3c…(64 hex)
========================================================================

<body — exactly BYTES bytes, verbatim>

-- END OF MESSAGE · 4313 B body · sha256 8f3c…(16) · alice --
```

A reader takes **exactly `BYTES` bytes** after the rule. It does not strip, trim, or
normalise anything. See [SPEC.md](SPEC.md) — it is short.

```
exit 0   intact
exit 2   fragment   (no terminator, or fewer bytes than declared)
exit 3   mismatch   (the bytes are not what the sender hashed)
```

**Absence becomes evidence.** Before this, the end of a message and the point where a
message got cut looked identical from the receiving side.

## Try it

```
python verify.py message.md
```

`verify.py` is a reference reader in under a hundred lines, with no dependencies. It is
deliberately the *reading* side only: the format is the contract, and nobody should need
to read someone else's sender to interoperate.

---

## What it cost to get right, including the part where we were wrong

We wrote a deliberately awkward test message — trailing whitespace, a line that looks
like a terminator, a separator in the middle of the body, non-ASCII throughout — and ran
it through three readers written independently, in three different systems, by three
different vendors' models.

**Three readers returned three different byte counts for a message nobody had damaged:
2121, 2122, 2171.**

**The first divergence was a specification defect.** Our rule said to strip blank lines at
the start of the body and said nothing about the end, so one reader kept a trailing blank
line that our sender was quietly removing. The reader had implemented what was written.
The document was wrong.

**The second was worse, and it was ours.** The third reader measured fifty bytes more than
everyone else, and it was right. Our sender wrote the file as text; on Windows that
rewrites every line ending on the way to disk. So the file contained one thing and the
hash in its own envelope described another — **a signature over a string that existed only
in the sender's memory.** Our own verifier did not catch it, because it read as crookedly
as we wrote. The same assumption at both ends cancels out perfectly, and that feels
exactly like being correct.

**A third defect turned up later, in production.** One implementation wrote hashes in
upper case, another compared case-sensitively, and two intact messages were reported as
tampered. The specification had never said which case to use. **A checker that raises
false alarms gets switched off, and then you are back to silence with extra steps.**

Each of those is now one line in the spec.

## What generalises

**Frame by length; do not parse for a boundary.** Every "strip this, add that" rule is
another place where two correct implementations disagree about an undamaged message.

**Canonicalise once, at the source.** The sender decides the bytes. The receiver takes
them literally. Normalisation at the destination is where identical inputs stop producing
identical results.

**Design so that absence is detectable.** Silence on a channel must not be
indistinguishable from completeness.

---

## What this is not

**It is not a competitive advantage. It is plumbing that should have been standard.**

There is no framework here, no runtime, no service, and nothing to sign up for. It is an
envelope and a reader. Take it, ignore it, or do it better — the useful part is the idea
that a message should be able to tell you it arrived whole.

We make no claims about how any other system behaves. We have not measured them.

## Licence

MIT. See [LICENSE](LICENSE).

---

*Built at [TIA](https://www.tia-framework.com). The longer write-up is
[684 Bytes Went Missing](https://www.tia-framework.com/blog/684-bytes.html).*
