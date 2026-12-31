"""Check one specific 43-page PDF against its CSV and answer outlines."""
import argparse
import csv
import hashlib
import math
import re
from collections import Counter
from pathlib import Path

from check import FOUR, EIGHT, HERE, describe, inspect, parse_list, paths

NEW_SHA256 = "ec47af991ed96d47823f2709195dbb3b90077251a3a0f16aece8f0a6b6bd39f6"
PDF_SHA256 = "64c0603cc60833068d250eaeb0dbefae06f13ecedf3e0fafac351a09d638b294"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def cells(page):
    letters = page.get_text("words", clip=(70, 117, 540, 580))
    require(len(letters) == 196 and all(re.fullmatch("[A-Z]", t[4]) for t in letters),
            f"page {page.number + 1}: expected 196 letters")
    centers = [((x0 + x1) / 2, (y0 + y1) / 2) for x0, y0, x1, y1, *_ in letters]
    return ["".join(t[4] for t in letters[i:i + 14]) for i in range(0, 196, 14)], centers


def outlines(page, centers):
    def nearest(a, b):
        point = ((a.x + b.x) / 2, (a.y + b.y) / 2)
        i = min(range(len(centers)), key=lambda n: math.dist(point, centers[n]))
        require(math.dist(point, centers[i]) < 6, "outline outside grid")
        return (1 + i // 14, 1 + i % 14)

    marks = Counter()
    for drawing in page.get_drawings():
        parts = drawing["items"]
        if [part[0] for part in parts] == ["l", "c", "l", "c"]:
            a = nearest(parts[0][1], parts[3][1])
            b = nearest(parts[2][1], parts[1][1])
            marks[tuple(sorted((a, b)))] += 1
    return marks


def verify(doc, source):
    require(len(doc) == 43 and len(source) == 20, "wrong sample size")
    total = marked = 0
    for number, (topic, *terms) in enumerate(source, 1):
        page, key = doc[number + 2], doc[number + 22]
        grid, _ = cells(page)
        solution, centers = cells(key)
        lines = page.get_text().splitlines()
        require(grid == solution, f"puzzle {number}: key grid differs")
        require(lines[2] == topic and len(terms) == 15, f"unexpected topic {number}")
        words = parse_list("\n".join(terms))
        bank = parse_list("\n".join(lines[199:214]))
        rows, errors = inspect(grid, words, FOUR, bank)
        require(not errors, f"{topic}: {errors}")
        needed = Counter(tuple(sorted(pair)) for _, pairs in rows for pair in pairs)
        require(needed == outlines(key, centers), f"{topic}: outline mismatch")
        for word, pairs in rows:
            excluded = set(paths(grid, word, EIGHT)) - set(pairs)
            if len(pairs) > 1 or excluded:
                print(f"{topic} / {word}   pages {number+3}, {number+23}")
                print("  Allowed:", " | ".join(map(describe, pairs)))
                if excluded:
                    print("  Excluded:", " | ".join(map(describe, sorted(excluded))))
        total += len(rows)
        marked += sum(needed.values())
    return total, marked


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path, help="local copy of word-search-20.pdf")
    args = parser.parse_args()
    try:
        import pymupdf
    except ImportError:
        parser.error("install PyMuPDF for this optional check")
    try:
        data = args.pdf.read_bytes()
        require(hashlib.sha256(data).hexdigest() in (PDF_SHA256, NEW_SHA256),
                "different file version; this check only supports the documented sample")
        with (HERE / "data/source.csv").open(encoding="utf-8-sig", newline="") as f:
            source = list(csv.reader(f))[1:]
        with pymupdf.open(stream=data, filetype="pdf") as doc:
            total, marked = verify(doc, source)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(f"Verified {total} entries, {marked} outlines and {len(source)} grid pairs.")


if __name__ == "__main__":
    main()
