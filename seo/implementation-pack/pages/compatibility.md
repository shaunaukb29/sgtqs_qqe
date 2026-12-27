---
slug: /compatibility/
title: "MP4 & MOV Video Repair Compatibility | Unspool"
meta_description: "See which MP4, MOV and fragmented MP4 recovery workflows Unspool has tested, including H.264, HEVC HDR, AAC, PCM and camera-origin examples."
h1: "MP4, MOV and fragmented MP4 compatibility"
primary_intent: "MP4 MOV video repair compatibility"
---

# MP4, MOV and fragmented MP4 compatibility

Unspool focuses on supported MP4, QuickTime MOV and fragmented MP4 recovery workflows. Compatibility is determined by the container structure, codec, recording settings and damage pattern—not just the file extension.

## Containers

| Container | Evidence status | Tested use |
|---|---|---|
| MP4 | Verified in the application | Container parsing and supported recovery workflows. |
| QuickTime MOV | Verified in the application | MOV parsing, tested remux and missing-index recovery cases. |
| Fragmented MP4 (fMP4) | Tested | Fragment parsing and supported truncated-fragment recovery. |

## Tested video and audio combinations

| Media component | Tested configurations | Notes |
|---|---|---|
| H.264 / AVC | Canon EOS 6D MOV; GoPro HERO5/HERO6 MP4; synthetic MP4 | Tested in specific recording configurations only. |
| HEVC Main 10 HDR | iPhone 14 MOV, HLG HDR, 1920×1080 at 30 fps | Native FFmpeg test decoding passed; browser decoding depends on HEVC Main 10 support in the browser/device. |
| AAC-LC | Mono/stereo examples at 44.1/48 kHz | Tested in recorded combinations. |
| PCM S16LE | Canon EOS 6D 48 kHz example | Tested in the documented camera sample. |

Other codecs and recording profiles should not be assumed compatible just because the file is MP4 or MOV. The test list is not a promise that every camera mode or profile is supported.

## Supported recovery patterns

| Damage pattern | Recovery path | Reference requirement in tested cases |
|---|---|---|
| Truncated MP4/MOV | Remux and rebuild supported container indexing | No reference required in tested cases. |
| Truncated fragmented MP4 | Retain complete fragments and omit incomplete trailing structures | No reference required in tested cases. |
| Missing/damaged `moov` atom | Generic scan and track reconstruction | Matching built-in camera profile where available, or a compatible healthy reference. |
| Unsupported or incompatible stream configuration | May be rejected or safely blocked | Do not force a profile mismatch. |

## Camera-origin examples in the test archive

### Canon EOS 6D

A camera-origin 1920×1080, 25 fps H.264 MOV recording with PCM audio was used for truncation and missing-index tests. The missing-index case used a separate healthy same-model reference recording. The rebuilt output contained video, PCM audio and metadata/timecode tracks.

### GoPro HERO5 Black and HERO6 Black

Reference-assisted missing-index tests reconstructed five streams: H.264 video, AAC audio and three data streams. The GPMF telemetry payload was byte-identical to the source in the recorded tests. No-reference profile attempts were rejected safely rather than exported as valid recovery.

### Apple iPhone 14

A 1920×1080, 30 fps MOV recording using HEVC Main 10 HDR HLG and AAC was tested with a reference. Native FFmpeg decoding reported zero errors. Browser WebCodecs verification can be inconclusive when the browser lacks an HEVC Main 10 decoder.

## Browser and device considerations

The production workflow depends on browser support for OPFS, workers, cross-origin isolation and WebCodecs. The documented benchmark environment used Chromium 160 on an Apple M2 with 8 GB RAM. Safari and Firefox should not be advertised as verified until their complete import, repair, verification and export workflows have been tested.

There is no server upload-size limit because the video is processed in the browser. Practical file-size limits still depend on device memory, browser storage quota, available disk space and decoder support. The 320.4 MB synthetic end-to-end benchmark demonstrates a tested workflow; it is not a guaranteed maximum.

## Compatibility questions

### Does Unspool support every MP4 or MOV?

No. MP4 and MOV are containers that can carry many different codecs, profiles, tracks and metadata layouts. Unspool supports specific recovery paths and has tested the configurations listed here.

### Can a missing moov atom be repaired without a reference?

Sometimes, when a compatible built-in profile can be selected. Other cases need a healthy recording made with matching settings. Some files cannot be reconstructed safely.

### Does Unspool support DJI original camera files?

The supplied evidence includes a DJI Neo YouTube-transcoded fragmented-MP4 test. That is not proof of compatibility with original DJI camera recordings. Original DJI footage needs its own test coverage before device-specific support is claimed.

### Is a browser check the same as full-file verification?

No. WebCodecs checks sampled frames. It does not decode every frame of the entire file.

See the [recovery evidence library](/recovery-evidence/) for exact test conditions and recorded results.
