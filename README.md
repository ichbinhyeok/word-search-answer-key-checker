# Word search answer key checker

Does the word list match the grid? Can two solutions both be right? Trace every straight path in a text grid on your own computer. Compare the original list to the printed list, then check the answer key against the coordinates.

**[Try the puzzle](examples/sky.txt) · [See the solution](sky-key.png) · [Get the 20-topic CSV](data/source.csv) · [Open the sample PDF at puzzle 10](https://pyoji.com/tools/print-word-search-twenty#page=13)**

## Make a word search book from a CSV

**[Download Word Search Studio for free (ZIP, 152 KB)](https://github.com/ichbinhyeok/word-search-answer-key-checker/releases/download/studio-v1.0.0/Pyoji-Word-Search-Studio-v1.zip)** · [What's in the kit](https://github.com/ichbinhyeok/word-search-answer-key-checker/releases/tag/studio-v1.0.0)

Extract the ZIP and open **Word-Search-Studio.html** in a desktop browser. It runs offline with JavaScript enabled. You can make a book without Python, Excel or an account.

1. Choose **Load sample**. Select RAIN in Sky. The two paths start at R1C13 and R13C11. Check cell C11 in **Answer-Paths.csv** against pages 13 and 33 of the included book.
2. Edit a copy of **Topics.csv**. Keep the header, put a topic in A and 15 words in B through P. Use 3–12 English letters per word. A gap or a repeated word in a row stops export and identifies the cell.
3. Choose **Open CSV** and enter your title. Download the US Letter PDF and the answer paths for the same layout. The book includes a contents section, puzzles and full-page keys. The sample has 20 topics, 300 entries and 301 valid paths in 43 pages.

The offline edition handles up to 100 rows and uses 14 × 14 grids with four directions. For [lists of different lengths](https://pyoji.com/tools/word-search-csv-checker?utm_source=github&utm_medium=referral&utm_campaign=word_search_kit&utm_content=readme), the online checker accepts 3–15 words per row. Use your own lists for publication. Check your printer's requirements separately.

![Find RAIN twice in the 14 by 14 grid from puzzle 10. Read right, down or diagonally down.](sky.png)

## Check an existing puzzle with Python

Download the [Python checker source](https://github.com/ichbinhyeok/word-search-answer-key-checker/archive/refs/heads/main.zip), unzip it and run the following commands in that directory. Python 3.10 or later is enough. The text checker has no package dependencies, account or network calls.

```sh
python check.py
python -B -m unittest -v
```

In the default example, all 15 words appear. One has two paths.

```text
RAIN           2   R1C13 to R4C10 | R13C11 to R13C14
RAINBOW        1   R1C13 to R7C7
```

Count rows from the top and columns from the left, starting at 1. The first RAIN shares four cells with RAINBOW. The other is near the bottom of the puzzle. [Page 33 of the PDF](https://pyoji.com/tools/print-word-search-twenty#page=33) outlines both.

## Check your own puzzle

Put one grid row on each line in a UTF-8 text file, like [sky.txt](examples/sky.txt). Spaces between letters are optional. Put one word per line in a second file, like [sky-words.txt](examples/sky-words.txt). Use the original list if you have it. Copying only the printed bank can hide an omission.

```sh
python check.py --grid examples/workshop.txt --words examples/workshop-words.txt
python check.py --grid examples/workshop.txt --words examples/workshop-words.txt --directions 8
```

Watch **SAW**. The default four directions are right, down, down-left and down-right. Eight directions also finds a path running up from row 4 to row 2. [The printed instructions](https://pyoji.com/tools/print-word-search-twenty#page=18) exclude that path.

To check the printed bank as well, add a third file. This intentionally broken example drops SUN from both places.

```sh
python check.py --grid examples/broken.txt --words examples/broken-words.txt --printed examples/broken-printed.txt
```

Expected diagnostics and exit status 1

```text
Missing from printed list: SUN
No allowed path: SUN
```

| Exit | Meaning |
| --- | --- |
| 0 | All source words have an allowed path. The printed list matches if supplied. |
| 1 | A word has no allowed path or the printed list differs. |
| 2 | Check the arguments, file names or input format. |

Rectangular grids and English A–Z words are supported. Case is ignored. Blank lines are skipped and duplicate words are rejected. A palindrome counts once per physical path. The checker does not wrap across edges, bend around corners or read images. A second path alone is never a failure. The text checker reports coordinates for you to compare with your own key.

## Verify the actual PDF outlines

An optional, separate check works with [this exact 43-page sample](https://pyoji.com/tools/print-word-search-twenty). Save it as `word-search-20.pdf`. Use a local virtual environment for the optional dependency. Tested with PyMuPDF 1.28.0.

```sh
python -m pip install PyMuPDF
python verify_sample.py word-search-20.pdf
```

Expected final line

```text
Verified 300 entries, 301 outlines and 20 grid pairs.
```

The script verifies the file version, compares each printed word bank to its source row, checks that puzzle and key grids agree, then matches the rounded ends of the drawn outlines to cell centers. It rejects other PDFs because a different layout or drawing method needs its own extraction rules.

## Three exports from the same lists

[Read the illustrated comparison on Medium](https://medium.com/@shinhyeok22/we-tested-3-word-search-makers-with-the-same-300-entries-all-three-hid-rain-twice-53dd65e1e3a0) to see where the short answer ends inside the longer one and why an eight-direction search can overcount.

We make Pyoji. We tested one export from each tool on December 31, 2026. The same 20 themes each had 15 entries, with 295 distinct spellings across the book. Each tool got the input format it expects. All three kept the groups together and showed at least one answer mark for every entry.

| Tool | Input | Grid | Pages | Puzzle 10 → key | Separate RAIN marks |
| --- | --- | --- | ---: | --- | ---: |
| [Word Puzzle Generator](https://wordpuzzlegenerator.com/kdp-word-search-generator/) | Title and word per row | 15 × 15 | 26 | 11 → 24 | 1 |
| [Makerfern](https://makerfern.com/word-search-maker) | 20 lists added individually | 15 × 15 | 40 | 10 → 30 | 1 |
| [Pyoji](https://pyoji.com/tools/word-search-csv-checker?utm_source=github&utm_medium=referral&utm_campaign=rain) | One row per topic | 14 × 14 | 43 | 13 → 33 | 2 |

All three marked the standalone RAIN and the full RAINBOW. Only Pyoji added a shorter outline ending at N inside RAINBOW. Showing one path per word is a valid convention.

- [Master input](data/source.csv) uses topic in column A and words in B through P. Sky is row 11.
- [Comparison](data/comparison.csv) records 900 entries. Tool IDs are `wpg`, `maker` and `pyoji`. Endpoints are sorted by cell position. Row and column refer to the master input.
- [Detailed paths](data/paths.csv) puts all 916 paths in reading order. Of those, 901 had matching marks. The scan includes all eight directions, even when the printed rules exclude some. The other 15 paths are **not** 15 missing answers.
- [Method and findings](https://pyoji.com/guides/kdp-book-maker-comparison?utm_source=github&utm_medium=referral&utm_campaign=rain#word-search-test) cover the tested exports. Regenerating a puzzle can change its grid.

The tests cross-check the two result tables against the original lists. The optional PDF check independently reads the Pyoji file. We do not redistribute the other two books, so their rows are observations from our trial. The diagrams redraw the Pyoji grid from the published PDF with AI-assisted code.

Please use synthetic examples in public issues. Keep client word lists and unpublished books on your computer.

## PEACH twice, without a duplicate inside a topic

I make Pyoji. Run `python -B verify_editions.py` for a local input check. The [one-column exercise](data/topics-125.txt) has five consecutive topics of 25. A guess of 15 puts rows 48 and 55 together. Choosing 25 keeps PEACH in both colors and fruit. Splitting each original group into 13 and 12 gives ten puzzles.

To repeat the PDF check with PyMuPDF installed, save these three practice books locally.

1. Save the [43-page book](https://pyoji.com/tools/print-word-search-twenty) as `whole.pdf`.
2. In the [CSV checker](https://pyoji.com/tools/word-search-csv-checker?utm_source=github), use [the 20-topic file](data/source.csv), choose a maximum of 12, approve 8 + 7, then export the 40-puzzle book as `split.pdf`.
3. Paste the 125 lines, set the original size to 25 and the output limit to 15. Approve 13 + 12 and export as `mine.pdf`.

```sh
python -B verify_editions.py whole.pdf split.pdf mine.pdf
```

The January 1, 2027 controls yielded 301, 300 and 125 marked paths respectively. The first two books reuse the same words. That makes 725 printed entries, 357 unique words and 726 marked paths. RAIN has two valid paths in puzzle 10 of the first file. This exercise expects the three specific 14 × 14 text layouts and curved key outlines, with right, down and both downward diagonals enabled. A different grid may yield different totals. [Method and limitations](https://pyoji.com/research/word-search-pdf-answer-audit?utm_source=github) · [Check a supported book](https://pyoji.com/tools/word-search-book-audit?utm_source=github).
