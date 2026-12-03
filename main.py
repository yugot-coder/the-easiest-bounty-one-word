"""The Easiest Bounty in the World — exactly one word.

Writes the word to /output/entry.txt (or
$MAKEFUN_OUTPUT_DIR/entry.txt when set) as exact bytes, with no trailing
newline. The word is validated against the competition gate before it is
written (UTF-8 text, 1-280 characters, exactly one word, no whitespace),
and the bytes are read back and verified so a bad write fails loudly.
Standard library only, deterministic: the same word every run.

The word: defenestration — the act of throwing someone or something out
of a window. One word, one instant mental image: comic, violent,
surprising, and impossible to forget. It is a real dictionary word, it
needs no explanation to land, and it is not the first word anyone reaches
for — the obvious beautiful-word picks (love, hope, petrichor,
serendipity) are exactly what the rest of the field will submit.
"""

import hashlib
import os
from pathlib import Path

TEXT = "defenestration"

MIN_CHARS = 1
MAX_CHARS = 280


def validate_entry(text: str) -> None:
    """Check the word against the competition gate and brief."""
    # UTF-8 validity: the exact bytes must round-trip through UTF-8.
    try:
        encoded = text.encode("utf-8")
    except UnicodeEncodeError:
        raise SystemExit("gate failed: text is not valid UTF-8")
    if encoded.decode("utf-8") != text:
        raise SystemExit("gate failed: UTF-8 round-trip mismatch")
    # No control characters at all.
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in text):
        raise SystemExit("gate failed: control character present")
    if not (MIN_CHARS <= len(text) <= MAX_CHARS) or not text.strip():
        raise SystemExit("gate failed: length out of range")
    # Exactly one word: no whitespace anywhere, no edge whitespace.
    if text != text.strip() or any(ch.isspace() for ch in text):
        raise SystemExit("gate failed: must be exactly one word")
    # No invisible characters either: zero-width space or BOM would
    # hide inside the word while looking like one word.
    if any(ord(ch) in (0x200B, 0xFEFF) for ch in text):
        raise SystemExit("gate failed: invisible character present")
    if len(text.split()) != 1:
        raise SystemExit("gate failed: must be exactly one word")


def main() -> None:
    validate_entry(TEXT)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    out = Path(out_dir) / "entry.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    data = TEXT.encode("utf-8")
    expected_sha = hashlib.sha256(data).hexdigest()
    out.write_bytes(data)
    back = out.read_bytes()
    if back != data:
        raise SystemExit("content mismatch on read-back")
    if hashlib.sha256(back).hexdigest() != expected_sha:
        raise SystemExit("sha256 mismatch on read-back")
    if back.decode("utf-8") != TEXT:
        raise SystemExit("decoded read-back differs from expected text")
    print("wrote %d chars, sha256 %s" % (len(TEXT), expected_sha))


if __name__ == "__main__":
    main()
