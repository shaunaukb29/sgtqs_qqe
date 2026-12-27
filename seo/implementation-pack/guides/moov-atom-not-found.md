---
slug: /guides/moov-atom-not-found/
title: "How to Fix ‘Moov Atom Not Found’ in MP4 or MOV"
meta_description: "Understand why an MP4 or MOV reports ‘moov atom not found’, what the moov atom stores, and when video recovery needs a matching reference clip."
h1: "How to fix ‘moov atom not found’ in an MP4 or MOV video"
primary_intent: "moov atom not found fix"
---

# How to fix ‘moov atom not found’ in an MP4 or MOV video

The message `moov atom not found` usually means the player or media tool cannot locate the movie metadata needed to interpret the MP4 or QuickTime MOV container. It does not automatically mean that every video sample has disappeared.

## What is the `moov` atom?

MP4 and QuickTime MOV files are organised into boxes, historically also called atoms. The `moov` atom contains movie and track metadata, including sample tables used to locate and interpret the encoded media. The `mdat` atom commonly contains the media payload itself.

A file may still contain a substantial `mdat` region even when its `moov` metadata is missing. Conversely, a readable `moov` atom does not prove that every encoded sample in the media payload is intact.

## Why does the error happen?

Common situations include:

- A camera or phone lost power before finalising the recording.
- Recording stopped unexpectedly or storage became full.
- A file copy was interrupted before all data was written.
- The file was truncated or the metadata region was damaged.
- A memory card or storage device returned read errors.

The error message is a clue about the container, not a complete diagnosis of the underlying cause.

## What to do first

1. **Preserve the original.** Do not overwrite or repeatedly edit the only copy.
2. **Make a separate copy** to work with, if the storage device is stable enough to read it.
3. **Avoid writing to a failing memory card.** If the card disconnects or reports read errors, stop using it and consider a proper storage-recovery workflow before attempting container repair.
4. **Inspect the file structure.** A read-only probe can show which streams and metadata remain available.
5. **Use a recovery method that fits the damage.** A missing index may need a compatible reference recording; a truncated file may have a different repair path.

## Can a missing `moov` atom be rebuilt?

Sometimes. A reconstruction method needs enough media data to identify the streams and rebuild their container metadata. It may use a matching built-in camera profile or a healthy reference recording made with compatible settings.

A reference video is a structural example. It does not contain the missing scene and cannot recreate footage that was never recorded, overwritten or lost from unreadable storage.

## When does a reference video need to match?

Match the camera and recording mode as closely as possible: resolution, frame rate and frame-rate mode, codec and profile, bit depth, HDR mode, audio configuration and relevant metadata tracks. Two recordings from the same camera can use different settings, so the camera name alone is not sufficient.

Read the [reference-video guide](/guides/reference-video-for-repair/) before choosing a reference clip.

## Try a browser-based recovery check

Unspool can diagnose supported MP4 and MOV structures and attempt recovery where the available media and recording configuration match a supported path. It processes video locally in your browser and does not upload the video to a remote repair server.

[Open the free video repair tool](/)

## Further reading

- [How Unspool works](/how-it-works/)
- [MP4/MOV compatibility](/compatibility/)
- [Recovery test evidence](/recovery-evidence/)

## Technical references

- [Apple QuickTime File Format: Movie Atoms](https://developer.apple.com/documentation/quicktime-file-format/movie_atoms)
- [Library of Congress: QuickTime File Format](https://www.loc.gov/preservation/digital/formats/fdd/fdd000052.shtml)
- [FFprobe documentation](https://ffmpeg.org/ffprobe.html)
