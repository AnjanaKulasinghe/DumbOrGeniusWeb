# SEO remediation report

## Findings and root causes

- The homepage had no `rel="canonical"`, so query variants such as AppAgg referral and UTM URLs had no user-selected canonical signal.
- The homepage Open Graph URL lacked the preferred trailing slash.
- Header links on policy pages linked to `index.html`, exposing an alternate homepage path rather than linking to `/`.
- There was no repository `robots.txt` or XML sitemap.
- The four standalone policy pages did not declare their own canonicals. Without them, each page relied on Google's URL selection.
- No structured data was present; none was added because this static promotional site has no clear structured data requirement.
- This repository contains no hosting redirect configuration. GitHub Pages HTTPS enforcement is a Pages setting, and its live status could not be verified from this environment.

## Changes

- Added one absolute canonical to each HTML page. The homepage canonical is `https://dog.koungasolutions.co.nz/`; query parameters remain available to analytics because the page does not redirect or remove them.
- Matched each page's Open Graph URL to its canonical.
- Updated policy-page navigation to link to the root homepage and its root-section anchors.
- Added a crawlable `robots.txt` and a sitemap containing the homepage and each independent policy page.
- Added `scripts/check_seo.py` as a dependency-free static regression check.

No design, page copy, animations, interactions, or responsive styles were changed.

## Verification

Local regression check, run before deployment:

```sh
python3 scripts/check_seo.py
git diff --check
```

Both passed. The script verifies one absolute canonical per HTML page, canonical/Open Graph consistency, absence of `index.html` navigation links, sitemap membership, crawl directives, and that independent pages remain self-canonical.

## Deployment

- Pushed branch: `main` → `origin/main`
- Deployment commit: `3b5c905ee4b2c9d8f6692e8a1a2c8d9e810d37c7` (`Add canonical SEO signals and sitemap`)
- Deployment provider: existing GitHub Pages hosting for `dog.koungasolutions.co.nz`
- Live checks performed: 30 November 2026 (Pacific/Auckland)

## Live verification results

All requested public HTTP checks passed after the push:

- `https://dog.koungasolutions.co.nz/` returned HTTP 200, with exactly one absolute canonical and one Open Graph URL, both `https://dog.koungasolutions.co.nz/`.
- The original AppAgg URL returned HTTP 200. Its exact `from`, `utm_campaign`, `utm_medium`, and `utm_source` values remained in the final request URL; the response declared the clean root canonical and matching Open Graph URL.
- `/index.html` returned HTTP 200 and declared the root homepage canonical.
- `age-suitability.html`, `child-safety.html`, `privacy.html`, and `terms.html` each returned HTTP 200 and had exactly one self-referencing canonical and matching Open Graph URL.
- Both `/sitemap.xml` and `/robots.txt` returned HTTP 200. The sitemap contained exactly the five canonical pages. Robots allowed crawling and referenced `https://dog.koungasolutions.co.nz/sitemap.xml`.
- HTTP requests for `/`, `/index.html`, and the AppAgg tagged URL each returned one 301 to the same HTTPS URL, followed by HTTP 200. The referral query survived the HTTP redirect. No loops or multi-hop redirect chains were observed.
- Checked 59 same-origin navigation links and fragment targets across the five HTML pages; all resolved successfully.

Visual and functional regression review: the commit changed no CSS or JavaScript files. HTML changes are limited to head metadata and home-navigation destinations; all checked internal destinations and fragments resolve on the live site. No design, copy, animation, interaction, or responsive-style changes were made.

## Outstanding limitations and follow-up

- The live responses and query retention were verified, but this static site contains no analytics event implementation. These checks confirm that tracking parameters remain available in the landing URL; they do not independently confirm ingestion by an external analytics service.
- Search Console's recrawl and index-selection outcome cannot be confirmed from the website deployment. Inspect the live homepage in Search Console and allow recrawling before expecting its duplicate and HTTP-redirect reports to update.
- To repeat the live redirect checks manually:

```sh
curl -sSIL --max-redirs 10 'http://dog.koungasolutions.co.nz/'
curl -sSIL --max-redirs 10 'http://dog.koungasolutions.co.nz/index.html'
curl -sSIL --max-redirs 10 'http://dog.koungasolutions.co.nz/?from=AppAgg.com&utm_campaign=AppAgg.com&utm_medium=referral&utm_source=AppAgg.com'
curl -sSI 'https://dog.koungasolutions.co.nz/'
curl -sSI 'https://dog.koungasolutions.co.nz/robots.txt'
curl -sSI 'https://dog.koungasolutions.co.nz/sitemap.xml'
python3 scripts/check_seo.py
```
