#!/usr/bin/env python3
"""Pre-flight check for a Kling 4.5 text-to-video prompt.

Usage:
    python3 preflight.py prompt.txt [--duration 45] [--limit 10000] [--strict]

Reads the prompt as plain text and reports the things that are cheap to check
by machine and expensive to discover in a render:

  - character count against the prompt limit
  - shot / segment timeline: gaps, overlaps, total length
  - spoken words per second in each shot (lines in { }, or in quotes if the
    prompt uses no braces)
  - spoken lines that are written more than once
  - the number of shots found against the number the text states
  - any reference tag (@Image1, Image 1...): never allowed in the prompt
  - a ledger of every "NAME's LEFT/RIGHT thing", to spot a hand that changed

It only reports. It never edits the prompt. Exit code is 0 unless --strict is
given and at least one FAIL was found.
"""
import argparse
import re
import sys
from collections import Counter, OrderedDict

DASH = r"[-–—]"
TIME = r"(\d+:\d\d(?:\.\d+)?|\d+(?:\.\d+)?)"

NUMBER_WORDS = {
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
    "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13,
    "fourteen": 14, "fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18,
    "nineteen": 19, "twenty": 20, "thirty": 30, "forty": 40,
}

# A labelled shot header with a time range: "3 (7.5-11s).", "SHOT 2 (4-6s)",
# "SHOT 1 - 0:00-0:04 - NAME", "SEGMENT 2 - 4.0-10.9 - ...", "BLOCK 2 | 5-11s"
RE_LABELLED = re.compile(
    r"^\s*\[?(?:(SHOT|Shot|SEGMENT|Segment|BLOCK|Block|STAGE|Stage)\s+)?(\d+)\s*"
    r"(?:\(|\[|\||" + DASH + r")\s*" + TIME + r"\s*s?\s*" + DASH + r"\s*" + TIME + r"\s*s?"
)
# A bare range at the start of a line: "[0-2 s] ...", "0.0-3.0s (SHOT 1, ...", "7-11 s. The camera"
RE_BARE = re.compile(
    r"^\s*\[?" + TIME + r"\s*s?\s*" + DASH + r"\s*" + TIME + r"\s*s?\s*\]?(?=[\s.(:]|$)"
)
# Duration only: "Shot 3 (2s):"
RE_DURATION = re.compile(r"^\s*(?:SHOT|Shot)\s+(\d+)\s*\(\s*(\d+(?:\.\d+)?)\s*s\s*\)")
# No time at all: "SHOT 3 - cut to a shot", "BLOCK 2 - shot", "Shot 7: roastery, ..."
RE_UNTIMED = re.compile(r"^\s*(SHOT|Shot|SEGMENT|Segment|BLOCK|Block)\s+(\d+)\b")

# Lines that end the shot list (closing blocks)
RE_CLOSING = re.compile(
    r"^\s*\[?(STYLE|SOUND|AUDIO|Audio:|LIFE|LOCKS|PHYSICS|PHYSICAL|LOCATION|CONSTRAINTS|"
    r"POSITIVE|FORBIDDEN|DO NOT SHOW|Framing holds|Dialogue:|END:)"
)

RE_TAGS = [
    ("@Image1", re.compile(r"@(Image|Video|Audio)\s?(\d+)\b")),
    ("@image_1", re.compile(r"@(image|video|audio)_?(\d+)\b")),
    ("<<<image_1>>>", re.compile(r"<<<(image|video|audio)_(\d+)>>>")),
    ("Image 1", re.compile(r"(?<![@<\w])(Image|Video|Audio) (\d+)\b")),
]


def to_seconds(token):
    if ":" in token:
        minutes, seconds = token.split(":", 1)
        return int(minutes) * 60 + float(seconds)
    return float(token)


def find_shots(lines):
    """Return a list of dicts: label, start, end (or None), first_line, last_line."""
    labelled, bare, durations, untimed = [], [], [], []
    for index, line in enumerate(lines):
        match = RE_LABELLED.match(line)
        if match:
            labelled.append({
                "label": ((match.group(1) or "shot") + " " + match.group(2)).lower(),
                "start": to_seconds(match.group(3)), "end": to_seconds(match.group(4)), "line": index,
            })
            continue
        match = RE_DURATION.match(line)
        if match:
            durations.append({"label": "shot " + match.group(1), "length": float(match.group(2)), "line": index})
            continue
        match = RE_BARE.match(line)
        if match:
            bare.append({
                "label": "range %d" % (len(bare) + 1),
                "start": to_seconds(match.group(1)), "end": to_seconds(match.group(2)), "line": index,
            })
            continue
        match = RE_UNTIMED.match(line)
        if match:
            untimed.append({"label": (match.group(1) + " " + match.group(2)).lower(), "start": None, "end": None, "line": index})

    if len(labelled) >= 2:
        shots, kind = labelled, "timed headers"
    elif len(durations) >= 2:
        clock, shots = 0.0, []
        for item in durations:
            shots.append({"label": item["label"], "start": clock, "end": clock + item["length"], "line": item["line"]})
            clock += item["length"]
        kind = "shot lengths (added up)"
    elif len(bare) >= 2 and len(untimed) < 2:
        shots, kind = bare, "time ranges"
    elif len(untimed) >= 2:
        shots, kind = untimed, "untimed headers"
    elif len(bare) >= 2:
        shots, kind = bare, "time ranges"
    else:
        return [], "none"

    for position, shot in enumerate(shots):
        stop = shots[position + 1]["line"] if position + 1 < len(shots) else len(lines)
        last = shot["line"]
        for index in range(shot["line"] + 1, stop):
            if RE_CLOSING.match(lines[index]):
                break
            last = index
        shot["last_line"] = last
    return shots, kind


RE_LINE_OF = re.compile(r"^\s*[A-Z][A-Za-z' -]*'s line \([^)]*\):\s*(.+)$", re.MULTILINE)


def spoken(text, use_quotes):
    """Spoken lines: {in braces}, or "in quotes" when the prompt has no braces,
    plus lines written as: NAME's line (delivery): the words."""
    if use_quotes:
        found = re.findall(r"[\"“]([^\"”]{2,})[\"”]", text)
    else:
        found = re.findall(r"\{([^{}]+)\}", text)
    found += RE_LINE_OF.findall(text)
    return [item.strip() for item in found if re.search(r"[A-Za-z]", item)]


def word_count(line):
    return len(re.findall(r"[A-Za-z0-9']+", line))


def stated_number(text, noun):
    """Numbers written before a noun: 'thirteen shots', '24 shots', 'twenty-four shots'."""
    values = []
    pattern = re.compile(r"\b([A-Za-z]+(?:-[A-Za-z]+)?|\d+)\s+(?:hard\s+)?" + noun + r"\b", re.IGNORECASE)
    for match in pattern.finditer(text):
        token = match.group(1).lower()
        if token.isdigit():
            values.append(int(token))
            continue
        parts = token.split("-")
        if all(part in NUMBER_WORDS for part in parts):
            values.append(sum(NUMBER_WORDS[part] for part in parts))
    return values


def main():
    parser = argparse.ArgumentParser(description="Pre-flight check for a Kling 4.5 prompt (text-to-video or reference-image mode).")
    parser.add_argument("prompt", help="path to the prompt text file")
    parser.add_argument("--duration", "--seconds", dest="duration", type=float, default=None, help="target length of the film in seconds")
    parser.add_argument("--mode", choices=["auto", "t2v", "refs"], default="auto", help="auto (default): refs when --refs > 0, else t2v")
    parser.add_argument("--refs", type=int, default=0, help="number of attached reference images (0 = pure text-to-video)")
    parser.add_argument("--limit", type=int, default=None, help="prompt character limit (default 10000 for t2v, 30000 for refs)")
    parser.add_argument("--strict", action="store_true", help="exit with code 1 if any FAIL is found")
    args = parser.parse_args()

    mode = ("refs" if args.refs > 0 else "t2v") if args.mode == "auto" else args.mode
    limit = args.limit if args.limit is not None else (30000 if mode == "refs" else 10000)

    with open(args.prompt, encoding="utf-8") as handle:
        text = handle.read().strip()
    lines = text.split("\n")
    report, fails, warns = [], 0, 0

    def say(level, message):
        nonlocal fails, warns
        if level == "FAIL":
            fails += 1
        elif level == "WARN":
            warns += 1
        report.append("%-4s  %s" % (level, message))

    # 1. Length
    size = len(text)
    share = 100.0 * size / limit
    if size > limit:
        say("FAIL", "%d characters: %d over the %d limit." % (size, size - limit, limit))
    elif share > 92:
        say("WARN", "%d characters (%.0f%% of the %d limit): little room left for fixes." % (size, share, limit))
    else:
        say("OK", "%d characters (%.0f%% of the %d limit)." % (size, share, limit))

    # 2. Timeline
    shots, kind = find_shots(lines)
    timed = [shot for shot in shots if shot["start"] is not None]
    if not shots:
        say("WARN", "No shot, block or segment headers found: timeline not checked.")
    else:
        say("OK", "%d shots or segments found (%s)." % (len(shots), kind))
    if timed:
        if abs(timed[0]["start"]) > 0.01:
            say("WARN", "The timeline starts at %.1fs, not at 0." % timed[0]["start"])
        for previous, current in zip(timed, timed[1:]):
            gap = current["start"] - previous["end"]
            if gap > 0.05:
                say("WARN", "Gap of %.1fs between %s (ends %.1f) and %s (starts %.1f)." % (
                    gap, previous["label"], previous["end"], current["label"], current["start"]))
            elif gap < -0.05:
                say("FAIL", "Overlap of %.1fs between %s (ends %.1f) and %s (starts %.1f)." % (
                    -gap, previous["label"], previous["end"], current["label"], current["start"]))
        for shot in timed:
            if shot["end"] <= shot["start"]:
                say("FAIL", "%s ends (%.1f) before it starts (%.1f)." % (shot["label"], shot["end"], shot["start"]))
        total = timed[-1]["end"]
        if args.duration is not None:
            if abs(total - args.duration) > 0.6:
                say("FAIL", "The timeline ends at %.1fs but the film is %.1fs." % (total, args.duration))
            else:
                say("OK", "The timeline ends at %.1fs (target %.1fs)." % (total, args.duration))
        else:
            say("OK", "The timeline ends at %.1fs." % total)

    # 3. Stated counts
    if shots:
        found = len(shots)
        # small numbers are usually prose ("the first three shots"), not the film's count
        claims = [value for noun in ("shots", "segments") for value in stated_number(text, noun) if value >= 4]
        wrong = sorted(set(value for value in claims if value != found))
        if claims and found not in claims:
            say("WARN", "The text states %s shots or segments, but %d were found." % (
                ", ".join(str(value) for value in wrong), found))
        cuts = [value for value in stated_number(text, "cuts") if value >= 1]
        if cuts and (found - 1) not in cuts and not re.search(r"no cuts?\b", text, re.IGNORECASE):
            say("WARN", "The text states %s hard cuts; %d shots need %d." % (
                ", ".join(str(value) for value in sorted(set(cuts))), found, found - 1))

    # 4. Dialogue
    use_quotes = "{" not in text
    bodies = ["\n".join(lines[shot["line"]: shot["last_line"] + 1]) for shot in shots]
    # count lines inside the shots when there are shots, so that a dialogue
    # list placed before them is not counted twice
    if shots:
        all_lines = [line for body in bodies for line in spoken(body, use_quotes)]
    else:
        all_lines = spoken(text, use_quotes)
    quoted_only = use_quotes and not RE_LINE_OF.search(text)
    if not all_lines:
        say("OK", "No spoken lines found.")
    else:
        marks = "quotes" if use_quotes else "braces"
        say("OK", "%d spoken lines found (in %s), %d words." % (
            len(all_lines), marks, sum(word_count(line) for line in all_lines)))
        if quoted_only:
            say("WARN", "Lines are in quotation marks, so quoted words that are not speech may be counted. "
                        "Put spoken lines in { } for an exact check.")
        for shot in timed:
            body = "\n".join(lines[shot["line"]: shot["last_line"] + 1])
            words = sum(word_count(line) for line in spoken(body, use_quotes))
            length = shot["end"] - shot["start"]
            if words and length > 0:
                rate = words / length
                if rate > 2.6:
                    say("WARN" if quoted_only else "FAIL", "%s: %d spoken words in %.1fs (%.1f per second). Split the shot or cut words." % (
                        shot["label"], words, length, rate))
                elif rate > 2.0:
                    say("WARN", "%s: %d spoken words in %.1fs (%.1f per second): tight." % (
                        shot["label"], words, length, rate))
        repeated = [(line, count) for line, count in Counter(
            re.sub(r"\s+", " ", line.lower()) for line in all_lines).items() if count > 1]
        for line, count in repeated:
            say("WARN", "The line {%s} is written %d times. Say how many times it is spoken, "
                        "or the 'each said once' rule contradicts it." % (line, count))

    # 5. One-take hygiene
    if re.search(r"one continuous take|one uninterrupted take|single unbroken", text, re.IGNORECASE):
        if re.search(r"^\s*(?:HARD )?CUT(?: TO)?\.?\s*$", text, re.MULTILINE) or re.search(r"\)\.\s*CUT\.", text):
            say("FAIL", "The prompt declares one continuous take but contains CUT lines.")

    # 6. Reference tags: banned in t2v, validated in refs mode
    if mode == "t2v":
        found_tags = Counter()
        for style, pattern in RE_TAGS:
            for match in pattern.finditer(text):
                found_tags["%s %s" % (match.group(1).capitalize(), match.group(2))] += 1
        if found_tags:
            say("FAIL", "Reference tags found (%s): no @tag in a Kling text-to-video prompt, even with start/end frames. Use NAMES, CAST lines and FIRST/LAST FRAME in words." % (
                ", ".join(sorted(found_tags))))
        else:
            say("OK", "No reference tags: pure text-to-video.")
    else:
        angle_refs = sorted(set(int(m.group(1)) for m in re.finditer(r"<<<image_(\d+)>>>", text)))
        out_of_range = [n for n in angle_refs if n < 1 or n > args.refs]
        unused = [n for n in range(1, args.refs + 1) if n not in angle_refs]
        if out_of_range:
            say("FAIL", "Out-of-range reference tag(s) %s for --refs %d." % (
                ", ".join("<<<image_%d>>>" % n for n in out_of_range), args.refs))
        elif angle_refs:
            say("OK", "Reference tags valid for --refs %d (%s)." % (
                args.refs, ", ".join("<<<image_%d>>>" % n for n in angle_refs)))
        else:
            say("WARN", "Mode is 'refs' (--refs %d) but no <<<image_N>>> tags were found." % args.refs)
        if unused:
            say("WARN", "Attached ref slot(s) not referenced in text: %s." % (
                ", ".join("<<<image_%d>>>" % n for n in unused)))
        if args.refs > 6:
            say("WARN", "%d refs exceeds the common 6-reference UI cap; consider collaging 2 character sheets onto one 16:9 white plate." % args.refs)

    # 7. Blocks
    if mode == "t2v" and not re.search(r"^\s*\[?CAST\b", text, re.MULTILINE):
        say("WARN", "No CAST block found: without references, each person needs one fixed LOOK line.")
    if mode == "refs" and not re.search(r"^\s*\[?REFERENCES\b", text, re.MULTILINE):
        say("WARN", "No REFERENCES block found: explain each attached <<<image_N>>> explicitly.")
    if not re.search(r"^\s*\[?(AUDIO|SOUND|Audio|Sound)\b", text, re.MULTILINE):
        say("WARN", "No AUDIO or SOUND block found: the model will choose the sound itself.")
    if mode == "t2v" and not re.search(r"subtitle", text, re.IGNORECASE):
        say("WARN", "The word 'subtitles' never appears: add 'no subtitles' unless on-screen text is wanted.")

    # 8. Hands and sides ledger
    ledger = Counter()
    for match in re.finditer(r"\b([A-Z][A-Za-z-]+)'s\s+(?:free\s+|cuffed\s+|own\s+)?(LEFT|RIGHT)\s+([a-z]+)", text):
        ledger[(match.group(1).upper(), match.group(3), match.group(2))] += 1

    print("Kling 4.5 pre-flight (%s): %s" % (mode, args.prompt))
    print("-" * 64)
    for row in report:
        print(row)
    if ledger:
        print("-" * 64)
        print("Hands and sides as written (a prop stays on one side; two hands are normal):")
        grouped = OrderedDict()
        for (owner, thing, side), count in sorted(ledger.items()):
            grouped.setdefault((owner, thing), []).append("%s x%d" % (side, count))
        for (owner, thing), sides in grouped.items():
            flag = "   <- both" if len(sides) > 1 else ""
            print("  %-12s %-10s %s%s" % (owner, thing, ", ".join(sides), flag))
    print("-" * 64)
    status = "FAIL" if fails else "PASS"
    print("%s — %d FAIL, %d WARN" % (status, fails, warns))
    if args.strict and fails:
        sys.exit(1)


if __name__ == "__main__":
    main()
