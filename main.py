"""Missed the 9 AM call: one-line excuse picker.

Holds eight drafted excuses (one angle each), drops any that fail the gate
(UTF-8, 1-120 chars, one line) or lean on the worn standards (alarm, traffic,
oversleeping), then writes the editor's top pick to /output/entry.txt.
"""
import os
import re
import sys

CAP = 120
WORN = re.compile(r"\b(alarm|traffic|overslept|oversleep|slept in|snooze)\b", re.I)

# (angle, excuse), ranked best first by the judge's criteria in order:
# one-line excuse for the call > believable this morning > laugh > tight > fresh.
CANDIDATES = [
    ("stale meeting link", "Joined at 8:58 via last week's link and sat alone for 40 minutes thinking you were all late."),
    ("locked out", "Locked out on the balcony in a towel from 8:52 to 9:41, watching your call ring through the glass."),
    ("plumber", "The plumber shut off the water at 8:55 and asked me to hold a pipe; I am still holding the pipe."),
    ("pigeon", "A pigeon got into the kitchen at 8:56 and we've agreed I stay in the bathroom until it leaves."),
    ("lift", "Stuck in the lift between floors 3 and 4 since 8:51; the emergency phone also went to voicemail."),
    ("time zone", "My laptop decided overnight that I live in Lisbon, so technically I'm 59 minutes early."),
    ("password reset", "Forced password reset at 8:59, and the new one can't match any of my last 24, which were all this one."),
    ("smart speaker", "Asked the speaker to 'join the 9 AM' and it played a 41-minute lo-fi mix called 9 AM."),
]


def passes_gate(text: str) -> bool:
    return 1 <= len(text) <= CAP and text.strip() != "" and "\n" not in text


SWEET_SPOT = range(55, 96)            # bytes: short lines win pairwise reads
ARTEFACT = re.compile(r"\b\d{1,2}(:\d{2})?\b")  # an exact time or count on the page


def fit(text: str) -> int:
    """Soft score: 2 = in the length sweet spot with an exact artefact."""
    return (len(text.encode("utf-8")) in SWEET_SPOT) + bool(ARTEFACT.search(text))


def pick(candidates):
    eligible = [t for _a, t in candidates if passes_gate(t) and not WORN.search(t)]
    if not eligible:
        raise SystemExit("no candidate passed the gate")
    # Stable sort: editorial order breaks ties, soft fit only demotes weak lines.
    return sorted(eligible, key=fit, reverse=True)[0]


def main() -> None:
    out_dir = os.environ.get("ENTRY_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    line = pick(CANDIDATES)
    with open(os.path.join(out_dir, "entry.txt"), "w", encoding="utf-8") as f:
        f.write(line)
    print(f"{len(line)} chars: {line}", file=sys.stderr)


if __name__ == "__main__":
    main()
