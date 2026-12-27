# Unspool SEO keyword map

**Status:** Implemented page ownership map, reviewed 28 December 2026. **Market assumption:** broad English-language audience; initial qualitative SERP review focused on the United States. Search volumes and keyword difficulty have not been verified. Do not invent metrics.

## Live indexable page ownership

| URL | Primary intent | Lead topic | Supporting topics | Role |
|---|---|---|---|---|
| / | Repair a damaged video now | free online video repair | online MP4 repair, free MOV repair, corrupted video repair | Main transactional tool |
| /how-it-works/ | Understand the recovery process | how video repair works | browser-local repair, OPFS, remux, WebCodecs verification | Product methodology |
| /compatibility/ | Check format and codec support | MP4/MOV repair compatibility | H.264, HEVC, AAC, PCM, fragmented MP4, browser support | Tested capability boundaries |
| /recovery-evidence/ | Evaluate real test evidence | video repair test results | Canon MOV, GoPro MP4, iPhone HEVC, fMP4 test fixtures | Original evidence and methodology |
| /about/ | Identify the publisher and standards | about Unspool | project ownership, testing, corrections, source repository | Accountability |
| /guides/moov-atom-not-found/ | Fix a missing movie index | moov atom not found | missing moov atom MP4, MOV index recovery, reference video | Diagnostic guide |
| /guides/recording-interrupted/ | Recover an unfinished recording | interrupted video recording recovery | camera power loss, unfinished MP4, incomplete MOV | Practical troubleshooting |
| /guides/reference-video-for-repair/ | Select a compatible donor clip | video repair reference file | matching camera, codec, frame rate, bit depth, HDR | Method-specific guide |
| /guides/fragmented-mp4-repair/ | Understand incomplete fMP4 | fragmented MP4 repair | moof, mdat, fragment trimming, truncated fMP4 | Technical niche guide |
| /ai-video-repair/ | Understand “AI video repair” terminology | AI video repair | AI enhancement vs structural file recovery | Informational acquisition |
| /ai-corrupted-video-repair/ | Diagnose a damaged file | AI corrupted video repair | corrupted MP4, corrupted MOV, missing moov, interrupted video | Problem-solving acquisition |
| /free-ai-video-repair-online/ | Evaluate a free online tool | free AI video repair online | no credits, no account, browser-local MP4/MOV recovery | Free-tool evaluation |

## Homepage ownership and conversion

The homepage owns the main transactional intent: a visitor with an unplayable or interrupted MP4/MOV should be able to start diagnosis immediately. The real repair workspace remains prominent above the supporting explanatory content.

Do not create separate near-duplicate pages for “MP4 repair”, “MOV repair”, “online video repair” and minor word-order variants. Format and damage-specific instructions belong in the compatibility page and the four technical guides unless evidence demonstrates a genuinely distinct user task.

## AI-query policy

The AI-related pages answer the language people use when searching. They must clearly distinguish visual enhancement from structural file recovery and state that Unspool does not use AI. Do not label the software AI-powered, imply it enhances visual quality, or add AI claims to the homepage product description, H1 or structured data.

Keep these three pages secondary. Their content, links and examples must remain distinct:
- /ai-video-repair/ explains the two meanings of the term.
- /ai-corrupted-video-repair/ helps diagnose file-level failure and choose a recovery path.
- /free-ai-video-repair-online/ explains how to evaluate free processing, upload, credit and export conditions.

## Cannibalization and quality rules

- Every page must answer a distinct user question and link to the relevant next step.
- Do not publish device pages for Canon, GoPro, DJI, iPhone, dashcam or drone unless that page adds device-specific test evidence and instructions.
- Do not create location pages or synonym-swapped pages.
- Keep /repair/ noindex, follow because it duplicates the homepage workspace; keep it out of the sitemap.
- Include only successful, canonical, indexable HTML pages in the sitemap.
- Search volume and difficulty are unverified. Do not add keyword-density targets.
