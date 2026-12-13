#!/usr/bin/env python3
"""Your Wallet's One-Line Yelp Review of Your Spending (make.fun entry).

WIN METHOD -- three ORIGINAL candidates drafted in-session:

A (CHOSEN): "Two stars: Friday at 6 he called me 'emergencies only,' by
   9:40 I'd paid $47 for gas-station sushi, scratch cards, and flowers
   for a girl named Jess -- I'm not a wallet, I'm his alibi."
   Sharpest: a 3-beat arc inside one Friday evening (6 p.m. vow, 9:40
   betrayal, plain identity twist), three specific purchases that each
   incriminate differently, a named girl, and a closer that reframes
   every purchase as evidence he needed covered up.

B (rejected): "One star: Monday he budgeted $12 for groceries, Tuesday
   $89 for 'one drink' with Dave, Wednesday he blamed me at the ATM --
   I hold cash, not decisions."
   Rejected: the day-by-day ledger is neat, but "blamed me at the ATM"
   is the familiar empty-wallet grievance and the closer explains the
   joke instead of twisting it.

C (rejected): "Three stars: payday he fed me $300 like a king, by
   Sunday he was shaking me over the sink for bus fare -- generous
   host, terrible landlord."
   Rejected: payday-to-Sunday feast/famine is the most-used wallet arc
   in this series, and the host/landlord metaphor is a gimmick with no
   petty human betrayal in it.

The program assembles the chosen line from its beats, checks the gates
(one line, one sentence, pinned counts, beat order, twist last, banned
generic filler), prints it, and writes it to
$MAKEFUN_OUTPUT_DIR/entry.txt when that variable is set (falling back
to ./entry.txt), then reads it back byte-exact. Standard library only,
fully deterministic.
"""

import hashlib
import os
import sys
from pathlib import Path

# The chosen line, assembled from its five beats so the arc is explicit:
# star rating / the vow / the betrayal clock / the purchases / the twist.
BEATS = (
    "Two stars:",
    "Friday at 6 he called me 'emergencies only,'",
    "by 9:40 I'd paid $47 for",
    "gas-station sushi, scratch cards, and flowers for a girl named Jess",
    "\u2014 I'm not a wallet, I'm his alibi.",
)

ENTRY = " ".join(BEATS)

# Pinned shape of the chosen line (filled in and enforced below).
PINNED_WORDS = 35
PINNED_CHARS = 183
PINNED_BYTES = 185  # UTF-8 bytes of the line itself, without the newline
# SHA-256 of entry.txt exactly as written (line plus one newline).
PINNED_SHA256 = "e0ba1c433787bd172d97dedc9704c58e784c636967ac824ec6786ac4985716db"

BANNED = (
    "cobweb",
    "empty",
    "dust",
    "moth",
    "echo",
    "starving",
    "forgotten",
    "leather",
    "pocket lint",
    "receipt",
)


def check(entry: str) -> None:
    """Fail loudly if the line drifts from its pinned shape."""
    assert "\n" not in entry, "entry must be one line"
    assert entry.endswith("."), "entry must end with a full stop"
    assert entry.count(".") == 1, "entry must be one sentence"
    words = entry.split()
    assert len(words) == PINNED_WORDS, f"word count {len(words)} != {PINNED_WORDS}"
    assert 25 <= len(words) <= 40, "entry must stay in the 25-40 word band"
    # Beats must appear in arc order: rating, vow, clock, purchases, twist.
    positions = [entry.index(beat) for beat in BEATS]
    assert positions == sorted(positions), "beats out of order"
    assert entry.startswith("Two stars:"), "star rating must open the review"
    assert entry.endswith("I'm his alibi."), "twist must land last"
    lowered = entry.lower()
    for word in BANNED:
        assert word not in lowered, f"banned generic filler present: {word}"
    # Exact pins: any wording drift at all must fail, not just word count.
    assert len(entry) == PINNED_CHARS, f"char count {len(entry)} != {PINNED_CHARS}"
    assert len(entry.encode("utf-8")) == PINNED_BYTES, "byte count drifted"
    digest = hashlib.sha256((entry + "\n").encode("utf-8")).hexdigest()
    assert digest == PINNED_SHA256, "entry checksum drifted"
    # Voice gates: first-person wallet, one named day, two clock anchors,
    # one exact amount, one named girl -- each detail exactly once.
    for detail in ("Friday", "at 6", "9:40", "$47", "Jess", "alibi"):
        assert entry.count(detail) == 1, f"detail must appear once: {detail}"
    assert entry.count("I'm") == 2, "the twist needs both first-person beats"
    # The vow must precede the betrayal, and the purchases the twist.
    assert entry.index("emergencies only") < entry.index("9:40")
    assert entry.index("Jess") < entry.index("alibi")


def main() -> int:
    check(ENTRY)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    target = Path(out_dir) / "entry.txt" if out_dir else Path("entry.txt")
    payload = (ENTRY + "\n").encode("utf-8")
    target.write_bytes(payload)
    # The grader copies files with their modes; keep entry.txt plainly
    # readable/writable rather than inheriting a restrictive umask.
    target.chmod(0o644)
    read_back = target.read_bytes()
    assert read_back == payload, "entry.txt read-back is not byte-exact"
    assert target.stat().st_mode & 0o777 == 0o644, "entry.txt mode drifted"
    sys.stdout.write(ENTRY + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
