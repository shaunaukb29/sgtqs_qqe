# Unspool

**Free browser-based MP4 & MOV video repair**

Unspool is a free browser-based tool for diagnosing and attempting supported structural recovery of corrupted or unfinished MP4 and MOV recordings.

**Live website:** https://unspoolai.vercel.app

## What the product does

The repair workflow runs in the browser. It can diagnose supported MP4/MOV container problems, attempt applicable recovery paths, check output structure and sampled decoding, and export a separate recovered copy. In the tested workflow, the selected video is processed in browser-origin storage rather than uploaded to a remote repair server.

Unspool does **not** currently use an AI model. It does not enhance image quality, upscale, sharpen, denoise, deblur, interpolate frames or generate replacement footage. The explanatory pages about AI video repair searches make this distinction explicit.

Recovery is conditional: browser storage, available memory, codec support and the damage to the source file all matter. There is no service-imposed daily or monthly repair quota, but no claim of unlimited file size or universal recovery is made.

## Repository layout

- `website/build_site.py` — static page generator, metadata, structured data and sitemap.
- `website/repair/` — browser repair application, including its UI, worker and WebAssembly runtime.
- `website/assets/` — site styling, brand assets and social preview image.
- `scripts/test_site_output.py` — generated-page, metadata, routing and asset regression checks.
- `brand/` — source Unspool logo assets.

## Product and engineering principles

- Preserve the original recording; export recovered output separately.
- Describe diagnosis, recovery methods, reference requirements and verification limits accurately.
- Never promise universal recovery, a guaranteed success rate or unsupported device coverage.
- Keep the core browser repair workflow free.
- Preserve bounded storage/memory behavior, cleanup and safe failure handling.

See [AGENTS.md](AGENTS.md) for repository-specific contribution and protected-code guidance.
