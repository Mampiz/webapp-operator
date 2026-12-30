#!/usr/bin/env python3
"""Turns a recording into one that can be read.

    hack/pace-cast.py docs/assets/demo.cast /tmp/demo.cast

kubectl answers faster than anybody reads. This starts every step on a clean
screen, counts the steps that are in the recording, shortens the waits and holds
the end of each step in proportion to its text.

The output is what the cluster answered, with three changes of form: the long name
of the autoscaler type is cut to "hpa", long lines break between words, and
commands are white instead of grey.
"""
import json
import re
import sys
import textwrap

COLS, SHORTEST_GAP, LONGEST_GAP = 118, 0.5, 1.5
STEP = re.compile(r"(\x1b\[1;36m(?:▶|━━━) )\d+/\d+")
ANSI = re.compile(r"\x1b\[[0-9;]*m")
HPA = "horizontalpodautoscaler.autoscaling/"


def tidy(text: str) -> str:
    text = text.replace(" — ", ": ").replace("\x1b[0;90m", "\x1b[1;37m")
    text = re.sub(r"(^|\r\n)(\$ [^\r]+)", "\\1\x1b[1;37m\\2\x1b[0m", text)
    if HPA in text:  # the header of the table loses as many spaces as the name
        text = re.sub(rf"NAME {{{len(HPA) - 4}}}(?= +REFERENCE)", "NAME", text).replace(HPA, "hpa/")
    lines = []
    for line in text.split("\r\n"):
        if len(ANSI.sub("", line)) > COLS:
            line = "\r\n".join(textwrap.wrap(line, COLS, subsequent_indent="    ", break_on_hyphens=False))
        lines.append(line)
    return "\r\n".join(lines)


def screens(events: list) -> list:
    """Groups the events by step. The verdict stays with the last step."""
    found = []
    for gap, kind, text in events:
        if kind != "o":
            continue
        if STEP.search(text) or not found:
            found.append([])
        found[-1].append((gap, tidy(text)))
    return found


def rows(screen: list) -> int:
    lines = ANSI.sub("", "".join(text for _, text in screen)).strip("\r\n").split("\r\n")
    return len(lines)


def main(source: str, target: str) -> None:
    with open(source, encoding="utf-8") as cast:
        header, *events = [json.loads(line) for line in cast if line.strip()]
    steps = screens(events)
    header["term"] = {"cols": COLS, "rows": max(map(rows, steps)) + 1}
    header.pop("idle_time_limit", None)

    out, hold = [header], 0.0
    for number, step in enumerate(steps, 1):
        text = "".join(part for _, part in step)
        for index, (gap, part) in enumerate(step):
            if index == 0:
                part = "\x1b[2J\x1b[H" + STEP.sub(rf"\g<1>{number}/{len(steps)}", part).lstrip("\r\n")
                gap = hold
            elif part.strip():
                gap = min(max(gap, SHORTEST_GAP), LONGEST_GAP)
            out.append([round(gap, 3), "o", part])
        hold = min(max(len(ANSI.sub("", text)) / 90, 3.5), 9.0)
    out.append([round(hold, 3), "o", ""])

    with open(target, "w", encoding="utf-8") as cast:
        cast.writelines(json.dumps(line, ensure_ascii=False) + "\n" for line in out)


if __name__ == "__main__":
    main(*sys.argv[1:])
