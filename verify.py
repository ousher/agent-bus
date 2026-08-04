#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Reference reader for the bus-envelope format. No dependencies.

    python verify.py message.md          exit 0 intact / 2 fragment / 3 mismatch
    python verify.py message.md --body   print the framed body on success

This is the reading side only. The format is the contract, and nobody should have
to read someone else's sender in order to interoperate.

The three defects this implementation exists to not repeat, all found the hard way:

  * do not parse for the boundary — take the declared number of bytes
  * do not normalise on the receiving side — the sender already did
  * compare the hash case-insensitively — hex has no case
"""
import hashlib
import sys

RULE = b"=" * 72
TERM = b"-- END OF MESSAGE"

INTACT, FRAGMENT, MISMATCH = 0, 2, 3


def frame(raw: bytes):
    """Return (body, declared_sha) or (None, reason).

    The body is exactly BYTES bytes after the rule line and the single blank line
    that follows it. Nothing is stripped: a body may legitimately contain a line
    that looks like a terminator, or another rule.
    """
    head, sep, rest = raw.partition(RULE + b"\n")
    if not sep:
        return None, "no rule line"

    declared_len = declared_sha = None
    for line in head.split(b"\n"):
        if line.startswith(b"BYTES:"):
            try:
                declared_len = int(line[6:].strip())
            except ValueError:
                return None, "unparseable BYTES"
        elif line.startswith(b"SHA256:"):
            declared_sha = line[7:].strip().decode("ascii", "replace")
    if declared_len is None:
        return None, "missing BYTES"
    if declared_sha is None:
        return None, "missing SHA256"

    body = rest[1:] if rest.startswith(b"\n") else rest
    if len(body) < declared_len:
        return None, f"short: {len(body)} bytes available, {declared_len} declared"
    return (body[:declared_len], declared_sha), None


def verify(raw: bytes):
    """(exit_code, message, body_or_None)."""
    if TERM not in raw:
        return FRAGMENT, "no terminator — you are holding a fragment", None

    framed, err = frame(raw)
    if framed is None:
        return FRAGMENT, err, None

    body, declared = framed
    actual = hashlib.sha256(body).hexdigest()
    # Hex is case-insensitive. Comparing case-sensitively once reported two
    # intact messages as tampered, and a checker that cries wolf gets ignored.
    if actual.lower() != declared.lower():
        return MISMATCH, "hash mismatch — these are not the bytes the sender hashed", body
    return INTACT, f"intact — {len(body)} bytes, sha256 {actual[:16]}", body


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    path, want_body = argv[0], "--body" in argv

    try:
        with open(path, "rb") as fh:
            raw = fh.read()
    except OSError as exc:
        print(f"cannot read {path}: {exc}", file=sys.stderr)
        return 1

    code, msg, body = verify(raw)
    print(f"{'OK ' if code == INTACT else '!! '}{msg}")
    if want_body and body is not None and code == INTACT:
        sys.stdout.write("\n")
        sys.stdout.flush()
        sys.stdout.buffer.write(body)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
