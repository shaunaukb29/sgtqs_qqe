#!/usr/bin/env python3
"""Build the complete static Unspool website with built-in SEO & integrity validation."""

from __future__ import annotations

import json
import shutil
import xml.etree.ElementTree as ET
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
BASE_URL = "https://unspoolai.vercel.app"
LASTMOD = "2026-12-28"

NAV = [
    ("/how-it-works/", "How it works"),
    ("/compatibility/", "Compatibility"),
    ("/recovery-evidence/", "Evidence"),
    ("/guides/moov-atom-not-found/", "Guides"),
]

PAGES: dict[str, dict] = {
    "/": {
        "title": "Free Online Video Repair for MP4 & MOV | Unspool",
        "description": "Repair corrupted MP4 and MOV videos online for free. No account, credits or daily repair quotas. Your video stays in your browser while Unspool diagnoses and attempts supported recovery.",
        "h1": "Free online video repair for corrupted <em>MP4 &amp; MOV</em> files.",
        "lead": "Diagnose unplayable or interrupted MP4 and MOV recordings, attempt a supported structural recovery, verify decoded frames with WebCodecs, and export the result — all inside your browser with no account, no credits, and no server uploads.",
        "type": "home",
        "body": """
<section class="section" aria-labelledby="how-heading">
  <div class="wrap">
    <h2 id="how-heading">Diagnose, recover, verify, export.</h2>
    <p class="section-intro">Every step runs locally in your browser using WebAssembly, OPFS working storage, and a Dedicated Web Worker. Your original file is never overwritten.</p>
    <div class="grid-3">
      <article class="card"><span class="card-num">01 · DIAGNOSE</span><h3>Inspect container structure</h3><p>Detects missing or damaged <code>moov</code> atoms, truncated fragments, and supported H.264/AAC or MOV tracks before attempting recovery.</p></article>
      <article class="card"><span class="card-num">02 · RECOVER</span><h3>Rebuild what survived</h3><p>Uses safe <code>remux</code> or fragment trimming when index data is intact, or profile/reference-assisted <code>generic_scan</code> when <code>moov</code> is missing.</p></article>
      <article class="card"><span class="card-num">03 · VERIFY &amp; EXPORT</span><h3>Check real decoded frames</h3><p>Independently demuxes the recovered file and decodes sampled frames through WebCodecs before enabling export.</p></article>
    </div>
  </div>
</section>

<section class="section" aria-labelledby="guides-heading">
  <div class="wrap">
    <h2 id="guides-heading">Start with the problem you are seeing</h2>
    <p class="section-intro">Different container failures require different recovery paths. Read the guide that matches your file before running a repair.</p>
    <div class="grid-2">
      <a class="card card-link" href="/guides/moov-atom-not-found/"><span class="card-num">CONTAINER ERROR</span><h3>“Moov atom not found”</h3><p>Why the movie index goes missing and when recovery needs a compatible reference clip.</p></a>
      <a class="card card-link" href="/guides/recording-interrupted/"><span class="card-num">INTERRUPTED CLIP</span><h3>Recording stopped unexpectedly</h3><p>What happens when a camera loses power or storage fills up mid-recording.</p></a>
      <a class="card card-link" href="/guides/fragmented-mp4-repair/"><span class="card-num">FRAGMENTED MP4</span><h3>Incomplete fMP4 recording</h3><p>How Unspool trims incomplete trailing fragments while keeping playable preceding segments.</p></a>
      <a class="card card-link" href="/guides/reference-video-for-repair/"><span class="card-num">REFERENCE MATCHING</span><h3>Choosing a reference video</h3><p>Match camera model, resolution, frame rate, codec, bit depth, HDR, and audio settings.</p></a>
    </div>
  </div>
</section>

<section class="section" aria-labelledby="scope-heading">
  <div class="wrap">
    <h2 id="scope-heading">Structural file recovery — not visual enhancement</h2>
    <div class="callout">
      <p><strong>What Unspool does:</strong> repairs unreadable or damaged MP4, MOV, and fragmented MP4 container structures so surviving encoded video and audio can play again. Processing runs deterministically in WebAssembly — Unspool does <strong>not</strong> use AI upscaling, sharpening, denoising, frame interpolation, or footage generation.</p>
      <p>See <a href="/compatibility/">tested compatibility</a>, <a href="/recovery-evidence/">documented recovery tests</a>, or our explanation of <a href="/ai-video-repair/">what “AI video repair” can and cannot fix</a>.</p>
    </div>
  </div>
</section>

<section class="section" aria-labelledby="faq-heading">
  <div class="wrap wrap--narrow">
    <h2 id="faq-heading">Frequently asked questions</h2>
    <div class="faq-list">
      <details><summary>Is Unspool really free with no daily limits?</summary><p>Yes. There is no account, credit system, subscription, or service-imposed daily/monthly repair quota. Practical limits depend only on your browser's memory, OPFS storage quota, and codec support.</p></details>
      <details><summary>Are my videos uploaded to a server?</summary><p>No. Import, diagnosis, recovery, verification, and export execute locally in your browser using WebAssembly, OPFS, Dedicated Web Workers, and WebCodecs. Automated network audits confirmed zero external requests during local repair.</p></details>
      <details><summary>Why do some repairs need a healthy reference video?</summary><p>When the <code>moov</code> atom is missing completely, the raw media payload may not describe every track header or timing parameter. A healthy clip from the same camera and recording mode helps reconstruct that container structure without replacing missing footage.</p></details>
      <details><summary>Does Unspool guarantee every corrupted video can be repaired?</summary><p>No. If encoded media bytes were overwritten or lost, no container repair tool can recreate them. Unspool reports partial, inconclusive, and failed outcomes honestly and blocks invalid outputs from export.</p></details>
    </div>
  </div>
</section>
""",
    },
    "/how-it-works/": {
        "title": "How Online Video Repair Works | Unspool",
        "description": "See how Unspool diagnoses MP4 and MOV damage, chooses a recovery method, checks the output and saves a separate recovered video in your browser.",
        "h1": "How Unspool repairs and checks damaged videos",
        "lead": "A look at the four-stage browser-local pipeline: chunked OPFS import, structural diagnosis, targeted recovery, and independent WebCodecs verification.",
        "type": "article",
        "crumb": "How it works",
        "body": """
<h2>1. Bounded-memory OPFS import</h2>
<p>Rather than uploading gigabytes to a remote server or loading an entire recording into JavaScript RAM, Unspool streams your selected copy into the browser's Origin Private File System (OPFS) in bounded chunks. Your original file on disk is never modified.</p>
<h2>2. Container diagnosis</h2>
<p>The WebAssembly engine scans top-level MP4/MOV boxes (<code>ftyp</code>, <code>moov</code>, <code>mdat</code>, <code>moof</code>, <code>mfra</code>) and reports whether the file is healthy, truncated inside its index, truncated inside a fragment, or missing its <code>moov</code> atom altogether.</p>
<h2>3. Recovery strategies</h2>
<ul>
  <li><strong><code>remux</code> (no reference required):</strong> Rebuilds the index for classic MP4/MOV files whose <code>moov</code> exists but lists samples past EOF, or cleanly trims fragmented MP4 files at the last complete fragment boundary.</li>
  <li><strong><code>generic_scan</code> (profile or reference-assisted):</strong> Scans raw media payloads to reconstruct missing <code>moov</code> metadata using a matching built-in camera profile or a user-supplied healthy reference recording.</li>
</ul>
<h2>4. Independent WebCodecs verification</h2>
<p>Unspool never trusts a repair result solely because bytes were written. It independently demuxes the output in TypeScript (<code>mp4_demux.ts</code>) and attempts to decode sampled video and audio frames through WebCodecs before enabling export. Sampled verification is not a full-stream decode, so results are labeled transparently.</p>
<div class="cta-band"><div><h2>Ready to check a damaged file?</h2><p>Run diagnosis locally in your browser with no account or upload.</p></div><a class="btn" href="/#repair-workspace">Open Repair Workspace</a></div>
""",
    },
    "/compatibility/": {
        "title": "MP4 & MOV Video Repair Compatibility | Unspool",
        "description": "See which MP4, MOV and fragmented MP4 recovery workflows Unspool has tested, including H.264, HEVC HDR, AAC, PCM and camera-origin examples.",
        "h1": "MP4, MOV and fragmented MP4 compatibility",
        "lead": "Compatibility depends on container layout, codec profile, damage type, and browser decoder support — not file extension alone.",
        "type": "article",
        "crumb": "Compatibility",
        "body": """
<h2>Tested container &amp; codec matrix</h2>
<div class="table-wrap"><table>
  <thead><tr><th>Format / Codec</th><th>Recovery Path</th><th>Reference Needed?</th><th>Evidence Status</th></tr></thead>
  <tbody>
    <tr><td>MP4 / MOV — H.264 + AAC (truncated)</td><td><code>remux</code></td><td>No</td><td>Tested &amp; verified (FFmpeg + WebCodecs)</td></tr>
    <tr><td>MOV — H.264 + PCM S16LE (Canon EOS 6D)</td><td><code>remux</code> / <code>generic_scan</code></td><td>No for truncation; optional profile / ref for missing <code>moov</code></td><td>Tested (controlled corruption)</td></tr>
    <tr><td>MP4 — H.264 + AAC + GPMF (GoPro HERO5/6)</td><td><code>generic_scan</code></td><td>Yes (self-reference tested; 5 streams preserved)</td><td>Tested (controlled corruption)</td></tr>
    <tr><td>MOV — HEVC Main 10 HDR (iPhone 14)</td><td><code>generic_scan</code></td><td>Yes (browser verification may be inconclusive if decoder unavailable)</td><td>Tested (native FFmpeg verified)</td></tr>
    <tr><td>Fragmented MP4 (<code>moof</code>/<code>mdat</code>, truncated)</td><td><code>remux</code> (fragment trim)</td><td>No</td><td>Tested (may leave 0.9–2.1 s trailing video without audio)</td></tr>
  </tbody>
</table></div>
<h2>Browser &amp; hardware requirements</h2>
<p>Unspool requires a modern browser supporting OPFS, WebAssembly, Dedicated Web Workers, and WebCodecs (Chromium-based desktop browsers recommended). <code>SharedArrayBuffer</code> cooperative cancellation requires cross-origin isolation headers, which Unspool serves automatically on <code>/</code> and <code>/repair/</code>.</p>
<p>One active recovery job runs per browser tab. No arbitrary server upload cap applies, though your device's RAM and OPFS storage quota govern practical maximum file size.</p>
<div class="cta-band"><div><h2>Check your specific file</h2><p>Diagnosis runs locally and tells you whether a supported method applies.</p></div><a class="btn" href="/#repair-workspace">Diagnose a Video</a></div>
""",
    },
    "/recovery-evidence/": {
        "title": "Video Repair Test Results & Benchmarks | Unspool",
        "description": "Explore Unspool's MP4, MOV and fragmented MP4 recovery tests, including Canon, GoPro, iPhone, large-file browser benchmarks and telemetry preservation.",
        "h1": "Video repair tests and recovery benchmarks",
        "lead": "Every claim on Unspool separates authentic camera-original recordings, publicly downloadable test fixtures, and synthetic benchmarks.",
        "type": "article",
        "crumb": "Recovery evidence",
        "body": """
<h2>Category A — Authentic camera-origin recordings (controlled corruption)</h2>
<div class="table-wrap"><table>
  <thead><tr><th>Device &amp; Sample</th><th>Damage Scenario</th><th>Method &amp; Reference</th><th>Outcome</th></tr></thead>
  <tbody>
    <tr><td>Canon EOS 6D (<code>mvi_9112.mov</code>)</td><td>Mild &amp; moderate truncation</td><td><code>remux</code> (no reference)</td><td>Completed, 10 WebCodecs frames, FFmpeg decode <code>rc=0</code></td></tr>
    <tr><td>Canon EOS 6D (<code>mvi_9112.mov</code>)</td><td>Missing <code>moov</code> atom</td><td><code>generic_scan</code> (built-in profile)</td><td>Completed, 3 tracks rebuilt, FFmpeg decode <code>rc=0</code></td></tr>
    <tr><td>GoPro HERO5 / HERO6 (<code>hero5.mp4</code>, <code>hero6.mp4</code>)</td><td>Missing <code>moov</code> atom</td><td><code>generic_scan</code> (self-reference*)</td><td>Completed, 5 streams incl. GPMF telemetry preserved, FFmpeg video &amp; audio <code>rc=0</code></td></tr>
    <tr><td>iPhone 14 HEVC Main 10 HDR (<code>IMG_1860_2.MOV</code>)</td><td>Missing <code>moov</code> atom</td><td><code>generic_scan</code> (self-reference*)</td><td>3 tracks rebuilt, native FFmpeg decode zero errors</td></tr>
  </tbody>
</table></div>
<p><small>*Self-reference tests demonstrate structural reconstruction when exact matching parameters are supplied; they are not independent-donor validation.</small></p>
<h2>Category B — Publicly downloadable test fixtures</h2>
<ul>
  <li><strong>SampleFiles <code>fragmented.mp4</code> (2.82 MB):</strong> Truncated final <code>mdat</code> recovered via fragment trim (2 fragments, 8 WebCodecs frames, FFmpeg <code>rc=0</code>; 0.889 s trailing video without audio).</li>
  <li><strong>YouTube-transcoded <code>dji_neo.mp4</code> (46.08 MB, <em>not</em> camera-original):</strong> Truncated at 80% recovered via fragment trim (51 fragments, 12 WebCodecs frames, FFmpeg <code>rc=0</code>; 2.068 s trailing video without audio).</li>
  <li><strong>SampleFiles <code>60fps.mp4</code> &amp; <code>moov-at-end.mp4</code>:</strong> Missing <code>moov</code> self-reference recovery passed WebCodecs &amp; FFmpeg checks.</li>
</ul>
<h2>Category C — Synthetic browser benchmarks</h2>
<ul>
  <li><strong>Largest demonstrated synthetic input:</strong> 320.4 MB end-to-end (import → diagnosis → recovery → verification → export) in Chromium on macOS. 500 MiB and 1 GiB benchmarks have not yet been run.</li>
  <li><strong>Repeated-workload reliability:</strong> 5 consecutive 100 MiB remux jobs and 3 consecutive generic-scan jobs completed without OPFS storage accumulation.</li>
</ul>
<div class="callout"><p><strong>Privacy verification:</strong> Automated Chromium network audits confirmed <code>external=0</code> requests during local repair and export.</p></div>
""",
    },
    "/about/": {
        "title": "About Unspool | Free Browser-Based Video Repair",
        "description": "Learn how Unspool is built, how its MP4 and MOV recovery tests are run, and how the project checks video repair results.",
        "h1": "About Unspool",
        "lead": "Unspool is an independent, free browser-based MP4 and MOV repair project built around transparent engineering and verifiable test results.",
        "type": "article",
        "crumb": "About",
        "body": """
<h2>Why browser-local matters</h2>
<p>Personal, dashcam, drone, and client recordings are sensitive and often large. Processing them directly inside the user's browser via WebAssembly and OPFS removes the need for server upload queues, cloud storage retention, accounts, or paywalls.</p>
<h2>Editorial &amp; testing standards</h2>
<ul>
  <li>No fabricated recovery percentages, ratings, or testimonials.</li>
  <li>Authentic camera samples are strictly separated from transcoded or synthetic test files.</li>
  <li>Every repair outcome is independently checked with WebCodecs sampled decoding before export is enabled.</li>
  <li>Known limitations — such as trailing audio cutoff on truncated fragmented MP4s or reference requirements for missing <code>moov</code> files — are disclosed openly.</li>
</ul>
<p>Explore the <a href="/how-it-works/">recovery methodology</a>, <a href="/compatibility/">compatibility matrix</a>, and <a href="/recovery-evidence/">documented test evidence</a>.</p>
""",
    },
    "/guides/moov-atom-not-found/": {
        "title": "How to Fix ‘Moov Atom Not Found’ in MP4 or MOV",
        "description": "Understand why an MP4 or MOV reports ‘moov atom not found’, what the moov atom stores, and when video recovery needs a matching reference clip.",
        "h1": "How to fix ‘moov atom not found’ in an MP4 or MOV video",
        "lead": "This error means a player or parser cannot locate a usable movie-metadata index inside the container — even when encoded video and audio bytes may still be present.",
        "type": "article",
        "crumb": "Moov atom not found",
        "body": """
<div class="callout"><p><strong>Protect the original first:</strong> do not format the memory card or overwrite the damaged file. Always copy it and run repair attempts on the copy.</p></div>
<h2>What the <code>moov</code> atom stores</h2>
<p>In MP4 and MOV files, <code>mdat</code> holds the compressed video and audio frames while <code>moov</code> acts as the table of contents — storing track headers, codec descriptions, frame timing, and byte offsets. If recording stops before <code>moov</code> is written, players cannot open the file.</p>
<h2>When recovery works</h2>
<p>Using <a href="/#repair-workspace">Unspool's browser repair workspace</a>, Unspool inspects the file and runs <code>generic_scan</code> when <code>moov</code> is absent. If a built-in camera profile matches, it can attempt recovery directly; otherwise, supply a <a href="/guides/reference-video-for-repair/">compatible healthy reference video</a> from the same camera and recording settings.</p>
<h2>Related guides</h2>
<ul><li><a href="/guides/recording-interrupted/">How to repair an interrupted video recording</a></li><li><a href="/guides/reference-video-for-repair/">How to choose a reference video</a></li><li><a href="/guides/fragmented-mp4-repair/">Fragmented MP4 repair guide</a></li></ul>
""",
    },
    "/guides/recording-interrupted/": {
        "title": "How to Repair a Video Recording That Was Interrupted",
        "description": "Learn what to do when a camera or phone stops recording unexpectedly, why MP4/MOV files may be unfinished, and how to preserve footage before repair.",
        "h1": "How to repair a video recording that was interrupted",
        "lead": "When a battery dies, a card fills up, or an app crashes mid-recording, the container index is often left unfinished or cut off before the final frame.",
        "type": "article",
        "crumb": "Interrupted recording",
        "body": """
<h2>First steps before attempting recovery</h2>
<ol>
  <li>Stop recording onto the affected SD card or drive so surviving data is not overwritten.</li>
  <li>Copy the damaged file to a healthy drive and keep the original untouched.</li>
  <li>If copying triggers read errors, stop repeated attempts — physical storage faults cannot be repaired by container rebuilding.</li>
</ol>
<h2>How Unspool handles interrupted recordings</h2>
<p>If the file has an intact index that lists samples past EOF, <code>remux</code> can rebuild a playable container without needing a reference clip. If it is a <a href="/guides/fragmented-mp4-repair/">fragmented MP4</a>, complete preceding fragments can often be preserved. If no <code>moov</code> atom was written, see the <a href="/guides/moov-atom-not-found/">moov atom guide</a>.</p>
<div class="cta-band"><div><h2>Diagnose your interrupted clip</h2><p>Runs locally in your browser with zero uploads.</p></div><a class="btn" href="/#repair-workspace">Repair a Video</a></div>
""",
    },
    "/guides/reference-video-for-repair/": {
        "title": "How to Choose a Reference Video for MP4 & MOV Repair",
        "description": "Learn how to choose a healthy reference video for MP4 or MOV repair. Match camera, resolution, frame rate, codec, bit depth, HDR and audio settings.",
        "h1": "How to choose a reference video for MP4 and MOV repair",
        "lead": "A reference clip supplies container and codec structure when a damaged recording is missing its <code>moov</code> index — it does not donate missing footage.",
        "type": "article",
        "crumb": "Reference video guide",
        "body": """
<h2>What must match</h2>
<ul>
  <li><strong>Same camera or device model</strong> (same encoder firmware family where possible).</li>
  <li><strong>Resolution &amp; frame rate</strong> (e.g., 1920×1080 at 30 fps vs. 60 fps).</li>
  <li><strong>Codec, profile &amp; bit depth / HDR mode</strong> (e.g., H.264 vs. HEVC Main 10 HDR).</li>
  <li><strong>Audio format &amp; sample rate</strong> (e.g., AAC 48 kHz vs. PCM S16LE).</li>
</ul>
<h2>What to avoid</h2>
<p>Do not use an edited, exported, trimmed, or messaging-app-compressed clip as your reference — re-encoding alters the container and sample tables. Never record a new reference clip onto the damaged memory card.</p>
<div class="cta-band"><div><h2>Ready with a matching reference?</h2><p>Load both your damaged copy and healthy reference inside Unspool.</p></div><a class="btn" href="/#repair-workspace">Open Repair Tool</a></div>
""",
    },
    "/guides/fragmented-mp4-repair/": {
        "title": "Fragmented MP4 Repair: Recover an Incomplete fMP4 Recording",
        "description": "Understand fragmented MP4 files and how supported recovery can preserve complete fragments when an fMP4 recording is truncated.",
        "h1": "Fragmented MP4 repair: what happens when an fMP4 file is incomplete?",
        "lead": "Fragmented MP4 (fMP4) stores sample tables across repeated <code>moof</code> + <code>mdat</code> pairs rather than solely inside <code>moov</code>.",
        "type": "article",
        "crumb": "Fragmented MP4 repair",
        "body": """
<h2>Why standard remux tools fail on fMP4</h2>
<p>In a classic MP4, <code>moov</code> lists every sample offset. In an fMP4, <code>moov</code> is only a small initialization header and the sample tables live inside each <code>moof</code> box. A naive <code>remux</code> sees zero samples in <code>moov</code> and aborts.</p>
<h2>How Unspool recovers truncated fMP4</h2>
<p>Unspool identifies complete fragments via <code>fragment::plan_trim</code>, turns stale <code>mehd</code> duration metadata into <code>free</code> space, caps track durations, and discards the incomplete trailing fragment and stale <code>mfra</code> box — with no reference clip required.</p>
<div class="callout"><p><strong>Known limitation:</strong> in tested truncated fMP4 cases (SampleFiles and YouTube-transcoded DJI Neo footage), trimming at the incomplete final <code>mdat</code> left approximately <strong>0.9–2.1 seconds</strong> of trailing video without audio. Initial and mid-stream A/V sync remained intact.</p></div>
<div class="cta-band"><div><h2>Test a truncated fMP4 locally</h2><p>Check whether complete preceding fragments can be preserved.</p></div><a class="btn" href="/#repair-workspace">Open Repair Tool</a></div>
""",
    },
    "/ai-video-repair/": {
        "title": "AI Video Repair: Can AI Fix a Corrupted MP4 or MOV? | Unspool",
        "description": "Learn what AI video repair can actually fix and the difference between visual enhancement and corrupted-file recovery.",
        "h1": "AI video repair: can AI fix a corrupted MP4 or MOV?",
        "lead": "Most tools marketed as “AI video repair” actually enhance visual quality — they do not fix broken MP4/MOV container headers or missing <code>moov</code> atoms.",
        "type": "article",
        "crumb": "AI video repair",
        "body": """
<h2>Visual enhancement vs. structural file recovery</h2>
<ul>
  <li><strong>AI video enhancement:</strong> upscales resolution, denoises grain, sharpens soft footage, or interpolates frames — it requires a file that already opens and plays.</li>
  <li><strong>Structural file recovery (Unspool):</strong> parses binary MP4/MOV containers deterministically in WebAssembly to rebuild missing indexes or trim truncated fragments so unplayable files open again.</li>
</ul>
<p><strong>Honesty note:</strong> Unspool does <strong>not</strong> use a machine-learning model and does <strong>not</strong> enhance visual quality, denoise, upscale, or invent missing frames. It focuses strictly on safe, verifiable MP4/MOV container recovery.</p>
<div class="cta-band"><div><h2>Need to fix a file that will not open?</h2><p>Run free, deterministic browser-local recovery in Unspool.</p></div><a class="btn" href="/#repair-workspace">Open Repair Tool</a></div>
""",
    },
    "/ai-corrupted-video-repair/": {
        "title": "AI Corrupted Video Repair: Can AI Fix Damaged MP4 & MOV Files? | Unspool",
        "description": "Can AI repair a corrupted MP4 or MOV? Learn what causes video corruption and when structural file recovery is needed.",
        "h1": "AI corrupted video repair: what actually fixes a damaged MP4 or MOV?",
        "lead": "When a video reports “invalid file” or “moov atom not found”, deterministic container reconstruction — not generative AI — is what restores playback safely.",
        "type": "article",
        "crumb": "AI corrupted video repair",
        "body": """
<h2>Why you do not want generative AI rebuilding damaged footage</h2>
<p>A real recording has exact encoded frames stored in <code>mdat</code>. Recovering them requires locating real sample boundaries, restoring valid <code>moov</code>/<code>stbl</code> or <code>moof</code> tables, and verifying decoded output — not generating plausible-looking synthetic frames.</p>
<h2>When Unspool can help</h2>
<p>Unspool runs deterministic Rust/WASM recovery directly in your browser for truncated MP4/MOV files, truncated fragmented MP4s, and supported missing-<code>moov</code> cases (with a built-in profile or matching reference video). Read our <a href="/guides/moov-atom-not-found/">moov atom guide</a> or <a href="/recovery-evidence/">documented test results</a>.</p>
<div class="cta-band"><div><h2>Diagnose your corrupted file</h2><p>Free, no account, processed locally in your browser.</p></div><a class="btn" href="/#repair-workspace">Try Unspool Free</a></div>
""",
    },
    "/free-ai-video-repair-online/": {
        "title": "Free AI Video Repair Online: What Can You Fix Without Paying? | Unspool",
        "description": "Compare free AI video enhancement with MP4/MOV file recovery and understand credits, limits, uploads and export restrictions.",
        "h1": "Free AI video repair online: understand the tools before you upload",
        "lead": "Many “free” online repair tools let you upload and preview a clip, then lock full downloads behind credits or subscriptions. Here is how Unspool differs.",
        "type": "article",
        "crumb": "Free AI video repair online",
        "body": """
<h2>Watch for common “free” restrictions</h2>
<ul>
  <li>Pay-to-export walls that charge only after waiting for a server upload.</li>
  <li>Daily/monthly credit caps or low-resolution watermarked previews.</li>
  <li>Cloud storage retention of personal, dashcam, or client videos.</li>
</ul>
<h2>How Unspool works instead</h2>
<p>Unspool is completely free for MP4 and MOV structural recovery — no account, no credits, no subscription, and no service-imposed daily quotas. Processing runs locally in your browser with WebAssembly and OPFS. Note that Unspool does <strong>not</strong> use AI enhancement or upscaling; it recovers damaged container structures.</p>
<div class="cta-band"><div><h2>Repair a corrupted MP4 or MOV now</h2><p>No upload queue, no account, no paywall.</p></div><a class="btn" href="/#repair-workspace">Open Unspool</a></div>
""",
    },
}


def header(active: str) -> str:
    def nav_link(h: str, label: str) -> str:
        aria_current = ' aria-current="page"' if h == active else ""
        return f'<a href="{escape(h)}"{aria_current}>{escape(label)}</a>'

    links = "".join(nav_link(h, lbl) for h, lbl in NAV)
    return f"""<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header"><div class="wrap header-inner">
  <a class="brand-link" href="/" aria-label="Unspool home"><img src="/assets/unspool-logo.svg" alt="Unspool"></a>
  <nav class="nav" aria-label="Primary navigation">{links}<a class="nav-cta" href="/#repair-workspace">Repair a video</a></nav>
</div></header>"""


def footer() -> str:
    return """<footer class="site-footer"><div class="wrap">
  <div class="footer-grid">
    <div class="footer-brand"><img src="/assets/unspool-logo.svg" alt="Unspool"><p>Free browser-local MP4 and MOV video repair and recovery. Honest verification, zero server uploads.</p></div>
    <div><h3>Product</h3><a href="/#repair-workspace">Repair workspace</a><a href="/how-it-works/">How it works</a><a href="/compatibility/">Compatibility</a><a href="/recovery-evidence/">Recovery evidence</a><a href="/about/">About Unspool</a></div>
    <div><h3>Repair guides</h3><a href="/guides/moov-atom-not-found/">Moov atom not found</a><a href="/guides/recording-interrupted/">Interrupted recording</a><a href="/guides/reference-video-for-repair/">Reference video guide</a><a href="/guides/fragmented-mp4-repair/">Fragmented MP4 repair</a></div>
    <div><h3>Learn</h3><a href="/ai-video-repair/">AI video repair explained</a><a href="/ai-corrupted-video-repair/">AI corrupted video repair</a><a href="/free-ai-video-repair-online/">Free online options</a></div>
  </div>
  <div class="footer-bottom"><span>© 2026 Unspool</span><span>Browser-local WebAssembly &amp; OPFS recovery · Free with no account</span></div>
</div></footer>"""


def jsonld_for(path: str, page: dict) -> str:
    canonical = BASE_URL + path
    if path == "/":
        data = {
            "@context": "https://schema.org",
            "@graph": [
                {"@type": "Organization", "@id": f"{BASE_URL}/#org", "name": "Unspool", "url": f"{BASE_URL}/", "logo": f"{BASE_URL}/assets/unspool-mark.svg"},
                {"@type": "WebSite", "@id": f"{BASE_URL}/#website", "name": "Unspool", "url": f"{BASE_URL}/", "publisher": {"@id": f"{BASE_URL}/#org"}},
                {"@type": "SoftwareApplication", "name": "Unspool", "url": f"{BASE_URL}/", "applicationCategory": "MultimediaApplication", "operatingSystem": "Web browser", "description": page["description"], "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}},
            ],
        }
    else:
        data = {
            "@context": "https://schema.org",
            "@graph": [
                {"@type": "Article", "headline": page["h1"], "description": page["description"], "mainEntityOfPage": canonical, "publisher": {"@type": "Organization", "name": "Unspool", "url": f"{BASE_URL}/"}},
                {"@type": "BreadcrumbList", "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{BASE_URL}/"},
                    {"@type": "ListItem", "position": 2, "name": page["crumb"], "item": canonical},
                ]},
            ],
        }
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "</script>"


def render_page(path: str, page: dict) -> str:
    canonical = BASE_URL + path
    title = escape(page["title"])
    desc = escape(page["description"])
    if page["type"] == "home":
        main = f"""<main id="main">
  <section class="hero"><div class="wrap">
    <span class="eyebrow">Free · Browser-local · MP4 &amp; MOV recovery</span>
    <h1>{page['h1']}</h1>
    <p class="hero-lead">{escape(page['lead'])}</p>
    <div class="trust-strip"><span>No account or payment</span><span>No daily repair quotas</span><span>Processed locally in your browser</span><span>WebCodecs frame verification</span></div>
    <div id="repair-workspace" class="workspace-shell" aria-label="Unspool browser video repair workspace">
      <iframe src="/repair/" title="Unspool Browser Video Repair Workspace" class="workspace-frame" allow="cross-origin-isolated" loading="eager"></iframe>
    </div>
  </div></section>
  {page['body']}
</main>"""
    else:
        main = f"""<main id="main">
  <section class="article-hero"><div class="wrap wrap--narrow">
    <nav class="breadcrumb" aria-label="Breadcrumb"><a href="/">Home</a> / <span>{escape(page['crumb'])}</span></nav>
    <h1>{escape(page['h1'])}</h1>
    <p class="hero-lead">{escape(page['lead'])}</p>
  </div></section>
  <article class="article-body"><div class="wrap wrap--narrow">{page['body']}</div></article>
</main>"""

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{desc}">
  <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">
  <link rel="canonical" href="{canonical}">
  <meta property="og:type" content="{'website' if path == '/' else 'article'}">
  <meta property="og:site_name" content="Unspool">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:url" content="{canonical}">
  <meta name="twitter:card" content="summary">
  <meta name="twitter:title" content="{title}">
  <meta name="twitter:description" content="{desc}">
  <link rel="icon" href="/assets/unspool-mark.svg" type="image/svg+xml">
  <link rel="stylesheet" href="/assets/site.css">
  {jsonld_for(path, page)}
</head>
<body>{header(path)}{main}{footer()}</body>
</html>
"""


def main() -> None:
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir(parents=True, exist_ok=True)
    shutil.copytree(ROOT / "assets", DIST / "assets")
    shutil.copytree(ROOT / "repair", DIST / "repair")

    for path, page in PAGES.items():
        rel = Path("index.html") if path == "/" else Path(path.strip("/")) / "index.html"
        dst = DIST / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(render_page(path, page), encoding="utf-8")

    (DIST / "404.html").write_text(
        f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>Page not found | Unspool</title><link rel="icon" href="/assets/unspool-mark.svg" type="image/svg+xml"><link rel="stylesheet" href="/assets/site.css"></head><body>{header("")}<main id="main"><section class="article-hero"><div class="wrap wrap--narrow"><span class="eyebrow">404</span><h1>Page not found</h1><p class="hero-lead">Return to the Unspool homepage to repair a corrupted MP4 or MOV video.</p><a class="btn" href="/">Return to Unspool</a></div></section></main>{footer()}</body></html>\n',
        encoding="utf-8",
    )
    (DIST / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {BASE_URL}/sitemap.xml\n", encoding="utf-8")
    urls = "\n".join(f"  <url><loc>{BASE_URL}{p}</loc><lastmod>{LASTMOD}</lastmod></url>" for p in PAGES)
    (DIST / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n',
        encoding="utf-8",
    )

    # Built-in SEO validation
    titles = [p["title"] for p in PAGES.values()]
    assert len(titles) == len(set(titles)), "Duplicate page title detected!"
    sm = ET.parse(DIST / "sitemap.xml").getroot()
    locs = [n.text for n in sm.findall("{http://www.sitemaps.org/schemas/sitemap/0.9}url/{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
    assert locs == [BASE_URL + p for p in PAGES], "Sitemap mismatch!"
    assert not any("/repair" in l for l in locs), "/repair/ must not be in sitemap!"
    rep_html = (DIST / "repair" / "index.html").read_text(encoding="utf-8")
    assert "noindex, follow" in rep_html and "example.com" not in rep_html, "/repair/ metadata invalid!"
    print(f"BUILD_OK: {len(PAGES)} indexable pages, 0 duplicate titles, valid sitemap, /repair/ noindex verified.")


if __name__ == "__main__":
    main()
