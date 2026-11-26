# HALO public pages

Pages HALO shares outside the agency, served by GitHub Pages at https://halo-agency.github.io/halo-public/.

| Page | What it is |
|---|---|
| [cam-site-links/](https://halo-agency.github.io/halo-public/cam-site-links/) | Can a cam model link to OnlyFans? Nine cam sites, read from their own rules on 26 Nov 2026 |

## cam-site-links

- `index.html`: the page.
- `data/decisions-<site>.tsv`: every decision, with its answer, the exact quote, the source address and a note.
  Columns: `site question answer quote url file note`. `file` names the saved page's text file; the saved pages
  aren't republished here, but `url` names where each one came from.
- `scripts/collect.py`: fetches one site's help-centre articles, sitemaps, rules and legal pages, and renders
  JavaScript pages in headless Chromium. Run it as `python3 -I collect.py <site> <data root>`.
- `scripts/extract.py`: pulls every sentence that matters into `passages.tsv`.
- `scripts/check_quotes.py`: checks that every quote in the decision files is word for word in its saved page.
- `scripts/check_page.py`: checks that every quote on the page is word for word in a saved page.
- `scripts/BRIEF-OPUS.md`: the brief each Opus reader followed.

These are rules as published on 26 Nov 2026, not legal advice.
