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

Run:

```sh
python3 scripts/check_seo.py
```

The check verifies one absolute canonical per HTML page, canonical/Open Graph consistency, absence of `index.html` navigation links, sitemap membership, crawl directives, and that independent pages remain self-canonical.

Live HTTP checks could not be completed in this environment: DNS resolution for `dog.koungasolutions.co.nz` failed. The repository's README instructs the maintainer to enable GitHub Pages **Enforce HTTPS**, but the live Pages setting and redirect behavior need post-deployment confirmation.

## Post-deployment validation

1. Confirm in GitHub **Settings → Pages** that **Enforce HTTPS** is enabled.
2. Run `curl -sSIL http://dog.koungasolutions.co.nz/` and confirm a permanent redirect (301 or 308) to `https://dog.koungasolutions.co.nz/`.
3. Fetch `https://dog.koungasolutions.co.nz/`, `https://dog.koungasolutions.co.nz/index.html`, and a homepage URL with UTM/referral parameters. Confirm the response serves normally and each HTML response has exactly one canonical to `https://dog.koungasolutions.co.nz/`; confirm analytics still receives query parameters.
4. Fetch each policy page and confirm its canonical remains its own `.html` URL.
5. Confirm `https://dog.koungasolutions.co.nz/robots.txt` and `/sitemap.xml` return 200, are not blocked by robots rules, and that every sitemap URL matches a canonical.
6. In Search Console, inspect the live URLs, then request indexing for the preferred homepage and sitemap. Allow recrawl before judging whether the duplicate and redirect reports clear.
