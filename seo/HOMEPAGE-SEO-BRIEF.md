# Unspool homepage SEO and product brief

## Purpose

The homepage is the primary landing page for visitors who want to repair an unplayable, corrupted or interrupted MP4/MOV file. The actual repair workspace is the principal experience; explanatory copy supports diagnosis and informed use.

## Current live metadata

- **Production hostname:** https://unspoolai.vercel.app
- **Title:** Free Online Video Repair Tool for MP4 & MOV | Unspool
- **Description:** Repair supported corrupted MP4 and MOV videos online for free. Diagnose the file, try a suitable recovery and check the result locally in your browser.
- **H1:** Free online video repair for corrupted MP4 & MOV files.
- **Canonical:** https://unspoolai.vercel.app/
- **Robots:** index, follow.

## Current page structure

1. Unspool header and concise navigation.
2. Product H1 and copy that tells visitors the actual job: diagnose and attempt structural recovery of supported MP4/MOV damage.
3. Real repair application embedded directly on the homepage. No mock uploader.
4. Three-stage workflow: diagnose container structure, choose a supported recovery method, verify sampled frames and export separately.
5. Problem-oriented links: missing moov, interrupted recording, incomplete fragmented MP4 and reference-video selection.
6. Recovery-method comparison and explicit limitations.
7. Privacy explanation that distinguishes the selected video payload from website assets downloaded by the browser.
8. Secondary AI-intent guide links with an explicit statement that Unspool does not use AI or enhance footage.
9. Practical FAQ.

## Product claims and limitations

- Free to use: no account, subscription, credits or service-imposed daily/monthly quota.
- The selected video is processed locally in the browser in the tested workflow; do not imply that the website downloads no assets.
- The original file is not overwritten; export is separate.
- Recovery is limited to tested/supported MP4, MOV and fragmented MP4 cases.
- Some missing-moov cases need a built-in camera profile or matching healthy reference clip.
- WebCodecs validation is sampled decoding, not full-file validation.
- Browser storage, memory, hardware and codec support impose practical constraints. Do not promise unlimited file size.
- Unspool does not use an AI model and does not perform visual enhancement.

## Technical acceptance criteria

- One self-referencing canonical on the production hostname.
- One clear H1 and logical heading hierarchy.
- Product copy, links and capability boundaries are crawlable HTML.
- Real iframe has a descriptive title and does not block homepage indexing.
- /repair/ remains noindex, follow and excluded from the sitemap.
- Preserve COOP/COEP, CSP, WASM MIME, worker and same-origin iframe behavior.
- Sitemap contains only the 12 approved indexable routes.
- robots.txt allows crawlers to fetch public assets required for rendering.
- Structured data matches the visible application and publisher identity.
- No placeholder hostnames, fabricated testimonials, unverified claims or unsupported AI functionality.
