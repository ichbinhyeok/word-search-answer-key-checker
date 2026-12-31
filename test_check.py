import csv
import io
import unittest
from contextlib import redirect_stdout, redirect_stderr
from collections import Counter
from check import HERE, FOUR, EIGHT, parse_grid, parse_list, paths, inspect, main, describe


class TraceTests(unittest.TestCase):
    def example(self, name):
        folder = HERE / "examples"
        return (parse_grid((folder / f"{name}.txt").read_text()),
                parse_list((folder / f"{name}-words.txt").read_text()))

    def test_nested_word(self):
        grid, words = self.example("sky")
        self.assertEqual(len(words), 15)
        self.assertEqual(paths(grid, "RAIN"), [((1, 13), (4, 10)), ((13, 11), (13, 14))])
        self.assertEqual(paths(grid, "RAINBOW"), [((1, 13), (7, 7))])

    def test_direction_rule(self):
        grid, _ = self.example("workshop")
        self.assertEqual(paths(grid, "SAW", FOUR), [((1, 11), (1, 13))])
        self.assertEqual(paths(grid, "SAW", EIGHT)[1], ((4, 9), (2, 9)))

    def test_missing_in_two_places(self):
        grid, words = self.example("broken")
        bank = parse_list((HERE / "examples/broken-printed.txt").read_text())
        self.assertEqual(inspect(grid, words, FOUR, bank)[1],
                         ["Missing from printed list: SUN", "No allowed path: SUN"])

    def test_only_grid_missing(self):
        self.assertEqual(inspect(["CAT"], ["SUN"], FOUR, ["SUN"])[1],
                         ["No allowed path: SUN"])

    def test_word_bank_mismatch(self):
        self.assertEqual(inspect(["CATS"], ["CAT"], FOUR, ["DOG"])[1],
                         ["Missing from printed list: CAT", "Unexpected on printed list: DOG"])

    def test_no_wrap_or_bent_paths(self):
        self.assertEqual(paths(["XXA", "BCX"], "ABC", EIGHT), [])
        self.assertEqual(paths(["AB", "XC"], "ABC", EIGHT), [])

    def test_reject_bad_inputs(self):
        for fn, data in [(parse_grid, "C AT\nON"), (parse_grid, ""),
                         (parse_grid, "AB?"), (parse_list, "Dog\ndog"),
                         (parse_list, ""), (parse_list, "Straße")]:
            with self.subTest(data=data), self.assertRaises(ValueError):
                fn(data)

    def test_palindrome_is_one_geometric_path(self):
        self.assertEqual(len(paths(["LEVEL"], "LEVEL", EIGHT)), 1)
        self.assertEqual(len(paths(["A"], "A", EIGHT)), 1)

    def test_cli_success_and_failure(self):
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            self.assertEqual(main([]), 0)
            folder = HERE / "examples"
            self.assertEqual(main(["--grid", str(folder / "broken.txt"),
                                   "--words", str(folder / "broken-words.txt")]), 1)

    def test_saved_rows_match_detailed_paths(self):
        def load(name):
            with (HERE / "data" / name).open(encoding="utf-8-sig", newline="") as f:
                return list(csv.reader(f))[1:]

        source = load("source.csv")
        summary = load("comparison.csv")
        detail = load("paths.csv")
        self.assertEqual((len(source), len(summary), len(detail)), (20, 900, 916))
        names = {"pyoji": "Pyoji", "wpg": "Word Puzzle Generator", "maker": "Makerfern"}
        self.assertEqual(Counter(row[0] for row in summary), Counter(dict.fromkeys(names, 300)))
        self.assertEqual(len({tuple(row[:3]) for row in summary}), 900)
        remaining = Counter(tuple(row) for row in detail)
        for tool, r, c, word, puzzle, page, key, count, marked, all_ends, key_ends in summary:
            self.assertEqual(source[int(r)-2][int(c)-1].upper(), word)
            self.assertEqual(int(puzzle), int(r)-1)
            ends, ink = all_ends.split(" | "), key_ends.split(" | ")
            self.assertEqual((len(ends), len(ink)), (int(count), int(marked)))
            self.assertTrue(set(ink) <= set(ends))
            for end in ends:
                pts = [tuple(map(int, xy.split(","))) for xy in end.split("-")]
                base = (names[tool], source[int(r)-2][0], chr(64+int(c))+r, word,
                        puzzle, page, key, "14" if tool == "pyoji" else "15")
                mark = "yes" if end in ink else "no"
                option = base + (describe(pts), mark)
                if not remaining[option]:
                    option = base + (describe(pts[::-1]), mark)
                self.assertGreater(remaining[option], 0)
                remaining[option] -= 1
        self.assertFalse(+remaining)


if __name__ == "__main__":
    unittest.main()
