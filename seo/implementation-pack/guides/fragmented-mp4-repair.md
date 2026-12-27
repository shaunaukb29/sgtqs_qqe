---
slug: /guides/fragmented-mp4-repair/
title: "Fragmented MP4 Repair: Recover an Incomplete fMP4 Recording"
meta_description: "Understand fragmented MP4 files and how supported recovery can preserve complete fragments when an fMP4 recording is truncated."
h1: "Fragmented MP4 repair: what happens when an fMP4 file is incomplete?"
primary_intent: "fragmented MP4 repair"
---

# Fragmented MP4 repair: what happens when an fMP4 file is incomplete?

Fragmented MP4 (fMP4) stores media as a sequence of fragments instead of relying only on one traditional movie index. This structure is used in streaming and other workflows where media is written or delivered in segments.

When an fMP4 recording or file copy is interrupted, the final fragment may be incomplete even when earlier fragments are usable.

## How fragmented MP4 is organised

An fMP4 file can contain an initial movie structure and a sequence of media fragments. Common boxes include:

- `ftyp` — file type and compatible brands.
- `moov` — movie and track metadata.
- `mvex` — movie extends information for fragmented media.
- `moof` — metadata for a movie fragment.
- `mdat` — media payload for a fragment.
- `mfra` — optional fragment random-access information.

The precise layout depends on the file and how it was produced. A file extension alone cannot establish that a recording is valid fragmented MP4.

## What can truncation recovery do?

For supported fMP4 truncation patterns, a recovery workflow can retain complete preceding fragments and omit an incomplete trailing fragment and stale fragment-index structures. This can make the surviving media accessible in a valid container.

It cannot restore media samples that were never written or are missing from the file. A repaired container may therefore be playable but shorter than the intended recording.

## Does fragmented MP4 repair require a reference clip?

The documented Unspool fragmented-MP4 truncation tests used the remux recovery path without a reference clip. This applies to the tested structures and fault patterns, not every fMP4 file.

## Unspool fragmented-MP4 tests

The current test report records:

- A 36.86 MB public transcoded fMP4 sample with 51 fragments; 36.84 MB output; repair and verification recorded at 0.133–0.198 seconds.
- A 46.08 MB DJI Neo YouTube-transcoded fMP4 sample tested with 80% truncation; 51 fragments, 12 sampled WebCodecs frames and an FFmpeg exit code of zero.
- A 2.82 MB public fragmented-MP4 sample with a truncated final `mdat`; two fragments, eight sampled WebCodecs frames and an FFmpeg exit code of zero.

The DJI sample was YouTube-transcoded, not a camera-original file. These results demonstrate specific fragmented-container tests and do not prove support for every DJI camera recording.

## Try a browser-based recovery check

Unspool supports tested fragmented-MP4 recovery paths alongside MP4 and MOV workflows. It processes the video locally in your browser and checks the output before export.

[Open Unspool free](/)

## Further reading

- [How Unspool works](/how-it-works/)
- [Compatibility](/compatibility/)
- [Recovery test evidence](/recovery-evidence/)
