---
slug: /recovery-evidence/
title: "Video Repair Test Results & Benchmarks | Unspool"
meta_description: "Explore Unspool's MP4, MOV and fragmented MP4 recovery tests, including Canon, GoPro, iPhone, large-file browser benchmarks and telemetry preservation."
h1: "Video repair tests and recovery benchmarks"
primary_intent: "video repair test results"
---

# Video repair tests and recovery benchmarks

Unspool is developed against real container structures and repeatable recovery scenarios. The evidence below includes camera-origin recordings, public transcoded samples and synthetic stress tests. Each benchmark demonstrates a specific workflow; it is not a universal recovery rate or a guarantee for every file from a listed device.

## Browser pipeline benchmarks

| Test | Input | Recorded result | Evidence category |
|---|---:|---|---|
| Largest demonstrated import-to-export | 320.4 MB synthetic MP4 | Complete browser workflow tested in Chromium | Synthetic stress benchmark |
| Repeated remux reliability | 100 MiB per job | Five consecutive jobs completed | Synthetic stress benchmark |
| Repeated generic scan | Test jobs | Three consecutive jobs completed | Synthetic stress benchmark |
| Truncated fragmented MP4 | 36.86 MB | 51 fragments; 36.84 MB output; 0.133–0.198 s repair and verification | Public transcoded sample |
| DJI Neo fragmented MP4 | 46.08 MB | 80% truncation test; 51 fragments; 12 WebCodecs frames; FFmpeg exit code 0 | YouTube-transcoded sample, not camera-original |
| Smaller fragmented MP4 | 2.82 MB | Two fragments; eight WebCodecs frames; FFmpeg exit code 0 | Public sample |

## Camera-origin recovery examples

### Canon EOS 6D — interrupted MOV recording

- Source: authentic Canon EOS 6D camera-origin MOV sample (`mvi_9112.mov`).
- Recording configuration: H.264 High, 1920×1080, 25 fps, PCM audio at 48 kHz.
- Mild truncation benchmark: 17.9 MB input, 18.42 MB output.
- Recorded repair and verification time: 2.81–2.85 seconds.
- Native FFmpeg validation: exit code 0.
- Browser verification: 10 sampled WebCodecs frames in the recorded case.

A separate missing-index test used a different healthy Canon EOS 6D recording as its reference and reconstructed video, PCM audio and metadata/timecode streams. The reference is an independent clip from the same model, not a copy of the damaged video.

### GoPro HERO5 Black and HERO6 Black — five-stream reconstruction

- Source: authentic GoPro sample recordings.
- Damage: trailing `moov` atom removed from a disposable copy.
- Recovery: `generic_scan` using a reference recording.
- Result: five streams reconstructed, including H.264 video, AAC audio and three data streams.
- Telemetry: GPMF payload preserved byte-for-byte in the recorded cases.
- Recorded repair and verification time: 0.27–0.37 seconds.
- Native FFmpeg video/audio validation: exit code 0.
- Browser verification: 12 sampled frames in the recorded cases.

The no-reference attempts were safely rejected because the available profile did not match the source recording. They were not counted as successful repairs.

### Apple iPhone 14 — HEVC Main 10 HDR MOV

- Source: authentic iPhone 14 camera-origin MOV.
- Configuration: HEVC Main 10 HDR HLG, 1920×1080 at 30 fps, AAC audio.
- Damage: trailing `moov` atom removed from a disposable copy.
- Recovery: reference-assisted generic scan.
- Result: three tracks rebuilt.
- Native FFmpeg validation: exit code 0 with zero reported errors.

Browser verification depends on decoder support. The earlier documented Chromium environment did not have an HEVC Main 10 WebCodecs decoder, so that browser check was recorded as inconclusive rather than promoted to a full browser validation pass.

## What the verification numbers mean

Unspool uses a custom MP4/fMP4 parser and WebCodecs to decode selected frames before export. A successful sampled decode is useful evidence that the output contains decodable media at the sampled locations. It does not prove that every frame, every audio sample or the whole duration is intact.

A native FFmpeg exit code of zero is reported separately from browser sampling. These checks are not interchangeable. If a browser lacks a decoder for a specific codec, its verification result may be inconclusive even when another decoder can read the file.

## Original-file integrity

The recovery workflow keeps the source, working data and output in separate storage handles. The supplied test report records unchanged SHA-256 hashes for original files across tested recovery runs. This is a check that the source bytes remained unchanged during those tests.

## Evidence categories

- **Camera-origin samples:** recordings created by the named camera or phone, damaged afterward through controlled fault injection on disposable copies.
- **Public/transcoded samples:** publicly available or transcoded media used to exercise specific container structures, including fragmented MP4.
- **Synthetic tests:** generated media used for stress, repeatability and large-file workflow benchmarks.

The results demonstrate engineering work on defined inputs. They do not establish a percentage of naturally corrupted customer files that can be repaired.
