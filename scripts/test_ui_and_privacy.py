#!/usr/bin/env python3
"""Browser smoke and privacy test for the generated Unspool site (no media fixture required)."""

from __future__ import annotations

import functools
import http.server
import mimetypes
import socketserver
import threading
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

PUBLIC_DIR = Path("website/dist").resolve()


class IsolatedHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(PUBLIC_DIR), **kwargs)

    def end_headers(self):
        self.send_header("Cross-Origin-Opener-Policy", "same-origin")
        self.send_header("Cross-Origin-Embedder-Policy", "require-corp")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        self.send_header("X-Frame-Options", "SAMEORIGIN")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; base-uri 'self'; object-src 'none'; frame-ancestors 'self'; form-action 'self'; "
            "img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self' 'wasm-unsafe-eval'; "
            "worker-src 'self' blob:; connect-src 'self'; font-src 'self'; frame-src 'self'",
        )
        super().end_headers()

    def log_message(self, *_args):
        pass


def main() -> None:
    if not (PUBLIC_DIR / "index.html").is_file():
        raise SystemExit("Missing website/dist/index.html. Build the site first.")
    mimetypes.add_type("application/wasm", ".wasm")

    requests_seen: list[dict[str, str]] = []
    with socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(IsolatedHandler)) as httpd:
        port = httpd.server_address[1]
        base_url = f"http://127.0.0.1:{port}"
        threading.Thread(target=httpd.serve_forever, daemon=True).start()

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(viewport={"width": 1280, "height": 900})
            page = context.new_page()
            page.on("request", lambda req: requests_seen.append({
                "method": req.method, "url": req.url, "resource_type": req.resource_type
            }))
            page.goto(base_url, wait_until="networkidle")
            assert "Free Online Video Repair" in page.title()
            assert page.locator("h1").count() == 1
            assert page.locator("link[rel='canonical']").get_attribute("href") == "https://unspoolai.vercel.app/"
            assert page.locator("#repair-workspace iframe").count() == 1

            frame = page.frame_locator('iframe[title="Unspool Browser Video Repair Workspace"]')
            frame.locator("#drop-zone").wait_for(state="visible", timeout=15000)
            assert frame.locator("#file-input").count() == 1
            assert frame.locator("#btn-repair").is_disabled()
            isolated = frame.locator("body").evaluate("() => self.crossOriginIsolated")
            assert isolated, "Repair iframe is not cross-origin isolated; SharedArrayBuffer cancellation will be unavailable."
            shared_array_buffer = frame.locator("body").evaluate("() => typeof SharedArrayBuffer !== 'undefined'")
            assert shared_array_buffer, "SharedArrayBuffer unavailable inside repair iframe."

            desktop_overflow = page.evaluate("() => document.documentElement.scrollWidth > window.innerWidth")
            assert not desktop_overflow, "Horizontal overflow at desktop width."
            page.set_viewport_size({"width": 390, "height": 844})
            mobile_overflow = page.evaluate("() => document.documentElement.scrollWidth > window.innerWidth")
            assert not mobile_overflow, "Horizontal overflow at 390px mobile width."
            inner_mobile_overflow = frame.locator("html").evaluate("el => el.scrollWidth > window.innerWidth")
            assert not inner_mobile_overflow, "Repair workspace overflows horizontally at 390px."

            page.goto(f"{base_url}/compatibility/", wait_until="networkidle")
            assert "compatibility" in page.title().lower()
            assert page.locator("h1").count() == 1
            browser.close()
            context.close()

        httpd.shutdown()

    allowed_analytics_hosts = {
        "www.googletagmanager.com",
        "www.google-analytics.com",
        "region1.google-analytics.com",
    }
    external = [
        req for req in requests_seen
        if urlsplit(req["url"]).netloc != f"127.0.0.1:{port}"
        and urlsplit(req["url"]).netloc not in allowed_analytics_hosts
    ]
    non_get = [
        req for req in requests_seen
        if req["method"] != "GET"
        and urlsplit(req["url"]).netloc not in allowed_analytics_hosts
    ]
    assert not external, f"External requests detected: {external}"
    assert not non_get, f"Unexpected non-GET requests detected: {non_get}"
    print(f"UI_PRIVACY_OK: {len(requests_seen)} requests checked (analytics allowlisted); repair iframe, COI, SharedArrayBuffer, desktop and mobile checks passed.")


if __name__ == "__main__":
    main()
