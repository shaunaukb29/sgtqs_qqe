# Unspool SEO implementation pack

This pack contains completed page copy, metadata, keyword ownership, internal-link architecture, E-E-A-T content standards, and technical SEO specifications for Unspool.

## What this is

This is the Unspool SEO/content implementation pack. It contains publish-ready draft copy, page metadata, keyword ownership, internal-link architecture, editorial standards and technical SEO templates. Integrate the materials into the marketing website without changing the repair application.

## What it is not

This pack is a set of content and implementation source materials. It does not, by itself, mean that the website HTML has been integrated, deployed, crawled or indexed. The confirmed production hostname is `https://unspoolai.vercel.app`; use it for canonical URLs, sitemap URLs, Open Graph URLs and absolute structured-data URLs.

## File map

- `pages/homepage.md` — main commercial landing page copy.\n- `pages/ai-video-repair.md` — broad AI video repair explainer.
- `pages/ai-corrupted-video-repair.md` — corrupted MP4/MOV and file-recovery intent.
- `pages/free-ai-video-repair-online.md` — free-tool, credits, limits and online-processing intent.
- `pages/how-it-works.md` — technical product explanation.
- `pages/compatibility.md` — tested containers, codecs and recovery methods.
- `pages/recovery-evidence.md` — selected benchmark and device evidence.
- `pages/about.md` — project ownership, testing process and editorial accountability.
- `guides/*.md` — four problem-specific guides.
- `strategy/KEYWORD-OWNERSHIP.md` — intent clusters and page assignment.
- `strategy/INTERNAL-LINKING.md` — internal link plan.
- `strategy/COMPETITIVE-POSITIONING.md` — current competitor observations and positioning.
- `strategy/EEAT-AND-EDITORIAL-STANDARDS.md` — visible trust and expertise signals.
- `technical/TECHNICAL-SEO-SPEC.md` — crawl/index, metadata, schema and launch QA.
- `technical/JSON-LD-TEMPLATES.json` — domain-neutral schema templates with a `SITE_URL` token.

## Integration rules

1. Keep the current real repair workflow as the homepage's primary product experience. Do not replace it with a mock uploader or a new iframe unless the existing architecture already uses that approach.
2. Preserve all existing application code and assets. Only the marketing copy, page metadata, navigation, structured data and SEO plumbing should change.
3. Use `https://unspoolai.vercel.app` as the production domain for canonicals, sitemap URLs, Open Graph URLs and JSON-LD URLs. Do not ship the literal `SITE_URL` token or the obsolete `sgtqs-qqe.vercel.app` host as a canonical.
4. Keep the app-only route non-indexable only if it duplicates the homepage and has no independent search value. Never noindex the actual homepage/tool experience.
5. Do not make AI/ML claims: the repair engine is deterministic and contains no machine-learning model, neural network or LLM.
6. Maintain the distinction between sampled browser verification and full-file validation.
7. Publish the guides only when they are rendered as accessible, crawlable HTML and linked from the homepage/navigation or relevant pages.

## Content date

Prepared 28 December 2026 using the latest supplied technical evidence report and current public competitor pages. Dates in test records refer to their own test logs, not this content preparation date.
