#!/usr/bin/env python3
"""Static SEO regression checks for the Dumb or Genius GitHub Pages site."""

from html.parser import HTMLParser
from pathlib import Path
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
BASE = "https://dog.koungasolutions.co.nz"
EXPECTED = {
    "index.html": f"{BASE}/",
    "age-suitability.html": f"{BASE}/age-suitability.html",
    "child-safety.html": f"{BASE}/child-safety.html",
    "privacy.html": f"{BASE}/privacy.html",
    "terms.html": f"{BASE}/terms.html",
}


class SEOParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.canonicals = []
        self.og_urls = []
        self.links = []
        self.json_ld = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "link" and "canonical" in attrs.get("rel", "").lower().split():
            self.canonicals.append(attrs.get("href", ""))
        if tag == "meta" and attrs.get("property") == "og:url":
            self.og_urls.append(attrs.get("content", ""))
        if tag == "a":
            self.links.append(attrs.get("href", ""))
        if tag == "script" and attrs.get("type") == "application/ld+json":
            self.json_ld.append("")

    def handle_data(self, data):
        if self.json_ld:
            self.json_ld[-1] += data


def main():
    errors = []
    parsed = {}
    for filename, canonical in EXPECTED.items():
        parser = SEOParser()
        parser.feed((ROOT / filename).read_text(encoding="utf-8"))
        parsed[filename] = parser
        if parser.canonicals != [canonical]:
            errors.append(f"{filename}: expected one canonical {canonical!r}, got {parser.canonicals!r}")
        if parser.og_urls != [canonical]:
            errors.append(f"{filename}: expected one Open Graph URL matching canonical {canonical!r}")
        if any("index.html" in href for href in parser.links):
            errors.append(f"{filename}: internal navigation should not link to index.html")
        for block in parser.json_ld:
            if BASE in block and f'"url"' in block and canonical not in block:
                errors.append(f"{filename}: structured data URL does not match its canonical")

    sitemap_path = ROOT / "sitemap.xml"
    try:
        tree = ET.parse(sitemap_path)
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        sitemap_urls = [node.text for node in tree.findall("sm:url/sm:loc", ns)]
        if set(sitemap_urls) != set(EXPECTED.values()):
            errors.append("sitemap.xml: URLs must exactly match the independent canonical pages")
    except (ET.ParseError, OSError) as exc:
        errors.append(f"sitemap.xml: could not parse sitemap ({exc})")

    robots_path = ROOT / "robots.txt"
    robots = robots_path.read_text(encoding="utf-8") if robots_path.exists() else ""
    if "User-agent: *" not in robots or "Allow: /" not in robots:
        errors.append("robots.txt: site should be crawlable")
    if f"Sitemap: {BASE}/sitemap.xml" not in robots:
        errors.append("robots.txt: must reference the preferred HTTPS sitemap URL")

    if errors:
        for error in errors:
            print(f"FAIL: {error}")
        raise SystemExit(1)
    print(f"PASS: {len(EXPECTED)} independent HTML canonicals, Open Graph, navigation, sitemap, and robots checks")


if __name__ == "__main__":
    main()
