"""Command-line entry point for PoliteScraper."""

import argparse
import json
import sys

from .scraper import PoliteScraper, ScrapeError


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch a page politely and extract basic HTML content.")
    parser.add_argument("url", help="HTTP or HTTPS page URL to fetch")
    parser.add_argument("--delay", type=float, default=2.0, help="Minimum seconds between requests to the same host (default: 2)")
    parser.add_argument("--timeout", type=float, default=10.0, help="Request timeout in seconds (default: 10)")
    args = parser.parse_args()

    try:
        result = PoliteScraper(delay=args.delay, timeout=args.timeout).scrape(args.url)
    except (ScrapeError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc

    print(json.dumps(result.to_dict(), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
