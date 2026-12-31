"""Reproduce a column boundary error. Optionally inspect three specific Pyoji layouts."""
import csv
import sys
from collections import Counter
from verify_sample import HERE, cells, outlines, require
from check import FOUR, inspect, parse_list


def columns():
    words = (HERE / "data/topics-125.txt").read_text().upper().splitlines()
    require(len(words) == 125 and words[47] == words[54] == "PEACH", "unexpected input")
    require(words[45:60].count("PEACH") == 2, "bad 15-word control")
    for i in range(0, len(words), 25):
        group = words[i:i+25]
        require(len(set(group)) == 25, "repeated entry in original topic")
        yield group[:13]
        yield group[13:]


def verify_pdf(filename, puzzles, offset):
    import pymupdf
    with pymupdf.open(filename) as doc:
        require(len(doc) == offset + 2 * len(puzzles), "layout not supported")
        marks = 0
        for i, expected in enumerate(puzzles, offset):
            page, key = doc[i], doc[i + len(puzzles)]
            grid, _ = cells(page)
            answer, centers = cells(key)
            require(grid == answer, f"page {i+1} grid mismatch")
            for side in (page, key):
                bank = side.get_text().splitlines()[199:199+len(expected)]
                require(bank == expected, f"page {side.number+1} word list mismatch")
            rows, errors = inspect(grid, expected, FOUR, bank)
            require(not errors, str(errors))
            needed = Counter(tuple(sorted(pair)) for _, pairs in rows for pair in pairs)
            require(needed == outlines(key, centers), f"page {key.number+1} outline mismatch")
            marks += sum(needed.values())
        print(len(doc), "pages,", sum(map(len, puzzles)), "entries,", marks, "paths")
        return marks


if __name__ == "__main__":
    with (HERE / "data/source.csv").open(encoding="utf-8-sig", newline="") as f:
        full = [parse_list("\n".join(row[1:])) for row in list(csv.reader(f))[1:] if row]
    split = [part for row in full for part in (row[:8], row[8:])]
    mine = list(columns())
    all_words = [w for group in full + split + mine for w in group]
    require((len(all_words), len(set(all_words))) == (725, 357), "unexpected inputs")
    print("PEACH: rows 48 and 55. Original groups 2 and 3. 10 puzzles, 125 entries.")
    if len(sys.argv) == 4:
        counts = [verify_pdf(p, groups, offset) for p, groups, offset in
                  zip(sys.argv[1:], [full, split, mine], [3, 4, 2])]
        print(len(all_words), "entries,", len(set(all_words)), "unique words,", sum(counts), "paths")
    elif len(sys.argv) != 1:
        sys.exit("Provide either zero files or the 43, 84 and 22 page PDFs in order.")
