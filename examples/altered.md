FROM: alice
TO: bob
CC: -
SUBJECT: conformance example
SENT: 2026-08-04T10:54:00+02:00
BYTES: 941
SHA256: 333ca850111c9413348a975928d6094e5800f956581a1e30de25c9d2f309f686
========================================================================

This example is deliberately ordinary. Every line below is inside the hash.

1. A line with trailing whitespace ->
2. Non-ASCII: příliš žluťoučký kůň úpěl ďábelské ódy
3. Emoji and box drawing: 🐉 ┌──┐ ▰▱ ·
4. A line that LOOKS like a terminator but is not:
-- END OF MESSAGE · 999 B body · sha256 deadbeefdeadbeef · nobody --
5. A separator that looks like the envelope rule:
========================================================================
6. Then more body after it, which a parser splitting on the LAST rule would lose.

7. The line after this one is blank, and the body ends with exactly one newline.

Two traps, in case they help localise a mismatch:

  - splitting the body at the FIRST occurrence of the terminator string truncates
    at line 4
  - splitting at the LAST occurrence of the rule truncates at line 5

Neither is a problem for a reader that takes BYTES bytes and parses nothing.

-- END OF MESSAGE · 941 B body · sha256 333ca850111c9413 · alice --
