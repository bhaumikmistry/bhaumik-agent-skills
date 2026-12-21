# Data file

One JSON file. Everything personal lives here. Build with `scripts/build.py --data file.json --out page.html`.

## Top level

| Key | Meaning |
|---|---|
| `owner` | Display name, shown in the title and on the stats card |
| `handle` | Short alias shown as `@handle` on the stats card |
| `year` | Four digits, as a string |
| `feedback_url`, `feedback_label` | Where reviewers should leave feedback, and the link text |
| `cr_base` | URL prefix for code review links, the id is appended |
| `data_as_of`, `data_as_of_iso` | Human date for the footer, and `YYYY-MM-DD` for the stats card clock |
| `home_title`, `home_text` | Heading and paragraph on the Start here page |
| `agent_head` | First paragraph of the markdown copy for AI agents |
| `projects` | List, oldest first (see below) |
| `small` | List of small wins (see below) |
| `commits` | Optional. List of `{date, cr, files, changes, langs, pkg}`. Left out, the card uses generated placeholders |

## Project

`id` (unique, used in the URL), `title`, `short`, `when` (group heading such as "Q1 2026"), `span` ("Jan to Mar 2026"), `icon` (`app`, `chart`, `flow`, `shield`, `book`, `search`), `tags`, `summary`, `S`, `T`, `A`, `R` (the STAR text), `lps` (exactly three `[name, reason]` pairs), `arts` (`[label, url]` pairs), `collaborators` (`{name, role}`, shown with initials only, no photos), `crs` (code review ids used to match commits), `rng` (`[start, end]` dates for the stats card).

## Small win

`when`, `title`, `text`, `links` (`[label, url]` pairs).
