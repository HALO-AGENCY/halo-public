# Brief: read one cam site's own rules and decide what a performer may do to send fans to her OnlyFans

This is the brief each Opus reader got on 26 Nov 2026, one reader per site. Folder paths are shortened to the
`data/` and `decisions/` folders, and the background is cut to what a reader needed.

## Why

HALO is a talent agency for cam performers. The question: can a performer link straight to OnlyFans, must she go
through Instagram, or must she use a link page of her own? An earlier pass got Chaturbate wrong: it never read the
help centre, and it called OnlyFans links banned when they're allowed in the bio. This time a script, not a model,
collected the data. You are the Opus that reads it and decides.

## Your data (read only this)

`data/<site>/`:
- `passages.tsv`: every sentence on the site's saved pages that mentions links, socials, other sites, promotion,
  advertising, penalties and the like. Columns: pid, pages (how many pages carry it), file, url, sentence.
  **Read every row.** Don't just keyword-search it: the point is that nothing is missed.
- `pages.tsv`: every saved page (file, url, how it was fetched, size, first line).
- `text/<file>.txt`: the full text of each page. Open the terms, the model or broadcaster agreement, the rules or
  community guidelines, and any page whose passages matter. Read the surrounding paragraph before you decide.
- `manifest.tsv`: every address tried, with its HTTP status (404s and errors included).

Stay blind: don't open HALO's earlier answers or the earlier research passes (those are what you're checking). Don't
use the web: every answer must trace to a saved page. If the data lacks something, say so.

## Decide these, for a performer ("her") on this site

Grid (answer each `yes`, `limits`, `no` or `silent`):
- `onlyfans`: a link to her OnlyFans, or naming it, anywhere on the site. Say where: bio or profile, chat, on stream, room subject, private messages.
- `social`: links to her Instagram, X, TikTok or other social accounts.
- `linkPage`: a link-in-bio page (Linktree, Beacons, AllMyLinks and the like).
- `ownSite`: a link to her own website.
- `elsewhere`: streaming on other sites.

Ways round a "no" (same four answers; a sentence or `silent`):
- `indirect`: does any rule address a social or link page that itself leads to a paid site?
- `verbal`: saying another site's name on stream or in chat.
- `onscreen`: text, images, QR codes, logos or watermarks on her stream.
- `subject`: the room subject, topic or title.
- `pm`: private messages to viewers.
- `name`: a username or display name that carries another brand.
- `offsitePay`: taking payment or selling content off the site.
- `exclusive`: an exclusive programme that forbids other platforms.
- `penalty`: what happens if she breaks these rules (warnings, fines with amounts, suspension, termination).
- `route`: the best path from this site to her OnlyFans **that its rules allow**, built only from your other answers. Use `answer=route`, and put the path in `note`, e.g. "bio → Instagram → link page → OnlyFans".

Rules for an answer:
- `no` needs a sentence that bans it: by name, or under a general rule that plainly covers it (say which in `note`).
- `limits` means allowed with a condition. Give the condition.
- `silent` means nothing in the data addresses it. Never write `no` because you found no permission.
- Where pages disagree (an older agreement against a newer help page), give both rows and say which is newer, if the data shows it.
- Inference is allowed only when labelled: start `note` with "our reading:".

## Output

Write `decisions/<site>.tsv`, tab-separated, header exactly: `site	question	answer	quote	url	file	note`.
- At least one row per question above. Add a row for each further quote that matters.
- `quote`: copied **exactly** from `text/<file>.txt`, 15 to 400 characters, one contiguous run. A script checks
  each one word for word, and a miss counts against you. For `silent`, leave quote, url and file empty.
- `note`: one plain sentence.

Then return at most 8 lines: how many rows you wrote for each answer value, your one-line answer to "can she link
straight to OnlyFans here", and any saved page that looked broken or empty but matters (for example a terms page that
saved only a menu).
