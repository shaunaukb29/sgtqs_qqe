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
            homepage_events = page.evaluate("() => (window.dataLayer || []).filter(item => item.event === 'unspool_workspace_loaded')")
            assert homepage_events and homepage_events[-1].get("page_path") == "/", homepage_events
            assert homepage_events[-1].get("entry_point") == "homepage", homepage_events
            assert homepage_events[-1].get("experiment_id") == "video_repair_homepage_split_v1", homepage_events

            # Check the homepage and its embedded repair frame while this document is still active.
            desktop_overflow = page.evaluate("() => document.documentElement.scrollWidth > window.innerWidth")
            assert not desktop_overflow, "Homepage has horizontal overflow at desktop width."
            page.set_viewport_size({"width": 390, "height": 844})
            mobile_overflow = page.evaluate("() => document.documentElement.scrollWidth > window.innerWidth")
            assert not mobile_overflow, "Homepage has horizontal overflow at 390px mobile width."
            homepage_frame_overflow = frame.locator("html").evaluate("el => el.scrollWidth > window.innerWidth")
            assert not homepage_frame_overflow, "Homepage repair workspace overflows at 390px."
            page.set_viewport_size({"width": 1280, "height": 900})

            frame.locator("#file-input").set_input_files({
                "name": "all-zero-video.mp4",
                "mimeType": "video/mp4",
                "buffer": b"\x00" * (1024 * 1024),
            })
            frame.locator("#diag-banner").wait_for(state="visible", timeout=30000)
            zero_diagnosis = frame.locator("#diag-banner").inner_text().strip()
            assert zero_diagnosis.startswith("Unsupported:"), f"All-zero input was not refused by browser diagnosis: {zero_diagnosis}"
            assert "holds only zero bytes where the recording should be" in zero_diagnosis, zero_diagnosis
            assert "The data is not in this file." in zero_diagnosis, zero_diagnosis

            assert frame.locator("#btn-repair").is_disabled(), "Recovery must not be offered for an all-zero input."
            print(f"ALL_ZERO_BROWSER_DIAGNOSIS_OK: {zero_diagnosis}")

            # The checker is a separate organic entry point but uses the same real repair workspace.
            page.goto(f"{base_url}/mp4-mov-checker/", wait_until="networkidle")
            assert "MP4 & MOV File Checker" in page.title()
            checker_frame = page.frame_locator('iframe[title="Unspool local MP4 and MOV checker and repair workspace"]')
            checker_frame.locator("#drop-zone").wait_for(state="visible", timeout=15000)
            checker_event = page.wait_for_function(
                "() => (window.dataLayer || []).some(item => item.event === 'unspool_workspace_loaded' && item.entry_point === 'mp4_mov_checker' && item.page_path === '/mp4-mov-checker/')",
                timeout=10000,
            )
            checker_events = page.evaluate("() => (window.dataLayer || []).filter(item => item.event === 'unspool_workspace_loaded' && item.entry_point === 'mp4_mov_checker')")
            assert checker_events, "Checker workspace load was not attributed."
            assert "experiment_id" not in checker_events[-1], checker_events[-1]
            assert "experiment_variant" not in checker_events[-1], checker_events[-1]
            assert "filename" not in checker_events[-1] and "file_name" not in checker_events[-1], checker_events[-1]

            # The checker has its own responsive layout and the same real repair workspace.
            checker_desktop_overflow = page.evaluate("() => document.documentElement.scrollWidth > window.innerWidth")
            assert not checker_desktop_overflow, "Checker page has horizontal overflow at desktop width."
            page.set_viewport_size({"width": 390, "height": 844})
            checker_mobile_overflow = page.evaluate("() => document.documentElement.scrollWidth > window.innerWidth")
            assert not checker_mobile_overflow, "Checker page has horizontal overflow at 390px mobile width."
            checker_frame_overflow = checker_frame.locator("html").evaluate("el => el.scrollWidth > window.innerWidth")
            assert not checker_frame_overflow, "Checker repair workspace overflows at 390px."
            page.set_viewport_size({"width": 1280, "height": 900})



            page.goto(f"{base_url}/guides/repaired-video-wrong-speed-or-glitches/", wait_until="networkidle")
            assert "Repaired Video Too Fast or Glitched" in page.title()
            wrong_page_text = page.locator("main").inner_text()
            assert "27.7 seconds" in wrong_page_text and "34.6 seconds" in wrong_page_text
            assert "77 lines of decoder errors" in wrong_page_text
            page.goto(f"{base_url}/guides/video-file-full-of-zeros/", wait_until="networkidle")
            assert "Video Has the Right Size" in page.title()
            zeros_page_text = page.locator("main").inner_text()
            assert "every byte is zero" in zeros_page_text.lower()
            assert "partially overwritten" in zeros_page_text.lower()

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
