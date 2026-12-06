#!/usr/bin/env python3
"""Generate XML sitemaps from a list of URLs or by crawling a website."""

import sys
import argparse
from datetime import datetime, timezone
from urllib.parse import urlparse, urljoin
from xml.etree.ElementTree import Element, SubElement, tostring
from xml.dom.minidom import parseString

import requests
from bs4 import BeautifulSoup


NAMESPACE = "http://www.sitemaps.org/schemas/sitemap/0.9"


def crawl(start_url: str, max_pages: int = 100) -> list[str]:
    parsed = urlparse(start_url)
    domain = parsed.netloc
    visited = set()
    to_visit = [start_url]
    found = []

    while to_visit and len(found) < max_pages:
        url = to_visit.pop(0)
        if url in visited:
            continue
        visited.add(url)

        try:
            resp = requests.get(
                url,
                timeout=10,
                headers={"User-Agent": "Sitemap-Generator/1.0"},
            )
            if resp.status_code != 200:
                continue
            if "text/html" not in resp.headers.get("Content-Type", ""):
                continue
        except requests.RequestException:
            continue

        found.append(url)
        print(f"  [{len(found):>3}] {url}")

        soup = BeautifulSoup(resp.text, "html.parser")
        for link in soup.find_all("a", href=True):
            href = urljoin(url, link["href"]).split("#")[0].split("?")[0]
            if urlparse(href).netloc == domain and href not in visited:
                to_visit.append(href)

    return found


def generate_xml(urls: list[str], changefreq: str = "weekly", priority: str = "0.8") -> str:
    urlset = Element("urlset")
    urlset.set("xmlns", NAMESPACE)

    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    for url in urls:
        url_elem = SubElement(urlset, "url")
        SubElement(url_elem, "loc").text = url
        SubElement(url_elem, "lastmod").text = today
        SubElement(url_elem, "changefreq").text = changefreq
        SubElement(url_elem, "priority").text = priority

    raw = tostring(urlset, encoding="unicode")
    pretty = parseString(raw).toprettyxml(indent="  ")
    lines = pretty.split("\n")[1:]
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Generate XML sitemaps")
    parser.add_argument("source", help="URL to crawl or file with URLs")
    parser.add_argument("-o", "--output", default="sitemap.xml", help="Output file (default: sitemap.xml)")
    parser.add_argument("-m", "--max-pages", type=int, default=100, help="Max pages to crawl (default: 100)")
    parser.add_argument("--changefreq", default="weekly", choices=["always", "hourly", "daily", "weekly", "monthly", "yearly", "never"])
    parser.add_argument("--priority", default="0.8", help="Priority value (default: 0.8)")
    args = parser.parse_args()

    if args.source.startswith("http"):
        print(f"\n  Crawling {args.source} (max {args.max_pages} pages)...\n")
        urls = crawl(args.source, args.max_pages)
    else:
        with open(args.source) as f:
            urls = [line.strip() for line in f if line.strip() and not line.startswith("#")]
        print(f"\n  Loaded {len(urls)} URLs from {args.source}\n")

    xml = generate_xml(urls, args.changefreq, args.priority)

    with open(args.output, "w", encoding="utf-8") as f:
        f.write(xml)

    print(f"\n  Sitemap generated: {args.output} ({len(urls)} URLs)\n")


if __name__ == "__main__":
    main()
