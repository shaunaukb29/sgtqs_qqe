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

<section class="section" aria-labelledby="ai-guides-heading">
  <div class="wrap">
    <h2 id="ai-guides-heading">Looking for AI video repair?</h2>
    <p class="section-intro">The term can mean visual enhancement or recovery of a corrupted recording. These guides explain the difference and help you choose the right tool for the problem.</p>
    <div class="grid-3">
      <a class="card card-link" href="/ai-video-repair/"><span class="card-num">UNDERSTAND THE TERM</span><h3>AI video repair explained</h3><p>Compare AI enhancement with structural MP4 and MOV file recovery.</p></a>
      <a class="card card-link" href="/ai-corrupted-video-repair/"><span class="card-num">FIX A FILE ERROR</span><h3>AI corrupted video repair</h3><p>Learn what causes corrupted recordings and which recovery method may apply.</p></a>
      <a class="card card-link" href="/free-ai-video-repair-online/"><span class="card-num">COMPARE FREE OPTIONS</span><h3>Free AI video repair online</h3><p>Check credits, export walls, upload handling and practical file limits.</p></a>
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
        "title": "AI Video Repair: Fix Visual Problems or a Corrupted MP4? | Unspool",
        "description": "Understand what AI video repair means, when visual enhancement helps, and when a damaged MP4 or MOV needs structural file recovery instead.",
        "h1": "AI video repair: understand what needs fixing first",
        "lead": "The phrase “AI video repair” can describe visual restoration or file recovery. They solve different problems. This guide helps you choose the right approach before you risk changing an important recording.",
        "type": "article",
        "crumb": "AI video repair",
        "body": """
<p class="section-intro">A video can be damaged in two very different ways: the picture may look poor even though the file plays, or the file itself may be incomplete and refuse to open. The first problem may call for visual enhancement. The second needs a file-recovery workflow.</p>

<h2>What do people mean by AI video repair?</h2>
<p>Most searches for AI video repair fall into one of two groups. Some people want to improve the appearance of footage. Others have a recording that will not open, has the wrong duration, stops partway through or displays a file error. A tool that improves decoded frames is not automatically able to repair the MP4 or MOV container that holds those frames.</p>
<div class="grid-2">
  <div class="card"><span class="card-num">VISUAL RESTORATION</span><h3>Improve footage that already plays</h3><p>AI enhancement products may denoise grain, sharpen soft footage, upscale resolution, stabilise motion or generate intermediate frames. These operations change how decoded footage looks.</p></div>
  <div class="card"><span class="card-num">FILE RECOVERY</span><h3>Make an unreadable recording playable</h3><p>Structural recovery inspects the media container, tracks and sample indexes. It may rebuild supported metadata or preserve complete media fragments when a recording was interrupted.</p></div>
</div>

<h2>Which kind of tool matches your problem?</h2>
<div class="table-wrap"><table>
  <thead><tr><th>What you notice</th><th>What to investigate</th><th>Why</th></tr></thead>
  <tbody>
    <tr><td>The video opens, but looks blurry or noisy</td><td>Visual enhancement or restoration</td><td>The file is readable; the issue is the appearance of decoded frames.</td></tr>
    <tr><td>The picture is low resolution</td><td>Upscaling</td><td>Upscaling creates a larger output and may generate visual detail.</td></tr>
    <tr><td>An MP4 or MOV will not open</td><td>File diagnosis and structural recovery</td><td>The container, index or recording may be incomplete.</td></tr>
    <tr><td>The player reports “moov atom not found”</td><td>MP4/MOV metadata reconstruction</td><td>The movie index may be missing even when encoded media bytes remain.</td></tr>
    <tr><td>A recording stops at the same point every time</td><td>Truncation or fragment analysis</td><td>The final media data or fragment may be incomplete.</td></tr>
  </tbody>
</table></div>

<h2>Can AI repair a video that will not open?</h2>
<p>Not by visual enhancement alone. An enhancement model generally needs frames it can decode. When an MP4 or MOV cannot be parsed because its <code>moov</code> index is missing, a visual model cannot simply infer the original track tables, timestamps and sample offsets. A file-recovery tool must first determine whether enough original media data and compatible metadata remain.</p>
<p>Even a successful structural repair cannot recreate encoded footage that was never written, deleted or overwritten. AI-generated frames may look plausible, but they are not a recovery of the original recording.</p>

<h2>Where Unspool fits</h2>
<p>Unspool is a free browser-based MP4 and MOV structural-recovery tool. Unspool does not use AI: its recovery engine uses deterministic Rust and WebAssembly logic, not a machine-learning model. The workflow diagnoses the file, attempts a supported recovery method, checks the output with container parsing and sampled WebCodecs decoding, then saves a separate recovered copy.</p>
<ul>
  <li><strong>Truncated MP4 or MOV:</strong> attempts a remux when the existing index can be used to preserve complete media samples.</li>
  <li><strong>Truncated fragmented MP4:</strong> can trim an incomplete trailing fragment while retaining complete preceding fragments.</li>
  <li><strong>Missing <code>moov</code> atom:</strong> may attempt reconstruction with a matching built-in profile or a compatible healthy reference recording.</li>
</ul>
<p>Unspool does not denoise, deblur, sharpen, upscale, interpolate frames or generate replacement footage. It is for damaged file structure, not visual enhancement.</p>
<div class="callout"><p><strong>Not sure which problem you have?</strong> Start with diagnosis. Unspool reports what it detects and whether a supported recovery path is available before you choose to run it.</p></div>
<div class="cta-band"><div><h2>Trying to open a corrupted MP4 or MOV?</h2><p>Diagnose it in your browser. No account, credits or service-imposed repair quota.</p></div><a class="btn" href="/#repair-workspace">Open free video repair</a></div>

<h2>How to choose a video repair tool safely</h2>
<ol>
  <li>Keep an untouched copy of the original recording.</li>
  <li>Check whether the file opens. If it does, decide whether the problem is visual quality or file playback.</li>
  <li>Read the actual recovery methods and supported formats rather than relying on the word “AI” in a product description.</li>
  <li>Check whether processing uploads your recording to a remote server and whether export requires payment.</li>
  <li>Play the recovered output and test more than its first few seconds. A completed export is not proof that every frame and audio sample is intact.</li>
</ol>

<h2>Frequently asked questions</h2>
<div class="faq-list">
  <details><summary>Is AI video repair the same as video recovery?</summary><p>No. AI video repair often refers to changing visual quality, while file recovery addresses damaged container metadata, incomplete recordings and truncated media structures.</p></details>
  <details><summary>Can AI restore a video that will not open?</summary><p>A visual enhancement model normally needs decodable frames. If the container is damaged, diagnose and recover the file structure first. Whether recovery is possible depends on the data that remains.</p></details>
  <details><summary>Does Unspool use AI?</summary><p>No. Unspool uses deterministic Rust/WebAssembly parsing and recovery methods for supported MP4 and MOV damage. It does not use a machine-learning model, neural network or LLM.</p></details>
  <details><summary>Can Unspool improve blurry or low-resolution footage?</summary><p>No. Unspool repairs supported file-structure problems. It does not sharpen, denoise, upscale or otherwise enhance the visual quality of a playable video.</p></details>
</div>
""",
    },
    "/ai-corrupted-video-repair/": {
        "title": "AI Corrupted Video Repair: Recover Damaged MP4 & MOV Files | Unspool",
        "description": "Learn how to diagnose a corrupted MP4 or MOV, what recovery methods can fix, when a reference clip is needed, and where AI enhancement falls short.",
        "h1": "AI corrupted video repair: how to recover a damaged MP4 or MOV",
        "lead": "When an MP4 or MOV will not open, the problem may be inside the file container rather than the picture. Identify the failure before choosing a repair method or an AI enhancement tool.",
        "type": "article",
        "crumb": "AI corrupted video repair",
        "body": """
<p class="section-intro">A corrupted video may refuse to open, show an incorrect duration, freeze during playback or stop before the recording ends. The label “AI repair” does not explain which of these problems a service can actually recover.</p>

<h2>What causes an MP4 or MOV to become corrupted?</h2>
<ul>
  <li><strong>Recording interrupted:</strong> a camera loses power, a battery runs out or storage fills before the file is finalised.</li>
  <li><strong>Incomplete transfer:</strong> a copy from a memory card, phone or external drive ends before all bytes are transferred.</li>
  <li><strong>Container metadata damaged:</strong> the movie index or track information is missing or inconsistent, even though some encoded media remains.</li>
  <li><strong>Truncated media:</strong> the file ends during a video or audio sample, or in the middle of a fragmented MP4 segment.</li>
  <li><strong>Unsupported encoding:</strong> the file may be structurally healthy but use a codec or profile that the playback application cannot decode.</li>
</ul>
<div class="callout"><p><strong>Protect the recording first.</strong> Do not format the memory card, overwrite the original or repeatedly run repair attempts against the only copy. Make a duplicate and work from that copy.</p></div>

<h2>Can AI fix a corrupted video file?</h2>
<p>That depends on what the tool means by AI repair. A visual model can work with frames that are already decoded, but it does not automatically reconstruct a missing MP4 index or recover media bytes that were never recorded. File-level recovery needs to inspect the container and determine which original streams and samples remain usable.</p>
<p>Generated replacement frames are not the same as recovering the original footage. If the encoded data has been overwritten or was never saved, no structural repair can restore those exact frames.</p>

<h2>Match the repair method to the damage</h2>
<div class="table-wrap"><table>
  <thead><tr><th>Symptom or damage</th><th>Possible recovery path</th><th>Important limitation</th></tr></thead>
  <tbody>
    <tr><td>MP4/MOV index exists but points past the end of a truncated file</td><td>Structural remux</td><td>Can preserve complete samples; missing tail data cannot be recreated.</td></tr>
    <tr><td>Fragmented MP4 ends in an incomplete fragment</td><td>Fragment-aware trimming</td><td>The incomplete trailing fragment may be discarded; the recovered duration can be shorter.</td></tr>
    <tr><td>“Moov atom not found”</td><td>Missing-index reconstruction</td><td>May require a matching built-in camera profile or a healthy reference clip from the same recording mode.</td></tr>
    <tr><td>Unsupported codec or profile</td><td>Compatible playback or decoding software</td><td>A container repair cannot add codec support to a browser decoder.</td></tr>
    <tr><td>Encoded media bytes are missing or overwritten</td><td>Restore from a backup or source card image</td><td>Missing original data cannot be recovered by rebuilding the container.</td></tr>
  </tbody>
</table></div>

<h2>How to try recovering a corrupted video with Unspool</h2>
<ol>
  <li><strong>Make a copy.</strong> Keep the original untouched on its storage device.</li>
  <li><strong>Open the repair workspace.</strong> Select the copied MP4 or MOV file. Processing runs locally in your browser.</li>
  <li><strong>Read the diagnosis.</strong> Check the detected container issue, suggested strategy and whether a reference recording is required.</li>
  <li><strong>Attempt the available recovery.</strong> Unspool uses a no-reference remux for supported truncation, fragment trimming for supported fragmented MP4 cases, or profile/reference-assisted reconstruction for selected missing-index cases.</li>
  <li><strong>Review verification.</strong> Unspool checks container structure and samples decoded frames using WebCodecs. Sampled verification is not a guarantee that every frame or audio sample in the full file is valid.</li>
  <li><strong>Save a separate output.</strong> Export does not overwrite the selected original.</li>
</ol>

<h2>When does a reference video help?</h2>
<p>If the <code>moov</code> atom is completely missing, the file may no longer contain the track descriptions, codec configuration or timing tables needed to interpret the remaining media payload. A healthy reference recording from the same camera and matching recording settings can provide compatible structural information. Match the camera model, resolution, frame rate, codec, bit depth, HDR mode and audio settings as closely as possible.</p>
<p>Some supported camera profiles can be attempted without supplying a reference. Other files require a compatible reference clip. The diagnosis should tell you which route is available. Read the <a href="/guides/moov-atom-not-found/">moov atom not found guide</a> and <a href="/guides/reference-video-for-repair/">reference video guide</a> before selecting a donor clip.</p>

<div class="cta-band"><div><h2>Diagnose your corrupted MP4 or MOV</h2><p>Free browser-local recovery for supported file damage. Your original stays separate.</p></div><a class="btn" href="/#repair-workspace">Try video recovery</a></div>

<h2>Frequently asked questions</h2>
<div class="faq-list">
  <details><summary>Can AI repair a corrupted MP4 file?</summary><p>Some products advertise AI-assisted repair, but check whether they rebuild container metadata, recover streams or only enhance decoded frames. Those are different operations, and results depend on the data that remains.</p></details>
  <details><summary>Can a corrupted MOV be repaired without a reference file?</summary><p>Some supported truncation cases do not need a reference. Missing-index reconstruction may need a matching built-in profile or a healthy reference recorded with compatible settings.</p></details>
  <details><summary>What does “moov atom not found” mean?</summary><p>The player or parser cannot find the MP4/MOV movie metadata index it needs to locate and time the media tracks. Recovery may be possible if enough media data remains and compatible track information can be reconstructed.</p></details>
  <details><summary>Does Unspool use an AI model?</summary><p>No. Unspool does not use AI. Its supported recovery methods use deterministic Rust/WebAssembly container parsing and reconstruction. It does not generate replacement frames or enhance image quality.</p></details>
</div>
""",
    },
    "/free-ai-video-repair-online/": {
        "title": "Free AI Video Repair Online: No Credits or Upload Paywall | Unspool",
        "description": "Compare free AI video repair options, check for credits and export limits, and learn when a corrupted MP4 or MOV needs file recovery instead.",
        "h1": "Free AI video repair online: what is actually free?",
        "lead": "Before uploading a video, check whether “free” means full repair and export or only a short preview. Also make sure the tool solves your problem: visual enhancement and corrupted-file recovery are not the same.",
        "type": "article",
        "crumb": "Free AI video repair online",
        "body": """
<p class="section-intro">A free online video tool can still have limits at the point that matters most: exporting the repaired file. Compare the whole workflow, not just the upload button or the promise of a free preview.</p>

<h2>What should you check before using a free online video repair tool?</h2>
<div class="table-wrap"><table>
  <thead><tr><th>Question</th><th>Why it matters</th></tr></thead>
  <tbody>
    <tr><td>Is the full repair free, or only the preview?</td><td>Some services let you upload or preview a result before asking for payment to export.</td></tr>
    <tr><td>Are there credits or daily limits?</td><td>A free tier may run out after a small number of jobs or a short amount of footage.</td></tr>
    <tr><td>Is there a file-size or duration cap?</td><td>Camera, drone and dashcam recordings can be much larger than short social clips.</td></tr>
    <tr><td>Is an account required?</td><td>Registration may be required before processing, downloading or using the next repair.</td></tr>
    <tr><td>Is the video uploaded to a server?</td><td>Remote processing means transferring a personal or client recording outside your device.</td></tr>
    <tr><td>What does the output check prove?</td><td>A completed progress bar or generated preview does not prove the full recording plays correctly.</td></tr>
  </tbody>
</table></div>

<h2>Free AI enhancement and free video-file recovery are different</h2>
<div class="grid-2">
  <div class="card"><span class="card-num">VISUAL QUALITY</span><h3>Enhance a video that opens</h3><p>AI video enhancers may sharpen, denoise, upscale or interpolate frames. Check their output resolution, processing credits and whether a watermark is added to exports.</p></div>
  <div class="card"><span class="card-num">FILE STRUCTURE</span><h3>Recover a video that will not open</h3><p>MP4/MOV recovery addresses incomplete indexes, interrupted recordings and truncated fragments. Visual enhancement is not a substitute for repairing a damaged container.</p></div>
</div>

<h2>What is free with Unspool?</h2>
<p>Unspool is free to use for its supported MP4 and MOV structural-recovery workflows. There is no account, subscription, credit system, paid export step or service-imposed daily or monthly repair quota.</p>
<ul>
  <li><strong>Browser-local processing:</strong> the selected video is handled in your browser and is not uploaded to a remote repair server.</li>
  <li><strong>Separate original and output:</strong> recovery uses working data and saves a separate recovered file rather than overwriting the source.</li>
  <li><strong>No service upload-size cap:</strong> there is no arbitrary server upload allowance because the repair runs on your device.</li>
  <li><strong>Diagnosis before recovery:</strong> the tool reports the detected issue and available recovery strategy so you can decide whether to proceed.</li>
  <li><strong>Output checks:</strong> container parsing and sampled WebCodecs decoding are used to assess the recovered file before export.</li>
</ul>
<div class="callout"><p><strong>Free does not mean unlimited device resources.</strong> Practical file size and processing depend on your browser's OPFS storage quota, available memory, hardware, codec support and the complexity of the recording. One recovery job runs at a time in a browser tab.</p></div>

<h2>Does Unspool use AI?</h2>
<p>No. Unspool uses deterministic Rust/WebAssembly recovery logic. It does not use a machine-learning model, neural network or LLM, and it does not sharpen, denoise, upscale or generate replacement footage. This page targets the wording people use when searching for free AI video repair, but the tool itself is specifically for supported MP4/MOV file recovery.</p>
<p>If your video opens but looks blurry, noisy or low-resolution, Unspool is not the right tool. Look for a visual enhancement product that shows its before-and-after results and clearly explains whether it uses credits or limits exports. If the file will not open or was interrupted during recording, Unspool may be able to recover the supported file structure.</p>

<h2>Try free browser-based MP4 and MOV recovery</h2>
<p>Choose a damaged copy of your file in the repair workspace. The tool diagnoses the container, attempts a compatible recovery if one is available and reports what it could verify. It cannot recreate encoded media data that was never written or has been overwritten.</p>
<div class="cta-band"><div><h2>Repair a supported MP4 or MOV for free</h2><p>No account, credits, export paywall or remote video upload.</p></div><a class="btn" href="/#repair-workspace">Open Unspool</a></div>

<h2>Frequently asked questions</h2>
<div class="faq-list">
  <details><summary>Is Unspool really free?</summary><p>Yes. There is no account, subscription, credit system, paid export step or service-imposed daily/monthly repair quota. Browser storage, memory, hardware and codec support still affect practical use.</p></details>
  <details><summary>Is there a maximum file size?</summary><p>There is no arbitrary server upload-size cap because processing is local. The practical maximum depends on the browser's available storage and memory, the device and the file's codec and structure.</p></details>
  <details><summary>Are videos uploaded when I use Unspool?</summary><p>No. The repair workflow processes the selected video locally in your browser and does not upload it to a remote repair server.</p></details>
  <details><summary>Does free AI video repair improve blur or resolution?</summary><p>That is generally a visual enhancement task. Unspool does not use AI and does not enhance picture quality; it attempts supported structural recovery for corrupted MP4 and MOV files.</p></details>
</div>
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
