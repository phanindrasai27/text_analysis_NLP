"""Read the article texts in `output/` and write `output_metrics.csv`.

One row per text file, with the sentiment and readability figures named for
what they actually hold. The positive and negative scores come from the Hu and
Liu opinion lexicon in `MasterDictionary/`; polarity and subjectivity come from
TextBlob. Stop words are dropped before the readability counts, but not before
the lexicon counts, because some sentiment words are also stop words.
"""

import csv
import os
import re
import sys

from textblob import TextBlob
import textstat

OUTPUT_DIR = "output"
OUTPUT_CSV = "output_metrics.csv"
DICTIONARY_DIR = "MasterDictionary"
STOPWORD_DIR = "StopWords"
STOPWORD_FILES = (
    "StopWords_Auditor.txt",
    "StopWords_Currencies.txt",
    "StopWords_DatesandNumbers.txt",
    "StopWords_Generic.txt",
    "StopWords_GenericLong.txt",
    "StopWords_Geographic.txt",
    "StopWords_Names.txt",
)
PERSONAL_PRONOUNS = ("i", "me", "my", "mine", "we", "us", "our", "ours")
LONG_WORD_LENGTH = 5
COMPLEX_WORD_SYLLABLES = 3

WORD = re.compile(r"[A-Za-z']+")
SENTENCE_END = re.compile(r"[.!?]+")


def load_word_list(path):
    """Read one word list into a lower-case set."""
    with open(path, "r", encoding="latin-1") as handle:
        return {line.strip().lower() for line in handle if line.strip()}


def load_lexicons(dictionary_dir=DICTIONARY_DIR):
    """Return the positive and negative word sets."""
    positive = load_word_list(os.path.join(dictionary_dir, "positive-words.txt"))
    negative = load_word_list(os.path.join(dictionary_dir, "negative-words.txt"))
    return positive, negative


def load_stop_words(stopword_dir=STOPWORD_DIR):
    """Return every stop word in `stopword_dir` as one set."""
    words = set()
    for name in STOPWORD_FILES:
        words |= load_word_list(os.path.join(stopword_dir, name))
    return words


def tokenize(text):
    """Split text into words, dropping punctuation and digits."""
    return WORD.findall(text)


def split_sentences(text):
    """Split text into sentences on `.`, `!` and `?`, dropping empty pieces."""
    return [piece.strip() for piece in SENTENCE_END.split(text) if piece.strip()]


def compute_metrics(url_id, text, positive_words, negative_words, stop_words):
    """Return the metrics for one article as a dict of CSV column to value."""
    tokens = tokenize(text)
    content = [token for token in tokens if token.lower() not in stop_words]
    sentences = split_sentences(text)

    word_count = len(content)
    sentence_count = len(sentences)
    long_words = [token for token in content if len(token) > LONG_WORD_LENGTH]
    complex_words = [token for token in content
                     if textstat.syllable_count(token) >= COMPLEX_WORD_SYLLABLES]

    sentiment = TextBlob(text).sentiment

    def ratio(numerator, denominator):
        return round(numerator / denominator, 6) if denominator else 0.0

    avg_words_per_sentence = ratio(word_count, sentence_count)
    percentage_complex_words = ratio(100 * len(complex_words), word_count)

    return {
        "URL_ID": url_id,
        # The lexicon counts run over every word: some sentiment words, "good"
        # among them, are also in the stop-word lists, and dropping them first
        # would quietly lose them.
        "POSITIVE SCORE": sum(1 for token in tokens if token.lower() in positive_words),
        "NEGATIVE SCORE": sum(1 for token in tokens if token.lower() in negative_words),
        "POLARITY SCORE": round(sentiment.polarity, 6),
        "SUBJECTIVITY SCORE": round(sentiment.subjectivity, 6),
        "WORD COUNT": word_count,
        "SENTENCE COUNT": sentence_count,
        "AVG WORDS PER SENTENCE": avg_words_per_sentence,
        "PERCENTAGE OF COMPLEX WORDS": percentage_complex_words,
        "COMPLEX WORD COUNT": len(complex_words),
        "FOG INDEX": round(0.4 * (avg_words_per_sentence + percentage_complex_words), 6),
        "WORDS LONGER THAN FIVE CHARACTERS": len(long_words),
        # Both of these run over every word as well: nearly every pronoun in
        # the list is also a stop word, and the syllable count is taken over
        # the whole text, so the denominator has to be the whole text too.
        "SYLLABLES PER WORD": ratio(textstat.syllable_count(text), len(tokens)),
        "PERSONAL PRONOUNS": sum(1 for token in tokens
                                 if token.lower() in PERSONAL_PRONOUNS),
        "AVG WORD LENGTH": ratio(sum(len(token) for token in content), word_count),
    }


def analyse_folder(output_dir=OUTPUT_DIR, output_csv=OUTPUT_CSV,
                   dictionary_dir=DICTIONARY_DIR, stopword_dir=STOPWORD_DIR):
    """Write one CSV row per text file in `output_dir`. Returns the row count."""
    if not os.path.isdir(output_dir):
        raise FileNotFoundError(
            "there is no %s/ folder, so there is nothing to analyse; run "
            "data_extracter.py first" % output_dir)

    names = sorted(name for name in os.listdir(output_dir) if name.endswith(".txt"))
    if not names:
        raise FileNotFoundError(
            "no .txt files in %s/, so there is nothing to analyse; run "
            "data_extracter.py first" % output_dir)

    positive_words, negative_words = load_lexicons(dictionary_dir)
    stop_words = load_stop_words(stopword_dir)

    rows = []
    for name in names:
        path = os.path.join(output_dir, name)
        with open(path, "r", encoding="utf-8") as handle:
            text = handle.read()
        rows.append(compute_metrics(os.path.splitext(name)[0], text,
                                    positive_words, negative_words, stop_words))

    with open(output_csv, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    return len(rows)


def main():
    try:
        count = analyse_folder()
    except FileNotFoundError as error:
        print(error, file=sys.stderr)
        return 1
    print("Wrote %d rows to %s" % (count, OUTPUT_CSV))
    return 0


if __name__ == "__main__":
    sys.exit(main())
