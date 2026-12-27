#!/usr/bin/env python3
"""G8.2 regression test: truncated fragmented MP4 recovery via WASM + OPFS."""

import hashlib
import http.server
import json
import shutil
import socketserver
import subprocess
import threading
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

DJI_ORIG = Path("/tmp/video-device-validation/dji/dji_neo.mp4")
WORK_DIR = Path("/tmp/video-device-validation/g8_2")
WEB_DIR = Path("web/public")
PROF = Path("/tmp/ff_g8_2_prof")


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


class IsolatedHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(WEB_DIR), **kwargs)

    def end_headers(self):
        self.send_header("Cross-Origin-Opener-Policy", "same-origin")
        self.send_header("Cross-Origin-Embedder-Policy", "require-corp")
        super().end_headers()

    def log_message(self, *args):
        pass


def main() -> int:
    if not DJI_ORIG.exists():
        print(f"SKIP: missing fixture {DJI_ORIG}")
        return 1

    WORK_DIR.mkdir(parents=True, exist_ok=True)
    orig_sha_before = sha256(DJI_ORIG)
    orig_size = DJI_ORIG.stat().st_size

    trunc = WORK_DIR / "dji_neo_trunc_80.mp4"
    trunc.write_bytes(DJI_ORIG.read_bytes()[: int(orig_size * 0.80)])
    out_mp4 = WORK_DIR / "dji_neo_trunc_80_recovered.mp4"

    shutil.rmtree(PROF, ignore_errors=True)
    PROF.mkdir(parents=True)

    httpd = socketserver.TCPServer(("127.0.0.1", 0), IsolatedHandler)
    url = f"http://127.0.0.1:{httpd.server_address[1]}"
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

    results = {"orig_size": orig_size, "orig_sha_before": orig_sha_before}
    try:
        with sync_playwright() as p:
            ctx = p.chromium.launch_persistent_context(
                str(PROF), headless=True, accept_downloads=True
            )
            page = ctx.pages[0] if ctx.pages else ctx.new_page()
            page.goto(url, wait_until="networkidle")

            # 1. Healthy fMP4 remains unchanged
            page.set_input_files("#file-input", str(DJI_ORIG))
            page.wait_for_function(
                "() => ['ready','failed'].includes(document.body.dataset.jobState)",
                timeout=60000,
            )
            healthy = {
                "job_state": page.evaluate("() => document.body.dataset.jobState"),
                "meta_format": page.locator("#meta-format").inner_text(),
                "diag_banner": page.locator("#diag-banner").inner_text(),
                "repair_disabled": page.eval_on_selector("#btn-repair", "el => el.disabled"),
            }
            results["healthy"] = healthy
            assert healthy["job_state"] == "ready", healthy
            assert healthy["meta_format"] == "FRAGMENTEDMP4", healthy
            assert healthy["repair_disabled"] is True, healthy

            page.click("#btn-clear")
            page.wait_for_timeout(300)

            # 2. Truncated fMP4 recovers playable preceding fragments
            page.evaluate("delete window.showSaveFilePicker;")
            page.set_input_files("#file-input", str(trunc))
            page.wait_for_function(
                "() => ['ready','failed'].includes(document.body.dataset.jobState)",
                timeout=60000,
            )
            t0 = time.monotonic()
            page.click("#btn-repair")
            page.wait_for_function(
                "() => ['completed','failed'].includes(document.body.dataset.jobState)",
                timeout=120000,
            )
            repair_s = round(time.monotonic() - t0, 3)
            final_state = page.evaluate("() => document.body.dataset.jobState")
            recovery_banner = page.locator("#recovery-banner").inner_text()
            verify_banner = page.locator("#verify-banner").inner_text()

            print(f"DEBUG state={final_state} | recovery={recovery_banner!r} | verify={verify_banner!r}")
            export_visible = page.locator("#btn-export").is_visible()
            if not export_visible:
                ctx.close()
                print(f"BLOCKED: #btn-export hidden (state={final_state})")
                return 1

            # 3. Export recovered file and validate with FFmpeg
            with page.expect_download(timeout=60000) as dl_info:
                page.click("#btn-export")
            dl = dl_info.value
            dl.save_as(str(out_mp4))

            ff = subprocess.run(
                ["ffmpeg", "-v", "error", "-i", str(out_mp4), "-f", "null", "-"],
                capture_output=True,
                text=True,
            )
            probe = subprocess.run(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-show_entries",
                    "format=duration,size:stream=codec_name,codec_type",
                    "-of",
                    "json",
                    str(out_mp4),
                ],
                capture_output=True,
                text=True,
            )

            results["trunc_80"] = {
                "input_bytes": trunc.stat().st_size,
                "export_bytes": out_mp4.stat().st_size,
                "repair_verify_s": repair_s,
                "final_state": final_state,
                "recovery_banner": recovery_banner,
                "verify_banner": verify_banner,
                "ffmpeg_rc": ff.returncode,
                "ffmpeg_stderr": ff.stderr[:500],
                "ffprobe": json.loads(probe.stdout) if probe.returncode == 0 else None,
            }
            ctx.close()
    finally:
        httpd.shutdown()

    orig_sha_after = sha256(DJI_ORIG)
    results["orig_sha_after"] = orig_sha_after
    results["orig_sha_preserved"] = orig_sha_before == orig_sha_after
    print(json.dumps(results, indent=2))

    assert results["orig_sha_preserved"], "Original SHA-256 changed!"
    assert results["trunc_80"]["ffmpeg_rc"] == 0, results["trunc_80"]["ffmpeg_stderr"]
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
