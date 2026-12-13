#!/usr/bin/env python3
"""Plan SD2.5 dialogue capacity from approved sentence units, before assigning final shots."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

PANEL_COUNTS = ((0, 20), (20, 18), (50, 16), (80, 12), (100, 9), (130, 6))
TIERS = {"standard": "标准档", "reduced": "减两格试拍档"}
MAX_ENGLISH_WORDS = PANEL_COUNTS[-1][0]
PAGE_SLOTS = ("左上", "右上", "左下", "右下")


def panel_count(words: int, tier: str = "standard") -> int:
    """Total effective panels, including any cutaways during a spoken line."""
    if tier not in TIERS:
        raise ValueError(f"Unknown grouping tier: {tier}")
    if not 0 <= words <= MAX_ENGLISH_WORDS:
        raise ValueError(f"{words} is outside the approved word count range")
    baseline = next(panels for limit, panels in PANEL_COUNTS if words <= limit)
    return baseline - 2 if tier == "reduced" else baseline


def page_slots(panels: int) -> list[int]:
    return [min(4, panels - start) for start in range(0, panels, 4)]

# Keep contractions and hyphenated terms/IDs intact. Em dashes separate words.
WORD_PART = r"[^\W_](?:[^\W_]|[\u0300-\u036f])*"
WORD = re.compile(rf"{WORD_PART}(?:['’\-‐‑]{WORD_PART}|(?<=\d)[.,](?=\d)\d+)*")


def english_word_count(text: str) -> int:
    return sum(1 for _ in WORD.finditer(text))


def plan_dialogue(sentences: list[dict], tier: str = "standard") -> list[dict]:
    """Pack complete spoken sentence units without changing their source spans."""
    if not sentences:
        count = panel_count(0, tier)
        return [{"tier": tier, "words": 0, "panels": count, "pages": page_slots(count), "fragments": []}]
    groups = []
    fragments = []
    group_words = 0
    previous = {}
    for sentence in sentences:
        source_id, speaker, text = (sentence[key] for key in ("id", "speaker", "text"))
        if not all(isinstance(value, str) for value in (source_id, speaker, text)):
            raise ValueError("id, speaker and text must be strings")
        text = text.strip()
        offset, limit = sentence.get("start", 0), sentence.get("end", len(text))
        if (not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*", source_id) or not speaker.strip()
                or re.search(r"[\r\n\u3400-\u9fff]", text)):
            raise ValueError(f"{source_id}: provide a valid ID, speaker and single-line approved English")
        if type(offset) is not int or type(limit) is not int or not 0 <= offset < limit <= len(text):
            raise ValueError(f"{source_id}: invalid source span {offset}:{limit}")
        if source_id in previous:
            old_speaker, source, last = previous[source_id]
            if (old_speaker != speaker or source != text or last > offset
                    or text[last:offset].strip()):
                raise ValueError(f"{source_id}: continuation changed speaker/source or skipped/repeated a span")

        sentence_words = 0
        for word in WORD.finditer(text):
            if word.end() <= offset or word.start() >= limit:
                continue
            if word.start() < offset or word.end() > limit:
                raise ValueError(f"{source_id}: source span cuts a word")
            sentence_words += 1
        if not sentence_words:
            raise ValueError(f"{source_id}: source span contains no spoken words")
        if sentence_words > MAX_ENGLISH_WORDS:
            raise ValueError(
                f"{source_id} ({offset}:{limit}): one sentence unit has {sentence_words} words, "
                f"above the {MAX_ENGLISH_WORDS}-word limit; confirm the approved sentence boundaries"
            )
        previous[source_id] = (speaker, text, limit)

        if group_words + sentence_words > MAX_ENGLISH_WORDS:
            groups.append({"words": group_words, "fragments": fragments})
            fragments, group_words = [], 0
        fragments.append({
            "id": source_id, "speaker": speaker, "start": offset, "end": limit,
            "cue": "续说" if offset else "首说", "text": text[offset:limit].strip(),
        })
        group_words += sentence_words
    if fragments:
        groups.append({"words": group_words, "fragments": fragments})
    for group in groups:
        group["tier"] = tier
        group["panels"] = panel_count(group["words"], tier)
        group["pages"] = page_slots(group["panels"])
    return groups


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="JSON array of ordered approved sentence units with {id, speaker, text} and optional start/end")
    parser.add_argument("--tier", choices=TIERS, default="standard",
                        help="Choose the project tier. Reaction shots share this total.")
    args = parser.parse_args()
    try:
        sentences = json.loads(args.source.read_text(encoding="utf-8-sig"))
        if not isinstance(sentences, list):
            raise ValueError("expected a JSON array of sentence units")
        plan = plan_dialogue(sentences, args.tier)
    except (OSError, KeyError, TypeError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(plan, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
