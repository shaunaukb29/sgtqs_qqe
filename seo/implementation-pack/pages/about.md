---
slug: /about/
title: "About Unspool | Free Browser-Based Video Repair"
meta_description: "Learn how Unspool is built, how its MP4 and MOV recovery tests are run, and how the project checks video repair results."
h1: "About Unspool"
primary_intent: "about Unspool video repair"
---

# About Unspool

Unspool is an independently maintained software project focused on free, browser-based MP4, MOV and fragmented MP4 video repair. It exists to help people inspect damaged recordings, attempt supported recovery methods and understand what could be checked before saving an output.

## Built around a real browser recovery engine

The repair workflow uses a deterministic Rust recovery engine compiled to WebAssembly. Browser-managed OPFS storage holds job data, dedicated web workers run recovery tasks, and WebCodecs checks sampled output frames before export.

The engine does not use a machine-learning model, neural network or LLM to reconstruct footage. Its recovery methods work with the video data and container structure that remain in the file.

## How we test

The project records the source type, recording configuration, damage pattern, recovery method, reference condition, output measurements and verification result for each selected case.

Tests use three kinds of input: camera-origin recordings, public or transcoded sample files, and synthetic benchmarks. For controlled damage experiments, the healthy source is kept intact and the simulated fault is applied to a separate disposable copy.

Browser frame sampling and native decoder results are recorded separately. A test is not described as fully verified merely because a file was produced or a repair routine finished.

## What our experience demonstrates

The current evidence includes Canon EOS 6D MOV recovery, GoPro HERO5/HERO6 five-stream reconstruction with GPMF telemetry preservation, an iPhone 14 HEVC Main 10 HDR MOV case, and fragmented MP4 recovery benchmarks.

These examples show the exact configurations exercised by the project. They are not blanket compatibility claims for every device, codec profile or recording mode.

## Editorial standards

- Describe the exact formats and workflows that have been tested.
- Separate authentic camera-origin recordings from transcoded and synthetic benchmarks.
- Report verification methods precisely, including sampled browser decoding.
- Avoid universal recovery guarantees and invented success rates.
- Correct material technical errors when they are identified.
- Link technical explanations to primary standards and documentation wherever possible.

## Corrections and questions

Unspool welcomes specific reports about inaccurate technical statements, unsupported compatibility assumptions or reproducible product issues. Use the project's public support or issue-reporting channel once the official Unspool contact route is published. Do not publish a placeholder email address or an unverified repository URL.

**Publisher:** Unspool project. This is a project-level attribution; it does not imply third-party certification, laboratory accreditation or independent expert endorsement.
