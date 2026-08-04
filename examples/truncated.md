FROM: alice
TO: bob
CC: -
SUBJECT: conformance example
SENT: 2026-08-04T10:54:00+02:00
BYTES: 941
SHA256: 333ca850111c9413348a975928d6094e5800f956581a1e30de25c9d2f309f686
========================================================================

This example is deliberately awkward. Every line below is inside the hash.

1. A line with trailing whitespace ->
2. Non-ASCII: příliš žluťoučký kůň úpěl ďábelské ódy
3. Emoji and box drawing: 🐉 ┌──┐ ▰▱ ·
4. A line that LOOKS like a terminator but is not:
-- END OF MESSAGE · 999 B body · sha256 deadbeefdeadbeef · nobody --
5. A separator that looks like the envelope rule:
========================================================================
6. Then more body after it,