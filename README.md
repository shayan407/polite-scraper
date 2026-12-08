# PoliteScraper

A small, responsible Python web scraper built with Requests and BeautifulSoup. It demonstrates practical scraping fundamentals while prioritizing clear identification, conservative request pacing, and respect for website rules.

## Features

- Checks `robots.txt` before fetching pages (fails closed if the policy cannot be retrieved; a missing file returning HTTP 404 is treated as no published robots policy).
- Uses an identifiable User-Agent.
- Adds a configurable delay between requests to the same host.
- Uses request timeouts and handles common HTTP/network errors.
- Extracts page title, headings, and links.
- Prints results as JSON from the command line.

## Requirements

- Python 3.10+

## Install

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -e .
```

## Usage

```bash
polite-scraper https://example.com --delay 2
```

Or run it from the source tree:

```bash
python -m polite_scraper.cli https://example.com --delay 2
```

The command emits JSON containing the requested URL, page title, headings, and links. Keep the delay conservative and only scrape pages you are permitted to access.

## Responsible use

This project is for learning and legitimate, low-impact data collection. Before scraping a site:

1. Read its terms of service and `robots.txt`.
2. Prefer an official API when one is available.
3. Identify your client honestly and use a reasonable request rate.
4. Do not bypass CAPTCHAs, paywalls, logins, rate limits, or other access controls.
5. Stop if a site owner asks you to stop.

A `robots.txt` check is a useful signal, not legal permission to scrape. You are responsible for complying with applicable laws and site policies.

## Development

```bash
pip install -e ".[dev]"
pytest
```

## License

MIT. See [LICENSE](LICENSE).
