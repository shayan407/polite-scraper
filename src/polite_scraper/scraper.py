"""Responsible, deliberately simple HTML scraping utilities."""

from __future__ import annotations

import time
from dataclasses import dataclass
from threading import Lock
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup


class ScrapeError(RuntimeError):
    """Raised when a page cannot be fetched or should not be fetched."""


@dataclass
class ScrapeResult:
    url: str
    status_code: int
    title: str | None
    headings: list[str]
    links: list[dict[str, str]]

    def to_dict(self) -> dict:
        return {
            "url": self.url,
            "status_code": self.status_code,
            "title": self.title,
            "headings": self.headings,
            "links": self.links,
        }


class PoliteScraper:
    """Fetch pages with robots checks and a per-host minimum delay."""

    def __init__(
        self,
        user_agent: str = "PoliteScraper/0.1 (+https://github.com/shayan407/polite-scraper)",
        delay: float = 2.0,
        timeout: float = 10.0,
        session: requests.Session | None = None,
    ) -> None:
        if delay < 0:
            raise ValueError("delay must be zero or greater")
        if timeout <= 0:
            raise ValueError("timeout must be greater than zero")
        self.delay = delay
        self.timeout = timeout
        self.session = session or requests.Session()
        self.session.headers.update({"User-Agent": user_agent})
        self._last_request: dict[str, float] = {}
        self._lock = Lock()
        self._robots_cache: dict[str, RobotFileParser] = {}

    @staticmethod
    def _origin(url: str) -> str:
        parsed = urlparse(url)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            raise ScrapeError("Only valid HTTP and HTTPS URLs are supported")
        return f"{parsed.scheme}://{parsed.netloc}"

    def _robots_parser(self, origin: str) -> RobotFileParser:
        if origin in self._robots_cache:
            return self._robots_cache[origin]
        parser = RobotFileParser()
        robots_url = f"{origin}/robots.txt"
        try:
            response = self.session.get(robots_url, timeout=self.timeout)
            if response.status_code == 404:
                parser.parse([])
            else:
                response.raise_for_status()
                parser.parse(response.text.splitlines())
        except requests.RequestException as exc:
            raise ScrapeError(f"Could not check robots.txt at {robots_url}: {exc}") from exc
        self._robots_cache[origin] = parser
        return parser

    def _wait(self, origin: str) -> None:
        with self._lock:
            now = time.monotonic()
            previous = self._last_request.get(origin)
            if previous is not None:
                remaining = self.delay - (now - previous)
                if remaining > 0:
                    time.sleep(remaining)
            self._last_request[origin] = time.monotonic()

    def scrape(self, url: str) -> ScrapeResult:
        origin = self._origin(url)
        robots = self._robots_parser(origin)
        user_agent = self.session.headers.get("User-Agent", "*")
        if not robots.can_fetch(user_agent, url):
            raise ScrapeError(f"Scraping is disallowed by robots.txt: {url}")

        self._wait(origin)
        try:
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()
        except requests.RequestException as exc:
            raise ScrapeError(f"Request failed for {url}: {exc}") from exc

        soup = BeautifulSoup(response.text, "html.parser")
        title = soup.title.get_text(" ", strip=True) if soup.title else None
        headings = [tag.get_text(" ", strip=True) for tag in soup.find_all(["h1", "h2", "h3"])]
        links = []
        for anchor in soup.find_all("a", href=True):
            links.append({"text": anchor.get_text(" ", strip=True), "href": anchor["href"]})

        return ScrapeResult(
            url=response.url,
            status_code=response.status_code,
            title=title,
            headings=headings,
            links=links,
        )
