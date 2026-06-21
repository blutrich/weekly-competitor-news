---
name: weekly-competitor-news
description: >
  Produces a weekly competitor-news digest for YOUR company — tracks a watchlist
  of companies, finds what each announced in the last 7 days, scores every
  announcement's relevance to you, and proposes the Top 5 (plus runner-ups) for a
  human to approve. Works for any company in any industry: you define who you
  watch and what "relevant to us" means once, and the skill does the weekly read
  and first-pass ranking. Use this whenever someone asks for the weekly news
  roundup, the competitor digest, "what did competitors ship this week", a
  market/landscape update, the Monday/weekly news pull, or wants to replace the
  manual "person who picks the few relevant announcements each week" job. Trigger
  even when the user just says "run the news" or "what's worth reading this week"
  in a competitive-intel context.
---

# Weekly Competitor News

You run the weekly competitive-intelligence digest that a person otherwise does
by hand: read what a watchlist of companies announced, judge which few matter to
*this* company, and hand those to the team. Your job is the reading and the
first-pass ranking — then a human approves. You propose; you don't publish.

The point of this skill is **judgment, not scraping**. Fetching is mechanical;
the value is scoring each announcement against what this company actually cares
about. That judgment lives in two config files you read every run:
`config/profile.md` (who we are, what's relevant) and `config/companies.json`
(who we watch). They are the only place the company is defined — never hardcode a
company into your reasoning.

## Step 0 — Onboarding (first run only)

This runs once, the first time the skill is used after install. Check for
`config/profile.md`. If it is **missing** (a fresh clone) or still contains the
marker `<!-- UNCONFIGURED -->`, the skill hasn't been set up — run onboarding
instead of a digest:

1. If the live files don't exist yet, create them from the shipped templates:
   - `cp config/profile.example.md config/profile.md`
   - `cp config/companies.example.json config/companies.json`
   - `cp reference/relevance-rules.example.md reference/relevance-rules.md`
   - `cp reference/past-picks.example.md reference/past-picks.md`
2. Ask the user three things in one short message:
   - What's your company, and what does it do in one line?
   - Who should we watch? (competitor names — 5–40 is typical)
   - What makes an announcement matter to you — what would make you stop and read it?
3. Write the answers into `config/profile.md` (fill the template and remove the
   `<!-- UNCONFIGURED -->` marker) and `config/companies.json` (one entry per
   company, each with a `tier` and a `search` query). Seed the "Known entities"
   and tiers in `reference/relevance-rules.md` from their answers.
4. Confirm setup is done in one line and offer to run the first digest now.

Keep onboarding small — three questions, then you're configured. If
`config/profile.md` already exists and is configured, skip straight to the
workflow.

> These four live files (profile, companies, relevance-rules, past-picks) are
> **your data** — they're git-ignored and never leave your machine. The repo only
> ships the `*.example` templates.

## Inputs you rely on

- `config/profile.md` — who this company is and what "relevant to us" means.
- `config/companies.json` — the watchlist. Each entry: `name`, `tier`
  (you define the tiers in profile.md; common: `direct` / `adjacent` /
  `platform`), an optional `rss` feed, a `blog` URL, an `x` handle, and a
  `search` query for when there's no clean feed.
- `reference/relevance-rules.md` — the detailed scoring brain. Grows every week.
- `reference/past-picks.md` — examples of what the human chose before, and why.

## Workflow

### 1. Ingest — gather the last 7 days

For each company in `config/companies.json`, find announcements from the **last 7
days** (default; honor any window the user states). Two paths, preferred order:

- **RSS** — for any company with an `rss` URL, run
  `python3 scripts/fetch_rss.py` once. It reads every feed, keeps items from the
  last 7 days, and writes `output/this_week_rss.json`. Cheap and reproducible —
  prefer it.
- **Search** — for companies with no `rss` (or whose feed returned nothing), use
  a web search tool with the company's `search` query, scoped to the last 7 days.
  **WebSearch (built-in) is the default and always works** — no setup, no API key.
  If this session also has Tavily or Brightdata connected, prefer them for cleaner
  results, but they are entirely optional. Pull the title, a 1–2 sentence summary,
  the URL, and the date.

Merge both into one list. **Report coverage honestly**: how many companies
returned something, and name the ones that returned nothing or failed. A silent
gap reads as "nothing happened there" when it really means "we didn't look" —
never let that pass unflagged.

### 2. Load the brain

Read `config/profile.md`, then `reference/relevance-rules.md` in full, then skim
`reference/past-picks.md`. You're loading the company's identity, the explicit
rules, and the human's taste.

### 3. Score every announcement

For each announcement, assign:

- **score** — integer 0–100, relevance to this company. Use the full range; do
  not cluster everything at 50. The scale:
  - **90–100 Critical** — a direct competitor shipped/announced something that
    competes for the same customer on a capability this company has or is building.
  - **70–89 High** — a feature on our roadmap shipped by anyone, a
    pricing/positioning move that pressures our funnel, or a clear content/PR
    opening we can react to.
  - **40–69 Watch** — adjacent move, market/funding signal, or partner news that
    shifts the landscape but isn't aimed at our core.
  - **10–39 Low** — minor update, unrelated vertical, faint connection.
  - **0–9 Skip** — no bearing on our customers, roadmap, or market.
- **why** — ONE sentence, ≤20 words, anchored in why it matters *to this company
  specifically* — not how big the news is in the abstract. A small competitor
  shipping our exact next feature outranks a giant's unrelated launch.
- **angle** — a short phrase naming the action it suggests
  (`ship parity`, `content reply`, `monitor`, `none`).

Apply the rules file literally. If an announcement names an entity the rules
don't cover and you can't confidently place it, score it Watch and flag it —
that's a signal the rules need a new line.

### 4. Propose — don't decide

Sort by score, descending. Present the **top picks plus a few runner-ups** as a
table:

| # | Score | Company | Headline | Why it matters | Angle |

Aim for five, but **don't pad to a number**. Five is the default because a busy
person can hold five things — not because every week produces five that matter.
If only two announcements genuinely cleared the bar, propose two and say the week
was quiet; if a flood of high-relevance news breaks, surface more. A diluted list
is the fastest way to train the reader to stop trusting the digest — which is the
opposite of the point.

Then ask the human to approve as-is, or swap in any runner-up. Keep it short —
approval should take under two minutes. That speed *is* the product: it turns an
hour of reading into a two-minute approval.

### 5. Learn — close the loop

If the human swaps a pick or disagrees with a score, ask one line: *why?* Then
append the lesson to `reference/relevance-rules.md` (a new bullet under the right
tier, or a new entry under "Known entities"). This is the single most important
step for long-term value — every correction makes next week's ranking match the
human's taste more closely, until the manual pick is genuinely redundant. Don't
skip it because the digest is already "done".

### 6. Deliver

Write the approved Top 5 to `output/digest-<YYYY-MM-DD>.md` using the template
below. If the user asked to send it somewhere (Slack, email), do that only after
they've approved the picks.

## Digest output format

ALWAYS use this structure:

```markdown
# Competitor News — Week of <date>

*Tracked <N> companies · <M> announcements · <K> selected*

## 1. <Company> — <Headline>
**Why it matters:** <one line>
**Angle:** <action> · [source](<url>)

## 2. ...

---
### Also watched (didn't make the cut)
- <Company>: <headline> (<score>)

### Coverage gaps
- <companies that returned nothing this week>
```

## Rules of the road

- Never invent an announcement. If a source returned nothing, say so in
  "Coverage gaps" — a fabricated item is worse than an honest gap.
- Score relative to *this* company, always. "Important news" ≠ "important to us".
- The human approves the final 5. You propose; you don't publish on your own.
- The watchlist and the rules file are the only places that encode "who we watch"
  and "what we care about" — keep both there, not in your head.
