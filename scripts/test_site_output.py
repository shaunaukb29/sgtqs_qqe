#!/usr/bin/env python3
"""Validate the generated Unspool site, SEO metadata, links and browser assets."""

from __future__ import annotations

import json
import re
import struct
from html import unescape
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "website" / "dist"
BASE_URL = "https://unspoolai.vercel.app"
ROUTES = [
    "/", "/how-it-works/", "/compatibility/", "/recovery-evidence/", "/about/",
    "/guides/", "/guides/moov-atom-not-found/", "/guides/recording-interrupted/",
    "/guides/reference-video-for-repair/", "/guides/fragmented-mp4-repair/",
    "/guides/repaired-video-wrong-speed-or-glitches/", "/guides/video-file-full-of-zeros/",
    "/ai-video-repair/", "/mp4-mov-checker/", "/mp4-mov-test-files/",
]
NS = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}


class AuditParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.title_parts: list[str] = []
        self.title_open = False
        self.h1_count = 0
        self.h1_open = False
        self.h1_text: list[str] = []
        self.meta: dict[str, list[str]] = {}
        self.canonicals: list[str] = []
        self.ids: set[str] = set()
        self.links: list[tuple[str, str]] = []
        self.jsonld: list[str] = []
        self.jsonld_open = False
        self.jsonld_parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = {key: (value or "") for key, value in attrs}
        if tag == "title":
            self.title_open = True
        elif tag == "h1":
            self.h1_count += 1
            self.h1_open = True
        elif tag == "meta":
            key = values.get("name", "").lower()
            if key:
                self.meta.setdefault(key, []).append(values.get("content", ""))
        elif tag == "link" and "canonical" in values.get("rel", "").lower().split():
            self.canonicals.append(values.get("href", ""))
        elif tag == "script" and values.get("type", "").lower() == "application/ld+json":
            self.jsonld_open = True
            self.jsonld_parts = []
        element_id = values.get("id")
        if element_id:
            self.ids.add(element_id)
        for attr in ("href", "src"):
            target = values.get(attr, "")
            if target:
                self.links.append((tag, target))

    def handle_data(self, data: str) -> None:
        if self.title_open:
            self.title_parts.append(data)
        if self.h1_open:
            self.h1_text.append(data)
        if self.jsonld_open:
            self.jsonld_parts.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self.title_open = False
        elif tag == "h1":
            self.h1_open = False
        elif tag == "script" and self.jsonld_open:
            payload = "".join(self.jsonld_parts).strip()
            if payload:
                self.jsonld.append(payload)
            self.jsonld_open = False
            self.jsonld_parts = []


def document_path(url_path: str) -> Path:
    clean = url_path.lstrip("/")
    if not clean:
        return DIST / "index.html"
    candidate = DIST / clean
    if candidate.is_dir():
        candidate = candidate / "index.html"
    elif url_path.endswith("/"):
        candidate = candidate / "index.html"
    if not candidate.suffix:
        candidate = candidate / "index.html"
    return candidate


def parse_html(path: Path) -> AuditParser:
    parser = AuditParser()
    parser.feed(path.read_text(encoding="utf-8"))
    parser.close()
    return parser


def main() -> int:
    if not DIST.is_dir():
        raise SystemExit("Missing website/dist. Run python3 website/build_site.py first.")

    page_audits: dict[str, AuditParser] = {}
    titles: set[str] = set()
    canonicals: set[str] = set()

    for route in ROUTES:
        path = document_path(route)
        assert path.is_file(), f"Missing generated route: {route} ({path})"
        audit = parse_html(path)
        page_audits[route] = audit
        title = "".join(audit.title_parts).strip()
        description = audit.meta.get("description", [])
        assert title, f"Missing title on {route}"
        assert title not in titles, f"Duplicate title: {title}"
        titles.add(title)
        assert len(description) == 1 and description[0].strip(), f"Missing/duplicate description on {route}"
        expected_canonical = BASE_URL + route
        assert audit.canonicals == [expected_canonical], f"Bad canonical on {route}: {audit.canonicals}"
        assert expected_canonical not in canonicals, f"Duplicate canonical: {expected_canonical}"
        canonicals.add(expected_canonical)
        assert audit.meta.get("robots", [""])[0].startswith("index, follow"), f"Unexpected robots on {route}"
        assert audit.h1_count == 1, f"Expected one H1 on {route}, got {audit.h1_count}"
        if route == "/":
            assert audit.meta.get("google-site-verification") == ["FwgoslkSBMbkNewUtM7tPOcwkoz7EQWKFT5BbkfiUBA"], "Missing Google Search Console verification tag on homepage."
        else:
            assert not audit.meta.get("google-site-verification"), f"Unexpected verification tag outside homepage: {route}"
        assert "".join(audit.h1_text).strip(), f"Empty H1 on {route}"
        assert audit.jsonld, f"Missing JSON-LD on {route}"
        parsed_schema = [json.loads(block) for block in audit.jsonld]
        if route != "/":
            assert audit.meta.get("author") == ["Unspool project"], f"Missing author attribution on {route}"
            page_html = path.read_text(encoding="utf-8")
            assert 'class="article-meta"' in page_html, f"Missing visible editorial attribution on {route}"
            if route == "/about/":
                about_nodes = [node for payload in parsed_schema for node in payload.get("@graph", []) if node.get("@type") == "AboutPage"]
                assert len(about_nodes) == 1, "About page must use AboutPage structured data."
                assert about_nodes[0].get("dateModified") == "2026-12-28", "Missing About page review date."
            else:
                article_nodes = [node for payload in parsed_schema for node in payload.get("@graph", []) if node.get("@type") == "Article"]
                assert len(article_nodes) == 1, f"Expected one Article schema node on {route}"
                article = article_nodes[0]
                assert article.get("author") == {"@id": f"{BASE_URL}/#org"}, f"Missing Article author on {route}"
                review_dates = {
                    "/mp4-mov-checker/": "2027-01-01",
                    "/mp4-mov-test-files/": "2027-01-01",
                    "/guides/": "2027-01-02",
                    "/ai-video-repair/": "2027-01-02",
                    "/recovery-evidence/": "2027-01-02",
                    "/guides/repaired-video-wrong-speed-or-glitches/": "2027-01-02",
                    "/guides/video-file-full-of-zeros/": "2027-01-02",
                }
                expected_review_date = review_dates.get(route, "2026-12-28")
                assert article.get("dateModified") == expected_review_date, f"Missing substantive review date on {route}"
            for payload in parsed_schema:
                graph_nodes = payload.get("@graph", [])
                assert any(node.get("@type") == "Organization" and node.get("@id") == f"{BASE_URL}/#org" for node in graph_nodes), f"Missing Organization schema on {route}"

    # Social previews are crawlable and use a correctly sized raster image.
    homepage_html = (DIST / "index.html").read_text(encoding="utf-8")
    assert 'property="og:image"' in homepage_html
    assert 'content="summary_large_image"' in homepage_html
    assert 'name="twitter:image"' in homepage_html
    og_image = DIST / "assets" / "unspool-og.png"
    assert og_image.is_file(), "Missing social preview image."
    og_bytes = og_image.read_bytes()
    assert og_bytes[:8] == bytes([137, 80, 78, 71, 13, 10, 26, 10]), "Social preview is not a PNG."
    assert struct.unpack(">II", og_bytes[16:24]) == (1200, 630), "Social preview must be 1200x630."
    wrong_output_html = document_path("/guides/repaired-video-wrong-speed-or-glitches/").read_text(encoding="utf-8")
    wrong_output_text = unescape(re.sub(r"<[^>]+>", " ", wrong_output_html))
    assert "27.7 seconds" in wrong_output_text and "34.6 seconds" in wrong_output_text, "Wrong-speed evidence figures missing."
    assert "77 lines of decoder errors" in wrong_output_text, "Mismatched-resolution evidence missing."
    assert "Node test harness" in wrong_output_text and "not completed browser-interface tests" in wrong_output_text, "Earlier U1 harness limitations must remain explicit."
    for phrase in ("4.010667 seconds", "5.000 seconds", "120 of 120 frames", "24 fps source", "30 fps rather than the source 24 fps", "controlled synthetic browser test", "not an automatic correction or a block"):
        assert phrase.lower() in wrong_output_text.lower(), f"Live browser timing evidence missing or overclaimed: {phrase}"
    zeros_html = document_path("/guides/video-file-full-of-zeros/").read_text(encoding="utf-8")
    zeros_text = unescape(re.sub(r"<[^>]+>", " ", zeros_html)).lower()
    assert "every byte is zero" in zeros_text and "partially overwritten" in zeros_text, "All-zero and partial-zero cases must remain distinct."
    assert "1 mib all-zero file" in zeros_text, "Browser test fixture size and scope must be documented."
    assert "holds only zero bytes where the recording should be" in zeros_text, "Actual all-zero browser diagnosis must be documented."
    assert "the data is not in this file." in zeros_text, "Actual all-zero browser diagnosis must be preserved."
    for phrase in ("4,863,105-byte file", "1 mib (1,048,576-byte) file", "repair control stayed disabled", "no naturally corrupted sd card", "file has the right size but will not play"):
        assert phrase.lower() in zeros_text, f"Live all-zero evidence or scope missing: {phrase}"


    evidence_title = "".join(page_audits["/recovery-evidence/"].title_parts)
    assert "Benchmarks" not in evidence_title, "Evidence title must not overstate benchmark coverage."

    all_html = list(DIST.rglob("*.html"))
    parsed_by_path = {path.resolve(): parse_html(path) for path in all_html}
    for source_path, source_audit in parsed_by_path.items():
        for tag, target in source_audit.links:
            parts = urlsplit(target)
            if parts.scheme or parts.netloc:
                if parts.netloc and parts.netloc not in {"unspoolai.vercel.app"}:
                    continue
            if not parts.path:
                target_path = source_path
            elif parts.path.startswith("/"):
                target_path = document_path(parts.path)
            else:
                target_path = (source_path.parent / parts.path).resolve()
                if target_path.is_dir():
                    target_path = target_path / "index.html"
                elif not target_path.suffix:
                    target_path = target_path / "index.html"
            assert target_path.is_file(), f"Broken {tag} link in {source_path.relative_to(DIST)}: {target}"
            if parts.fragment:
                target_audit = parsed_by_path.get(target_path.resolve())
                if target_audit is None and target_path.suffix == ".html":
                    target_audit = parse_html(target_path)
                assert target_audit is not None and parts.fragment in target_audit.ids, (
                    f"Broken anchor in {source_path.relative_to(DIST)}: {target}"
                )

    # Reject thin indexable pages across the whole site, not only the AI-intent cluster.
    for route in ROUTES:
        page_html = document_path(route).read_text(encoding="utf-8")
        content_html = re.sub(r"(?is)<script\b.*?</script>|<style\b.*?</style>|<nav\b.*?</nav>|<footer\b.*?</footer>", " ", page_html)
        visible_text = unescape(re.sub(r"<[^>]+>", " ", content_html))
        word_count = len(re.findall(r"\b[\w'-]+\b", visible_text))
        minimum_words = 600 if route == "/" else 450
        assert word_count >= minimum_words, f"Thin indexable page: {route} ({word_count} words; expected at least {minimum_words})"

    # Keep one accurate AI-intent explainer; do not split it into near-duplicate pages.
    intent_pages = {
        "/ai-video-repair/": ("visual enhancement", "structural recovery", "does not use ai"),
    }
    for route, required_phrases in intent_pages.items():
        page_html = document_path(route).read_text(encoding="utf-8")
        visible = unescape(re.sub(r"<[^>]+>", " ", page_html)).lower()
        words = re.findall(r"\b[\w'-]+\b", visible)
        assert len(words) >= 350, f"Thin AI-intent landing page: {route} ({len(words)} words)"
        assert len(re.findall(r"<h2\b", page_html, flags=re.IGNORECASE)) >= 5, f"Missing useful sections on {route}"
        for phrase in required_phrases:
            assert phrase in visible, f"Missing intent/scope phrase on {route}: {phrase}"
        internal_links = re.findall(r'href="/[^"]+"', page_html)
        assert len(internal_links) >= 3, f"AI-intent page is not sufficiently connected internally: {route}"

    homepage_text = (DIST / "index.html").read_text(encoding="utf-8")
    reference_guide_text = document_path("/guides/reference-video-for-repair/").read_text(encoding="utf-8")
    interrupted_guide_text = document_path("/guides/recording-interrupted/").read_text(encoding="utf-8")
    checker_page_text = document_path("/mp4-mov-checker/").read_text(encoding="utf-8")
    assert 'href="/guides/repaired-video-wrong-speed-or-glitches/"' in homepage_text
    assert 'href="/guides/repaired-video-wrong-speed-or-glitches/"' in reference_guide_text
    assert 'href="/compatibility/"' in wrong_output_html
    assert 'href="/guides/video-file-full-of-zeros/"' in interrupted_guide_text
    assert 'href="/guides/video-file-full-of-zeros/"' in checker_page_text
    assert 'href="/mp4-mov-checker/"' in zeros_html
    assert 'href="/guides/video-file-full-of-zeros/"' in homepage_text, "Homepage must expose the full-size/all-zero long-tail guide."

    guides_html = document_path("/guides/").read_text(encoding="utf-8")
    for required_guide in (
        "/guides/moov-atom-not-found/",
        "/guides/recording-interrupted/",
        "/guides/reference-video-for-repair/",
        "/guides/fragmented-mp4-repair/",
        "/guides/repaired-video-wrong-speed-or-glitches/",
        "/guides/video-file-full-of-zeros/",
        "/mp4-mov-checker/",
        "/mp4-mov-test-files/",
        "/recovery-evidence/",
    ):
        assert f'href="{required_guide}"' in guides_html, f"Guides hub is missing a useful route: {required_guide}"

    for stale_route in ("/ai-corrupted-video-repair/", "/free-ai-video-repair-online/"):
        for route in ROUTES:
            html = document_path(route).read_text(encoding="utf-8")
            assert f'href="{stale_route}"' not in html, f"Stale internal link to consolidated page {stale_route} in {route}"

    expected_redirects = {
        "/ai-corrupted-video-repair": "/ai-video-repair/",
        "/ai-corrupted-video-repair/": "/ai-video-repair/",
        "/free-ai-video-repair-online": "/ai-video-repair/",
        "/free-ai-video-repair-online/": "/ai-video-repair/",
    }
    for config_path in (ROOT / "vercel.json", ROOT / "website" / "vercel.json"):
        config = json.loads(config_path.read_text(encoding="utf-8"))
        configured = {
            item.get("source"): item.get("destination")
            for item in config.get("redirects", [])
            if item.get("permanent") is True
        }
        for old_path, destination in expected_redirects.items():
            assert configured.get(old_path) == destination, f"Missing permanent redirect in {config_path}: {old_path}"

    sitemap_index = ET.parse(DIST / "sitemap.xml").getroot()
    assert sitemap_index.tag == "{http://www.sitemaps.org/schemas/sitemap/0.9}sitemapindex"
    sitemap_files = [node.text for node in sitemap_index.findall("sm:sitemap/sm:loc", NS)]
    expected_groups = {
        "core": ["/", "/how-it-works/", "/compatibility/", "/recovery-evidence/", "/about/"],
        "guides": [
            "/guides/", "/guides/moov-atom-not-found/", "/guides/recording-interrupted/",
            "/guides/reference-video-for-repair/", "/guides/fragmented-mp4-repair/",
            "/guides/repaired-video-wrong-speed-or-glitches/", "/guides/video-file-full-of-zeros/",
        ],
        "learning": ["/ai-video-repair/"],
        "tools": ["/mp4-mov-checker/", "/mp4-mov-test-files/"],
    }
    assert sitemap_files == [
        f"{BASE_URL}/sitemap-{group}.xml" for group in expected_groups
    ], "Sitemap index must list exactly core, guides, learning and tools sitemaps."

    # URL lastmod values must reflect recorded page changes, and each sitemap-index
    # lastmod must reflect the latest route update in that child sitemap.
    expected_route_lastmods = {
        "/": "2027-01-02",
        "/mp4-mov-checker/": "2027-01-01",
        "/mp4-mov-test-files/": "2027-01-01",
        "/guides/": "2027-01-02",
        "/ai-video-repair/": "2027-01-02",
        "/recovery-evidence/": "2027-01-02",
        "/guides/repaired-video-wrong-speed-or-glitches/": "2027-01-02",
        "/guides/video-file-full-of-zeros/": "2027-01-02",
    }
    fallback_route_lastmod = "2026-12-28"
    index_nodes = sitemap_index.findall("sm:sitemap", NS)
    actual_index_lastmods = [node.find("sm:lastmod", NS).text for node in index_nodes]
    expected_index_lastmods = [
        max(expected_route_lastmods.get(route, fallback_route_lastmod) for route in routes)
        for routes in expected_groups.values()
    ]
    assert actual_index_lastmods == expected_index_lastmods, (
        f"Sitemap-index lastmod values do not match their child sitemap contents: "
        f"{actual_index_lastmods}"
    )

    combined_sitemap_urls: list[str] = []
    for group, expected_routes in expected_groups.items():
        child_path = DIST / f"sitemap-{group}.xml"
        assert child_path.is_file(), f"Missing {group} sitemap."
        child = ET.parse(child_path).getroot()
        assert child.tag == "{http://www.sitemaps.org/schemas/sitemap/0.9}urlset"
        url_nodes = child.findall("sm:url", NS)
        child_urls = [node.find("sm:loc", NS).text for node in url_nodes]
        child_lastmods = [node.find("sm:lastmod", NS).text for node in url_nodes]
        expected_lastmods = [
            expected_route_lastmods.get(route, fallback_route_lastmod) for route in expected_routes
        ]
        assert child_lastmods == expected_lastmods, f"Incorrect page lastmod values in {group} sitemap."
        assert child_urls == [BASE_URL + route for route in expected_routes], f"Incorrect routes in {group} sitemap."
        combined_sitemap_urls.extend(child_urls)

    assert combined_sitemap_urls == [BASE_URL + route for route in ROUTES], "Child sitemaps must cover every indexable route."
    assert len(combined_sitemap_urls) == len(set(combined_sitemap_urls)), "A route appears in multiple child sitemaps."
    robots = (DIST / "robots.txt").read_text(encoding="utf-8")
    assert f"Sitemap: {BASE_URL}/sitemap.xml" in robots
    assert "Disallow:" not in robots

    repair_html = (DIST / "repair" / "index.html").read_text(encoding="utf-8").lower()
    repair_robots = parse_html(DIST / "repair" / "index.html").meta.get("robots", [])
    assert repair_robots == ["noindex, follow"], "Repair iframe should remain noindex."
    assert '<script src="./embed.js"></script>' in repair_html, "Missing CSP-compatible embed script."
    for tag in (
        '<a class="brand" href="/" target="_top"',
        '<a href="/how-it-works/" target="_top"',
        '<a href="/compatibility/" target="_top"',
        '<a href="/recovery-evidence/" target="_top"',
    ):
        assert tag in repair_html, f"Embedded site navigation must escape the iframe: {tag}"
    assert (DIST / "repair" / "embed.js").is_file(), "Missing embed-mode script asset."
    embed_js_output = (DIST / "repair" / "embed.js").read_text(encoding="utf-8")
    assert 'params.get("embed") === "1"' in embed_js_output
    repair_css = (DIST / "repair" / "styles.css").read_text(encoding="utf-8")
    assert "html.embed-mode .site-header" in repair_css
    assert "html.embed-mode .hero" in repair_css
    assert 'src="/repair/?embed=1"' in homepage_html, "Homepage must load repair in embed mode."
    for stale in ("not yet available in browser", "writer integration is pending", "not yet enabled in the browser worker"):
        assert stale not in repair_html, f"Outdated repair claim remains: {stale}"
    assert (DIST / "repair" / "main.js").is_file()
    assert (DIST / "repair" / "recovery.worker.js").is_file()
    wasm = (DIST / "repair" / "wasm" / "footagefix_wasm_bg.wasm").read_bytes()
    assert wasm[:4] == b"\x00asm", "WASM binary magic header is invalid."

    for config_path, expected_output in ((ROOT / "vercel.json", "website/dist"), (ROOT / "website" / "vercel.json", "dist")):
        config = json.loads(config_path.read_text(encoding="utf-8"))
        assert config.get("outputDirectory") == expected_output, f"Wrong outputDirectory in {config_path}"
        assert config.get("trailingSlash") is True, f"trailingSlash must be true in {config_path}"
        headers = {header["key"].lower(): header["value"] for block in config["headers"] for header in block["headers"]}
        assert headers.get("cross-origin-opener-policy") == "same-origin"
        assert headers.get("cross-origin-embedder-policy") == "require-corp"
        assert "wasm-unsafe-eval" in headers.get("content-security-policy", "")
        assert "worker-src 'self' blob:" in headers.get("content-security-policy", "")
        assert any(".wasm" in block["source"] for block in config["headers"])

    assert len(ROUTES) == 15
    indexnow_key = DIST / "7f23885eee2c4289a8a7d3839b7d4697.txt"
    assert indexnow_key.is_file(), "IndexNow verification key must be published at the site root."
    assert indexnow_key.read_text(encoding="utf-8").strip() == "7f23885eee2c4289a8a7d3839b7d4697", "IndexNow key content must match its filename."
    checker_html = document_path("/mp4-mov-checker/").read_text(encoding="utf-8")
    assert 'src="/repair/?embed=1"' in checker_html, "MP4/MOV checker must embed the real workspace."
    assert "Free local MP4/MOV checker" in checker_html
    assert "not uploaded to a remote repair server" in checker_html
    assert '<script src="/assets/weekly-experiment.js" defer></script>' in checker_html
    homepage_tracker = (DIST / "index.html").read_text(encoding="utf-8")
    assert '<script src="/assets/weekly-experiment.js" defer></script>' in homepage_tracker

    samples_html = document_path("/mp4-mov-test-files/").read_text(encoding="utf-8")
    assert "third-party test fixtures" in samples_html.lower()
    assert "CC0" in samples_html
    assert "4f6196621f46dd7ad5a481297d2df9dfb84a1a384741962d406d4b68c2fd325f" in samples_html
    assert "Healthy MP4 files" in samples_html
    assert "Healthy MOV files" in samples_html
    assert "not an Unspool repair result" in samples_html
    assert 'href="/mp4-mov-checker/"' in samples_html
    print(f"SITE_CHECK_OK: {len(ROUTES)} indexable routes across 4 child sitemaps, unique metadata, valid JSON-LD, internal links/assets, sitemap index, noindex tool route and WASM/deployment headers.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
