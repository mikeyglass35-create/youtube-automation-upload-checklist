"""Check a YouTube upload draft and print a Markdown handoff."""

import argparse
import json
import re
import sys
from pathlib import Path


CHAPTER = re.compile(r"((?:[0-9]+:)?[0-9]+:[0-5][0-9])\s+(\S.*)", re.ASCII)


def load_draft(path):
    draft = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(draft, dict):
        raise ValueError("The draft must be a JSON object.")

    for field in ("title", "description"):
        if not isinstance(draft.get(field), str):
            raise ValueError(f"{field} must be a string.")

    chapters = draft.get("chapters", [])
    if not isinstance(chapters, list) or not all(isinstance(line, str) for line in chapters):
        raise ValueError("chapters must be a list of strings.")

    duration = draft.get("duration_seconds")
    if duration is not None and (type(duration) is not int or duration < 1):
        raise ValueError("duration_seconds must be a positive whole number or null.")
    if chapters and duration is None:
        raise ValueError("Set duration_seconds to check the length of the final chapter.")
    return draft["title"].strip(), draft["description"].strip(), chapters, duration


def chapter_block(lines, duration):
    notes = []
    formatted = []
    if lines and len(lines) < 3:
        notes.append("Use at least three manual chapters or leave the list empty.")

    previous = None
    for row, line in enumerate(lines, start=1):
        match = CHAPTER.fullmatch(line.strip())
        if not match or len(line.splitlines()) != 1:
            notes.append(f"Chapter {row} needs a timestamp and a title on one line.")
            continue

        stamp, label = match.groups()
        parts = [int(part) for part in stamp.split(":")]
        if len(parts) == 3 and parts[1] > 59:
            notes.append(f"Chapter {row} has an invalid minute field in H:MM:SS.")
            continue
        seconds = sum(part * 60**i for i, part in enumerate(reversed(parts)))

        if row == 1 and seconds != 0:
            notes.append("Start the chapter list at 00:00.")
        if seconds >= duration:
            notes.append(f"Chapter {row} starts at or after the end of the video.")
        if previous is not None:
            if seconds <= previous:
                notes.append(f"Chapter {row} must start after the previous chapter.")
            elif seconds - previous < 10:
                notes.append(f"Chapter {row} leaves the previous chapter under 10 seconds.")
        if row == len(lines) and 0 < duration - seconds < 10:
            notes.append("The final chapter is under 10 seconds.")

        minutes, seconds_part = divmod(seconds, 60)
        hours, minutes = divmod(minutes, 60)
        clock = f"{minutes:02}:{seconds_part:02}"
        if hours:
            clock = f"{hours}:{clock}"
        formatted.append(f"{clock} {label}")
        previous = seconds
    return formatted, notes


def text_block(text):
    longest = max((len(run) for run in re.findall(r"`+", text)), default=0)
    fence = "`" * max(3, longest + 1)
    return f"{fence}text\n{text}\n{fence}"


def build_report(title, description, chapters, duration):
    formatted, notes = chapter_block(chapters, duration)
    if not title:
        notes.append("Add a video title.")
    elif len(title.splitlines()) != 1:
        notes.append("Keep the video title on one line.")
    if len(title) > 100:
        notes.append("Shorten the title to 100 characters or fewer.")

    final_description = "\n\n".join(filter(None, (description, "\n".join(formatted))))
    if len(final_description) > 5000:
        notes.append("Shorten the description, including timestamps, to 5,000 characters or fewer.")

    status = "Draft needs changes" if notes else "Draft checks passed"
    chapter_count = f"{len(chapters)} manual" if chapters else "No manual chapters"
    detail = [
        "# YouTube upload review",
        "",
        f"**{status}**",
        "",
        f"- Title length — {len(title)} / 100 characters",
        f"- Description length — {len(final_description)} / 5,000 characters",
        f"- Chapters — {chapter_count}",
    ]
    if duration is not None:
        detail.append(f"- Video duration — {duration} seconds")

    if notes:
        detail.extend(["", "## Changes needed", "", *(f"- {note}" for note in notes)])
    else:
        detail.extend([
            "", "## Title", "", text_block(title),
            "", "## Description", "", text_block(final_description),
        ])

    detail.extend([
        "",
        "## Review in YouTube Studio",
        "",
        "- [ ] Compare the timestamps with the final video.",
        "- [ ] Review the thumbnail and captions.",
        "- [ ] Confirm audience, any applicable disclosures, and visibility.",
        "- [ ] Check the preview and verify the selected channel.",
    ])
    return "\n".join(detail) + "\n", bool(notes)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("draft", type=Path, help="UTF-8 JSON upload draft")
    parser.add_argument("--output", type=Path, help="Save to a new UTF-8 Markdown file")
    args = parser.parse_args()
    try:
        report, needs_changes = build_report(*load_draft(args.draft))
        encoded_report = report.encode("utf-8")
        if args.output:
            with args.output.open("xb") as file:
                file.write(encoded_report)
        else:
            sys.stdout.buffer.write(encoded_report)
    except (OSError, ValueError) as error:
        print(f"Cannot check draft: {error}", file=sys.stderr)
        return 2
    return int(needs_changes)


if __name__ == "__main__":
    sys.exit(main())
