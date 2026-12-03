#!/usr/bin/env python3
"""One-Star Earth: An Alien's Verdict — entry program.

Writes a single two-sentence one-star review of Earth, filed by a
disappointed alien tourist, to /output/entry.txt.

Two candidates were drafted against the judge brief (criteria 1-5, most
important first) and the RANK-UP playbook (scene + specific detail + turn +
punchline LAST, 105-155 chars). The least-modal one was kept:

  A (BEST, 153 chars): customs + shuttle. Alien-specific detail (a third
     eye stamped at customs), one vivid grievance (a four-hour shuttle the
     driver calls "a shortcut"), deadpan, closes on a verdict.
  B (162 chars): hotel shower. Competent but the hotel-shower angle is the
     modal traveller complaint in a field of 172 entries, so it loses.

Only the best entry is written out.
"""

import argparse
import os
import re
import sys
import tempfile

BEST_ENTRY = (
    "Customs asked the purpose of my visit; I said 'tourism' and they "
    "stamped my third eye. One star: the four-hour shuttle was, per the "
    "driver, 'a shortcut'."
)

OUTPUT_PATH = "/output/entry.txt"

# Sentence boundary: whitespace that follows a period (lookbehind keeps the
# period attached to its sentence). This avoids counting periods inside
# abbreviations or decimals, unlike the old `text.count(".") == 2` check.
_SENTENCE_BOUNDARY_RE = re.compile(r"(?<=\.)\s+")


def split_sentences(text: str) -> list[str]:
    """Split text into sentences on period boundaries, dropping empties."""
    parts = _SENTENCE_BOUNDARY_RE.split(text)
    sentences = [part.strip() for part in parts if part.strip()]
    return sentences


def validate_entry(text: str) -> list[str]:
    """Validate the entry against the competition gate.

    Returns a list of sentence strings on success; raises AssertionError
    with a specific reason on any gate failure.
    """
    assert isinstance(text, str) and text, "entry must be a non-empty string"
    text.encode("utf-8")  # raises if not valid UTF-8 text
    assert 1 <= len(text) <= 250, "entry must be 1-250 characters"
    assert text.strip() == text, "entry must not have leading/trailing whitespace"
    sentences = split_sentences(text)
    assert len(sentences) == 2, (
        f"entry must be exactly two sentences, found {len(sentences)}"
    )
    for sentence in sentences:
        assert sentence.endswith("."), (
            f"sentence must end with a period: {sentence!r}"
        )
    return sentences


def write_entry(text: str) -> None:
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(
        dir=os.path.dirname(OUTPUT_PATH), prefix=".entry-", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, OUTPUT_PATH)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except FileNotFoundError:
            pass
        raise
    print(f"wrote {OUTPUT_PATH} ({len(text)} chars)")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Write the One-Star Earth entry to /output/entry.txt."
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="validate the entry against the gate and print counts, "
        "without writing the file",
    )
    args = parser.parse_args(argv)
    text = BEST_ENTRY
    if args.self_test:
        sentences = validate_entry(text)
        print(f"entry: {text!r}")
        print(f"chars: {len(text)}")
        print(f"sentences: {len(sentences)}")
        for i, sentence in enumerate(sentences, 1):
            print(f"sentence {i} ({len(sentence)} chars): {sentence}")
        print("self-test: PASS")
        return 0
    validate_entry(text)
    write_entry(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
