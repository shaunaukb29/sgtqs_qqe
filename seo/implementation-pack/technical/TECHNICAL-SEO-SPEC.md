# Unspool technical SEO specification

## 1. Production hostname and canonicals

The SEO project currently records `https://sgtqs-qqe.vercel.app` as a temporary Vercel hostname. The final production hostname has not been confirmed.

- Configure one final `SITE_URL` at build time.
- Every indexable HTML page must have one absolute self-referencing canonical on that final host.
- Do not emit placeholder canonicals, `example.com` or URLs from unrelated development environments.
- Redirect non-canonical host variants only after the final domain is selected and verified.
- Do not switch canonical hosts simply because a preview hostname is available.

## 2. Indexable URLs

Initial target set:

1. `/`
2. `/how-it-works/`
3. `/compatibility/`
4. `/recovery-evidence/`
5. `/about/`
6. `/guides/moov-atom-not-found/`
7. `/guides/recording-interrupted/`
8. `/guides/reference-video-for-repair/`
9. `/guides/fragmented-mp4-repair/`

Only publish routes that return HTTP 200, have substantive unique HTML and are internally linked. If a proposed route isn't implemented, omit it from navigation and sitemap rather than publishing a thin placeholder.

## 3. App-only route

If the application has a separate route that duplicates the homepage's app experience and does not provide distinct search content, it may use `noindex,follow` and stay out of the sitemap. Do not apply this to the homepage or to any route whose indexing decision has not been checked against the rendered page.

## 4. Robots and sitemap

- `robots.txt` should allow Googlebot to fetch HTML, CSS, JS, images and WASM needed to render the public site.
- Include one sitemap location using the final production domain.
- Sitemap should include only canonical, indexable, HTTP 200 HTML pages.
- Exclude preview URLs, duplicate app shells, 404s and noindex legal/utility routes.
- `lastmod` should represent a meaningful content change/review, not the build timestamp on every deployment.
- For a small site, internal linking matters at least as much as sitemap presence.

## 5. Rendered HTML and links

- Main content, page titles, H1s, guide text and anchor links should be present in crawlable HTML at initial response or reliable rendering.
- Use ordinary anchor links with `href` values; do not rely only on JS click handlers for navigation.
- The repair application can remain an interactive browser app, but its existence must not hide the main explanatory homepage content from crawlers.
- Give any iframe a descriptive `title` if the existing app architecture uses one.

## 6. Metadata templates

- One unique `<title>` per page.
- One useful meta description per page; do not repeat the same sitewide description.
- One descriptive H1 per page.
- Use Open Graph title, description and image that match the visible page.
- Use a final-domain absolute `og:url`.
- Provide real alt text for informative images; decorative diagrams can use empty alt text.
- Avoid date churn and repetitive exact-match headings.

## 7. Structured data

Use only markup that matches visible page content:

- `Organization` and `WebSite` on the homepage/site-wide entity definition.
- `WebPage` on standard pages.
- `Article` or `TechArticle` on substantive guides where publisher/date/description are present.
- `BreadcrumbList` on interior pages.

Do not add invented ratings, reviews, price comparisons, awards, employee credentials, invented external `sameAs` references, or AI-related application properties. Do not assume FAQ structured data will generate a rich result; focus on visible useful questions and answers.

## 8. Browser-processing claims and headers

Preserve the app's required COOP/COEP, CSP, WASM MIME, worker and cross-origin-isolation headers. Do not weaken security headers for SEO. Verify the actual live responses after domain configuration; source config alone does not prove production headers.

## 9. Performance and user experience

- Keep marketing CSS/JS lightweight and avoid blocking app startup.
- Use appropriately sized WebP/AVIF images and width/height to limit layout shift.
- Lazy-load below-the-fold editorial images; do not lazy-load the primary product workspace if it delays the core action excessively.
- Keep mobile navigation and file selection usable.
- No horizontal overflow at common mobile widths.
- Make headings, links, focus states and color contrast accessible.

## 10. Release QA

Before launch, test:

- All nine intended URLs return 200 and correct canonical.
- Unique title, meta description and one H1 per page.
- No accidental noindex on primary pages.
- All internal links and fragments resolve.
- Sitemap URLs match canonical routes and return 200.
- Robots does not block rendering resources.
- JSON-LD parses and matches visible content.
- Mobile rendering, keyboard navigation and browser console.
- Homepage app still works; repair engine and workflow files unchanged.
- Privacy claim: confirm no video payload leaves the browser in a production network capture.
- COOP/COEP, CSP, WASM MIME and worker headers still work in production.
- No unrelated project or development-environment links or canonical references.

## Google references

- Search Essentials: https://developers.google.com/search/docs/essentials
- Helpful, reliable, people-first content: https://developers.google.com/search/docs/fundamentals/creating-helpful-content
- JavaScript SEO basics: https://developers.google.com/search/docs/crawling-indexing/javascript/javascript-seo-basics
- Sitemap overview: https://developers.google.com/search/docs/crawling-indexing/sitemaps/overview
- Crawling and indexing FAQ: https://developers.google.com/search/help/crawling-index-faq
