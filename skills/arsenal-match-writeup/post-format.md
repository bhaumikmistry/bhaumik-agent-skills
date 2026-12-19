# Post format

What every match post on bhaumikmistry.com looks like, taken from the 60-odd already there.

## File

`app/blog/posts/<subject>_<DD>_<MM>_<YY>.mdx`

The subject is the story, not the fixture: `coventry_opener_21_08_26`, `champions_palace_24_05_26`, `etihad_heartbreak_19_04_26`. Posts from 2025 use the American order in their names, posts from 2026 use day first. Follow the 2026 pattern.

## Frontmatter

```yaml
---
title: "Title Defence Begins: Three Past Coventry on Opening Night"
publishedAt: "2026-08-21"
summary: "Havertz, Saka and Ødegaard see off the newly promoted Sky Blues 3-0, with Christos Tzolis involved in two on his debut."
tags: [arsenal, premier-league, christos-tzolis, kai-havertz]
---
```

- `publishedAt` is the match date.
- Tags are lowercase and hyphenated: `[arsenal, premier-league, champions-league, kai-havertz]`. Some older posts use `["Premier League", "Arsenal"]` in title case, which splits the tag filter on `/blog` into two chips for the same thing. Do not add more of those.
- Tags decide what appears on `/sports`, which selects on club and competition tags.

## Body

- No `# H1`. The title comes from the frontmatter. Sections are `###`.
- Two to four sections, named for what happened, not "First Half" and "Second Half". "The New Boy", "The Garnacho Scare", "Five Kicks".
- **Bold** on first mention of a player who did something. Not on every name in the post.
- Blockquote for the manager, one or two, and only ever real words.
- Close with `**Man of the Match: <name>** <flag emoji>` and a line or two saying why.
- Write as a supporter. "We" and "us", not "Arsenal" and "the Gunners" every sentence.
- Minutes and scorers belong in the prose, not in a table. The tracker holds the data.

## Images

Only URLs that have been seen to resolve. Never write a path by hand. Two real
shapes exist on arsenal.com, both fine:

```
https://www.arsenal.com/sites/default/files/styles/large/public/images/GettyImages-2233029167_yjd52c2n.jpg?auto=webp&itok=xVM0yowk
https://assets.arsenal.com/prod/images/large_landscape/131cfa7dd629-london-england-martin-odegaard-of-arsenal-celebrates-scoring-his-teams-second-g.webp
```

A tidy-looking invented path such as `.../images/kai_havertz_celebration.jpg?auto=webp`
has no token and no hash, and will 404.

**`curl` on an arsenal.com article page gets refused. `WebFetch` does not.**
Fetch the match's own report page (`https://www.arsenal.com/news/report-<slug>`,
found by searching `arsenal.com "Report:" <team> <score> <team> <date>`) and
ask it to list every image on the page hosted on `assets.arsenal.com`, in
order. The report, the celebration shots, and Arteta's reaction are usually
the first three or four. Everything after that is boilerplate: U21 reports,
"related articles," the same two or three thumbnails on every single match
page (`dc69687a9735-gettyimages-2310328623`, `668b619b09a4-...david-horseman`,
`29fd0b38a630-...harriman-annous`, `490ad4f6d97b-...ife-ibrahim` have all shown
up on reports for completely unrelated matches). Skip those. Then `curl -o
/dev/null -w '%{http_code}'` every URL before it goes in the post, because the
list WebFetch returns is a transcription and transcriptions typo filenames.

If the person writing has pasted real URLs, those are just as good and need
the same 200 check. If neither route turns up anything, a post with no images
is fine. If there are no images, there is no credits line either.

## A worked example

`app/blog/posts/coventry_opener_21_08_26.mdx` is the reference: verified timeline, two real Arteta quotes, man of the match going to the debutant who set up two rather than to a scorer, and a closing line pointing at the next fixture.
