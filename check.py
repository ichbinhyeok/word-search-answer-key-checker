"""Trace straight word-search paths in a text grid. Python 3.10+, offline."""
import argparse
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
FOUR = ((0, 1), (1, 0), (1, 1), (1, -1))
EIGHT = FOUR + tuple((-r, -c) for r, c in FOUR)


def letters(s):
    if not re.fullmatch(r"[A-Za-z]+", s):
        raise ValueError(f"expected A-Z letters, got {s!r}")
    return s.upper()


def parse_grid(text):
    rows = [letters("".join(line.split())) for line in text.splitlines() if line.strip()]
    if not rows or len({len(row) for row in rows}) != 1:
        raise ValueError("grid must have nonempty rows of equal width")
    return rows


def parse_list(text):
    terms = [letters(t.strip()) for t in text.splitlines() if t.strip()]
    if not terms:
        raise ValueError("supply at least one word")
    repeated = [w for w, n in Counter(terms).items() if n > 1]
    if repeated:
        raise ValueError("duplicate entries: " + ", ".join(repeated))
    return terms


def paths(grid, word, directions=FOUR):
    """Return one-based endpoints in reading order. Count a palindrome once."""
    height, width = len(grid), len(grid[0])
    result = set()
    for r, line in enumerate(grid):
        for c, ch in enumerate(line):
            if ch != word[0]:
                continue
            for dr, dc in directions:
                y = r + dr * (len(word) - 1)
                x = c + dc * (len(word) - 1)
                if not (0 <= y < height and 0 <= x < width):
                    continue
                if all(grid[r + i * dr][c + i * dc] == letter
                       for i, letter in enumerate(word)):
                    pair = ((r + 1, c + 1), (y + 1, x + 1))
                    if pair[::-1] not in result:
                        result.add(pair)
    return sorted(result)


def describe(pair):
    return " to ".join(f"R{r}C{c}" for r, c in pair)


def inspect(grid, words, directions, printed=None):
    problems = []
    if printed is not None:
        for word in sorted(set(words) - set(printed)):
            problems.append(f"Missing from printed list: {word}")
        for word in sorted(set(printed) - set(words)):
            problems.append(f"Unexpected on printed list: {word}")
    rows = []
    for word in words:
        matches = paths(grid, word, directions)
        if not matches:
            problems.append(f"No allowed path: {word}")
        rows.append((word, matches))
    return rows, problems


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--grid", type=Path, help="one row per line, optional spaces")
    parser.add_argument("--words", type=Path, help="source words, one per line")
    parser.add_argument("--printed", type=Path, help="printed word bank, one per line")
    parser.add_argument("--directions", type=int, choices=(4, 8), default=4)
    args = parser.parse_args(argv)
    if bool(args.grid) != bool(args.words):
        parser.error("use --grid and --words together")

    def read(path):
        return path.read_text(encoding="utf-8-sig")

    try:
        grid = parse_grid(read(args.grid or HERE / "examples/sky.txt"))
        words = parse_list(read(args.words or HERE / "examples/sky-words.txt"))
        printed = parse_list(read(args.printed)) if args.printed else None
        directions = FOUR if args.directions == 4 else EIGHT
        rows, problems = inspect(grid, words, directions, printed)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    for word, matches in rows:
        print(f"{word:<14} {len(matches)}   " + " | ".join(map(describe, matches)))
    print(f"{sum(bool(m) for _, m in rows)}/{len(words)} found in the grid"
          f" using {args.directions} directions. "
          f"{sum(len(m) > 1 for _, m in rows)} with multiple paths.")
    for issue in problems:
        print(issue, file=sys.stderr)
    return int(bool(problems))


if __name__ == "__main__":
    sys.exit(main())
