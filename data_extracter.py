"""Fetch the article URLs listed in Input.xlsx and save each one as a text file.

Every article is written to `output/<URL_ID>.txt` with its title and body text.
A URL that cannot be fetched, or whose page has no article body, is reported on
stderr and makes the run exit non-zero, so a run that saved nothing cannot look
like a success.
"""

import os
import sys

import pandas as pd
import requests
from bs4 import BeautifulSoup

INPUT_FILE = "Input.xlsx"
OUTPUT_DIR = "output"
TITLE_CLASS = "entry-title"
BODY_CLASS = "td-post-content tagdiv-type"
# The byline the source pages carried inside the article body.
BOILERPLATE = ("Blackcoffer Insights 46: Atishay Jain, Shaheed Sukhdev College "
               "of Business Studies (SSCBS)")
TIMEOUT_SECONDS = 30


def extract_article(html):
    """Return the (title, body) of one article page.

    A missing title or body comes back as an empty string, so the caller can
    decide what to do about it instead of saving "No text found" as the article.
    """
    soup = BeautifulSoup(html, "lxml")

    title_element = soup.find("h1", class_=TITLE_CLASS)
    title = title_element.get_text(strip=True) if title_element else ""

    body_element = soup.find("div", class_=BODY_CLASS)
    body = body_element.get_text() if body_element else ""
    body = body.replace(BOILERPLATE, "").strip()

    return title, body


def save_article(url_id, title, body, output_dir=OUTPUT_DIR):
    """Write one article to `output_dir/<url_id>.txt` and return its path."""
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, "%s.txt" % url_id)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write("Title: %s\n\ntext: %s" % (title, body))
    return path


def fetch_html(url, timeout=TIMEOUT_SECONDS):
    """Download one page and return its HTML."""
    response = requests.get(url, timeout=timeout)
    response.raise_for_status()
    return response.text


def extract_all(frame, output_dir=OUTPUT_DIR, fetch=fetch_html):
    """Save every article in `frame` and return the ones that failed.

    Each failure is a (url_id, url, reason) tuple. Nothing is swallowed: the
    caller decides what to do with the list.
    """
    failures = []
    for _, row in frame.iterrows():
        url_id = str(row["URL_ID"])
        url = row["URL"]
        try:
            html = fetch(url)
        except Exception as exc:
            failures.append((url_id, url, "%s: %s" % (type(exc).__name__, exc)))
            continue

        title, body = extract_article(html)
        if not body:
            failures.append((url_id, url, "the page has no article body"))
            continue

        save_article(url_id, title, body, output_dir)

    return failures


def main(input_file=INPUT_FILE):
    frame = pd.read_excel(input_file)
    failures = extract_all(frame)

    if failures:
        print("%d of %d URLs could not be saved:" % (len(failures), len(frame)),
              file=sys.stderr)
        for url_id, url, reason in failures:
            print("  %s %s: %s" % (url_id, url, reason), file=sys.stderr)
        return 1

    print("Saved all %d articles to %s/" % (len(frame), OUTPUT_DIR))
    return 0


if __name__ == "__main__":
    sys.exit(main())
