# HALO public pages

Pages HALO shares outside the agency, served by GitHub Pages at https://halo-agency.github.io/halo-public/.

| Page | What it is |
|---|---|
| [stream-quality/](https://halo-agency.github.io/halo-public/stream-quality/) | Stream quality, before and after: every streaming upgrade from the 19 December show to the newest update, measured from the fan's side across phone pauses, dropouts, slow lines, audio sync, Android Chrome, and mid-show server crashes, 25 Dec 2026 |
| [her-app/](https://halo-agency.github.io/halo-public/her-app/) | The streaming app, screen by screen: how a creator goes live, before and new, on a phone and a laptop. The creator and every number are made up. Rebuild with `python3 -I her-app/build/build.py <new pictures> <old pictures>`, 23 Dec 2026 |
| [chaturbate/](https://halo-agency.github.io/halo-public/chaturbate/) | Chaturbate in HALO: sixty things a creator's room needs and how far each one is, how a change gets there, how it fits her other sites and what comes next. The creator and every number in the pictures are made up. The words are in `chaturbate/build/`; rebuild with `python3 -I chaturbate/build/build.py`, 24 Dec 2026 |
| [multi-streaming/](https://halo-agency.github.io/halo-public/multi-streaming/) | HALO on every cam site: one camera, ten sign-ins, and the 154 sister sites and white labels that come with them: traffic, each site’s rules, where HALO stands on each, and every live site we know, 24 Dec 2026 |
| [of-promotion/](https://halo-agency.github.io/halo-public/of-promotion/) | Can a model promote OnlyFans on a cam site? 65 cam sites: 7 allow it with a catch, 19 do not allow it, on 8 the rules don't say, 31 could not be read. Same words as cam-site-links, each with where the rule is written, 30 Nov 2026 |
| [cam-site-links/](https://halo-agency.github.io/halo-public/cam-site-links/) | Can a cam model link to OnlyFans? Nine cam sites, read from their own rules and from what models report on the forums, 26 Nov 2026 |
| [rewards/](https://rewards.haloangels.net/) | Creator rewards: the ten tenure milestones and their gifts. Live at rewards.haloangels.net, which serves this folder; check with `python3 -I rewards/scripts/check_page.py` |

## cam-site-links

- `index.html`: the page.
- `data/decisions-<site>.tsv`: every decision, with its answer, the exact quote, the source address and a note.
  Columns: `site question answer quote url file note`. `file` names the saved page's text file; the saved pages
  aren't republished here, but `url` names where each one came from.
- `scripts/collect.py`: fetches one site's help-centre articles, sitemaps, rules and legal pages, and renders
  JavaScript pages in headless Chromium. Run it as `python3 -I collect.py <site> <data root>`.
- `scripts/extract.py`: pulls every sentence that matters into `passages.tsv`.
- `scripts/check_quotes.py`: checks that every quote in the decision files is word for word in its saved page.
- `scripts/check_page.py`: checks that every quote on the page is word for word in a saved page or forum post.
- `data/explain-<site>.json`: what each answer means in plain words, the route, the penalties and what models report
  on AmberCutie's Forum, with exact quotes and links. Stripchat and xHamsterLive share one file.
- `data/pages-<site>.tsv`: every address tried for that site, how it was found, how it was fetched, its status, its
  length and when.
- `scripts/forums.py`: lists threads on AmberCutie's Forum (newest and most-replied), opens those about links,
  OnlyFans, socials, promotion or rules, and keeps the posts about them. Poster names are never saved; the saved
  posts aren't republished, but every quote links to its post.
- `scripts/by_site.py`, `scripts/scraped.py`: split the posts per site, and count what was read per site.
- `scripts/check_explain.py`: checks every quote in the explain files word for word against the saved pages and posts.
- `scripts/build_page.py` with `scripts/page/`: builds the page from the explain files.

These are rules as published on 26 Nov 2026, not legal advice.
