# text_analysis_NLP

Two scripts that turn a list of article URLs into a table of readability and
sentiment scores.

1. `data_extracter.py` reads the article URLs in `Input.xlsx`, fetches each page
   and saves the article's title and text as `output/<URL_ID>.txt`. It fetches
   the pages, so it needs a network connection.
2. `text_analysis.py` reads every file in `output/` and writes
   `output_metrics.csv`: one row per article.

## Setup

```bash
pip install -r requirements.txt
python data_extracter.py     # writes output/*.txt from the URLs in Input.xlsx
python text_analysis.py      # writes output_metrics.csv
```

`requirements.txt` includes `lxml`, which the page parsing uses through
BeautifulSoup; without it every page fails to parse. `text_analysis.py` expects
`output/` to hold at least one `.txt` file, so run `data_extracter.py` first, or
put your own `.txt` files there. If the folder is empty it says so and exits 1.

## When a page cannot be fetched

`data_extracter.py` writes no placeholder file. A URL that fails, or whose page
has no article body, is listed on stderr with the reason, and the run exits 1, so
a run that saved nothing cannot look like a success. The same goes for
`text_analysis.py` with an empty `output/` folder.

## Columns in `output_metrics.csv`

| Column | What it holds |
| --- | --- |
| `URL_ID` | the text file's name without `.txt` |
| `POSITIVE SCORE` | words found in the Hu and Liu positive list, counted over every word in the text |
| `NEGATIVE SCORE` | words found in the Hu and Liu negative list, counted the same way |
| `POLARITY SCORE` | TextBlob polarity, from -1 to 1 |
| `SUBJECTIVITY SCORE` | TextBlob subjectivity, from 0 to 1 |
| `WORD COUNT` | words left after the stop words are dropped |
| `SENTENCE COUNT` | sentences, split on `.`, `!` and `?` |
| `AVG WORDS PER SENTENCE` | word count divided by sentence count |
| `PERCENTAGE OF COMPLEX WORDS` | words of three or more syllables, as a percentage of the word count |
| `COMPLEX WORD COUNT` | words of three or more syllables |
| `FOG INDEX` | 0.4 x (average words per sentence + percentage of complex words) |
| `WORDS LONGER THAN FIVE CHARACTERS` | a separate count of long words, which is not the complex-word count |
| `SYLLABLES PER WORD` | syllables in the text divided by the number of words in it |
| `PERSONAL PRONOUNS` | first-person pronouns: I, me, my, mine, we, us, our, ours, counted over every word |
| `AVG WORD LENGTH` | average characters per word |

The lexicon counts, the pronoun count and the syllable count run over every
word, because some sentiment words are also listed as stop words ("good" is one)
and nearly every pronoun in the list is one too. The word counts and the
readability figures use the text with the stop words dropped.
Stop words are the seven lists in `StopWords/`. The word lists are third-party;
see `NOTICE`.

## Tests

```bash
pip install -r requirements.txt -r requirements-dev.txt
python -m pytest -q
```

The tests use a saved HTML page and a fake fetch, so they do not need the
network. CI runs the same command on Python 3.10 for pushes to `main` and for
pull requests.

## Layout

- `Input.xlsx` - the article list (URL_ID and URL); see `NOTICE`
- `data_extracter.py` - the fetch step
- `text_analysis.py` - the analysis step
- `MasterDictionary/` - the positive and negative word lists used by the
  analysis; see `NOTICE`
- `StopWords/` - the stop-word lists
- `tests/` - tests for both scripts
- `scut_work.ipynb` - the notebook the scripts came from, kept as it was and not
  kept in step with the fixes below

## License

MIT for the analysis code. See `LICENSE`. The input list and the word lists are
third-party and are not covered: see `NOTICE`.
