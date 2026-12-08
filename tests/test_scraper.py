from unittest.mock import Mock

import pytest
import requests

from polite_scraper.scraper import PoliteScraper, ScrapeError


def make_response(text: str, status_code: int = 200, url: str = "https://example.com"):
    response = Mock()
    response.text = text
    response.status_code = status_code
    response.url = url
    response.raise_for_status.return_value = None
    return response


def test_scrape_extracts_title_headings_and_links():
    session = Mock(spec=requests.Session)
    session.headers = {"User-Agent": "TestBot/1.0"}
    session.get.side_effect = [
        make_response("User-agent: *\\nAllow: /", url="https://example.com/robots.txt"),
        make_response("<html><head><title>Demo</title></head><body><h1>Hello</h1><a href='/about'>About</a></body></html>"),
    ]
    scraper = PoliteScraper(delay=0, session=session)

    result = scraper.scrape("https://example.com")

    assert result.title == "Demo"
    assert result.headings == ["Hello"]
    assert result.links == [{"text": "About", "href": "/about"}]


def test_refuses_url_disallowed_by_robots():
    session = Mock(spec=requests.Session)
    session.headers = {"User-Agent": "TestBot/1.0"}
    session.get.return_value = make_response("User-agent: *\\nDisallow: /private", url="https://example.com/robots.txt")
    scraper = PoliteScraper(delay=0, session=session)

    with pytest.raises(ScrapeError, match="disallowed"):
        scraper.scrape("https://example.com/private")

    assert session.get.call_count == 1


def test_rejects_non_http_url():
    scraper = PoliteScraper(delay=0)
    with pytest.raises(ScrapeError, match="HTTP and HTTPS"):
        scraper.scrape("file:///etc/passwd")
