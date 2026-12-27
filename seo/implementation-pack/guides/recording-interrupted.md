---
slug: /guides/recording-interrupted/
title: "How to Repair a Video Recording That Was Interrupted"
meta_description: "Learn what to do when a camera or phone stops recording unexpectedly, why MP4/MOV files may be unfinished, and how to preserve footage before repair."
h1: "How to repair a video recording that was interrupted"
primary_intent: "repair interrupted video recording"
---

# How to repair a video recording that was interrupted

If a camera or phone loses power, runs out of storage or stops responding while recording, the MP4 or MOV file may be left unfinished. The video may not open even though part of the media was written successfully.

## First, protect the recording

Before attempting a repair:

1. Stop recording and avoid writing new files to the same memory card if you suspect a storage problem.
2. Do not format the card when the camera asks you to do so.
3. Copy the damaged file to a stable drive if it can be read reliably.
4. Keep the original file unchanged and make a working copy.
5. If the card is disconnecting or returning read errors, address the storage issue first. A container repair cannot recover unreadable sectors.

These steps reduce the risk of overwriting the only remaining copy. They do not guarantee that the file can be recovered.

## Why an interrupted MP4 or MOV may not open

Many MP4 and MOV recordings rely on metadata written when the recording is finalised. If power is lost before finalisation, the file may have an incomplete container index or a missing `moov` atom. Other recordings may contain an incomplete final sample or a truncated media fragment.

The right recovery path depends on the damage:

- **Truncated recording:** supported remux methods can rebuild indexing around samples that remain in the file.
- **Missing or damaged `moov`:** reconstruction may need a compatible built-in camera profile or a healthy reference recording.
- **Fragmented MP4:** a supported recovery method may keep complete preceding fragments and omit an incomplete trailing fragment.
- **Missing or unreadable media:** container repair cannot recreate data that was never written or cannot be read.

## Can I repair a video without a reference file?

Some tested truncation and fragmented-MP4 recovery cases do not need a reference. Missing-index reconstruction is different: it may need a reference recording with matching camera and encoding settings, unless a compatible built-in profile is available.

## Try Unspool's free browser-based recovery tool

Unspool processes supported MP4, MOV and fragmented MP4 recovery jobs locally in your browser. There is no account, subscription, credit system or daily/monthly repair quota. The original is kept separate from the recovery output, and the output is checked before export.

[Repair an MP4 or MOV video free](/)

## Related guides

- [What “moov atom not found” means](/guides/moov-atom-not-found/)
- [How to choose a reference video](/guides/reference-video-for-repair/)
- [Fragmented MP4 recovery](/guides/fragmented-mp4-repair/)
