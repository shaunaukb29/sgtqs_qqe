#!/usr/bin/env python3
"""Playwright UI, responsive, and network-privacy test suite for Milestone F."""

from __future__ import annotations

import functools
import http.server
import socketserver
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

PUBLIC_DIR = Path("web/public").resolve()
FIXTURES_DIR = Path("/tmp/footagefix_validation_fixtures")


def main() -> None:
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(PUBLIC_DIR))
    with socketserver.TCPServer(("127.0.0.1", 0), handler) as httpd:
        port = httpd.server_address[1]
        base_url = f"http://127.0.0.1:{port}"
        thread = threading.Thread(target=httpd.serve_forever, daemon=True)
        thread.start()

        requests_seen: list[dict] = []

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(accept_downloads=True, viewport={"width": 1280, "height": 800})
            page = context.new_page()

            def on_request(req):
                requests_seen.append({"method": req.method, "url": req.url, "resource_type": req.resource_type})

            page.on("request", on_request)
            page.goto(f"{base_url}/index.html", wait_until="networkidle")

            # Verify crawlable SEO elements
            title = page.title()
            assert "Free Online Video Repair" in title
            assert page.locator("h1").inner_text().strip() == "Repair corrupted videos online."

            # Desktop no-overflow check
            overflow_desktop = page.evaluate("() => document.documentElement.scrollWidth > window.innerWidth")
            assert not overflow_desktop, "Horizontal overflow on desktop"

            # Upload truncated_end.mp4 -> Diagnose
            page.locator("#file-input").set_input_files(str(FIXTURES_DIR / "truncated_end.mp4"))
            page.locator("#diag-banner").wait_for(state="visible", timeout=30000)
            diag_text = page.locator("#diag-banner").inner_text()
            print("UI_DIAG:", diag_text)
            assert "remux" in diag_text and "Confirmed structural issue" in diag_text

            # Attempt Video Recovery -> Verify -> Export button visible
            page.locator("#btn-repair").click()
            page.locator("#recovery-banner").wait_for(state="visible", timeout=30000)
            page.locator("#verify-banner").wait_for(state="visible", timeout=30000)
            rec_text = page.locator("#recovery-banner").inner_text()
            ver_text = page.locator("#verify-banner").inner_text()
            print("UI_RECOVERY:", rec_text)
            print("UI_VERIFY:", ver_text)
            assert "Partially recovered" in rec_text
            assert "partially validated" in ver_text
            assert "decoded frames: " in ver_text and "decoded frames: 0" not in ver_text
            assert page.locator("#btn-export").is_visible()

            # Clear Job
            page.locator("#btn-clear").click()
            page.locator("#file-meta").wait_for(state="hidden", timeout=10000)

            # Mobile viewport no-overflow check
            page.set_viewport_size({"width": 390, "height": 844})
            overflow_mobile = page.evaluate("() => document.documentElement.scrollWidth > window.innerWidth")
            assert not overflow_mobile, "Horizontal overflow on mobile 390px"

            browser.close()

        httpd.shutdown()

        # Network privacy audit: only GET requests to local static assets
        non_get = [r for r in requests_seen if r["method"] != "GET"]
        external = [r for r in requests_seen if not r["url"].startswith(base_url)]
        print(f"NETWORK_AUDIT: total_requests={len(requests_seen)}, non_get={len(non_get)}, external={len(external)}")
        for r in requests_seen:
            print(f"  {r['method']} {r['url']} ({r['resource_type']})")
        assert len(non_get) == 0, f"Unexpected non-GET requests: {non_get}"
        assert len(external) == 0, f"Unexpected external requests: {external}"


if __name__ == "__main__":
    main()
