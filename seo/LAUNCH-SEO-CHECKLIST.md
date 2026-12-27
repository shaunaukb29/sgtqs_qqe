# Unspool SEO launch and quality checklist

## Verified in the repository

- [x] Production hostname and canonical base are set to https://unspoolai.vercel.app.
- [x] Homepage contains the real browser repair interface, not a mock uploader.
- [x] Twelve indexable routes are generated as static HTML.
- [x] Each page has a unique title, description, canonical and one H1.
- [x] The repair-only /repair/ route is noindex, follow and excluded from the sitemap.
- [x] Sitemap and robots.txt are generated from the intended routes.
- [x] Internal links and fragment anchors are checked.
- [x] Organization, SoftwareApplication, Article and BreadcrumbList structured data are generated from visible page content.
- [x] Article pages show truthful Unspool project attribution and a substantive-review date.
- [x] Evidence page links to test scripts, public fixture sources and corpus provenance.
- [x] Automated tests reject thin indexable pages across all twelve routes.
- [x] Browser smoke test checks the homepage app, cross-origin isolation, SharedArrayBuffer and responsive overflow.
- [x] CI passed for the repository page/content checks and browser smoke test on commit f72124a9434d6349f84b2b2b7e903655c1a83f33. A newer run is checking the latest trust/content updates.

## Still required before public launch or search submission

- [ ] Fast-forward the local Antigravity workspace to the latest main commit.
- [ ] Deploy the approved main commit to the Vercel project using the confirmed project root/build settings.
- [ ] Verify all 12 production URLs return HTTP 200 and match the canonical hostname.
- [ ] Verify production COOP/COEP, CSP, WASM MIME, iframe, OPFS and worker behavior.
- [ ] Repeat production network capture to confirm the selected video payload is not sent to a remote repair server.
- [ ] Test at least one successful media recovery and one safe failure against the currently deployed build, using the documented fixtures and a preserved original.
- [ ] Check mobile file selection and actual recovery usability, not just layout.
- [ ] Verify Search Console ownership and submit the production sitemap once deployment is confirmed.
- [ ] Use URL Inspection to check the homepage and priority pages; monitor indexing and crawl data over time.

Do not claim pages are indexed or ranking until verified in Search Console. Do not repeatedly change sitemap lastmod or titles to provoke crawling.
