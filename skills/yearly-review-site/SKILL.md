---
name: yearly-review-site
description: Build a yearly review page for someone's own work year, as one self-contained HTML file (project list on the left, one project in the middle with summary, STAR and three Leadership Principles, commit and code review stats on the right, a small wins page, and a plain markdown copy for AI agents). Fires on "yearly review page", "annual review site", "year in review doc", "build my review app", "STAR project pages".
---

# yearly-review-site

Builds the layout and writing format of a personal yearly review. The skill holds the format only. Names, aliases, links, numbers and stories come from a data file the user supplies, and never live in this skill.

## Privacy rule (read first)

- This skill and everything in it must stay free of personal data: no real names, aliases, emails, team names, internal URLs, ticket or CR ids, or numbers from real work. The shipped sample is lorem ipsum, a made-up person ("Jane Doe") and `example.com` links.
- The user's real data goes in a data JSON kept outside this repo. Do not commit it, and do not paste it into this skill.
- Before committing any change to this skill, run `python3 scripts/check_clean.py` from the skill folder. It fails on emails, non-example URLs and internal host names.

## What it produces

One HTML file with three panes, light and dark themes, no network calls and no framework:

| Pane | Content |
|---|---|
| Left | Index: Start here, Small wins, then projects grouped by quarter, oldest first, each with an icon and months |
| Middle | One page per project: title, tags, summary box, STAR (four cards), three Leadership Principles each with a reason, collaborators, artifacts, Previous and Next |
| Right | Stats card for the selected project or month: code reviews merged, day streak, busiest day, lines changed, languages, activity calendar, and the code review links |

Extras: a "Using an AI agent?" card that copies a prompt or the whole review as markdown, keyboard arrows between projects, `#project-id` deep links.

## Steps

1. Ask the user for the data file path. If they have none, copy `assets/sample-data.json` outside the repo and fill it with them. Schema and writing rules: `references/data-schema.md` and `references/writing-rules.md`.
2. Build: `python3 scripts/build.py --data <their data.json> --out <output.html>`. Without a `commits` array the stats card shows generated placeholder commits, so say so, and offer to load real commit data in the same shape.
3. Open the HTML in the browser and look at it: every project, small wins, both themes, the agent card.
4. Nothing is uploaded or shared by this skill. Publishing the page (Artifactory or elsewhere) is a separate step that needs the user's go-ahead, because the page holds their name and work.

## Writing the content

Follow `references/writing-rules.md`. Short version: plain first person, concrete numbers only when a source has them, say what is not finished, no em dashes, no AI-sounding phrasing (use the `not-ai` skill on the text).

## Files

- `assets/template.html`: layout, CSS and JS with `{{PLACEHOLDERS}}`
- `assets/sample-data.json`: lorem ipsum example of the data file
- `scripts/build.py`: fills the template from a data file
- `scripts/check_clean.py`: privacy scan for this skill's own files
- `references/data-schema.md`, `references/writing-rules.md`
