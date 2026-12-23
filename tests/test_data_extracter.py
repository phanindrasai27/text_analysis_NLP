import pandas as pd

from data_extracter import extract_all, extract_article, save_article

PAGE = """<html><body>
<h1 class="entry-title">A title</h1>
<div class="td-post-content tagdiv-type">
<p>Body text one.</p>
<p>Blackcoffer Insights 46: Atishay Jain, Shaheed Sukhdev College of Business Studies (SSCBS)</p>
</div></body></html>"""

EMPTY_PAGE = "<html><body><p>nothing here</p></body></html>"


def test_extract_article_returns_the_title_and_the_body_without_the_byline():
    title, body = extract_article(PAGE)
    assert title == "A title"
    assert "Body text one." in body
    assert "Blackcoffer" not in body


def test_extract_article_returns_empty_strings_when_the_page_has_no_article():
    assert extract_article(EMPTY_PAGE) == ("", "")


def test_saved_file_holds_the_title_and_the_body(tmp_path):
    path = save_article("7", "T", "B", output_dir=str(tmp_path))
    with open(path, encoding="utf-8") as handle:
        assert handle.read() == "Title: T\n\ntext: B"


def test_extract_all_saves_the_good_urls_and_reports_the_rest(tmp_path):
    frame = pd.DataFrame({"URL_ID": [1, 2, 3], "URL": ["good", "bad", "empty"]})

    def fetch(url):
        if url == "good":
            return PAGE
        if url == "bad":
            raise ConnectionError("boom")
        return EMPTY_PAGE

    failures = extract_all(frame, output_dir=str(tmp_path), fetch=fetch)

    assert sorted(path.name for path in tmp_path.iterdir()) == ["1.txt"]
    reasons = {url_id: reason for url_id, _, reason in failures}
    assert reasons["2"].startswith("ConnectionError")
    assert "no article body" in reasons["3"]
