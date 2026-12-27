---
slug: /guides/reference-video-for-repair/
title: "How to Choose a Reference Video for MP4 & MOV Repair"
meta_description: "Learn how to choose a healthy reference video for MP4 or MOV repair. Match camera, resolution, frame rate, codec, bit depth, HDR and audio settings."
h1: "How to choose a reference video for MP4 and MOV repair"
primary_intent: "video repair reference file"
---

# How to choose a reference video for MP4 and MOV repair

Some MP4 and MOV files can be recovered by rebuilding the container around the media that remains. Other cases—especially a missing or damaged movie index—may need a healthy reference recording to identify how the original camera wrote its streams.

A reference video is a structural example. It helps a recovery method infer track and encoding parameters. It does not supply missing scenes, frames or audio from the damaged recording.

## The best reference is from the same camera and recording mode

Start with a healthy recording made by the same camera or phone using the same settings. A clip from the same model is useful only when its recording configuration is compatible.

Check these properties:

| Setting | What to match |
|---|---|
| Camera / device | Same model where possible; same recording mode is more important than brand alone. |
| Resolution | Same frame dimensions, such as 1920×1080. |
| Frame rate | Match the rate and whether it is constant or variable. |
| Codec and profile | Match H.264/AVC or HEVC and the relevant profile. |
| Bit depth | Match 8-bit or 10-bit encoding where relevant. |
| HDR mode | Match HLG, PQ or SDR recording mode. |
| Audio | Match codec, sample rate, channel layout and relevant audio settings. |
| Metadata tracks | Preserve camera-specific data/timecode tracks where they are part of the recording. |

## How long should the reference be?

Use a healthy clip that is long enough to contain a representative part of the recording structure and streams. The exact minimum depends on the recovery method and the source camera. Do not assume that a very short clip is sufficient for every camera mode.

## Can I use another video from the same camera?

Potentially, if the recording settings match. A camera can produce different codecs, frame rates, bit depths and metadata tracks depending on its selected mode. A reference recorded at 4K60 HEVC is not interchangeable with a 1080p30 H.264 clip simply because both came from the same device.

## Independent reference versus self-reference

- **Independent reference:** a different healthy recording from the same camera and compatible settings.
- **Self-reference:** an intact copy of the same source recording, supplied separately from the damaged copy.

These are different test conditions and should be reported accurately. A successful self-reference test does not prove that an independent donor clip will work for every recording.

## What if I do not have a reference?

Some supported truncation and fragmented-MP4 repairs do not need one. Missing-index reconstruction may use a matching built-in camera profile, but it can also require a compatible healthy reference. If neither is available, the safest outcome may be to stop rather than export a mismatched reconstruction.

## Try Unspool

Unspool explains when a supported recovery path requires a reference recording. Its browser-local workflow processes the video on your device and checks the output before export.

[Open the free MP4/MOV video repair tool](/)

## Related pages

- [How Unspool works](/how-it-works/)
- [Compatibility](/compatibility/)
- [Recovery evidence](/recovery-evidence/)

## Technical references

- [Apple QuickTime File Format: Movie Atoms](https://developer.apple.com/documentation/quicktime-file-format/movie_atoms)
- [FFmpeg documentation](https://ffmpeg.org/documentation.html)
