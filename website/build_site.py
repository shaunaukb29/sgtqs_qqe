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
INDEXNOW_KEY_FILE = "7f23885eee2c4289a8a7d3839b7d4697.txt"
LASTMOD = "2026-12-28"  # Substantive editorial review date; do not advance for sitemap-only changes.
SITEMAP_LASTMOD = LASTMOD  # Default to the substantive review date for unchanged routes.
SITEMAP_ROUTE_LASTMOD = {
    "/": "2027-01-02",
    "/mp4-mov-checker/": "2027-01-01",
    "/mp4-mov-test-files/": "2027-01-01",
    "/guides/": "2027-01-02",
    "/guides/repaired-video-wrong-speed-or-glitches/": "2027-01-02",
    "/guides/video-file-full-of-zeros/": "2027-01-02",
    "/ai-video-repair/": "2027-01-02",
    "/recovery-evidence/": "2027-01-02",
}

NAV = [
    ("/how-it-works/", "How it works"),
    ("/compatibility/", "Compatibility"),
    ("/recovery-evidence/", "Evidence"),
    ("/guides/", "Guides"),
    ("/mp4-mov-checker/", "MP4/MOV checker"),
]

SITEMAP_GROUPS: dict[str, tuple[str, ...]] = {
    "core": ("/", "/how-it-works/", "/compatibility/", "/recovery-evidence/", "/about/"),
    "guides": (
        "/guides/",
        "/guides/moov-atom-not-found/",
        "/guides/recording-interrupted/",
        "/guides/reference-video-for-repair/",
        "/guides/fragmented-mp4-repair/",
        "/guides/repaired-video-wrong-speed-or-glitches/",
        "/guides/video-file-full-of-zeros/",
    ),
    "learning": ("/ai-video-repair/",),
    "tools": ("/mp4-mov-checker/", "/mp4-mov-test-files/"),
}

PAGES: dict[str, dict] = {
    "/": {
        "title": "Free Online Video Repair Tool for MP4 & MOV | Unspool",
        "description": "Repair supported corrupted MP4 and MOV videos online for free. Diagnose the file, try a suitable recovery and check the result locally in your browser.",
        "h1": "Repair a corrupted MP4 or MOV video online — free.",
        "lead": "Select a file and run the repair workflow now. Unspool inspects supported MP4/MOV structures, attempts an applicable recovery path, checks the output with browser decoding and lets you export a separate copy. No account, credits or payment.",
        "type": "home",
        "body": """
<section class="section" aria-labelledby="how-heading">
  <div class="wrap">
    <h2 id="how-heading">Diagnose, recover, verify, export.</h2>
    <p class="section-intro">Unspool is a browser-based MP4 and MOV file-recovery tool. It uses Rust compiled to WebAssembly, browser-local working storage and a Dedicated Web Worker to process the selected video without sending the video payload to a remote repair server.</p>
    <p class="section-intro">Want a diagnosis before choosing recovery? Use the <a href="/mp4-mov-checker/">free MP4 and MOV file checker</a> to inspect the container locally and see whether an applicable recovery path is available.</p>
    <p class="section-intro">You can also test the workflow with the public <a href="/mp4-mov-test-files/">MP4/MOV sample files and damaged test cases</a>.</p>
    <div class="grid-3">
      <article class="card"><span class="card-num">01 · DIAGNOSE</span><h3>Inspect the container</h3><p>Identify supported MP4/MOV structures and look for missing movie metadata, sample indexes that extend beyond the file, or incomplete fragmented MP4 data.</p></article>
      <article class="card"><span class="card-num">02 · RECOVER</span><h3>Choose a compatible method</h3><p>Use a remux or fragment-trimming path when the surviving structure allows it, or profile/reference-assisted scanning for selected missing-index cases.</p></article>
      <article class="card"><span class="card-num">03 · VERIFY &amp; EXPORT</span><h3>Check before saving</h3><p>Independently parse the output and attempt sampled video/audio decoding through WebCodecs. Export is kept separate from the source file.</p></article>
    </div>
  </div>
</section>

<section class="section" aria-labelledby="problems-heading">
  <div class="wrap">
    <h2 id="problems-heading">What kind of video problem are you trying to fix?</h2>
    <p class="section-intro">The file extension alone does not tell the whole story. Diagnosis matters because a missing movie index, a truncated media stream and an unsupported codec need different responses.</p>
    <div class="grid-2">
      <a class="card card-link" href="/guides/moov-atom-not-found/"><span class="card-num">MISSING INDEX</span><h3>“Moov atom not found”</h3><p>Understand why the movie metadata is needed and when a built-in profile or matching healthy reference may help.</p></a>
      <a class="card card-link" href="/guides/recording-interrupted/"><span class="card-num">UNFINISHED RECORDING</span><h3>The camera stopped recording</h3><p>What to do after a battery failure, full memory card, app crash or interrupted file transfer.</p></a>
      <a class="card card-link" href="/guides/fragmented-mp4-repair/"><span class="card-num">FRAGMENTED MP4</span><h3>The last fragment is incomplete</h3><p>How a fragmented MP4 stores media in segments and why recovery may discard an unfinished trailing fragment.</p></a>
      <a class="card card-link" href="/guides/reference-video-for-repair/"><span class="card-num">REFERENCE CLIP</span><h3>A repair asks for a healthy reference</h3><p>How to choose a reference recorded with matching camera and encoding settings.</p></a>
      <a class="card card-link" href="/guides/repaired-video-wrong-speed-or-glitches/"><span class="card-num">AFTER RECOVERY</span><h3>The repaired video plays too fast or glitches</h3><p>Check timing, dimensions and picture quality when a repair produces an output that still looks wrong.</p></a>
      <a class="card card-link" href="/guides/video-file-full-of-zeros/"><span class="card-num">FILE SIZE LOOKS NORMAL</span><h3>The video has the right size but will not play</h3><p>Check whether a copied MP4 or MOV is entirely zero-filled before trying a container repair.</p></a>
    </div>
    <p><a href="/guides/">Browse all MP4 and MOV repair guides</a> for a complete troubleshooting path.</p>
  </div>
</section>

<section class="section" aria-labelledby="method-heading">
  <div class="wrap">
    <h2 id="method-heading">Which recovery methods are available?</h2>
    <div class="table-wrap"><table>
      <thead><tr><th>Detected situation</th><th>Possible Unspool path</th><th>What to expect</th></tr></thead>
      <tbody>
        <tr><td>Classic MP4/MOV is truncated but has usable movie metadata</td><td><code>remux</code></td><td>Can rebuild a playable container around complete samples that remain. Missing tail data is not recreated.</td></tr>
        <tr><td>Fragmented MP4 ends partway through a fragment</td><td>Fragment trimming</td><td>May keep complete earlier fragments and omit the incomplete tail.</td></tr>
        <tr><td>Movie index (<code>moov</code>) is missing</td><td><code>generic_scan</code></td><td>Selected files may be reconstructed with a matching built-in profile or a compatible healthy reference clip.</td></tr>
      </tbody>
    </table></div>
    <p>These are supported recovery paths, not a promise that every MP4 or MOV is repairable. See the <a href="/compatibility/">tested compatibility matrix</a> and <a href="/recovery-evidence/">documented test evidence</a> for the specific sample types that have been exercised.</p>
  </div>
</section>

<section class="section" aria-labelledby="scope-heading">
  <div class="wrap">
    <h2 id="scope-heading">File recovery is not video enhancement</h2>
    <div class="callout">
      <p><strong>Unspool repairs supported file-structure problems.</strong> It does not use an AI model and does not upscale, sharpen, denoise, deblur, interpolate frames or generate replacement footage. If a video already opens but looks blurry or noisy, this is not the right tool.</p>
      <p>If you arrived searching for <a href="/ai-video-repair/">AI video repair</a>, read the explanation of visual restoration versus corrupted-file recovery before choosing a tool.</p>
    </div>
  </div>
</section>

<section class="section" aria-labelledby="privacy-heading">
  <div class="wrap">
    <h2 id="privacy-heading">What happens to your video?</h2>
    <p>The selected file is imported into browser-origin storage for processing. The repair workflow does not upload the video payload to a remote repair server. This does not mean the website downloads no assets: your browser still loads the page, application code and supporting files from the site. The original file is not overwritten, and the recovered result is exported as a separate file.</p>
    <p>Browser storage quotas, available memory, hardware and codec support still apply. There is no service-imposed daily or monthly repair quota, but that is not the same as unlimited device capacity. Read <a href="/how-it-works/">how the repair pipeline works</a> and the <a href="/about/">project testing and editorial standards</a>.</p>
  </div>
</section>

<section class="section" aria-labelledby="enhancement-heading">
  <div class="wrap">
    <h2 id="enhancement-heading">Looking for AI video enhancement?</h2>
    <p class="section-intro">AI enhancement usually changes the appearance of footage that can already be decoded. Unspool does not use AI and does not sharpen, denoise, upscale or generate replacement frames. It focuses on supported structural recovery when an MP4 or MOV file has trouble opening.</p>
    <p>Read <a href="/ai-video-repair/">AI video enhancement versus corrupted-file recovery</a> to choose the right type of tool for the problem you actually have.</p>
  </div>
</section>

<section class="section" aria-labelledby="faq-heading">
  <div class="wrap wrap--narrow">
    <h2 id="faq-heading">Frequently asked questions</h2>
    <div class="faq-list">
      <details><summary>Is Unspool free to use?</summary><p>Yes. There is no account, subscription, credit system or service-imposed daily/monthly repair quota. Practical file size and processing still depend on browser storage, memory, hardware and codec support.</p></details>
      <details><summary>Does Unspool upload my video?</summary><p>The selected video is processed locally in your browser and is not uploaded to a remote repair server. The website itself still loads its HTML, scripts, WebAssembly and other assets from the site.</p></details>
      <details><summary>Can every corrupted video be repaired?</summary><p>No. Recovery depends on the container, codec, damage and media bytes that remain. If encoded data has been overwritten or never written, a container repair cannot recreate it.</p></details>
      <details><summary>Why might a repair need a reference video?</summary><p>When the <code>moov</code> atom is missing, the file may lack track descriptions, codec configuration and timing tables. A healthy clip from the same camera and recording mode can supply compatible structural information.</p></details>
      <details><summary>Does Unspool support all cameras and formats?</summary><p>No universal device claim is made. The compatibility page lists tested examples; the file's actual container, codec profile, audio tracks and browser decoder matter more than the device name or extension alone.</p></details>
    </div>
  </div>
</section>
""",
    },

    "/how-it-works/": {
        "title": "How Online MP4 & MOV Video Repair Works | Unspool",
        "description": "Follow Unspool's browser-local MP4/MOV repair process: OPFS import, container diagnosis, recovery strategy, sampled decoding and separate export.",
        "h1": "How browser-based MP4 and MOV video repair works",
        "lead": "Unspool follows a staged pipeline: import a working copy, inspect its container, select a supported recovery method, independently check the output and export a separate file.",
        "type": "article",
        "crumb": "How it works",
        "body": """
<h2>1. Import a working copy into browser storage</h2>
<p>When you select a file, Unspool imports it into the browser's Origin Private File System (OPFS) in bounded chunks. This gives the application a seekable working copy without requiring a remote video upload or reading the entire recording into one large JavaScript buffer. The original file on your computer is not overwritten.</p>
<p>OPFS is private to the website origin and has its own browser-managed storage quota. It is not the same thing as a permanent cloud backup or your normal visible folders. Clearing the browser's site data can remove OPFS data, so keep the original recording and a separate backup until you have checked the exported result. See <a href="https://developer.mozilla.org/en-US/docs/Web/API/File_System_API/Origin_private_file_system">MDN's OPFS documentation</a> for the browser storage model.</p>

<h2>2. Diagnose the container before attempting recovery</h2>
<p>MP4 and MOV are container formats: they organise encoded audio and video samples alongside the metadata needed to interpret them. Unspool inspects the file's box/atom structure, including elements such as <code>ftyp</code>, <code>moov</code>, <code>mdat</code> and, for fragmented MP4, <code>moof</code>.</p>
<p>The <code>moov</code> atom contains movie and track metadata, including timing and sample-location information. The <code>mdat</code> atom normally contains media sample bytes. A file can therefore contain a large amount of encoded video while still being unplayable if the index that describes it is missing or inconsistent. Apple documents the role of the <a href="https://developer.apple.com/documentation/quicktime-file-format/movie_atoms">QuickTime movie atom</a>; the Library of Congress also describes the <a href="https://www.loc.gov/preservation/digital/formats/fdd/fdd000079.shtml">ISO Base Media File Format</a>.</p>
<p>Diagnosis distinguishes supported cases such as a missing movie index, index/sample references that extend past end-of-file, and incomplete trailing fragments. A generic player error alone is not enough to prove which condition is present.</p>

<h2>3. Select a recovery strategy that matches the diagnosis</h2>
<h3>Remux when existing metadata can still describe the surviving samples</h3>
<p>For supported classic MP4/MOV truncation, <code>remux</code> rebuilds a valid container from samples that can still be located. It is not a way to restore data beyond the truncation point. The output may be shorter than the original recording was expected to be.</p>
<h3>Trim an incomplete trailing fragment</h3>
<p>Fragmented MP4 stores media in repeated movie-fragment and media-data structures. When the final fragment is incomplete, the supported path can retain complete preceding fragments and omit the unfinished tail. It cannot infer media bytes that were never fully written.</p>
<h3>Reconstruct a missing index with a profile or reference</h3>
<p>When <code>moov</code> is missing, <code>generic_scan</code> may reconstruct selected track information using a built-in camera profile or a healthy reference recording with matching settings. This is more demanding than a simple remux because the application must identify real media samples and recreate compatible track descriptions and timing.</p>
<p>Read <a href="/guides/moov-atom-not-found/">the missing-moov guide</a> and <a href="/guides/reference-video-for-repair/">how to choose a reference recording</a> before attempting this recovery path.</p>

<h2>4. Run recovery in a worker and keep the interface responsive</h2>
<p>The browser application uses a Dedicated Web Worker for substantial processing so the main page does not have to perform all of the work on its UI thread. Worker scripts run in a separate execution context and communicate with the page by messages. This is a browser platform feature, not a claim that the work is performed on a remote server. See <a href="https://developer.mozilla.org/en-US/docs/Web/API/Web_Workers_API/Using_web_workers">MDN's guide to Web Workers</a>.</p>
<p>Unspool supports one active recovery job per tab. Browser storage quota, available memory, processor speed and decoder capabilities can affect the time and size of jobs. A browser tab closing or the device running out of resources can interrupt an attempt; keep an untouched copy of important source media.</p>

<h2>5. Verify the output with separate checks</h2>
<p>A successful write is not enough to prove that a recovered file will play. Unspool independently parses/demuxes the output and uses WebCodecs to attempt decoding sampled frames. WebCodecs provides browser interfaces for decoding audio and video, but the available codecs depend on the browser and device; see <a href="https://developer.mozilla.org/en-US/docs/Web/API/WebCodecs_API">MDN's WebCodecs overview</a>.</p>
<p>Sampled verification is useful evidence that selected sections decode. It is not a full-stream decode and does not prove that every frame, timestamp or audio sample is intact. An HEVC profile might be structurally recovered but still be inconclusive in a browser that cannot decode it.</p>

<h2>6. Export a separate recovered file and preserve the source</h2>
<p>When the workflow enables export, save the recovered output as a separate file. Open it in a player that supports the recording's codec, check the beginning and end, seek to several points and listen for audio continuity. Keep the original until the recovered copy has been checked and backed up.</p>
<div class="callout"><p><strong>What this process cannot do:</strong> it cannot reconstruct footage whose encoded bytes were never written or have been overwritten, guarantee recovery of every track, or turn an unsupported codec into a supported one.</p></div>

<h2>Where to go next</h2>
<p>Review the <a href="/compatibility/">tested format and codec matrix</a>, inspect the <a href="/recovery-evidence/">recovery test methodology and examples</a>, or start with the <a href="/#repair-workspace">real repair workspace</a>. For a recording that stopped early, see <a href="/guides/recording-interrupted/">interrupted recording recovery</a>.</p>
""",
    },

    "/compatibility/": {
        "title": "MP4 & MOV Video Repair Compatibility and Codecs | Unspool",
        "description": "Check Unspool's tested MP4, MOV and fragmented MP4 recovery cases, codec examples, browser requirements and known compatibility limits.",
        "h1": "MP4, MOV and fragmented MP4 compatibility",
        "lead": "A filename extension does not determine whether a recording can be recovered. Compatibility depends on container layout, codec/profile, track metadata, damage type and the browser's decoder support.",
        "type": "article",
        "crumb": "Compatibility",
        "body": """
<h2>Tested container and codec examples</h2>
<p>The matrix below records specific test cases. It is not a blanket promise that every file from the listed device, every setting or every codec profile is supported. A healthy MP4 can contain a codec that a particular browser cannot decode, and two files with the same extension can have very different internal structures.</p>
<div class="table-wrap"><table>
  <thead><tr><th>Source / sample</th><th>Container and tracks</th><th>Recovery path exercised</th><th>Evidence and limitation</th></tr></thead>
  <tbody>
    <tr><td>Canon EOS 6D, <code>mvi_9112.mov</code></td><td>MOV, H.264 video and PCM S16LE audio</td><td>Truncation remux; missing-<code>moov</code> profile reconstruction</td><td>Controlled-corruption cases completed; three tracks rebuilt in the missing-index case and FFmpeg decode returned <code>rc=0</code>.</td></tr>
    <tr><td>GoPro HERO5 / HERO6, <code>hero5.mp4</code> and <code>hero6.mp4</code></td><td>MP4, H.264/AAC plus GPMF telemetry</td><td>Missing-<code>moov</code> <code>generic_scan</code></td><td>Five streams including GPMF were preserved in the documented self-reference tests. This is not independent-donor validation.</td></tr>
    <tr><td>iPhone 14, <code>IMG_1860_2.MOV</code></td><td>MOV, HEVC Main 10 HDR</td><td>Missing-<code>moov</code> <code>generic_scan</code></td><td>Three tracks rebuilt and native FFmpeg decoding completed without reported errors. Browser decoding can still be inconclusive if the codec/profile is unavailable.</td></tr>
    <tr><td>Public sample <code>fragmented.mp4</code></td><td>Fragmented MP4 with <code>moof</code>/<code>mdat</code></td><td>Truncated-tail fragment trim</td><td>Two fragments and eight sampled WebCodecs frames; FFmpeg <code>rc=0</code>. The recovered output had about 0.889 seconds of trailing video without matching audio.</td></tr>
    <tr><td>YouTube-transcoded DJI Neo sample, <code>dji_neo.mp4</code></td><td>Transcoded fragmented MP4, not a camera-original file</td><td>Truncated-at-80% fragment trim</td><td>51 fragments and 12 sampled WebCodecs frames; FFmpeg <code>rc=0</code>. The output had about 2.068 seconds of trailing video without matching audio.</td></tr>
    <tr><td>Public samples <code>60fps.mp4</code> and <code>moov-at-end.mp4</code></td><td>MP4 samples with different index placement</td><td>Missing-index self-reference tests</td><td>WebCodecs and FFmpeg checks passed for the documented fixtures; this does not establish support for all 60 fps or all index layouts.</td></tr>
  </tbody>
</table></div>
<p>For the methodology behind these results, see <a href="/recovery-evidence/">how the test cases are classified and validated</a>.</p>

<h2>What “MP4 support” does and does not mean</h2>
<p>MP4 and MOV describe container families, not one single video encoding. A container can hold different video and audio codecs, profiles, bit depths and track arrangements. For a recovery tool, it matters whether the container can be parsed and whether sample boundaries and track metadata can be reconstructed. For playback verification, it also matters whether the browser can decode the specific codec configuration.</p>
<p>H.264/AVC with AAC is a common MP4 combination, but HEVC/H.265, HDR and less common audio formats have different browser and hardware support. WebCodecs exposes browser decoding interfaces, but implementations can support different subsets of codec profiles. MDN explains this variation in its <a href="https://developer.mozilla.org/en-US/docs/Web/API/WebCodecs_API">WebCodecs documentation</a> and <a href="https://developer.mozilla.org/en-US/docs/Web/API/WebCodecs_API/Codec_selection">codec selection guide</a>.</p>

<h2>Browser requirements</h2>
<ul>
  <li><strong>OPFS:</strong> the browser must support the Origin Private File System used for working storage.</li>
  <li><strong>WebAssembly:</strong> required to run the compiled recovery engine in the browser.</li>
  <li><strong>Dedicated Web Workers:</strong> used to run processing away from the main UI thread.</li>
  <li><strong>WebCodecs:</strong> used for sampled decode verification where the browser supports the codec configuration.</li>
  <li><strong>Cross-origin isolation:</strong> the site serves COOP/COEP headers for the shared-memory cancellation path.</li>
</ul>
<p>Chromium-based desktop browsers are the recommended starting point for the current workflow. Browser version, operating system, hardware decoder and available storage can all influence the result. If the file is important, test on a desktop browser with adequate free storage and retain the original.</p>

<h2>Known limitations and unsupported assumptions</h2>
<ul>
  <li>An MP4 or MOV extension does not guarantee that the internal container or codec is supported.</li>
  <li>Sampled WebCodecs decoding is not equivalent to decoding the entire file.</li>
  <li>Structural reconstruction cannot recreate overwritten or never-recorded media bytes.</li>
  <li>Missing-<code>moov</code> reconstruction may require a compatible built-in profile or healthy reference video.</li>
  <li>Trimming an incomplete fragmented MP4 can shorten the output or leave an audio/video endpoint difference.</li>
  <li>Browser storage quotas and available memory are practical limits; there is no promise of unlimited file size.</li>
</ul>

<h2>How to check a file before committing to recovery</h2>
<p>Keep an untouched copy, select the damaged copy in the workspace and read the diagnosis before starting a recovery. Check which method is offered, whether a reference clip is requested and what the verification result means. After export, play the file from beginning to end where practical, seek through it and check both audio and video.</p>
<div class="cta-band"><div><h2>Check your MP4 or MOV file</h2><p>Diagnosis runs in your browser and reports whether a supported path is available.</p></div><a class="btn" href="/#repair-workspace">Open the repair workspace</a></div>

<h2>Related technical guides</h2>
<p>Learn <a href="/guides/moov-atom-not-found/">what a missing moov atom means</a>, <a href="/guides/fragmented-mp4-repair/">how fragmented MP4 trimming works</a>, and <a href="/guides/reference-video-for-repair/">how to choose a reference clip</a>.</p>
""",
    },

    "/recovery-evidence/": {
        "title": "Video Repair Test Evidence & Methodology | Unspool",
        "description": "Review Unspool's documented Canon, GoPro, iPhone and fragmented MP4 recovery tests, fixture provenance, validation methods and limitations.",
        "h1": "Video repair test evidence and methodology",
        "lead": "This page records what has actually been exercised: the type of source file, the corruption scenario, the recovery path and the checks applied to the output. Camera originals, public transcodes and synthetic browser workloads are kept separate.",
        "type": "article",
        "crumb": "Recovery evidence",
        "review_date": "2027-01-02",
        "reviewed_display": "2 January 2027",
        "body": """
<h2>How to read the evidence</h2>
<p>A recovery result is meaningful only when the source and the test conditions are described. The examples below are grouped by provenance so a synthetic workload or public transcode is not mistaken for an authentic camera recording. “Completed” means the documented workflow finished; it does not mean every possible frame and audio sample has been proven intact.</p>
<div class="callout"><p><strong>Evidence standard:</strong> preserve the source fixture, record the damage applied, identify the selected recovery method, inspect the output structure and run independent playback/decode checks where available. Report inconclusive or partial outcomes instead of converting them into a success percentage.</p></div>

<h2>Category A — Camera-origin recordings with controlled corruption</h2>
<div class="table-wrap"><table>
  <thead><tr><th>Original source</th><th>Controlled damage</th><th>Recovery method</th><th>Recorded check</th></tr></thead>
  <tbody>
    <tr><td>Canon EOS 6D, <code>mvi_9112.mov</code></td><td>Mild and moderate truncation</td><td><code>remux</code>, no reference</td><td>Ten WebCodecs frames sampled; FFmpeg decode returned <code>rc=0</code>.</td></tr>
    <tr><td>Canon EOS 6D, <code>mvi_9112.mov</code></td><td>Missing <code>moov</code> atom</td><td><code>generic_scan</code> with a built-in profile</td><td>Three tracks rebuilt; FFmpeg decode returned <code>rc=0</code>.</td></tr>
    <tr><td>GoPro HERO5 and HERO6, <code>hero5.mp4</code> and <code>hero6.mp4</code></td><td>Missing <code>moov</code> atom</td><td><code>generic_scan</code> with self-reference</td><td>Five streams, including GPMF telemetry, preserved; FFmpeg video/audio decode returned <code>rc=0</code>.</td></tr>
    <tr><td>iPhone 14, <code>IMG_1860_2.MOV</code>, HEVC Main 10 HDR</td><td>Missing <code>moov</code> atom</td><td><code>generic_scan</code> with self-reference</td><td>Three tracks rebuilt; native FFmpeg decode reported zero errors.</td></tr>
  </tbody>
</table></div>
<p><strong>Important qualification:</strong> self-reference means the same recording supplied the matching structural parameters. It demonstrates a reconstruction path under known settings; it is not an independent-donor test in which a separate healthy recording proves matching behavior.</p>

<h2>Live browser rechecks — 2 January 2027</h2>
<p>Two controlled cases were run through the live Unspool repair workspace in a desktop Chromium browser. They confirm that the published workflow can reproduce these exact inputs; they do not establish support for every camera, codec or corruption pattern.</p>
<ul>
  <li><strong>Independent Canon EOS 6D reference:</strong> a disposable copy of the authentic <code>mvi_9112.mov</code> source had its top-level <code>moov</code> atom removed and was paired with a different healthy EOS 6D clip, <code>mvi_9113.mov</code>. The local reference check reported “Compatible” and matched 96.5% of the first 2 MB of media data. Recovery rebuilt three tracks into an 18.68 MB output. WebCodecs sampled 10 video frames; the application reported “partially recovered” and “partially validated”.</li>
  <li><strong>Truncated public fragmented-MP4 fixture:</strong> a controlled copy containing the first 80% of the 2,819,489-byte SampleFiles <code>fragmented.mp4</code> fixture was diagnosed as a fragmented MP4 cut off inside its last fragment. The output kept one complete fragment and discarded incomplete trailing fragment data. The 2.15 MB result had four video frames sampled and was marked “partially validated”; the full stream was not decoded.</li>
</ul>
<p>These live checks use controlled copies, not naturally field-corrupted customer recordings. A compatible reference describes recording structure; it does not replace missing scenes. Sampled decoding is not full-file validation, and neither result is a recovery-rate claim.</p>

<h2>Category B — Publicly downloadable fixtures</h2>
<ul>
  <li><strong>SampleFiles <code>fragmented.mp4</code> (2.82 MB):</strong> the final media data was truncated. Fragment trim retained two complete fragments; eight WebCodecs frames were sampled and FFmpeg returned <code>rc=0</code>. The recovered output contained about 0.889 seconds of trailing video without matching audio.</li>
  <li><strong>DJI Neo-labelled <code>dji_neo.mp4</code> (46.08 MB):</strong> this was a YouTube-transcoded file, not a camera-original sample. A truncation at 80% was recovered by fragment trim; 51 fragments and 12 WebCodecs frames were reported, with FFmpeg <code>rc=0</code>. The output contained about 2.068 seconds of trailing video without matching audio.</li>
  <li><strong>SampleFiles <code>60fps.mp4</code> and <code>moov-at-end.mp4</code>:</strong> missing-index self-reference tests passed WebCodecs and FFmpeg checks for these specific fixtures.</li>
</ul>
<p><strong>DJI fixture provenance note:</strong> the DJI Neo-labelled transcode was a local validation file. Its original source URL and checksum are not recorded in the public corpus manifest, so it is reported as a transcoded fMP4 test case, not as proof of repair on original DJI camera footage.</p>

<h2>Category C — Synthetic browser workload tests</h2>
<ul>
  <li><strong>Largest demonstrated synthetic input:</strong> 320.4 MB completed the end-to-end sequence in Chromium on macOS: import, diagnosis, recovery, verification and export.</li>
  <li><strong>Repeated remux workload:</strong> five consecutive 100 MiB jobs completed without observed OPFS storage accumulation.</li>
  <li><strong>Repeated scan workload:</strong> three consecutive <code>generic_scan</code> jobs completed without observed OPFS storage accumulation.</li>
</ul>
<p>These figures describe the workloads that were run. They are not a file-size guarantee, a maximum supported size, a benchmark against other products or a prediction for every device. The available record identifies Chromium on macOS but does not publish the exact machine model, OS build, Chromium version or raw timing trace; treat 320.4 MB as one demonstrated run, not a reproducible maximum.</p>

<h2>What verification means in these reports</h2>
<p>The application independently parses/demuxes the output and attempts sampled decoding with WebCodecs. Some reports also include FFmpeg decode results. A zero return code from FFmpeg is useful evidence for that exact file and invocation; sampled browser decoding confirms only the frames that were sampled. Neither statement should be read as a mathematical guarantee that every byte, track, edit list or playback environment is perfect.</p>
<p>Verification can also be inconclusive when the browser lacks a decoder for a codec profile such as some HEVC Main 10 HDR configurations. In that case, native decoding evidence and browser decode capability must be kept separate. See the <a href="/compatibility/">compatibility matrix</a> for the tested combinations.</p>

<h2>Privacy and network testing</h2>
<p>Automated browser network audits recorded zero external requests during the tested local repair/export workflow. The page and application assets are still delivered by the website, but the selected video payload is processed in browser storage rather than sent to a remote repair server. The audit describes the tested build and workflow; it should be repeated after material changes to network-facing code.</p>

<h2>What these tests do not establish</h2>
<ul>
  <li>They do not prove support for every camera model, firmware, recording mode, codec or browser.</li>
  <li>They do not prove recovery when media bytes have been overwritten or were never saved.</li>
  <li>They do not turn a self-reference test into independent reference-donor validation.</li>
  <li>They do not establish a universal success rate, a speed ranking or a guaranteed maximum input size.</li>
  <li>They do not replace playback checks on the target device or a separate backup of important footage.</li>
</ul>
<h2>Public test artefacts and source provenance</h2>
<p>The public repository exposes several artefacts used to maintain and check the project. They are useful for inspecting the test design, but they are not all interchangeable: a synthetic parser test is not a camera recovery test, and a website smoke test is not a damaged-media benchmark.</p>
<ul>
  <li><a href="https://github.com/shaunaukb29/sgtqs_qqe/blob/main/tests/g9_corpus_manifest.json">Test-corpus manifest</a>: records public fixture URLs, file sizes, SHA-256 values and licence/provenance notes where available. It also distinguishes camera-origin material that requires manual restoration and is not distributed as a public download.</li>
  <li><a href="https://github.com/shaunaukb29/sgtqs_qqe/blob/main/scripts/test_g8_2_fmp4_trim.py">Fragmented-MP4 end-to-end harness</a>: documents the browser import, diagnosis, recovery, export and FFmpeg validation sequence used for a truncated fMP4 fixture. It references historical local paths such as <code>web/public</code> and <code>/tmp/video-device-validation</code>; inspect it as a record of the procedure, not as a plug-and-play test on a clean checkout.</li>
  <li><a href="https://github.com/shaunaukb29/sgtqs_qqe/blob/main/scripts/test_g8_7_fmp4_edge_cases.mjs">Synthetic fMP4 parser edge-case tests</a>: exercise fragment demuxing details such as multi-track offsets, composition-time offsets, sample flags and malformed fragment limits. These test parser behavior, not an overall repair success rate.</li>
  <li><a href="https://github.com/shaunaukb29/sgtqs_qqe/blob/main/scripts/test_site_output.py">Website and SEO checks</a> and <a href="https://github.com/shaunaukb29/sgtqs_qqe/blob/main/scripts/test_ui_and_privacy.py">browser UI/privacy smoke test</a>: run in the current GitHub Actions workflow. They check generated pages, links, metadata, the embedded repair interface and same-origin browser requests; they are not media-recovery fixture tests.</li>
</ul>
<p>Publicly downloadable SampleFiles fixtures used in the corpus include <a href="https://samplefiles-cdn.com/edge-cases/video/fragmented.mp4">fragmented.mp4</a>, <a href="https://samplefiles-cdn.com/edge-cases/video/moov-at-end.mp4">moov-at-end.mp4</a> and <a href="https://samplefiles-cdn.com/edge-cases/video/60fps.mp4">60fps.mp4</a>. Their source and checksum details are listed in the manifest. The Canon, GoPro and iPhone camera-origin examples are not offered as downloads from this page.</p>
<p>For the container and browser APIs behind these workflows, consult Apple's <a href="https://developer.apple.com/documentation/quicktime-file-format">QuickTime File Format documentation</a>, the W3C <a href="https://www.w3.org/TR/mse-byte-stream-format-isobmff/">ISO BMFF Byte Stream Format note</a> and MDN's <a href="https://developer.mozilla.org/en-US/docs/Web/API/WebCodecs_API">WebCodecs documentation</a>.</p>
<p>Unspool's engineering and content notes are maintained in the <a href="https://github.com/shaunaukb29/sgtqs_qqe">public source repository</a>. You can also read <a href="/how-it-works/">the recovery pipeline</a> and <a href="/guides/fragmented-mp4-repair/">the fragmented MP4 method guide</a>.</p>
""",
    },

    "/about/": {
        "title": "About Unspool: Project, Testing & Video Repair Standards",
        "description": "Meet the Unspool project: a free browser-based MP4/MOV recovery tool with public source code, documented test cases and clear repair limitations.",
        "h1": "About the Unspool video repair project",
        "lead": "Unspool is an independent browser-based project focused on recovering supported structural damage in MP4 and MOV recordings. This page explains who publishes the site, how the tool is built and how its claims are checked.",
        "type": "article",
        "crumb": "About Unspool",
        "body": """
<h2>Who publishes Unspool?</h2>
<p>Unspool is published by the <strong>Unspool project</strong>. It is an independent software project centred on a real browser-based video-repair application, not a directory of repair providers or a marketplace for paid recovery services. We use the project name as the publisher attribution rather than inventing individual author credentials or a professional recovery-lab identity.</p>
<p>The public <a href="https://github.com/shaunaukb29/sgtqs_qqe">Unspool source repository</a> contains the website, application integration, tests and engineering notes. The repository provides a way to inspect the implementation and report a reproducible issue or correction.</p>

<h2>What problem is the product designed to solve?</h2>
<p>Unspool focuses on supported MP4, MOV and fragmented MP4 file-structure problems: incomplete recording metadata, selected truncation cases and some missing-index reconstruction workflows. It does not enhance visual quality. It does not use an AI model, sharpen or denoise footage, upscale resolution, generate missing scenes or guarantee that every corrupted recording can be recovered.</p>
<p>The distinction matters. Rebuilding an MP4 container may make surviving encoded samples readable, but it cannot restore picture or sound data that was never written or has been overwritten. When a missing movie index needs to be reconstructed, a matching built-in camera profile or a healthy reference clip may be required.</p>

<h2>How the project tests recovery claims</h2>
<p>Test evidence is separated into camera-origin recordings with controlled corruption, publicly downloadable fixtures and synthetic browser workloads. Each category is labelled so a transcoded sample is not presented as a camera original and a synthetic large-file workload is not presented as a camera compatibility result.</p>
<p>For a documented case, the project records the source/fixture, damage scenario, recovery path, reference condition and available output checks. These checks can include independent container parsing, sampled WebCodecs decoding and FFmpeg decode results. The evidence page also records limitations, including self-reference tests and audio/video endpoint differences.</p>
<p>Read the <a href="/recovery-evidence/">recovery evidence and methodology</a>, the <a href="/compatibility/">tested compatibility matrix</a> and <a href="/how-it-works/">the step-by-step repair process</a>.</p>

<h2>How videos are handled</h2>
<p>The selected file is processed in browser-origin storage using the local application workflow. The repair payload is not sent to a remote server for processing in the tested workflow. The browser still downloads the website, repair application and supporting assets. OPFS is browser-managed storage, not a permanent archive; clearing site data can remove it. Users should keep the source recording and create their own backup before attempting recovery.</p>

<h2 id="editorial-standards">Editorial standards and corrections</h2>
<ul>
  <li>We do not publish invented recovery percentages, customer counts, testimonials, star ratings or certifications.</li>
  <li>We separate successful, partial and inconclusive checks instead of treating every export as a complete recovery.</li>
  <li>We describe sampled browser decoding as sampled verification, not full-file validation.</li>
  <li>We update compatibility claims only when a specific test provides evidence for the relevant container, codec, damage and reference condition.</li>
  <li>We do not add device-specific landing pages without device-specific evidence and useful instructions.</li>
</ul>
<p>For a reproducible bug report or factual correction, use the <a href="https://github.com/shaunaukb29/sgtqs_qqe/issues">public project issue tracker</a>. Include the browser and operating system, a description of the file's origin and recording settings, the diagnosis shown by the app and the recovery outcome. Do not attach private or sensitive footage to a public issue.</p>
<p class="callout"><strong>Content review:</strong> this page and the linked technical explanations were reviewed on 28 December 2026 against the current published application scope and test records.</p>
""",
    },

    "/guides/": {
        "title": "MP4 & MOV Video Repair Guides | Unspool",
        "description": "Practical guides to MP4 and MOV container errors, interrupted recordings, fragmented MP4 files and reference-video recovery.",
        "h1": "MP4 and MOV video repair guides",
        "lead": "Choose the guide that matches what you see. These resources explain common container problems, when a reference file may help, what Unspool can inspect and what a repair result does not prove.",
        "type": "article",
        "crumb": "Video repair guides",
        "review_date": "2027-01-02",
        "reviewed_display": "2 January 2027",
        "body": """
<p class="section-intro">MP4 and MOV are container formats. A recording can contain video and audio bytes but still fail to open when the metadata that describes its tracks, timing or sample locations is missing or inconsistent. A file can also be structurally readable while using a codec that a particular player cannot decode. Start with the symptom and inspect the file before choosing a recovery method.</p>

<h2>Choose a guide by the problem you are seeing</h2>
<div class="grid-2">
  <a class="card card-link" href="/guides/moov-atom-not-found/"><span class="card-num">MISSING MOVIE INDEX</span><h3>“Moov atom not found”</h3><p>Understand the movie metadata box, why a recording may be left without a usable index and when a compatible profile or reference clip may help.</p></a>
  <a class="card card-link" href="/guides/recording-interrupted/"><span class="card-num">UNFINISHED RECORDING</span><h3>The recording stopped unexpectedly</h3><p>Work through battery failure, a full card, an application crash or a transfer that ended before all bytes were copied.</p></a>
  <a class="card card-link" href="/guides/reference-video-for-repair/"><span class="card-num">REFERENCE CLIP</span><h3>A repair asks for a healthy reference</h3><p>Learn which camera and encoding settings need to match, how to compare a donor clip and why a reference cannot replace missing scenes.</p></a>
  <a class="card card-link" href="/guides/fragmented-mp4-repair/"><span class="card-num">FRAGMENTED MP4</span><h3>The last MP4 fragment is incomplete</h3><p>See how repeated <code>moof</code>/<code>mdat</code> sections work and why a recovery may retain complete earlier fragments while excluding an unfinished tail.</p></a>
  <a class="card card-link" href="/guides/repaired-video-wrong-speed-or-glitches/"><span class="card-num">AFTER RECOVERY</span><h3>The repaired video plays too fast or glitches</h3><p>Compare the output with the original recording and understand how a mismatched reference can affect timing or picture decoding.</p></a>
  <a class="card card-link" href="/guides/video-file-full-of-zeros/"><span class="card-num">NO MEDIA DATA</span><h3>The file has the right size but won't play</h3><p>Check for an all-zero copy, separate it from partial corruption and understand when file repair cannot restore missing bytes.</p></a>
</div>

<h2>Check the file before attempting recovery</h2>
<p>The file extension alone does not identify the cause of a playback problem. An MP4 or MOV can have an intact container and an unsupported codec, a missing <code>moov</code> index, a truncated sample table, or a fragmented layout where the final media segment was not fully written. Renaming a file does not rebuild its internal structure, and moving an existing <code>moov</code> atom with a fast-start utility cannot create metadata that is absent.</p>
<p>Use the <a href="/mp4-mov-checker/">MP4/MOV checker</a> to inspect a copy in your browser. It reports whether the current workflow sees a supported structural issue, whether a reference may be needed, or whether the file falls outside the supported path. A healthy result does not guarantee that every player can decode the codec or that every frame and audio sample is intact.</p>
<p>For repeatable inputs, the <a href="/mp4-mov-test-files/">MP4 and MOV test-file collection</a> links to public fixtures with source details. The collection distinguishes deliberately damaged files from healthy files that simply use a less common container layout. A healthy fragmented MP4 is not corrupt merely because it contains <code>moof</code> boxes.</p>

<h2>Protect the original recording</h2>
<ol>
  <li>Keep an untouched copy of the original file and, where practical, preserve the source card or storage device.</li>
  <li>Work from a duplicate if the storage device reads reliably. If it disconnects or reports read errors, stop repeated repair attempts and protect the source first.</li>
  <li>Read the diagnosis and selected recovery method before proceeding. Different structural faults require different approaches.</li>
  <li>Review the output at multiple points, including the end of the recording, and listen for audio cut-off. A completed export is not proof of a complete recovery.</li>
</ol>

<h2>Understand what the checks can prove</h2>
<p>Unspool processes the selected video locally in the browser. Its workflow can inspect supported container structures, attempt an applicable recovery and check the resulting file with independent container parsing and sampled WebCodecs decoding. Sampled frames are useful evidence, but they are not a full-file decode. A successful structural rebuild cannot recreate encoded footage that was never written, deleted or overwritten.</p>
<p>The <a href="/how-it-works/">repair-process explanation</a> describes the stages, the <a href="/compatibility/">compatibility page</a> lists tested formats and conditions, and the <a href="/recovery-evidence/">recovery evidence page</a> separates camera-origin recordings, public fixtures and synthetic workloads. Those distinctions matter: a controlled fault injected into a copy of a healthy recording is not the same as recovering a naturally corrupted recording from a user's camera.</p>

<div class="cta-band">
  <div><h2>Ready to inspect a damaged MP4 or MOV?</h2><p>Start with a separate copy, read the diagnosis and decide whether a supported recovery path fits the file.</p></div>
  <a class="btn" href="/mp4-mov-checker/">Check a video file</a>
</div>
""",
    },
    "/guides/moov-atom-not-found/": {
        "title": "Moov Atom Not Found: Fix an MP4 or MOV File | Unspool",
        "description": "Understand “moov atom not found”, protect the original recording and learn when MP4/MOV metadata reconstruction may work with a matching reference clip.",
        "h1": "How to fix “moov atom not found” in an MP4 or MOV",
        "lead": "This error means a player or parser cannot find usable movie metadata. Encoded video or audio may still be present, but the file needs enough structural information to locate and interpret those samples.",
        "type": "article",
        "crumb": "Moov atom not found",
        "body": """
<div class="callout"><p><strong>Protect the original first.</strong> Stop recording to the affected card, do not format it and do not overwrite the damaged file. Make a separate copy and attempt recovery on that copy.</p></div>

<h2>What does “moov atom not found” mean?</h2>
<p>MP4 and MOV are container formats. They organise compressed video and audio samples and store the information a player needs to interpret them. The <code>moov</code> atom is a container for movie metadata: track descriptions, timing information and tables that map samples to their locations. The <code>mdat</code> atom normally contains media sample bytes.</p>
<p>This is why a video can occupy hundreds of megabytes and still refuse to open. Picture or sound data may remain in <code>mdat</code>, while the index describing the tracks is missing, incomplete or unreadable. Apple's <a href="https://developer.apple.com/documentation/quicktime-file-format/movie_atoms">QuickTime movie atom documentation</a> describes the metadata role of <code>moov</code>; its <a href="https://developer.apple.com/documentation/quicktime-file-format/movie_data_atom">movie data atom reference</a> explains that media samples are interpreted using movie metadata.</p>

<h2>Why might the movie index be missing?</h2>
<ul>
  <li><strong>Recording ended unexpectedly:</strong> a battery was removed, power failed, the camera froze or recording was interrupted before final metadata was written.</li>
  <li><strong>Storage ran out:</strong> the card or device reached capacity before the recording could be finalised.</li>
  <li><strong>File transfer was cut off:</strong> copying from a memory card, phone or external drive stopped before the full file arrived.</li>
  <li><strong>Storage or file-system errors:</strong> unreadable sectors or a failing card can affect metadata or media data.</li>
  <li><strong>Export failure:</strong> an application may have written an incomplete or malformed container.</li>
</ul>
<p>These are possible causes, not a diagnosis. A player can show a similar error for other structural problems or unsupported media. Check the file size, source device and whether another copy behaves differently before concluding that <code>moov</code> is absent.</p>

<h2>Can a missing moov atom be repaired?</h2>
<p>Sometimes. Recovery depends on whether the original encoded samples remain and whether the missing track information can be reconstructed. If usable media payload remains, a repair engine may scan sample boundaries and rebuild enough metadata to make the file readable. If the media bytes themselves are missing or overwritten, rebuilding an index cannot bring those exact frames back.</p>
<p>Unspool attempts selected missing-index cases through <code>generic_scan</code>. Where available, it first tries a matching built-in camera profile. If no profile fits, the application may request a healthy reference recording made with the same camera and recording mode. Not every camera profile or codec combination is supported.</p>

<h2>When is a healthy reference video needed?</h2>
<p>A reference recording can provide compatible structural details such as track layout, codec configuration and timing parameters. It should come from the same camera and match the original recording settings as closely as possible: resolution, frame rate, codec/profile, bit depth, HDR mode and audio configuration. A random MP4 from another camera is not a suitable substitute just because it has the same extension.</p>
<p>Some supported built-in profiles can attempt reconstruction without a user reference. Other missing-<code>moov</code> files need a compatible donor clip. Read <a href="/guides/reference-video-for-repair/">how to choose a reference video</a> before selecting one.</p>

<h2>Safe steps to try before and during recovery</h2>
<ol>
  <li><strong>Stop using the original storage.</strong> Avoid creating new recordings on the affected card or drive.</li>
  <li><strong>Copy the damaged file.</strong> Keep the original unchanged. If the device reports read errors, avoid repeated attempts that may stress failing hardware; consider a sector-level image or professional data-recovery help.</li>
  <li><strong>Check the copied file size.</strong> Compare it with the original if another copy exists. A dramatically smaller copy may indicate transfer truncation rather than only missing metadata.</li>
  <li><strong>Run diagnosis on the copy.</strong> Select it in the <a href="/#repair-workspace">Unspool repair workspace</a> and read the detected issue and suggested recovery path.</li>
  <li><strong>Supply a matching reference only when asked.</strong> Avoid transcoded or edited samples because they may have different track and codec parameters.</li>
  <li><strong>Review the output.</strong> Check the reported verification status, play from beginning to end where practical and inspect audio/video synchronisation before relying on the recovered file.</li>
</ol>

<h2>When this error is not a missing-moov problem</h2>
<p>If the file is truncated after a valid index, a no-reference remux may be more appropriate. If the file is fragmented MP4, incomplete trailing <code>moof</code>/<code>mdat</code> data needs a fragment-aware method. If the container is structurally valid but the browser cannot decode its codec, a repair may not change playback compatibility. Compare these cases in the <a href="/compatibility/">compatibility guide</a> and the <a href="/guides/fragmented-mp4-repair/">fragmented MP4 repair guide</a>.</p>

<div class="cta-band"><div><h2>Check whether your file has a supported recovery path</h2><p>Start with local diagnosis. Keep the original recording untouched.</p></div><a class="btn" href="/#repair-workspace">Diagnose an MP4 or MOV</a></div>

<h2>Frequently asked questions</h2>
<div class="faq-list">
  <details><summary>Does “moov atom not found” mean the video data is gone?</summary><p>Not necessarily. The movie metadata may be missing while some media samples remain. Recovery still depends on whether enough valid encoded data and compatible track information can be found.</p></details>
  <details><summary>Can I fix a missing moov atom without a reference file?</summary><p>Some supported files match a built-in camera profile and can be attempted without a reference. Other cases need a healthy clip with matching recording settings.</p></details>
  <details><summary>Will recovery restore the whole original recording?</summary><p>There is no guarantee. Recovery cannot recreate media bytes that were never written or have been overwritten, and the recovered duration or track set may differ from the expected original.</p></details>
  <details><summary>Is a MOV file different from an MP4 for this error?</summary><p>Both use related box/atom-based structures, but individual files can have different brands, track layouts and codec configurations. The extension alone does not determine compatibility.</p></details>
</div>
""",
    },

    "/guides/recording-interrupted/": {
        "title": "Interrupted Video Recording: Recover an Unfinished MP4 or MOV",
        "description": "What to do when a camera, phone or dashcam stops recording. Protect the original, diagnose unfinished MP4/MOV structure and choose a suitable recovery path.",
        "h1": "How to recover a video recording that was interrupted",
        "lead": "A battery failure, full memory card, app crash or sudden power loss can leave a recording unfinished. Preserve the original before testing whether its surviving MP4/MOV data can be recovered.",
        "type": "article",
        "crumb": "Interrupted recording",
        "body": """
<h2>First steps: protect the recording and its storage</h2>
<ol>
  <li><strong>Stop recording to the affected card or drive.</strong> New footage can overwrite data that might still be recoverable.</li>
  <li><strong>Do not format the card or run disk-repair actions blindly.</strong> Filesystem tools can change metadata and make a later recovery harder.</li>
  <li><strong>Make a copy of the damaged clip.</strong> Keep the original medium unchanged. If the card is producing read errors or disconnecting, stop repeated copy attempts and consider creating a sector-level image or getting specialist storage help.</li>
  <li><strong>Record what happened.</strong> Note the device, recording mode, approximate time, whether the battery or card failed, and whether the file was copied or edited after recording.</li>
</ol>
<p>These steps matter because a container-repair tool cannot fix a physically failing memory card or recover bytes that have already been overwritten. Work on a duplicate whenever the source can still be read safely.</p>

<h2>Why an interrupted recording may not play</h2>
<p>Many MP4/MOV recording workflows write media samples as the camera records and finalise important movie metadata when recording stops normally. If the stop/finalisation stage is interrupted, the file may lack a usable <code>moov</code> atom or contain inconsistent sample tables. A player then cannot reliably find the tracks, timestamps and sample offsets even if part of the media payload remains.</p>
<p>Not all cameras write files the same way. Some record fragmented MP4, writing a sequence of movie fragments and media data rather than relying only on one final index. For these files, an interruption may leave the last fragment incomplete while earlier fragments remain usable.</p>

<h2>Work out which type of file damage you may have</h2>
<div class="table-wrap"><table>
  <thead><tr><th>Observation</th><th>Possible explanation</th><th>What to check</th></tr></thead>
  <tbody>
    <tr><td>File is unexpectedly tiny or zero bytes</td><td>Recording or copy may have failed before meaningful media data was saved</td><td>Check the card, alternate copies and the device's recovery options.</td></tr>
    <tr><td>Player says “moov atom not found”</td><td>Movie metadata may not have been written or was damaged</td><td>Preserve the file and see whether profile/reference-assisted reconstruction is available.</td></tr>
    <tr><td>File plays but stops early</td><td>Container may be truncated at the index or media payload</td><td>Compare expected duration and file size; a remux may preserve complete samples before EOF.</td></tr>
    <tr><td>File is fragmented and ends unexpectedly</td><td>Last <code>moof</code>/<code>mdat</code> fragment may be incomplete</td><td>A fragment-aware recovery may retain complete earlier fragments and omit the unfinished tail.</td></tr>
    <tr><td>File size and structure appear normal but playback fails</td><td>Codec/profile or decoder compatibility may be the issue</td><td>Try a player that supports the recording's codec before assuming container corruption.</td></tr>
    <tr><td>File has a plausible size but may contain only zeros</td><td>The copy may contain no encoded media even though its reported length looks normal.</td><td>See the <a href="/guides/video-file-full-of-zeros/">all-zero video-file guide</a> before attempting a container repair.</td></tr>
  </tbody>
</table></div>

<p>Apple's <a href="https://developer.apple.com/documentation/quicktime-file-format/quicktime_movie_files">QuickTime movie-file reference</a> describes the relationship between movie atoms and media data. The error message alone does not establish that the <code>moov</code> atom is missing; the file must be diagnosed before choosing a recovery strategy.</p>

<h2>How Unspool approaches an unfinished recording</h2>
<p>Unspool diagnoses the copied file first. The recovery path depends on the structure it finds, not simply on the fact that recording stopped unexpectedly.</p>
<ul>
  <li><strong>Classic MP4/MOV with usable metadata:</strong> a supported <code>remux</code> path can rebuild a container using complete samples that remain addressable. This can produce a shorter file than the expected recording.</li>
  <li><strong>Missing <code>moov</code>:</strong> selected cases may use <code>generic_scan</code> with a matching built-in profile or a healthy reference clip from the same camera and recording mode.</li>
  <li><strong>Fragmented MP4 with incomplete trailing data:</strong> fragment trimming may preserve complete preceding fragments. The last seconds may be absent, and the recovered audio/video endpoints may not line up exactly.</li>
</ul>
<p>See <a href="/guides/moov-atom-not-found/">what a missing moov atom means</a>, <a href="/guides/fragmented-mp4-repair/">how incomplete fMP4 fragments are handled</a> and <a href="/guides/reference-video-for-repair/">how to choose a reference recording</a>.</p>

<h2>Step-by-step: try recovery on a copy</h2>
<ol>
  <li>Copy the interrupted recording to a healthy local drive.</li>
  <li>Open the <a href="/#repair-workspace">Unspool browser repair workspace</a> and select the copied MP4 or MOV.</li>
  <li>Wait for diagnosis and read the detected damage type and proposed method.</li>
  <li>If a reference is requested, choose a healthy sample recorded with the same camera and settings. Do not select a random file or a re-encoded export.</li>
  <li>Start the supported recovery and monitor the reported status. Cancel if needed rather than closing the browser mid-job.</li>
  <li>When export is available, save a separate recovered file. Do not overwrite the damaged source.</li>
  <li>Play the output in a compatible desktop player, seek across the timeline and listen for audio cut-off or sync changes.</li>
</ol>

<h2>What a recovered file may still be missing</h2>
<p>Recovery can only work with media bytes that remain. The final frames or audio samples may have been written only partially when the recording stopped. A fragment-trimming path may intentionally leave that incomplete portion out. A missing-index reconstruction may also produce a valid container with only the tracks and samples that could be identified. Sampled browser verification checks selected decode points; it is not proof that every frame and every audio sample is present.</p>
<div class="callout"><p><strong>Do not delete the original after a successful export.</strong> Keep it alongside the recovered copy until you have checked the full output, backed it up and decided it is suitable for your use.</p></div>

<h2>Related help</h2>
<p>Review the <a href="/compatibility/">tested compatibility cases</a> and <a href="/recovery-evidence/">recorded recovery tests</a> before relying on a particular format or device combination.</p>
""",
    },

    "/guides/reference-video-for-repair/": {
        "title": "Video Repair Reference File: How to Choose a Matching Clip",
        "description": "Choose a healthy reference video for MP4/MOV missing-moov recovery. Match camera, resolution, frame rate, codec, bit depth, HDR and audio settings.",
        "h1": "How to choose a reference video for MP4 or MOV repair",
        "lead": "A reference video is a healthy recording used to supply compatible track and codec information when a damaged file has lost its movie index. Matching the original recording settings matters more than matching the filename or extension.",
        "type": "article",
        "crumb": "Reference video for repair",
        "body": """
<h2>What is a reference video used for?</h2>
<p>Some damaged MP4/MOV files still contain encoded video and audio samples, but no usable <code>moov</code> atom describing their tracks. Reconstructing the missing metadata can require codec configuration, dimensions, timing and track-layout information that is no longer available in the damaged file.</p>
<p>A healthy reference recording can provide compatible structural information. It is not a replacement for the damaged clip, and it does not supply missing scenes or encoded frames. The goal is to rebuild enough of the container description to interpret media data that already exists. Apple's <a href="https://developer.apple.com/documentation/quicktime-file-format/movie_atoms">QuickTime format documentation</a> describes the metadata held by the movie atom.</p>

<h2>What should match between the damaged file and the reference?</h2>
<div class="table-wrap"><table>
  <thead><tr><th>Setting</th><th>Why it matters</th><th>Best practice</th></tr></thead>
  <tbody>
    <tr><td>Camera/device and recording mode</td><td>Different models or modes can write different track layouts and codec parameters.</td><td>Use the same physical camera when possible, and the same recording mode.</td></tr>
    <tr><td>Resolution and orientation</td><td>Dimensions and track metadata must describe the actual stream.</td><td>Match width, height and orientation; do not assume two “4K” modes are identical.</td></tr>
    <tr><td>Frame rate</td><td>Timing tables and sample durations depend on recording cadence.</td><td>Match the selected frame-rate setting, including high-frame-rate or variable modes where relevant.</td></tr>
    <tr><td>Video codec and profile</td><td>H.264, HEVC and their profiles use different codec configuration records.</td><td>Use the same codec, profile and bit depth, not merely the same file extension.</td></tr>
    <tr><td>HDR and colour mode</td><td>10-bit/HDR modes can have different codec and colour metadata from standard dynamic-range recording.</td><td>Match HDR/SDR, bit depth and the camera's colour setting.</td></tr>
    <tr><td>Audio configuration</td><td>Audio codec, channel count and sample rate affect the audio track description.</td><td>Keep the same audio settings and external-microphone configuration.</td></tr>
  </tbody>
</table></div>

<h2>How to make a suitable reference clip</h2>
<ol>
  <li>Use the same camera that created the damaged recording whenever possible.</li>
  <li>Set the same resolution, frame rate, codec, bit depth, HDR mode and audio options.</li>
  <li>Record a short normal clip and stop recording cleanly so the file is fully finalised.</li>
  <li>Copy the sample without editing, trimming, transcoding or exporting it through an editor.</li>
  <li>Play the reference to confirm it is healthy, and keep it separate from the damaged source.</li>
</ol>
<p>An adjacent recording from the same session can be especially useful when the settings have not changed. If the camera was switched from 25 fps to 50 fps, H.264 to HEVC, SDR to HDR or internal to a different audio setup, a clip from the wrong mode may not be a good match.</p>

<h2>What should not be used as a reference?</h2>
<ul>
  <li><strong>A different camera model:</strong> even two cameras from the same manufacturer can have different track and codec configurations.</li>
  <li><strong>A re-encoded export:</strong> editing software or a social platform may rewrite codec settings, audio tracks, time bases and metadata.</li>
  <li><strong>A clip with different settings:</strong> matching only the extension or resolution is not enough.</li>
  <li><strong>The damaged recording itself:</strong> a truncated or incomplete file cannot serve as a healthy donor for the missing information it lacks.</li>
  <li><strong>A file that does not play:</strong> first confirm the reference is complete and readable.</li>
</ul>

<h2>How Unspool uses reference candidates</h2>
<p>Unspool tries a matching built-in profile before asking for a user-supplied reference where that profile path is available. If no profile matches, selected missing-<code>moov</code> cases can use a healthy compatible reference. The current interface allows up to three candidate reference files to be selected so local matching can assess them. Supplying several unrelated clips does not make an incompatible camera mode compatible.</p>
<p>Reference matching runs locally in the browser in the tested workflow. The reference file is used as structural guidance; it does not replace the damaged video content. Read the <a href="/guides/moov-atom-not-found/">missing-moov guide</a> to understand when this method is relevant and the <a href="/recovery-evidence/">test evidence</a> to see which configurations have actually been exercised.</p>
<p><strong>Important limit:</strong> a candidate labelled “Compatible” is a preliminary reference-matching result, not a playback test of the recovered output. It does not independently prove that the donor has the exact resolution and frame rate, or that every output frame and audio sample will decode correctly. Compare the recovered duration, dimensions and frame rate with the source settings, then inspect the beginning, middle and end. See <a href="/guides/repaired-video-wrong-speed-or-glitches/">what to check when a repaired video plays too fast or glitches</a>.</p>

<h2>Troubleshooting a reference mismatch</h2>
<p>If the app reports no suitable candidate, check the exact camera mode, codec, frame rate, bit depth and audio settings. Look for an untouched original recording from the same session. Avoid repeatedly trying random files because a large collection of mismatched references does not improve the underlying evidence.</p>
<p>If the damaged file is a truncated recording whose movie metadata is still present, it may not need a reference at all. The diagnostic result should determine whether the appropriate path is a remux, fragment trim or missing-index reconstruction.</p>

<div class="cta-band"><div><h2>Have a healthy matching recording?</h2><p>Run diagnosis first; the workspace will indicate whether a reference is needed.</p></div><a class="btn" href="/#repair-workspace">Open Unspool</a></div>

<h2>Frequently asked questions</h2>
<div class="faq-list">
  <details><summary>Can I use a reference from another camera?</summary><p>Only when its track and codec configuration is genuinely compatible, which cannot be assumed from the brand or extension. The same camera and same recording mode is the safer starting point.</p></details>
  <details><summary>Does a reference video restore missing footage?</summary><p>No. It supplies structural information. The original encoded picture and sound samples must still exist in the damaged file to be recovered.</p></details>
  <details><summary>Should I edit or convert the reference clip first?</summary><p>No. Use a healthy, unedited recording. Transcoding or editing may change codec configuration, timing, tracks or metadata.</p></details>
  <details><summary>Does every missing-moov repair need a reference?</summary><p>No. Some supported files match built-in profiles. Other cases require a compatible healthy reference. The diagnosis and workflow indicate which route is available.</p></details>
</div>
""",
    },

    "/guides/fragmented-mp4-repair/": {
        "title": "Fragmented MP4 Repair: Recover an Incomplete fMP4 Video",
        "description": "Understand fragmented MP4 structure, what happens when recording stops mid-fragment, how trimming can preserve complete segments and what may be lost.",
        "h1": "Fragmented MP4 repair: recover an incomplete fMP4 recording",
        "lead": "Fragmented MP4 stores media in repeated movie-fragment and media-data sections. If recording or transfer stops during a fragment, earlier complete fragments may still be recoverable even though the final portion is incomplete.",
        "type": "article",
        "crumb": "Fragmented MP4 repair",
        "body": """
<h2>What is a fragmented MP4?</h2>
<p>A conventional MP4 commonly uses movie metadata to describe tracks and sample locations in the file. A fragmented MP4 (often written fMP4) divides media into a sequence of fragments. A typical fragment contains a <code>moof</code> movie-fragment box with information about following media samples and an <code>mdat</code> box carrying the sample bytes.</p>
<p>This layout is useful for streaming and recording workflows because media can be written and consumed in chunks. It also means an interruption can affect only the final fragment rather than destroying every earlier segment. The exact layout depends on the file's muxing and recording implementation.</p>

<h2>Why does an incomplete fragment make a file hard to play?</h2>
<p>If a camera, recorder or transfer process stops in the middle of a fragment, the final <code>moof</code> may describe data that is not fully present in the corresponding <code>mdat</code>. A parser may reject the file or fail when it reaches the incomplete tail. Some players stop at the damaged point; others may refuse the entire recording.</p>
<p>This differs from the classic “moov atom not found” case. A fragmented recording can contain many complete earlier fragment pairs, and recovery may be possible by retaining those complete sections and excluding the unfinished end.</p>

<h2>Why a simple remux may not be enough</h2>
<p>A remux tool needs to understand the file's actual container and sample references. Treating every MP4 as one flat collection of samples can fail when media is organised as a sequence of fragments with fragment-specific timing and track information. The appropriate approach is fragment-aware: identify complete units, validate the relationship between fragment metadata and media bytes, and avoid carrying an incomplete trailing fragment into the output.</p>

<p>The W3C <a href="https://www.w3.org/TR/mse-byte-stream-format-isobmff/">ISO BMFF Byte Stream Format specification</a> describes an initialization segment and media segments built around <code>moof</code> and <code>mdat</code> boxes. It is a useful reference for the fragmented layout, although Unspool's tested recovery support remains limited to the cases listed on its <a href="/compatibility/">compatibility page</a>.</p>

<h2>How Unspool handles supported truncated fMP4 files</h2>
<p>Unspool has a fragment-trimming recovery path for supported fragmented MP4 cases. It inspects the fragment structure, retains complete preceding fragments and trims at the last usable boundary when the trailing fragment is incomplete. This is structural recovery; it does not reconstruct sample data that was only partially written.</p>
<p>In one public fixture test, a 2.82 MB fragmented MP4 was truncated near its final media data. The documented recovery retained two fragments, eight WebCodecs frames were sampled, and FFmpeg returned <code>rc=0</code>. The resulting file had about 0.889 seconds of trailing video without matching audio. A separate 46.08 MB YouTube-transcoded DJI Neo-labelled fixture, truncated at 80%, retained 51 fragments and had 12 sampled WebCodecs frames; FFmpeg returned <code>rc=0</code>, with about 2.068 seconds of trailing video without matching audio. The latter is a transcode, not an original DJI camera file.</p>
<p>These are specific examples, not proof that every fragmented MP4, camera or truncation point is supported. See the <a href="/recovery-evidence/">full recovery evidence and test classification</a>.</p>

<h2>What can be lost when an incomplete fragment is trimmed?</h2>
<ul>
  <li>The incomplete final video fragment may be omitted, so the recovered duration can be shorter than expected.</li>
  <li>Audio and video may end at slightly different points if the last complete audio and video samples do not align.</li>
  <li>Metadata or auxiliary tracks that are not preserved by a particular recovery path may be absent from the output.</li>
  <li>Bytes inside a partially written sample cannot be made complete by changing container metadata.</li>
</ul>
<p>For these reasons, do not treat a successful export as a guarantee of seamless playback. Check the end of the video, listen for audio cut-off, seek to multiple places and compare the result with another copy if one exists.</p>

<h2>How to diagnose an incomplete fMP4 recording</h2>
<ol>
  <li>Make a separate copy of the recording and keep the original untouched.</li>
  <li>Check whether the file size is stable and whether copying from the storage device completed without errors.</li>
  <li>Select the copy in the <a href="/#repair-workspace">Unspool repair workspace</a>.</li>
  <li>Read the diagnosis and confirm that a fragmented MP4 recovery path is offered. A filename ending in <code>.mp4</code> alone does not prove that the file is fragmented.</li>
  <li>Attempt recovery and review the reported verification status before exporting a separate output.</li>
  <li>Play the output in a compatible player, test the beginning, middle and end, and check audio/video continuity.</li>
</ol>

<h2>How this differs from missing-moov recovery</h2>
<p>A missing-<code>moov</code> file may need metadata reconstruction using a built-in camera profile or a compatible reference recording. A truncated fragmented MP4 may instead have many complete fragments already present and need its incomplete trailing segment removed. These are separate container situations and should not be grouped under one generic “MP4 repair” claim. Read the <a href="/guides/moov-atom-not-found/">missing-moov guide</a> and the <a href="/guides/reference-video-for-repair/">reference video guide</a> for the other path.</p>

<div class="cta-band"><div><h2>Check whether your MP4 has a supported fragment-recovery path</h2><p>Run diagnosis locally before attempting a repair.</p></div><a class="btn" href="/#repair-workspace">Diagnose a video</a></div>

<h2>Frequently asked questions</h2>
<div class="faq-list">
  <details><summary>Is every MP4 a fragmented MP4?</summary><p>No. MP4 is a container family; files may use conventional sample tables or fragmented structures. The internal boxes, not the extension, determine which workflow is relevant.</p></details>
  <details><summary>Can fragmented MP4 repair restore the missing final seconds?</summary><p>It can preserve complete fragments that remain. It cannot reconstruct media bytes that were never fully written, so the recovered clip may be shorter.</p></details>
  <details><summary>Will audio and video stay perfectly in sync?</summary><p>Not guaranteed. A partial trailing fragment or different audio/video sample endpoints can create a small end-of-file difference. Check the output before relying on it.</p></details>
  <details><summary>Does Unspool need a reference video for fMP4 trimming?</summary><p>The documented fragment-trimming path does not require a reference clip. Reference-assisted recovery is a separate workflow for selected missing-index cases.</p></details>
</div>
""",
    },

    "/guides/repaired-video-wrong-speed-or-glitches/": {
        "title": "Repaired Video Too Fast or Glitched? Check Your Reference Clip",
        "description": "Repaired MP4 playing too fast, showing green blocks or coming out at the wrong frame rate? Check reference-clip mismatches and verify the output before using it.",
        "h1": "Why a repaired video plays too fast or shows broken frames",
        "lead": "A repair can finish and still leave you with a video that runs at the wrong speed, shows visual artefacts or will not decode cleanly. The recovered file needs to be checked against the original recording settings, not judged only by whether an export was created.",
        "type": "article",
        "crumb": "Repaired video plays too fast or glitches",
        "review_date": "2027-01-02",
        "reviewed_display": "2 January 2027",
        "body": """
<div class="callout"><p><strong>Keep the damaged original.</strong> Do not replace it with a recovered file until you have compared duration, dimensions, frame rate, picture and sound. A completed repair attempt is not the same as a fully correct video.</p></div>

<h2>What does a bad repaired video look like?</h2>
<p>A repaired MP4 or MOV may open but still be wrong. Common symptoms include playback that is noticeably too fast or too slow, a duration that is shorter than expected, green or blocky frames, frozen sections, decoding errors, audio that drifts out of sync, or a clip that works in one player but fails in another. These symptoms can have different causes. A wrong reference recording is one possibility, but an unsupported codec, incomplete source data or an inaccurate sample index can also affect playback.</p>
<p>The important distinction is between <strong>container recovery</strong> and <strong>media validation</strong>. Rebuilding an MP4 index can make a file readable without proving that the timestamps, every frame, every audio sample or every metadata track are correct.</p>

<h2>How can a reference clip change the result?</h2>
<p>When a damaged recording has lost its movie index, a repair method may use a healthy reference recording to supply track and codec information. That reference is not a replacement for the damaged footage. It must describe the damaged recording closely enough for the rebuilt metadata to match the media samples that remain.</p>
<p>Camera model alone is not enough. Resolution, frame rate, codec and profile, bit depth, HDR mode, audio settings and the camera's recording mode can all matter. Two clips can both be MP4 files from the same product family and still use different settings. A reference candidate labelled “Compatible” should therefore be treated as an initial matching result, not proof that the recovered output will play correctly.</p>

<h2>Two controlled tests show why the output matters</h2>
<p>The following findings came from controlled tests on disposable copies, not from customer recordings. They are examples of specific mismatches, not a prediction for every camera or damaged file.</p>
<div class="table-wrap"><table>
  <thead><tr><th>Test case</th><th>Observed result</th><th>What it demonstrates</th></tr></thead>
  <tbody>
    <tr><td>A 24 fps GoPro clip reconstructed with a 30 fps donor</td><td>The recovered output ran for 27.7 seconds instead of the expected 34.6 seconds.</td><td>A reference with a different recording cadence can produce the wrong playback timing even when the recovery pipeline creates an output file.</td></tr>
    <tr><td>A 360p damaged clip assessed with a 720p reference</td><td>The candidate was accepted as compatible; the resulting output produced 77 lines of decoder errors.</td><td>A reference match does not, by itself, prove that output dimensions and decoded picture data are correct.</td></tr>
  </tbody>
</table></div>
<p><strong>Test limitation:</strong> the 27.7-second GoPro timing case and the 77-line decoder-error case above were reproduced against the shipped WebAssembly engine in a Node test harness. They were not completed browser-interface tests. Keep those results separate from the live browser measurement below.</p>

<h2>Live browser test: a 24 fps source rebuilt with a 30 fps reference</h2>
<p>A separate test was run through the live Unspool repair workspace in Chromium on 2 January 2027. The fixture was a deterministic synthetic H.264/AAC clip, not footage from a real camera. A 640×360 source was created at 24 fps with its <code>moov</code> index removed, then paired with a 30 fps reference. The reference card displayed <strong>avc1 · 640×360 · 30 fps</strong> and a preliminary “Compatible” result, alongside a note to confirm the frame rate.</p>
<div class="table-wrap"><table>
  <thead><tr><th>Browser measurement</th><th>Observed result</th></tr></thead>
  <tbody>
    <tr><td>Expected source duration</td><td>5.000 seconds at 24 fps</td></tr>
    <tr><td>Exported duration</td><td><strong>4.010667 seconds</strong></td></tr>
    <tr><td>Exported video timing</td><td>30 fps rather than the source 24 fps</td></tr>
    <tr><td>Decoded video frames</td><td>120 of 120 frames</td></tr>
    <tr><td>FFmpeg full-stream decode</td><td>Completed with zero reported decode errors</td></tr>
  </tbody>
</table></div>
<p>The browser displayed a frame-rate warning before reference selection and a playback-speed warning after verification. The workflow still allowed the export: this is a warning and disclosure, not an automatic correction or a block. The output decoded, but it was approximately 19.8% shorter than expected because the 24 fps source was rebuilt at 30 fps. A clean decode does not prove correct timing.</p>
<p><strong>Scope:</strong> this is one controlled synthetic browser test on the live Unspool site. It does not establish that every reference mismatch will be warned about or that a 30 fps donor is suitable for a 24 fps source. H.264 bitstreams without usable VUI timing information can limit what the tool can infer from the damaged stream alone. Always compare the exported duration and playback speed with the original recording.</p>

<h2>What to compare when a repaired video is wrong</h2>
<ol>
  <li><strong>Check the duration.</strong> Compare the recovered clip with the original expected recording length or an adjacent healthy recording from the same session. A much shorter or longer result can indicate a timing mismatch or missing samples.</li>
  <li><strong>Check width and height.</strong> Compare the output resolution with the camera's selected recording mode. Do not rely on labels such as “HD” or “4K”; compare the actual pixel dimensions.</li>
  <li><strong>Check the frame rate.</strong> Compare the intended capture rate with the recovered file's reported timing. Do not assume a donor recorded at 30 fps is suitable for a 24, 25, 50 or 60 fps source.</li>
  <li><strong>Inspect the picture at several points.</strong> View the beginning, middle and end. Green blocks, frozen sections or decode errors can be missed by checking only the first frame.</li>
  <li><strong>Listen to the full audio track.</strong> Check for early cut-off, silence, repeated sections and drift against visible action.</li>
  <li><strong>Keep metadata in scope.</strong> If the original recording contains timecode, GPS, sensor data or other tracks, check those separately. A good-looking picture does not prove that every original track survived.</li>
</ol>

<h2>How to choose a better reference recording</h2>
<p>Start with an untouched clip from the same physical camera and recording session, where available. Match the resolution, frame rate, codec/profile, bit depth, HDR or SDR mode, audio configuration and any high-frame-rate or variable-frame-rate setting. Avoid a social-media download, edited export or transcoded clip: an editor may rewrite the codec settings, track layout and timestamps.</p>
<p>Read <a href="/guides/reference-video-for-repair/">how to choose a matching reference video</a> before selecting a donor. A reference recording contributes structural information; it cannot restore video bytes that are absent from the damaged file.</p>

<h2>What Unspool's checks can and cannot prove</h2>
<p>Unspool can inspect supported MP4/MOV structures, attempt an applicable recovery path and independently parse and sample-decode parts of an output in browsers that support the relevant codecs. Sampled WebCodecs frames are useful checks, but they are not a full-file decode. A successful export or a small number of decoded frames does not prove that the complete clip has the right duration, every frame is intact or every audio and metadata track is present. In particular, an MP4 can decode without errors while still playing too fast because its reconstructed frame timing is wrong.</p>
<p>When a result looks wrong, stop before deleting the source. Compare the output with the original and keep both files. The <a href="/compatibility/">compatibility page</a> lists tested formats and limitations, while the <a href="/recovery-evidence/">recovery evidence page</a> explains the difference between a controlled test, sampled verification and a complete playback check. You can also use the <a href="/mp4-mov-checker/">MP4/MOV checker</a> to inspect the original copy before another recovery attempt, but do not treat a structural diagnosis as a guarantee of output quality.</p>

<div class="cta-band"><div><h2>Check the source before another repair attempt</h2><p>Keep an untouched copy and read the diagnosis and reference requirements carefully.</p></div><a class="btn" href="/mp4-mov-checker/">Open the MP4/MOV checker</a></div>

<h2>Frequently asked questions</h2>
<div class="faq-list">
  <details><summary>Why does my repaired video play too fast?</summary><p>The recovered timing may not match the source recording. A reference clip recorded at a different frame rate can influence the reconstructed timing, but the cause can also be a player or codec issue. Compare the reported frame rate and total duration before attempting another repair.</p></details>
  <details><summary>Why does a repaired video show green blocks?</summary><p>Green blocks or broken frames can indicate that picture samples are being interpreted with unsuitable codec settings, that the media data is damaged, or that the player cannot decode the stream correctly. Test the output in a compatible player and inspect several points in the clip.</p></details>
  <details><summary>Does “Compatible” mean a reference video is guaranteed to work?</summary><p>No. Treat a candidate status as preliminary matching information. It is not a full playback test of the recovered file and does not prove that every frame, timestamp, dimension or track is correct.</p></details>
  <details><summary>Why can a repaired MP4 play too fast even when it has no decode errors?</summary><p>Successful decoding only shows that the decoder can read the exported stream. It does not prove that the presentation timing matches the original recording. In one controlled synthetic browser test, a 24 fps source paired with a 30 fps reference exported at 30 fps and lasted 4.010667 seconds instead of 5.000 seconds.</p></details>
  <details><summary>Can a reference say “Compatible” but still produce a broken repaired video?</summary><p>Yes. Compatibility is preliminary matching information, not a guarantee of matching frame rate, output resolution, complete frames, sound or metadata. Check the exported file independently before relying on it.</p></details>
  <details><summary>Can Unspool recreate the missing duration or damaged frames?</summary><p>No recovery method can recreate picture or sound bytes that were never written or have been overwritten. A repair can only use media data that remains and can be interpreted.</p></details>
</div>
""",
    },

    "/guides/video-file-full-of-zeros/": {
        "title": "Video Has the Right Size but Won't Play? Check for Zeros",
        "description": "Video file has the right size but will not play? Check whether an MP4 or MOV copy is entirely zero-filled, distinguish it from partial damage and protect the source SD card.",
        "h1": "When a full-size video file holds no video",
        "lead": "A video copied from a camera or memory card can have a plausible file size and still contain no usable picture or sound data. Check what is actually stored before trying to rebuild an MP4 or MOV container.",
        "type": "article",
        "crumb": "Video file full of zeros",
        "review_date": "2027-01-02",
        "reviewed_display": "2 January 2027",
        "body": """
<div class="callout"><p><strong>A normal-looking file size does not prove that media data exists.</strong> If every byte in a video file is zero, there is no encoded picture or audio for a container repair to recover. Keep the original card and look for another copy before trying repair software.</p></div>

<h2>How can a video have the right size but contain no video?</h2>
<p>A file's size records how many bytes the file system reports, not whether those bytes contain a valid recording. A copy operation, recovery attempt, storage error or failed export can leave a file whose length looks plausible while its contents are empty, zero-filled or otherwise unusable. A media player may show a black screen, refuse to open the file or report that the format is invalid.</p>
<p>An MP4 or MOV is more than a filename extension. It normally contains identifiable container boxes such as <code>ftyp</code>, movie metadata such as <code>moov</code>, and media data such as <code>mdat</code>. A file made entirely of zero bytes does not contain those valid structures. Renaming it, moving a <code>moov</code> atom or rebuilding sample tables cannot recreate encoded image and audio data that is not present.</p>

<h2>All-zero files and partially damaged files are different</h2>
<p>An <strong>all-zero file</strong> contains no non-zero bytes at all. It is different from a partially overwritten recording, where a valid header or some media samples remain but one or more regions have been replaced with zeros. It is also different from a truncated recording that ends early, a file with a missing <code>moov</code> index, or a valid MP4 whose codec is unsupported by the current player.</p>
<div class="table-wrap"><table>
  <thead><tr><th>What you observe</th><th>What it may mean</th><th>What to do next</th></tr></thead>
  <tbody>
    <tr><td>File has a non-zero size but every byte is zero</td><td>No usable MP4/MOV container or encoded media is present in that copy.</td><td>Stop repair attempts on that copy and look for the original, a backup or another copy from the source device.</td></tr>
    <tr><td>Only part of the file contains zero-filled regions</td><td>Some media or metadata may remain, but a damaged region may affect samples, indexes or fragments.</td><td>Preserve the file and diagnose a separate copy. Do not assume a partial-zero file is recoverable.</td></tr>
    <tr><td>File begins with zeros but later contains data</td><td>The header may be overwritten or the file may have an unusual layout.</td><td>Check the container and sample data; a whole-file all-zero test will not diagnose this case.</td></tr>
    <tr><td>File is much smaller than expected or stops early</td><td>The recording or transfer may have been cut off.</td><td>Compare the source size and follow the <a href="/guides/recording-interrupted/">interrupted-recording guide</a>.</td></tr>
    <tr><td>File structure is readable but playback fails</td><td>The codec/profile or player may be unsupported even when the media bytes are present.</td><td>Check the codec and try a compatible player before assuming data loss.</td></tr>
  </tbody>
</table></div>

<h2>How to check whether the entire file is zero-filled</h2>
<p>You can check a copy with a small Python script. It reads the file in chunks rather than loading the entire recording into memory, and it does not modify the file. Run it on a local copy that you have already preserved.</p>
<pre><code>from pathlib import Path

path = Path("video.mp4")
total = 0
has_nonzero_byte = False

with path.open("rb") as source:
    while chunk := source.read(4 * 1024 * 1024):
        total += len(chunk)
        if any(chunk):
            has_nonzero_byte = True

if total == 0:
    print("The file is empty (0 bytes).")
elif not has_nonzero_byte:
    print(f"The file is {total:,} bytes, but every byte is zero.")
else:
    print(f"The file is {total:,} bytes and contains non-zero data.")</code></pre>
<p>This check answers one narrow question: whether the complete file is empty or entirely zero-filled. A result saying that non-zero bytes exist does <strong>not</strong> prove that the file is a valid video, that every region is intact or that its frames can be decoded. It also does not identify partial overwrites. A structural checker and media decoder answer different questions.</p>
<p><strong>What the current test establishes:</strong> the shipped WebAssembly test run correctly refused empty and all-zero inputs. That is a diagnosis-only result for those exact simple cases. It does not establish that partly zeroed recordings, damaged middle fragments or invalid sample tables will always be detected.</p>
<p>In the automated Chromium check, a non-empty 1 MiB all-zero file was refused with this diagnosis: <q>Unsupported: all-zero-video.mp4 holds only zero bytes where the recording should be. The data is not in this file.</q> No recovered output was created. This confirms the complete all-zero test case only; it does not establish that partly zeroed recordings will be detected.</p>

<h2>Live browser checks for full-size and small all-zero files</h2>
<p>The live Unspool checker was tested in Chromium with two deterministic all-zero inputs: a <strong>4,863,105-byte file</strong> matching the size of a normal synthetic video fixture, and a <strong>1 MiB (1,048,576-byte) file</strong>. Both were refused during diagnosis, the repair control stayed disabled and no repaired output was exported. The diagnosis explained that the file held only zero bytes where the recording should be and that the data was not in that copy.</p>
<p>These tests support one narrow conclusion: the browser workflow recognises a completely zero-filled file at these two tested sizes. They do not show that a partly overwritten SD card recording, a file with only its header overwritten, or damaged sample tables will be recognised or repaired. No naturally corrupted SD card was used in these tests.</p>

<h2>SD card video has the right file size but will not play</h2>
<p>If a video copied from an SD card has a normal-looking size but will not open, do not assume the card or recording is recoverable just because the file is large. Check a preserved copy first. If the entire copy is zero-filled, try to locate the original on the card or another backup rather than repeatedly running MP4 repair. If the file contains non-zero data, that alone does not prove that its header, sample index or encoded frames are valid.</p>
<p>When the source card is still readable, stop recording to it and avoid formatting it. Compare the copied file with the original, try a known-good card reader or cable for a fresh copy, and preserve both versions. If the card disconnects or reports read errors, stop repeated attempts and prioritise protecting the source. A file-size match is not an integrity check.</p>

<h2>What if the file contains only zeros?</h2>
<p>Do not keep renaming the file or repeatedly running container-repair tools against the same copy. A missing-index repair needs surviving encoded media samples and enough information to describe them. If the full file is zero-filled, those samples are not present in that copy.</p>
<ol>
  <li><strong>Keep the source card or device unchanged.</strong> Stop recording to it and do not format it. New footage or writes can reduce the chance of recovering other data.</li>
  <li><strong>Look for another original.</strong> Check the camera, phone, drone, memory card, internal storage, computer imports, cloud library and any unedited backup.</li>
  <li><strong>Check the transfer path.</strong> If the zero-filled file was copied or exported, make a fresh copy from the original source using a different card reader, cable or computer where appropriate.</li>
  <li><strong>Stop if storage reports errors.</strong> Repeated read failures, disconnects or unusual capacity reports can indicate a failing device. Avoid writing to it; consider a sector-level image or professional data-recovery help.</li>
  <li><strong>Preserve both copies.</strong> Keep the zero-filled file for diagnosis, but do not mistake it for the only possible source of the recording if the original media may still exist elsewhere.</li>
</ol>

<h2>Can a video repair tool fix an all-zero file?</h2>
<p>No tool can reconstruct the original picture and sound from bytes that are not present. A video-repair workflow can sometimes rebuild a container index, remux complete samples or trim an incomplete trailing fragment. Those methods operate on media data that survived. They cannot infer the exact frames, audio or telemetry that an all-zero file does not contain.</p>
<p>Unspool's <a href="/mp4-mov-checker/">MP4/MOV checker</a> is a first structural check for supported file layouts. It is not a forensic data-recovery scan and a structural result should not be interpreted as proof that every part of a file contains valid media. For repeatable comparisons, see the <a href="/mp4-mov-test-files/">public MP4/MOV test-file collection</a> and the <a href="/recovery-evidence/">documented recovery tests</a>.</p>

<h2>How this differs from a missing-moov or interrupted recording</h2>
<p>A missing-<code>moov</code> recording may still contain encoded samples in <code>mdat</code>; a suitable reconstruction may rebuild the index that describes them. A truncated recording may retain complete samples up to the point where writing stopped. A fragmented MP4 may retain complete earlier fragments even if its last fragment is incomplete. An all-zero copy is different because it contains no media bytes to index or preserve.</p>
<p>Read <a href="/guides/moov-atom-not-found/">what a missing moov atom means</a> or <a href="/guides/recording-interrupted/">what to do after an interrupted recording</a> before choosing a repair path. Do not infer the damage type from the file name or reported size alone.</p>

<div class="cta-band"><div><h2>Inspect a copy before choosing a recovery method</h2><p>Keep the original safe and use diagnosis to check whether the file has a supported container structure.</p></div><a class="btn" href="/mp4-mov-checker/">Open the MP4/MOV checker</a></div>

<h2>Frequently asked questions</h2>
<div class="faq-list">
  <details><summary>Can a zero-byte or all-zero MP4 be repaired?</summary><p>No encoded video or audio can be recovered from a copy that contains no media bytes. Search for the original on the source device, card, backup or another transfer copy.</p></details>
  <details><summary>Why is my video file 2 GB if it contains only zeros?</summary><p>The file system can report a length independently of whether the bytes form a valid recording. File size alone is not a content or integrity check.</p></details>
  <details><summary>Does finding non-zero bytes mean the video is healthy?</summary><p>No. A file may contain non-zero bytes and still have a damaged header, overwritten media regions, invalid sample tables or an unsupported codec. The chunked check only detects a completely zero-filled file.</p></details>
  <details><summary>Can a partially zeroed MP4 still be recovered?</summary><p>Possibly, but it depends on which regions are damaged and which samples remain. A partial-zero file is not the same as a file that is zero-filled throughout; preserve it and assess a separate copy.</p></details>
  <details><summary>Why does my video file have the right size but will not play?</summary><p>File size records the reported byte length, not whether those bytes contain a valid MP4/MOV structure or encoded frames. A complete all-zero copy can have a plausible size and still contain no video data.</p></details>
  <details><summary>Why will a video copied from my SD card not play?</summary><p>The copy may be incomplete, zero-filled, structurally damaged or encoded in a format your player does not support. Preserve the card, compare another copy and inspect the file contents before attempting a repair.</p></details>
</div>
""",
    },

    "/ai-video-repair/": {
        "title": "AI Video Repair: Can It Fix a Corrupted MP4 or MOV? | Unspool",
        "description": "Understand what AI video repair means, when visual enhancement helps, and when a damaged MP4 or MOV needs structural file recovery instead.",
        "h1": "AI video repair: understand what needs fixing first",
        "lead": "The phrase “AI video repair” can describe visual restoration or file recovery. They solve different problems. This guide helps you choose the right approach before you risk changing an important recording.",
        "type": "article",
        "crumb": "AI video repair",
        "review_date": "2027-01-02",
        "reviewed_display": "2 January 2027",
        "body": """
<p class="section-intro">A video can be damaged in two very different ways: the picture may look poor even though the file plays, or the file itself may be incomplete and refuse to open. The first problem may call for visual enhancement. The second needs a file-recovery workflow.</p>
<div class="callout"><p><strong>Product clarification:</strong> Unspool does not use AI and does not enhance picture quality. This guide explains the different meanings of the search term so you can choose a tool that actually matches your problem.</p></div>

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

<h2>Related repair guidance</h2>
<p>If your file will not open, start with <a href="/guides/">the MP4/MOV repair guides</a>, especially the <a href="/guides/moov-atom-not-found/">moov atom troubleshooting guide</a>. The <a href="/how-it-works/">how-it-works page</a> explains Unspool’s actual recovery pipeline.</p>

<h2>Technical references</h2>
<p>For the underlying file-format distinction, see Apple's <a href="https://developer.apple.com/documentation/quicktime-file-format/movie_atoms">QuickTime movie atom reference</a> and MDN's <a href="https://developer.mozilla.org/en-US/docs/Web/API/WebCodecs_API">WebCodecs documentation</a>, which describes browser decoding of encoded media.</p>

<h2>Frequently asked questions</h2>
<div class="faq-list">
  <details><summary>Is AI video repair the same as video recovery?</summary><p>No. AI video repair often refers to changing visual quality, while file recovery addresses damaged container metadata, incomplete recordings and truncated media structures.</p></details>
  <details><summary>Can AI restore a video that will not open?</summary><p>A visual enhancement model normally needs decodable frames. If the container is damaged, diagnose and recover the file structure first. Whether recovery is possible depends on the data that remains.</p></details>
  <details><summary>Does Unspool use AI?</summary><p>No. Unspool uses deterministic Rust/WebAssembly parsing and recovery methods for supported MP4 and MOV damage. It does not use a machine-learning model, neural network or LLM.</p></details>
  <details><summary>Can Unspool improve blurry or low-resolution footage?</summary><p>No. Unspool repairs supported file-structure problems. It does not sharpen, denoise, upscale or otherwise enhance the visual quality of a playable video.</p></details>
</div>
""",
    },
    "/mp4-mov-checker/": {
        "title": "Free MP4 & MOV File Checker Online | Unspool",
        "description": "Check an MP4 or MOV for structural problems locally in your browser. See whether Unspool detects a supported recovery path — free, with no video upload.",
        "h1": "Check an MP4 or MOV file before you repair it.",
        "lead": "Use Unspool's free browser-local MP4/MOV checker to inspect a file's container and see whether it appears healthy, contains a supported structural issue, needs a compatible reference or falls outside the current workflow. Diagnosis happens before recovery and does not change your original file.",
        "type": "article",
        "crumb": "MP4/MOV file checker",
        "review_date": "2027-01-01",
        "reviewed_display": "1 January 2027",
        "body": r"""<div class="callout">
<p><strong>Free local MP4/MOV checker.</strong> Select a video below to inspect its container structure in your browser. Unspool reports what it can detect and whether a supported recovery path is available. You decide whether to continue to recovery; diagnosis alone does not modify the source file.</p>
</div>

<div id="repair-workspace" class="workspace-shell" aria-label="Unspool local MP4 and MOV file checker">
  <iframe src="/repair/?embed=1" title="Unspool local MP4 and MOV checker and repair workspace" class="workspace-frame" allow="cross-origin-isolated" loading="eager"></iframe>
</div>

<p>Need a repeatable input? Use the <a href="/mp4-mov-test-files/">MP4 and MOV sample-file library</a> to download a deliberately truncated MP4 and healthy container/codec test fixtures.</p>

<h2>What the MP4/MOV checker looks for</h2>
<p>MP4 and MOV are containers. They organise encoded audio and video alongside the metadata that describes tracks, timing and sample locations. A file can contain media bytes but still fail to open when the metadata that tells a player how to interpret those bytes is missing or inconsistent.</p>
<p>Unspool parses supported container structures locally, including common boxes such as <code>ftyp</code>, <code>moov</code> and <code>mdat</code>, plus fragmented MP4 structures such as <code>moof</code>. The diagnostic workflow can identify cases represented by the supported recovery paths, including missing movie metadata, sample indexes that point beyond the available file and incomplete trailing fragmented-MP4 data.</p>
<p>This is a structural check, not a promise that every codec, media stream or file damage pattern can be repaired. A file may be structurally readable but use a codec that the current browser cannot decode. A file may also contain missing or overwritten media bytes that no container rebuild can recreate.</p>
<p>A file can also have a plausible reported size while containing only zero bytes. In that case, there is no encoded picture or sound for a container repair to index. Read the <a href="/guides/video-file-full-of-zeros/">guide to checking an all-zero video file</a> before treating a normal-looking file size as evidence that media data survived.</p>

<h2>How to understand the diagnosis</h2>
<div class="table-wrap"><table>
<thead><tr><th>Result in the workspace</th><th>What it means</th><th>Next step</th></tr></thead>
<tbody>
<tr><td><strong>Healthy</strong></td><td>The checker did not find a supported structural fault that requires one of the current repair paths. This does not guarantee playback in every application or prove that every frame and audio sample is intact.</td><td>Try a player that supports the file's codec, and compare the expected duration and tracks.</td></tr>
<tr><td><strong>Repairable</strong></td><td>A supported structural issue was detected and the workflow identified a method that does not require a reference clip. A remux or other supported reconstruction may make surviving samples accessible.</td><td>Review the explanation, then choose whether to attempt recovery. Missing frames beyond a truncated file cannot be recreated.</td></tr>
<tr><td><strong>Reference required</strong></td><td>The file appears to need missing-index reconstruction. Unspool tries applicable built-in profiles first; if none matches, a healthy reference with closely matching camera and recording settings may be needed.</td><td>Read the <a href="/guides/reference-video-for-repair/">reference-video guide</a> before selecting a donor recording.</td></tr>
<tr><td><strong>Unsupported</strong></td><td>The file structure or recovery scenario does not match the current supported workflow. This is not proof that the recording is permanently lost.</td><td>Check the <a href="/compatibility/">compatibility notes</a> and preserve the original for another recovery route.</td></tr>
</tbody></table></div>

<h2>How to check a damaged MP4 or MOV safely</h2>
<ol>
<li><strong>Keep an untouched original.</strong> If the video came from a memory card or camera, do not format the card, record more footage to it or overwrite the only copy.</li>
<li><strong>Choose a copy when possible.</strong> If the storage device reads reliably, copy the damaged MP4/MOV to another drive and select that copy in the checker. If the card disconnects or reports read errors, stop repeated attempts.</li>
<li><strong>Select the file in the workspace.</strong> Unspool imports it into browser-managed working storage, then runs the container diagnosis locally.</li>
<li><strong>Read the detected issue and method.</strong> The checker explains whether the file looks healthy, whether a supported method is available, or whether a reference clip may be required.</li>
<li><strong>Decide whether to continue.</strong> A diagnosis is not a repair. Recovery is a separate step that you choose to start after reviewing the suggested method.</li>
<li><strong>Check any output carefully.</strong> Unspool parses the recovered container and attempts sampled decoding through WebCodecs. Sampled checks are useful but do not prove that the entire recording is flawless.</li>
</ol>

<h2>Does the checker upload your video?</h2>
<p>The selected video payload is processed in your browser using browser-managed storage, a WebAssembly recovery engine and a Dedicated Web Worker. It is not uploaded to a remote repair server for diagnosis or recovery. The website still makes normal network requests to load its page, scripts, WebAssembly and other assets; “local processing” refers to the selected video data, not the absence of all network traffic.</p>
<p>The original file on your device is not overwritten. Unspool uses a separate working copy and exports a separate recovered file. Browser storage quota, available memory, processor speed and codec support still affect practical file size and processing reliability. There is no service-imposed repair quota, but that is not a claim of unlimited browser capacity.</p>

<h2>Checker versus repair: what is the difference?</h2>
<p>A checker inspects a file and reports the structural condition it can observe. A repair attempt uses a method intended for a specific supported condition. Unspool combines both steps in one workflow so the diagnosis can guide the next action without asking you to upload your file to a separate service.</p>
<p>For example, a supported truncated classic MP4/MOV may be remuxed around complete samples that remain. A fragmented MP4 with an incomplete trailing fragment may allow complete earlier fragments to be retained while the unfinished tail is omitted. A missing <code>moov</code> index may need a built-in profile or compatible healthy reference. These are different situations and they do not have identical outcomes.</p>

<h2>What an MP4/MOV checker cannot prove</h2>
<ul>
<li>It cannot reconstruct encoded video or audio bytes that were never written, deleted or overwritten.</li>
<li>It cannot repair a physically failing memory card or recover unreadable storage sectors.</li>
<li>It cannot guarantee that a file will play in every browser or media player; codec and profile support vary.</li>
<li>It cannot establish full-file correctness from a few sampled decoded frames.</li>
<li>It cannot turn every unsupported container, codec or damage pattern into a supported one.</li>
</ul>
<p>If the checker reports a healthy structure but your video still will not play, the issue may be codec support, a damaged media stream or a problem in the playback application rather than the container structure. See the <a href="/compatibility/">format and browser compatibility page</a> and the <a href="/how-it-works/">repair workflow explanation</a>.</p>

<h2>Related MP4 and MOV troubleshooting guides</h2>
<ul>
<li><a href="/guides/moov-atom-not-found/">“Moov atom not found”</a> — understand missing movie metadata and reference-assisted recovery.</li>
<li><a href="/guides/recording-interrupted/">Interrupted recording recovery</a> — protect a video after battery loss, shutdown or a failed write.</li>
<li><a href="/guides/fragmented-mp4-repair/">Fragmented MP4 repair</a> — learn what happens when a final fragment is incomplete.</li>
<li><a href="/guides/video-file-full-of-zeros/">A video file with the right size but only zeros</a> — distinguish an all-zero copy from a missing index or truncated recording.</li>
<li><a href="/guides/reference-video-for-repair/">Choosing a reference video</a> — match a healthy donor clip to the damaged recording.</li>
<li><a href="/recovery-evidence/">Recovery evidence</a> — review the test cases, verification methods and known limitations.</li>
</ul>

<div class="cta-band">
  <div><h2>Ready to inspect your file?</h2><p>Run the real MP4/MOV checker and review the diagnosis before choosing recovery. Free, browser-local and no account required.</p></div>
  <a class="btn" href="#repair-workspace">Use the checker above</a>
</div>
""",
    },
    "/mp4-mov-test-files/": {
        "title": "Free MP4 & MOV Test Files for Repair Testing | Unspool",
        "description": "Download public MP4 and MOV test files, including a deliberately truncated MP4, fragmented MP4 and healthy MOV samples. Check files locally with Unspool.",
        "h1": "MP4 and MOV sample files for video-repair testing",
        "lead": "Use these public sample videos to explore MP4/MOV container behaviour and test the Unspool checker with repeatable inputs. The collection separates one deliberately truncated MP4 from healthy files with unusual but valid structures, so you can see the difference between corruption, container layout and codec variation.",
        "type": "article",
        "crumb": "MP4/MOV test files",
        "review_date": "2027-01-01",
        "reviewed_display": "1 January 2027",
        "body": r"""<div class="callout">
<p><strong>These are third-party test fixtures, not recordings repaired or created by Unspool.</strong> The files are hosted by SampleFiles.com. Its sample pages identify the fixtures below as CC0/public-use test files and publish their characteristics; download from the original host and check the listed SHA-256 where one is available. <a href="https://samplefiles.com/edge-cases/corrupt/" target="_blank" rel="noopener noreferrer">See the source's corrupt-file collection</a> and <a href="https://samplefiles.com/edge-cases/video/" target="_blank" rel="noopener noreferrer">healthy video edge-case collection</a>.</p>
</div>

<h2>Start with the deliberately damaged MP4</h2>
<div class="table-wrap"><table>
<thead><tr><th>Sample</th><th>What is unusual</th><th>How to use it</th></tr></thead>
<tbody>
<tr><td><strong>Truncated MP4</strong><br><a href="https://samplefiles-cdn.com/edge-cases/corrupt/truncated.mp4" target="_blank" rel="noopener noreferrer">Download MP4 · 532 KB</a><br><a href="https://samplefiles.com/edge-cases/corrupt/truncated-mp4/" target="_blank" rel="noopener noreferrer">Source details and checksum</a></td><td>SampleFiles describes this as the first part of a fast-start MP4: the <code>moov</code> index remains, but part of the media data is missing. Players may stop before the expected end.</td><td>Use it to observe how a checker handles a file with an intact index but truncated media. A supported recovery may preserve complete samples that remain; it cannot recreate the missing tail.</td></tr>
</tbody></table></div>
<p><strong>Published SHA-256:</strong> <code>4f6196621f46dd7ad5a481297d2df9dfb84a1a384741962d406d4b68c2fd325f</code>. The source lists the file as 544,786 bytes and CC0. These are the source publisher's fixture details, not an Unspool repair result.</p>

<h2>Healthy MP4 files with different container layouts</h2>
<p>These samples are intentionally valid. A checker should not label a file as corrupted merely because its MP4 layout differs from the most common fast-start arrangement.</p>
<div class="table-wrap"><table>
<thead><tr><th>Healthy sample</th><th>Published properties</th><th>Useful check</th></tr></thead>
<tbody>
<tr><td><strong>Fragmented MP4 (fMP4)</strong><br><a href="https://samplefiles-cdn.com/edge-cases/video/fragmented.mp4" target="_blank" rel="noopener noreferrer">Download MP4 · 2.6 MB</a><br><a href="https://samplefiles.com/edge-cases/video/fragmented/" target="_blank" rel="noopener noreferrer">Source details</a></td><td>1280×720, 10 seconds, H.264 video, AAC audio; uses repeated <code>moof</code>/<code>mdat</code> fragments.</td><td>Check how the workflow recognises a valid fragmented MP4. Fragmented structure alone does not mean the file is damaged.</td></tr>
<tr><td><strong>MP4 with the <code>moov</code> atom at the end</strong><br><a href="https://samplefiles-cdn.com/edge-cases/video/moov-at-end.mp4" target="_blank" rel="noopener noreferrer">Download MP4 · 2.6 MB</a><br><a href="https://samplefiles.com/edge-cases/video/moov-at-end/" target="_blank" rel="noopener noreferrer">Source details</a></td><td>1280×720, 10 seconds, H.264 video, AAC audio; the movie index follows the media data.</td><td>Distinguish a valid index-at-end layout from a missing or truncated <code>moov</code> atom.</td></tr>
<tr><td><strong>60 fps MP4</strong><br><a href="https://samplefiles-cdn.com/edge-cases/video/60fps.mp4" target="_blank" rel="noopener noreferrer">Download MP4 · 3.1 MB</a><br><a href="https://samplefiles.com/edge-cases/video/60fps/" target="_blank" rel="noopener noreferrer">Source details</a></td><td>1280×720, 10 seconds, H.264 video at 60 fps, AAC audio.</td><td>Use it as a higher-frame-rate input. It is not a corrupted-file sample.</td></tr>
<tr><td><strong>MP4 without an audio track</strong><br><a href="https://samplefiles-cdn.com/edge-cases/video/no-audio.mp4" target="_blank" rel="noopener noreferrer">Download MP4 · 2.5 MB</a><br><a href="https://samplefiles.com/edge-cases/video/no-audio/" target="_blank" rel="noopener noreferrer">Source details</a></td><td>1280×720, 10 seconds, H.264 video and no audio track.</td><td>Check whether the file is handled as a valid video-only recording rather than incorrectly treated as corrupted because it has no sound stream.</td></tr>
</tbody></table></div>

<h2>Healthy MOV files for a baseline test</h2>
<div class="table-wrap"><table>
<thead><tr><th>Sample</th><th>Published properties</th><th>Useful check</th></tr></thead>
<tbody>
<tr><td><strong>MOV 1080p, 30 seconds, H.264</strong><br><a href="https://samplefiles-cdn.com/video/mov/sample-1080p-30s.mov" target="_blank" rel="noopener noreferrer">Download MOV · 23.3 MB</a><br><a href="https://samplefiles.com/video/mov/sample-1080p-30s/" target="_blank" rel="noopener noreferrer">Source details</a></td><td>1920×1080, 30 seconds, H.264 video, AAC stereo audio, 30 fps.</td><td>A baseline MOV file with a common H.264/AAC combination. Use it to see whether the file imports and the browser can inspect its structure.</td></tr>
<tr><td><strong>MOV with ProRes 4444 and alpha</strong><br><a href="https://samplefiles-cdn.com/video/mov/sample-prores-4444-alpha-1080p-3s.mov" target="_blank" rel="noopener noreferrer">Download MOV · 11.6 MB</a><br><a href="https://samplefiles.com/video/mov/sample-prores-4444-alpha/" target="_blank" rel="noopener noreferrer">Source details</a></td><td>1920×1080, 3 seconds, ProRes 4444 with alpha. The source notes browser playback limitations for this codec.</td><td>An advanced codec-boundary fixture. A browser decoder limitation is not proof that the MOV is corrupt or that its media data is damaged.</td></tr>
</tbody></table></div>

<h2>Empty MP4: test the simplest failure path</h2>
<p><a href="https://samplefiles-cdn.com/edge-cases/empty/zero-byte.mp4" target="_blank" rel="noopener noreferrer">Download the zero-byte MP4 fixture</a> from the <a href="https://samplefiles.com/edge-cases/" target="_blank" rel="noopener noreferrer">SampleFiles edge-case collection</a>. It contains no video data. A useful checker should identify an empty file clearly rather than treating it as a recoverable container or implying it can reconstruct missing footage.</p>

<h2>How to use the files with Unspool</h2>
<ol>
<li><strong>Download a fixture from its original host.</strong> Begin with the truncated MP4 if you want to explore a deliberately damaged file. Use the healthy fragmented MP4 or MOV sample as a baseline.</li>
<li><strong>Keep the file unchanged.</strong> These downloads are test inputs. Do not edit or re-encode them before the first check, otherwise the test condition may change.</li>
<li><strong>Open the <a href="/mp4-mov-checker/">free MP4/MOV checker</a>.</strong> Select the downloaded file. The selected video is processed locally in your browser.</li>
<li><strong>Read the diagnosis before attempting recovery.</strong> A healthy file, an unsupported codec, a truncated media stream and a missing container index are different conditions. Do not expect every sample in this library to trigger a repair option.</li>
<li><strong>If recovery is offered, review its explanation.</strong> Unspool may preserve complete samples that remain in a supported file. It cannot restore media bytes that were never written or are absent from the file.</li>
<li><strong>Check any output independently.</strong> A generated file and sampled browser decoding do not guarantee that every frame, track or audio sample is intact.</li>
</ol>

<h2>What these sample files do not prove</h2>
<ul>
<li>They do not prove that Unspool has repaired each file. The source publisher's independent checks and fixture descriptions are not Unspool test results.</li>
<li>They do not represent every type of camera, phone, drone, dashcam or editing-software recording.</li>
<li>They do not establish a recovery rate or guarantee that real-world damaged recordings can be repaired.</li>
<li>They do not replace a backup. Keep the original recording and work from a copy whenever possible.</li>
</ul>

<div class="cta-band">
  <div><h2>Have a damaged MP4 or MOV of your own?</h2><p>Run the free browser-local diagnosis, review the detected issue and choose whether to attempt supported recovery.</p></div>
  <a class="btn" href="/mp4-mov-checker/">Check a video file</a>
</div>

<h2>Source and licensing notes</h2>
<p>SampleFiles.com identifies the linked files as CC0/public-use fixtures on their individual file pages and states that its public samples are generated for testing and independently checked. Unspool links to the original downloads rather than re-hosting the files. File descriptions, sizes and checksums are reproduced as source-publisher metadata; confirm the current details on the original page before using a fixture in a formal test. See <a href="https://samplefiles.com/edge-cases/corrupt/" target="_blank" rel="noopener noreferrer">corrupt-file samples</a>, <a href="https://samplefiles.com/edge-cases/video/" target="_blank" rel="noopener noreferrer">tricky video samples</a>, <a href="https://samplefiles.com/video/mov/" target="_blank" rel="noopener noreferrer">MOV samples</a> and the <a href="https://samplefiles.com/license/" target="_blank" rel="noopener noreferrer">SampleFiles license page</a>.</p>
<p>Unspool is not affiliated with SampleFiles.com. The third-party files are provided as convenient test inputs; they are not endorsements, compatibility certifications or official Unspool benchmarks.</p>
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
    <div class="footer-brand"><img src="/assets/unspool-logo.svg" alt="Unspool"><p>Free browser-local MP4 and MOV video recovery. The selected video is processed on your device, with honest verification limits.</p></div>
    <div><h3>Product</h3><a href="/#repair-workspace">Repair workspace</a><a href="/mp4-mov-checker/">MP4/MOV file checker</a><a href="/mp4-mov-test-files/">MP4/MOV test files</a><a href="/how-it-works/">How it works</a><a href="/compatibility/">Compatibility</a><a href="/recovery-evidence/">Recovery evidence</a><a href="/about/">About Unspool</a></div>
    <div><h3>Repair guides</h3><a href="/guides/">All MP4/MOV repair guides</a><a href="/guides/moov-atom-not-found/">Moov atom not found</a><a href="/guides/recording-interrupted/">Interrupted recording</a><a href="/guides/reference-video-for-repair/">Reference video guide</a><a href="/guides/fragmented-mp4-repair/">Fragmented MP4 repair</a></div>
    <div><h3>Learn</h3><a href="/ai-video-repair/">AI enhancement vs file recovery</a></div>
  </div>
  <div class="footer-bottom"><span>© 2026 Unspool</span><span>Browser-local WebAssembly &amp; OPFS recovery · Free with no account</span></div>
</div></footer>"""


def jsonld_for(path: str, page: dict) -> str:
    canonical = BASE_URL + path
    review_date = page.get("review_date", LASTMOD)
    organization = {
        "@type": "Organization",
        "@id": f"{BASE_URL}/#org",
        "name": "Unspool project",
        "url": f"{BASE_URL}/about/",
        "logo": f"{BASE_URL}/assets/unspool-mark.svg",
        "sameAs": ["https://github.com/shaunaukb29/sgtqs_qqe"],
    }
    website = {
        "@type": "WebSite",
        "@id": f"{BASE_URL}/#website",
        "name": "Unspool",
        "url": f"{BASE_URL}/",
        "publisher": {"@id": f"{BASE_URL}/#org"},
    }
    breadcrumb = {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{BASE_URL}/"},
            {"@type": "ListItem", "position": 2, "name": page.get("crumb", "Home"), "item": canonical},
        ],
    }

    if path == "/":
        page_entity = {
            "@type": "SoftwareApplication",
            "name": "Unspool",
            "url": f"{BASE_URL}/",
            "applicationCategory": "MultimediaApplication",
            "operatingSystem": "Web browser",
            "description": page["description"],
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
        }
        graph = [organization, website, page_entity]
    elif path == "/about/":
        page_entity = {
            "@type": "AboutPage",
            "@id": f"{canonical}#about",
            "name": page["h1"],
            "description": page["description"],
            "url": canonical,
            "dateModified": review_date,
            "inLanguage": "en",
            "publisher": {"@id": f"{BASE_URL}/#org"},
            "mainEntity": {"@id": f"{BASE_URL}/#org"},
        }
        graph = [organization, website, page_entity, breadcrumb]
    else:
        page_entity = {
            "@type": "Article",
            "headline": page["h1"],
            "description": page["description"],
            "mainEntityOfPage": canonical,
            "author": {"@id": f"{BASE_URL}/#org"},
            "publisher": {"@id": f"{BASE_URL}/#org"},
            "dateModified": review_date,
            "inLanguage": "en",
            "isPartOf": {"@id": f"{BASE_URL}/#website"},
        }
        graph = [organization, website, page_entity, breadcrumb]

    data = {"@context": "https://schema.org", "@graph": graph}
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "</script>"


def render_page(path: str, page: dict) -> str:
    canonical = BASE_URL + path
    reviewed_display = page.get("reviewed_display", "28 December 2026")
    title = escape(page["title"])
    desc = escape(page["description"])
    verification_meta = '<meta name="google-site-verification" content="FwgoslkSBMbkNewUtM7tPOcwkoz7EQWKFT5BbkfiUBA">' if path == "/" else ""
    if page["type"] == "home":
        main = f"""<main id="main">
  <section class="hero"><div class="wrap">
    <span class="eyebrow">Open the repair workspace · MP4 &amp; MOV</span>
    <h1>{page['h1']}</h1>
    <p class="hero-lead">{escape(page['lead'])}</p>
    <div class="trust-strip"><span>No account or payment</span><span>No repair credits</span><span>Video processed in your browser</span><span>Separate recovered copy</span></div>
    <div id="repair-workspace" class="workspace-shell" aria-label="Unspool browser video repair workspace">
      <iframe src="/repair/?embed=1" title="Unspool Browser Video Repair Workspace" class="workspace-frame" allow="cross-origin-isolated" loading="eager"></iframe>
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
    <p class="article-meta">Published by <a href="/about/">Unspool project</a> · Reviewed against the current published repair workflow and test records on {reviewed_display} · <a href="/about/#editorial-standards">Editorial standards</a></p>
  </div></section>
  <article class="article-body"><div class="wrap wrap--narrow">{page['body']}</div></article>
</main>"""

    return f"""<!doctype html>
<html lang="en">
<head>
  <script async src="https://www.googletagmanager.com/gtm.js?id=GTM-P3CQH7C7"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){{dataLayer.push(arguments);}}
    gtag('js', new Date());
  </script>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  {verification_meta}
  <title>{title}</title>
  <meta name="description" content="{desc}">
  <meta name="author" content="Unspool project">
  <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">
  <link rel="canonical" href="{canonical}">
  <meta property="og:type" content="{'website' if path == '/' else 'article'}">
  <meta property="og:site_name" content="Unspool">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{BASE_URL}/assets/unspool-og.png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="Unspool browser-based MP4 and MOV video repair, without uploading the video file">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{title}">
  <meta name="twitter:description" content="{desc}">
  <meta name="twitter:image" content="{BASE_URL}/assets/unspool-og.png">
  <meta name="twitter:image:alt" content="Unspool browser-based MP4 and MOV video repair, without uploading the video file">
  <link rel="icon" href="/assets/unspool-mark.svg" type="image/svg+xml">
  <link rel="stylesheet" href="/assets/site.css">
  {'<script src="/assets/weekly-experiment.js" defer></script>' if path in {"/", "/mp4-mov-checker/"} else ""}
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
    indexnow_key_path = ROOT / INDEXNOW_KEY_FILE
    if indexnow_key_path.read_text(encoding="utf-8").strip() != INDEXNOW_KEY_FILE.removesuffix(".txt"):
        raise RuntimeError("IndexNow key file content does not match its filename")
    shutil.copy2(indexnow_key_path, DIST / INDEXNOW_KEY_FILE)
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
    # Split indexable URLs by intent and expose them through a sitemap index.
    grouped_routes = [route for routes in SITEMAP_GROUPS.values() for route in routes]
    assert len(grouped_routes) == len(set(grouped_routes)), "A route appears in more than one sitemap group."
    assert set(grouped_routes) == set(PAGES), "Every indexable page must appear in exactly one sitemap group."

    sitemap_files: list[str] = []
    sitemap_lastmods: dict[str, str] = {}
    for group_name, routes in SITEMAP_GROUPS.items():
        filename = f"sitemap-{group_name}.xml"
        sitemap_files.append(filename)
        sitemap_lastmods[filename] = max(
            SITEMAP_ROUTE_LASTMOD.get(route, SITEMAP_LASTMOD) for route in routes
        )
        entries = "\n".join(
            f"  <url><loc>{BASE_URL}{route}</loc><lastmod>{SITEMAP_ROUTE_LASTMOD.get(route, SITEMAP_LASTMOD)}</lastmod></url>"
            for route in routes
        )
        (DIST / filename).write_text(
            f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            f'{entries}\n</urlset>\n',
            encoding="utf-8",
        )

    sitemap_refs = "\n".join(
        f"  <sitemap><loc>{BASE_URL}/{filename}</loc><lastmod>{sitemap_lastmods[filename]}</lastmod></sitemap>"
        for filename in sitemap_files
    )
    (DIST / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f'{sitemap_refs}\n</sitemapindex>\n',
        encoding="utf-8",
    )

    # Built-in SEO validation
    titles = [p["title"] for p in PAGES.values()]
    assert len(titles) == len(set(titles)), "Duplicate page title detected!"
    sitemap_ns = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
    sitemap_index = ET.parse(DIST / "sitemap.xml").getroot()
    assert sitemap_index.tag == sitemap_ns + "sitemapindex", "sitemap.xml must be a sitemap index."
    sitemap_locations = [
        node.text for node in sitemap_index.findall(sitemap_ns + "sitemap/" + sitemap_ns + "loc")
    ]
    expected_sitemaps = [BASE_URL + "/sitemap-" + name + ".xml" for name in SITEMAP_GROUPS]
    assert sitemap_locations == expected_sitemaps, "Sitemap index does not list expected child sitemaps."

    combined_locations: list[str] = []
    for group_name, routes in SITEMAP_GROUPS.items():
        child_root = ET.parse(DIST / f"sitemap-{group_name}.xml").getroot()
        assert child_root.tag == sitemap_ns + "urlset", f"Invalid child sitemap: {group_name}"
        child_locations = [
            node.text for node in child_root.findall(sitemap_ns + "url/" + sitemap_ns + "loc")
        ]
        assert child_locations == [BASE_URL + route for route in routes], f"Child sitemap mismatch: {group_name}"
        combined_locations.extend(child_locations)

    assert combined_locations == [BASE_URL + route for route in PAGES], "Child sitemaps do not cover every indexable route."
    assert len(combined_locations) == len(set(combined_locations)), "Duplicate URL across child sitemaps."
    assert not any(location == BASE_URL + "/repair" or location.startswith(BASE_URL + "/repair/") for location in combined_locations), "/repair/ must not be in sitemap!"
    rep_html = (DIST / "repair" / "index.html").read_text(encoding="utf-8")
    assert "noindex, follow" in rep_html and "example.com" not in rep_html, "/repair/ metadata invalid!"
    print(f"BUILD_OK: {len(PAGES)} indexable pages across {len(SITEMAP_GROUPS)} child sitemaps, 0 duplicate titles, valid sitemap index, /repair/ noindex verified.")


if __name__ == "__main__":
    main()
