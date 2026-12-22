# text_analysis_NLP

Two scripts that turn a list of article URLs into a table of readability and
sentiment scores.

1. `data_extracter.py` reads the article URLs in `Input.xlsx` and saves each
   article's text as a file in `output/`. It fetches the pages, so it needs a
   network connection.
2. `text_analysis.py` reads every file in `output/` and writes
   `output_metrics.csv`: positive and negative scores, polarity, subjectivity,
   average sentence length, percentage of complex words, FOG index, complex word
   count, word count, syllables per word and average words per sentence.

## Setup

```bash
pip install -r requirements.txt
python data_extracter.py     # writes output/*.txt from the URLs in Input.xlsx
python text_analysis.py      # writes output_metrics.csv
```

`text_analysis.py` expects `output/` to exist and to hold at least one text
file, so run `data_extracter.py` first, or put your own `.txt` files there.

## Layout

- `Input.xlsx` - the article list (URL_ID and URL); see `NOTICE`
- `data_extracter.py` - the fetch step
- `text_analysis.py` - the analysis step
- `MasterDictionary/` - the positive and negative word lists used by the
  analysis; see `NOTICE`
- `StopWords_*.txt` - stop-word lists
- `scut_work.ipynb` - the notebook the scripts came from

## License

MIT for the analysis code. See `LICENSE`. The input list and the word lists are
third-party and are not covered: see `NOTICE`.
