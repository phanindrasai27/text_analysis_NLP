import csv

import pytest
import textstat

from text_analysis import (STOPWORD_FILES, analyse_folder, compute_metrics,
                           split_sentences, tokenize)

POSITIVE = {"good", "great"}
NEGATIVE = {"bad"}
STOP = {"the", "a"}
TEXT = "The good article is great. A bad one is not good! Great, is it?"


def test_tokenize_keeps_words_and_drops_punctuation_and_numbers():
    assert tokenize("Well, 42 times!") == ["Well", "times"]


def test_split_sentences_ignores_the_empty_pieces():
    assert split_sentences("One. Two!  Three?") == ["One", "Two", "Three"]


def test_compute_metrics_counts_lexicon_words_after_stop_words():
    metrics = compute_metrics("1", TEXT, POSITIVE, NEGATIVE, STOP)
    assert metrics["POSITIVE SCORE"] == 4
    assert metrics["NEGATIVE SCORE"] == 1
    assert metrics["WORD COUNT"] == 12
    assert metrics["SENTENCE COUNT"] == 3
    assert metrics["PERSONAL PRONOUNS"] == 0


def test_compute_metrics_keeps_lexicon_words_that_are_also_stop_words():
    metrics = compute_metrics("1", "good day", POSITIVE, {"good"}, {"good"})
    assert metrics["POSITIVE SCORE"] == 1
    assert metrics["WORD COUNT"] == 1


def test_compute_metrics_names_each_column_for_what_it_holds():
    metrics = compute_metrics("1", TEXT, POSITIVE, NEGATIVE, STOP)
    assert metrics["POLARITY SCORE"] == round(metrics["POLARITY SCORE"], 6)
    assert -1.0 <= metrics["POLARITY SCORE"] <= 1.0
    assert 0.0 <= metrics["SUBJECTIVITY SCORE"] <= 1.0
    assert metrics["PERCENTAGE OF COMPLEX WORDS"] > 1
    assert metrics["FOG INDEX"] == round(
        0.4 * (metrics["AVG WORDS PER SENTENCE"]
               + metrics["PERCENTAGE OF COMPLEX WORDS"]), 6)


def test_compute_metrics_does_not_divide_by_zero_on_empty_text():
    metrics = compute_metrics("1", "", POSITIVE, NEGATIVE, STOP)
    assert metrics["WORD COUNT"] == 0
    assert metrics["SENTENCE COUNT"] == 0
    assert metrics["AVG WORDS PER SENTENCE"] == 0.0
    assert metrics["SYLLABLES PER WORD"] == 0.0


def test_analyse_folder_writes_one_row_per_text_file(tmp_path):
    output_dir = tmp_path / "output"
    output_dir.mkdir()
    (output_dir / "1.txt").write_text(
        "Title: A\n\ntext: The good article is great.", encoding="utf-8")
    (output_dir / "2.txt").write_text(
        "Title: B\n\ntext: A bad one.", encoding="utf-8")

    dictionary_dir = tmp_path / "dict"
    dictionary_dir.mkdir()
    (dictionary_dir / "positive-words.txt").write_text("good\ngreat\n", encoding="latin-1")
    (dictionary_dir / "negative-words.txt").write_text("bad\n", encoding="latin-1")

    stopword_dir = tmp_path / "stop"
    stopword_dir.mkdir()
    for name in STOPWORD_FILES:
        (stopword_dir / name).write_text("the\na\n", encoding="latin-1")

    csv_path = tmp_path / "metrics.csv"
    count = analyse_folder(str(output_dir), str(csv_path),
                           str(dictionary_dir), str(stopword_dir))

    assert count == 2
    with open(csv_path, encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    assert [row["URL_ID"] for row in rows] == ["1", "2"]
    assert rows[0]["POSITIVE SCORE"] == "2"
    assert rows[1]["NEGATIVE SCORE"] == "1"


def test_analyse_folder_says_so_when_there_is_nothing_to_analyse(tmp_path):
    empty = tmp_path / "output"
    empty.mkdir()
    with pytest.raises(FileNotFoundError):
        analyse_folder(str(empty), str(tmp_path / "metrics.csv"),
                       str(tmp_path), str(tmp_path))

def test_compute_metrics_counts_personal_pronouns_over_every_word():
    text = "I wrote my notes. We read our notes, and us too."
    metrics = compute_metrics("1", text, POSITIVE, NEGATIVE,
                              {"i", "my", "we", "our", "us"})
    assert metrics["PERSONAL PRONOUNS"] == 5


def test_syllables_per_word_divides_by_every_word_in_the_text():
    text = "The cat sat on the mat."
    metrics = compute_metrics("1", text, POSITIVE, NEGATIVE, {"the", "on"})
    assert metrics["WORD COUNT"] == 3
    assert metrics["SYLLABLES PER WORD"] == round(
        textstat.syllable_count(text) / len(tokenize(text)), 6)
