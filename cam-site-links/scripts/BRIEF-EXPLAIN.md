# Brief: explain each cam site's answers in plain English, and add what models report on the forums

## Why

HALO runs cam models and wants a public page to send to a business partner. The first version showed a grid of short
answers ("grey: training yes, terms no", "an unobtrusive mention", "profile only, and not leading to OnlyFans"). The agency owner,
today: "it's just not very much insight ... CamSoda says training yes terms no, what do they even mean ... MyFreeCams says
an unobtrusive mention ... more descriptions, more nuances, maybe looking on forums". The reader runs a model's
accounts. They are not a lawyer. They want to know what she can actually do, where, what the catch is, and what happens
in practice.

The grid answers below are settled: two Opus readings of every official page, and every quote is checked by script. Your
job is to **explain** them and to **add what models report**. You don't decide them again.

## Root

The research folder (call it ROOT). Read only inside ROOT.
Don't use the web.

- `decisions/<site>.tsv`: the rules decisions, each with the site's exact sentence, its url, its file and a note. Read every row.
- `data/<site>/text/<file>.txt`: the full text of each saved official page. Open it to read the paragraph around a
  quote, so your explanation says what the rule means in context (for example what MyFreeCams counts as "unobtrusive").
- `data/<site>/passages.tsv`: every relevant sentence on that site's pages (pid, pages, file, url, sentence).
- `forums/acf/by-site/<site>.tsv`: your site's posts from AmberCutie's Forum, the main English cam-model forum, newest
  first. They come from threads whose titles are about links, OnlyFans, socials, promotion or rules, plus the threads
  where site representatives post news. Each post names your site or sits on its board, and talks about links, socials,
  promotion or other sites. Columns: pid, board, thread_url, thread_title, post_date, post_url, sites (the sites a post
  names), role, text (lines joined by " / "; "[quote]" marks where an earlier post was quoted).
  `role` is the forum's badge for the poster: "Industry Representative (Chaturbate.com)" is the site's own staff; "Cam
  Model" and "Inactive Cam Model" are models; empty means a member or viewer. Read every row; for a long file, read it in
  chunks and keep reading until the end. All boards together are in `forums/acf/posts.tsv`; every title seen is in
  `forums/acf/threads.tsv`.
- `forums/web/pages.tsv` and `forums/web/text/<file>.txt`: a few third-party articles and guides, including Cam4's own
  support site (cam4support.com), a 2025 academic paper on cam-site moderation and a Vice article on Linktree banning
  sex workers (the paper didn't open). These are context, never a site's rule (cam4support.com counts as Cam4's own words).

## The settled grid

| Site | OnlyFans | Socials | Link page | Own site | Stream elsewhere |
|---|---|---|---|---|---|
| chaturbate | limits: bio Social Media section | limits: bio | limits: bio | limits: bio | yes |
| bongacams | limits: profile, after $100 withdrawn (help page; agreement doesn't list it) | limits: profile, after $100 | no | limits: profile | yes |
| camsoda | limits: grey, its University says cross-promote, its terms ban advertising | yes: profile fields | silent | silent | limits: not during a private show |
| stripchat / xhamsterlive | no | yes (not repeatedly) | yes: link-in-bio page by name | silent | limits |
| myfreecams | no | limits: an unobtrusive mention | silent | no | yes |
| cam4 | no, by name | limits: profile only, and not leading to OnlyFans | no, by name | limits: if it sells nothing | limits: may not move CAM4 fans or deals |
| livejasmin | no, by name | no | limits: only its own BeMyFan | no | limits |
| flirt4free | no | no | no | no | yes (VS Media's model FAQ) |

## Write, for each of your sites

`ROOT/explain/<site>.json`. Stripchat and xHamsterLive share one file, `stripchat.json`, with `"site": "stripchat"` and
`"name": "Stripchat and xHamsterLive"`. Read both `data/stripchat` and `data/xhamsterlive`, and say in `means` wherever
the two differ.

```json
{
  "site": "camsoda",
  "name": "CamSoda",
  "verdict": "One plain sentence: can she get fans to her OnlyFans from here, and how.",
  "cells": {
    "onlyfans":  {"answer": "limits", "label": "grey: course yes, terms no",
                  "means": "2 to 4 short sentences. What she can do, exactly where (bio, a profile field, chat, on stream, room subject, private messages), the catch, and what to do in practice.",
                  "rules": [{"quote": "exact sentence", "url": "https://...", "file": "text file name without .txt"}]},
    "social": {}, "linkPage": {}, "ownSite": {}, "elsewhere": {}
  },
  "route": {"steps": ["CamSoda profile: Instagram field", "her Instagram bio: link page", "link page: OnlyFans"],
            "why": "One sentence: why this route stays inside the rules.", "risk": "One sentence: what could still go wrong."},
  "never": ["short items: what gets her in trouble here"],
  "penalty": {"text": "plain sentence", "quote": "exact", "url": "https://...", "file": "..."},
  "practice": [{"point": "plain sentence of what models report", "quote": "exact words from the post",
                "source": "acf", "ref": "acf1234567", "url": "post_url", "date": "YYYY-MM-DD",
                "kind": "staff | first-hand | advice | hearsay"}],
  "contradictions": ["where two official pages disagree: which says what, and which is newer if the data shows it"],
  "unknowns": ["what couldn't be read or isn't said"],
  "flags": ["only if the data shows a settled answer is wrong: the quote and why"]
}
```

- `answer` must equal the grid's answer (yes, limits, no, silent). `label` is at most 7 words.
- `rules`: 1 to 3 of the deciding sentences per cell, copied exactly (15 to 300 characters) from `data/<site>/text/<file>.txt`.
  You may reuse a quote from `decisions/<site>.tsv`. For `silent`, leave `rules` empty and say in `means` what the
  rules do say nearby.
- `practice`: 0 to 8 items, the most useful first: what changed, what gets enforced, what she can get away with, and
  what got someone fined or banned. Use only posts about this site's rules or enforcement on links, OnlyFans, socials,
  promotion, streaming elsewhere or penalties. `staff` only when `role` says Industry Representative for this site.
  Something that happened to the poster is `first-hand`; a tip is `advice`; "I heard" is `hearsay`. Give the post's date. Say so in
  `point` when a post is from before 2024, because the rules may have changed since. If posts contradict the rules, say
  so plainly. For a web article, use `"source": "web"` and put the file name in `ref`.
- **No names:** never include a poster's name, a performer's name or a username. If a good quote contains one, pick
  another stretch of the post.
- Plain English: short sentences, no legal words, "she" for the model. Write for someone deciding what to put on her
  profile tonight. Don't pad: if the data has nothing for a field, leave it empty.

Then check your quotes, and fix every miss until it prints none:

`python3 -I ROOT/bin/check_explain.py ROOT ROOT/explain/<site>.json`

Return at most 8 lines: per site, the count of practice items by kind, any flag, and the check's last line.
