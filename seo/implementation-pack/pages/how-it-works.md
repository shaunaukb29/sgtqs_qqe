---
slug: /how-it-works/
title: "How Online Video Repair Works | Unspool"
meta_description: "See how Unspool diagnoses MP4 and MOV damage, chooses a recovery method, checks the output and saves a separate recovered video in your browser."
h1: "How Unspool repairs and checks damaged videos"
primary_intent: "how video repair works"
---

# How Unspool repairs and checks damaged videos

Unspool is a browser-based MP4, MOV and fragmented MP4 recovery tool. It inspects the file structure, selects a supported repair path, checks the resulting output and lets you save a separate file. Video processing takes place locally in your browser rather than being uploaded to a repair server.

## 1. Select the damaged recording

Choose the MP4 or MOV file that will not open, stops playing early or was left unfinished after a recording interruption. Unspool imports it into a dedicated recovery job using browser-managed storage. The original file is not overwritten.

## 2. Diagnose the container and streams

An MP4 or MOV file is a container: it organises encoded video and audio samples, timing information and metadata. The visible symptom—such as “moov atom not found”—does not by itself tell you whether the encoded picture and sound are intact.

Unspool examines the structure that remains and determines whether a supported recovery strategy can be attempted. A missing index, an incomplete recording and missing encoded media are different conditions.

## 3. Choose a supported recovery method

### Remux a supported truncated recording

When enough sample information remains, a remux workflow can rebuild container indexing around the media that is still present. The method can help with tested truncated MP4/MOV recordings and does not require a reference clip in those tested cases.

### Recover fragmented MP4

Fragmented MP4 stores media in a sequence of fragments. For supported truncation patterns, Unspool can retain complete preceding fragments and omit an incomplete trailing fragment and stale index information. The tested fragmented-MP4 cases did not need a reference clip.

### Reconstruct a missing or damaged movie index

A missing `moov` atom is a different problem. Unspool can use a matching built-in camera profile where available or a compatible healthy reference recording. A reference should match the actual recording configuration, not merely the camera brand or file extension.

## 4. Check the output before export

Unspool uses a custom MP4/fMP4 parser and WebCodecs decoding checks to sample output frames before export. The verification status is not a generic success animation: it reflects what the application could inspect and decode.

A browser may not have a decoder for a particular codec or profile. In that situation, browser verification can be inconclusive even if another independent decoder can read the file. Sampled frames also do not prove that every frame in a long recording is intact.

## 5. Export a separate recovered file

The recovered output is stored separately from the source. Unspool supports direct file export where the browser offers the File System Access API, with a Blob-based fallback for other supported browser configurations. The exact export experience depends on the browser.

## What happens to your video?

The repair workflow runs locally in the browser using Rust compiled to WebAssembly, OPFS random-access storage and dedicated web workers. The integrated end-to-end network test recorded six requests, zero non-GET requests and zero external requests; the requests were for local page and application assets. The video itself is not sent to a remote repair server for processing.

## What recovery cannot do

Container reconstruction cannot recreate footage that was never recorded, overwritten or lost from unreadable storage. If a memory card is failing, preserve the original and avoid repeated writes to it. If the file lacks usable encoded samples, creating a new container cannot restore the missing picture or sound.

## Explore related information

- [MP4 and MOV compatibility](/compatibility/)
- [Recovery test evidence](/recovery-evidence/)
- [What a missing moov atom means](/guides/moov-atom-not-found/)
- [How to choose a reference video](/guides/reference-video-for-repair/)
