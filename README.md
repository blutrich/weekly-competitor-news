# weekly-competitor-news

A Claude skill that replaces the weekly "someone reads what every competitor
announced and picks the few that matter" job — for **any company, any industry**.

You define who you watch and what "relevant to us" means once. Each week the
skill reads the last 7 days across your watchlist, scores every announcement
0–100 for relevance to *you*, and proposes a **Top 5 (+ runner-ups)** for a human
to approve in about two minutes. When you swap a pick, it learns — the lesson is
written back into its rules file, so next week's ranking matches your taste more
closely.

> It **proposes; it never publishes.** A human always approves the final list.

## Why it's a skill, not a script

The fetching is mechanical. The value is judgment — scoring each item against
what your company actually cares about — and that judgment **compounds**. Every
approval or swap edits `reference/relevance-rules.md`, so the skill gets sharper
every week instead of staying frozen in code.

## Install

Clone straight into your Claude skills directory:

```bash
git clone https://github.com/blutrich/weekly-competitor-news.git \
  ~/.claude/skills/weekly-competitor-news
```

…or run the installer (does the same thing, and won't clobber an existing copy):

```bash
curl -fsSL https://raw.githubusercontent.com/blutrich/weekly-competitor-news/main/install.sh | bash
```

That's it — Claude Code picks the skill up automatically. **No API keys, no paid
services.** Ingest uses Claude's built-in WebSearch by default; if you have Tavily
or Brightdata connected they're used automatically, but they're optional. The RSS
path needs only Python 3 (standard library).

## Setup (first run)

Just ask Claude to **"run the weekly competitor news"**. The first time, it sees
the skill is unconfigured and asks you three questions:

1. What's your company, and what does it do in one line?
2. Who should we watch? (competitor names — 5–40 is typical)
3. What makes an announcement matter to you?

It writes your answers into `config/profile.md` and `config/companies.json`, then
offers to run the first digest. You can also edit those two files by hand — see
the [`examples/`](examples/) folder for a fully worked setup (a real AI-app-builder
company with a 30-company watchlist).

## Weekly use

> "run the weekly competitor news" · "what did competitors ship this week?" ·
> "the Monday news pull"

Claude ingests the week (RSS where you've added feeds, web search otherwise),
scores everything, and hands you a table:

| # | Score | Company | Headline | Why it matters | Angle |
|---|-------|---------|----------|----------------|-------|

Approve it, or say "swap in the runner-up because …" — and that *because* becomes
a permanent rule.

## What's in the box

```
weekly-competitor-news/
├── SKILL.md                          # the workflow Claude follows
├── config/
│   ├── profile.example.md            # template → becomes your config/profile.md
│   └── companies.example.json        # template → becomes your config/companies.json
├── reference/
│   ├── relevance-rules.example.md    # the scoring brain template — grows every week
│   └── past-picks.example.md         # calibration template
├── scripts/fetch_rss.py              # stdlib RSS ingest, honest coverage report
├── examples/                         # a realistic filled-in setup to learn from
└── output/                           # weekly digests land here (git-ignored)
```

On first run, onboarding copies each `*.example` to its live counterpart
(`config/profile.md`, `config/companies.json`, `reference/relevance-rules.md`,
`reference/past-picks.md`) and fills them in from your answers. **Those live files
are your data — they're git-ignored and never pushed.** The repo only ever ships
the templates.

## Making it cheaper over time

Out of the box, ingest runs on web search. Add a real `rss` feed URL to any
company in `config/companies.json` and that company gets pulled by the fast,
free, reproducible script path instead. Fill them in as you find them.

## License

MIT — see [LICENSE](LICENSE).
