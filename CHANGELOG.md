# Changelog

All notable changes to this project are recorded here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Fixed

- `requirements.txt` did not list `lxml`, though `data_extracter.py` asks
  BeautifulSoup to parse with it. On a clean install every URL raised
  `FeatureNotFound`, a bare `except` swallowed it, and the run printed
  "Extraction completed" having written no files. `lxml` is pinned now.
- `data_extracter.py` no longer swallows failures. A URL that raises, or a page
  with no article body, is listed on stderr and the run exits 1, and a missing
  article is no longer saved as the text "No text found".
- Both scripts ran at import, and `text_analysis.py` truncated
  `output_metrics.csv` before reading anything, so neither could be imported or
  tested. They are functions with a `main()` guard now, and the CSV is written
  once, in one pass.
- The column names in `output_metrics.csv` now say what the columns hold.
  `NEGATIVE SCORE` held TextBlob polarity, a duplicate of `POLARITY SCORE`;
  `AVG SENTENCE LENGTH` held a sentence count; the complex-word figures counted
  words longer than five characters. The positive and negative scores are the
  lexicon counts the word lists were loaded for, the complex-word figures use
  three or more syllables, and `WORDS LONGER THAN FIVE CHARACTERS` keeps the old
  five-character measure under its own name.
- `FOG INDEX` used the complex-word count where the formula calls for the
  percentage of complex words; it uses the percentage now.
- The stop-word lists were loaded and never used. They are used now, for the
  word counts and readability figures, while the lexicon counts run over every
  word so a sentiment word that is also a stop word is still counted.

### Added

- Tests for the metric functions, the page parser and the failure reporting,
  run by CI on Python 3.10.
- `CHANGELOG.md`, `requirements-dev.txt` and a CI workflow.

### Removed

- The committed `output_metrics.csv` and `output.xlsx`, both produced by the old
  code and no longer matching the columns above. The code writes a CSV, not a
  workbook, so neither can be regenerated in place: run the two steps to make a
  fresh `output_metrics.csv`. Git history keeps the old tables.
