# Unspool technical SEO specification

## 1. Production hostname and canonicals

The confirmed production hostname is `https://unspoolai.vercel.app`.

- Configure one `SITE_URL=https://unspoolai.vercel.app` at build time.
- Every indexable HTML page must have one absolute self-referencing canonical on this host.
- Do not emit placeholder canonicals, preview-host canonicals or URLs from unrelated environments.
- Redirect non-canonical host variants only after verifying the production routing configuration.

## 2. Indexable URL set

Publish only routes that return HTTP 200, contain substantive unique HTML and are internally linked:

1. `/`
2. `/how-it-works/`
3. `/compatibility/`
4. `/recovery-evidence/`
5. `/about/`
6. `/guides/moov-atom-not-found/`
7. `/guides/recording-interrupted/`
8. `/guides/reference-video-for-repair/`
9. `/guides/fragmented-mp4-repair/`
10. `/ai-video-repair/`
11. `/ai-corrupted-video-repair/`
12. `/free-ai-video-repair-online/`

The three AI-intent pages are secondary educational acquisition pages. They must not claim or imply that Unspool uses AI, enhances picture quality, upscales, sharpens, denoises, deblurs, interpolates frames or generates replacement footage. If a page is not implemented with useful visible content, omit it from navigation and sitemap until it is ready.

## 3. App-only routes

If a separate route duplicates the homepage app experience without distinct search value, it may use `noindex,follow` and stay out of the sitemap. Do not apply noindex to the homepage or any route without checking its rendered content and indexing purpose.

## 4. Robots and sitemap

- `robots.txt` must allow Googlebot to fetch HTML, CSS, JS, images and WASM needed to render the public site.
- Publish one sitemap at `https://unspoolai.vercel.app/sitemap.xml`.
- Include only canonical, indexable, HTTP 200 HTML pages from the approved URL set.
- Exclude preview URLs, duplicate app shells, 404s and noindex legal/utility routes.
- Use meaningful `lastmod` values only when page content materially changes; do not refresh dates on every deployment.
- Ensure sitemap URLs exactly match canonical URLs, including trailing-slash policy.

## 5. Rendered HTML and links

- Page title, meta description, H1, primary copy and internal links should be present in crawlable HTML at initial response or reliable rendering.
- Use ordinary anchor links with `href`; do not rely only on JavaScript click handlers for navigation.
- The interactive repair app must not hide the explanatory homepage content from crawlers.
- Give any iframe a descriptive `title` if the existing architecture uses one.

## 6. Metadata

- One unique, descriptive `<title>` per page.
- One accurate meta description per page; avoid boilerplate repetition.
- One clear H1 matching the page's actual intent.
- Open Graph title, description and image must match visible content; `og:url` must use the production host.
- Use useful alt text for informative images; decorative images should have empty alt text.
- Avoid keyword stuffing, repetitive exact-match headings and artificial publication-date changes.

## 7. Structured data

Use only schema matching visible page content:
- `Organization` and `WebSite` for the site entity.
- `WebPage` for standard pages.
- `Article` or `TechArticle` for substantive guides with accurate author/publisher/date fields.
- `BreadcrumbList` for interior pages.

Do not add invented ratings, reviews, awards, credentials, `sameAs` references or AI application properties. Do not depend on FAQ schema for rich results; write useful visible answers.

## 8. Product-claim accuracy

- Describe Unspool as browser-based MP4/MOV structural repair and recovery.
- Do not call it an AI tool or video enhancer.
- Do not promise every file can be repaired, claim recovery of media data that is absent, or promise unlimited file size.
- Say "no service-imposed daily/monthly repair quota" rather than "unlimited file size".
- Describe WebCodecs checks as sampled decoding, not full-file validation.
- Keep local-processing claims aligned with production network-capture evidence.

## 9. Security, performance and accessibility

- Preserve required COOP/COEP, CSP, WASM MIME, worker and cross-origin-isolation headers; do not weaken security for SEO.
- Keep marketing CSS/JS lightweight and avoid blocking app startup.
- Use appropriately sized WebP/AVIF images and dimensions to reduce layout shift.
- Lazy-load below-the-fold editorial images; ensure the primary repair action remains fast.
- Test mobile navigation, file selection, keyboard focus, contrast and horizontal overflow.

## 10. Release QA

Before launch, verify:
- All 12 intended URLs return 200 and self-canonicalise to the production host.
- Unique title, description and one H1 on every route.
- No accidental noindex on intended pages.
- All internal links and fragments resolve.
- Sitemap URLs match canonical routes and return 200.
- Robots does not block rendering resources.
- JSON-LD parses and matches visible content.
- Mobile rendering, keyboard navigation and browser console are clean.
- Homepage repair workflow still works; engine files remain unchanged.
- Production network capture confirms no video payload leaves the browser.
- COOP/COEP, CSP, WASM MIME and worker headers work in production.
- No unrelated project, preview-host or development-environment references remain.

## Google references

- Search Essentials: https://developers.google.com/search/docs/essentials
- Helpful, reliable, people-first content: https://developers.google.com/search/docs/fundamentals/creating-helpful-content
- JavaScript SEO basics: https://developers.google.com/search/docs/crawling-indexing/javascript/javascript-seo-basics
- Sitemap overview: https://developers.google.com/search/docs/crawling-indexing/sitemaps/overview
