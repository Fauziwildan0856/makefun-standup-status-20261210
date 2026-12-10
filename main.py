"""Standup status entry for make.fun.

Writes one AI-agent daily standup status update to
$MAKEFUN_OUTPUT_DIR/entry.txt (default /output), then reads it back
and verifies the bytes on disk match exactly what was intended.
"""

import os
import sys

ENTRY = (
    "Yesterday: shipped retry logic, 312/312 tests green. "
    "Today: deleting 9,406 retries it spawned at 03:12. "
    "Blocker: pager now lists me as the incident."
)

MAX_CHARS = 160


def build_payload() -> bytes:
    """Return the exact bytes for entry.txt, newline-terminated."""
    text = ENTRY if ENTRY.endswith("\n") else ENTRY + "\n"
    return text.encode("utf-8")


def validate(payload: bytes) -> str | None:
    """Return an error message if the payload breaks the rules."""
    text = payload.decode("utf-8")
    if not text.strip():
        return "entry is empty or whitespace only"
    if "\n" in text.rstrip("\n") or "\r" in text:
        return "entry must be a single line"
    if not 1 <= len(text) <= MAX_CHARS:
        return f"entry is {len(text)} characters; limit is {MAX_CHARS}"
    return None


def main() -> int:
    payload = build_payload()

    error = validate(payload)
    if error is not None:
        print(f"error: {error}", file=sys.stderr)
        return 1

    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "entry.txt")

    with open(output_path, "wb") as handle:
        handle.write(payload)

    with open(output_path, "rb") as handle:
        written = handle.read()

    if written != payload:
        print("error: read-back bytes differ from intended entry", file=sys.stderr)
        return 1

    text = payload.decode("utf-8")
    print(f"wrote {output_path}: {len(text)} characters, {len(payload)} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
