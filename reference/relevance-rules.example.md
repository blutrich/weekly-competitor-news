# What "relevant to us" means

Template the skill copies to reference/relevance-rules.md on first run. This is
the scoring brain — read it before ranking anything. It is meant to **grow every
week**: when the human swaps a pick or corrects a score, add a line here so next
week is sharper. The goal is for these rules to eventually match the human's
taste so well that the manual pick becomes redundant.

Read `config/profile.md` first — it says who this company is. These rules turn
that identity into concrete scoring guidance.

> The lines below are starting defaults. Replace the bracketed bits and add your
> own as you learn what the human actually picks.

## Critical (90–100)
- A **direct competitor** ships or announces a capability that competes for the
  same customer on something we have or are actively building.
- Anyone shipping the thing that is **our current frontier** — treat as a direct
  hit regardless of who ships it.
- A competitor's **major step-change** in the quality of the thing customers
  compare us on.

## High (70–89)
- A feature that is **on our roadmap**, shipped by anyone — we lose the
  "first/only" narrative and the team needs to know now.
- A **pricing or packaging move** that pressures our funnel.
- A **funding round, acquisition, or key hire** at a direct competitor that
  signals where they're heading.
- A clear **content or PR opening** — a competitor stumble, a viral debate, a
  comparison we can credibly enter.

## Watch (40–69)
- Adjacent tools shipping something notable but not aimed at our core.
- Incumbents/platforms adding capabilities in our direction — slower-moving but
  directional.
- Market signals: funding in the space, analyst reports, benchmark releases.

## Low / Skip (<40)
- Minor version bumps, bugfix releases, routine changelog noise.
- Unrelated verticals.
- Generic hype with no product behind it.

## Known entities
Add entries as the human teaches you who matters and why. Format:
`Entity — how to treat it.`

- <competitor> — <e.g. closest direct competitor; their shipping news skews High/Critical>
- <competitor> — <e.g. adjacent; default Watch unless they move toward our core>

## Scoring discipline
- Anchor every score in **why it matters to us**, not how big the news is. A
  small competitor shipping our exact next feature outranks a giant's unrelated
  launch.
- Use the full 0–100 range. If everything is a 50, the ranking is useless.
- When unsure and the entity isn't covered above, score Watch and flag it — that
  flag is the prompt to add a new line to this file.
