#!/usr/bin/env python3
"""Build the yearly review page: one self-contained HTML file, from a data JSON and assets/template.html.

    python3 build.py --data ../assets/sample-data.json --out review.html

The data file is the only place a person's name, alias, links or numbers go. The template holds layout only.
With no "commits" in the data, the right-hand stats card is filled with generated placeholder commits.
"""
import argparse, datetime as dt, html, json, pathlib, random

HERE = pathlib.Path(__file__).resolve().parent
E = html.escape


def ic(body):
    return ('<svg class="icn" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
            'stroke-linejoin="round" aria-hidden="true">%s</svg>' % body)


ICONS = {
    "home": ic('<path d="M3 11l9-8 9 8"/><path d="M5 10v10h14V10"/><path d="M10 20v-6h4v6"/>'),
    "small": ic('<polygon points="12,3 14.6,9 21,9.5 16,14 17.8,20.5 12,17 6.2,20.5 8,14 3,9.5 9.4,9"/>'),
    "app": ic('<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8M12 16v4"/>'),
    "chart": ic('<path d="M5 20V10M12 20V4M19 20v-7"/>'),
    "flow": ic('<circle cx="6" cy="6" r="2.5"/><circle cx="6" cy="18" r="2.5"/><circle cx="18" cy="12" r="2.5"/><path d="M6 8.5v7M8.5 6C14 6 14 12 15.5 12M8.5 18C14 18 14 12 15.5 12"/>'),
    "shield": ic('<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/>'),
    "book": ic('<path d="M4 4h12a3 3 0 0 1 3 3v13H7a3 3 0 0 1-3-3z"/><path d="M4 17a3 3 0 0 1 3-3h12"/>'),
    "search": ic('<circle cx="11" cy="11" r="7"/><path d="M21 21l-5-5"/>'),
}
ARROW_L = ic('<path d="M20 12H4M10 6l-6 6 6 6"/>')
ARROW_R = ic('<path d="M4 12h16M14 6l6 6-6 6"/>')
CHIP = {"shipped": "lime", "review": "orange", "draft": "lilac"}


def initials(name):
    return "".join(w[0] for w in name.split()[:2]).upper()


def link(label, url):
    return '<a href="%s" target="_blank" rel="noopener">%s</a>' % (E(url, quote=True), E(label))


def collab(p):
    people = p.get("collaborators") or []
    if not people:
        return ""
    cards = "".join('<div class="cb"><span class="av ini">%s</span><div><b>%s</b><p>%s</p></div></div>'
                    % (E(initials(x["name"])), E(x["name"]), E(x["role"])) for x in people)
    return '<div class="pcard"><div class="mono lab">Collaborators</div><div class="collab">%s</div></div>' % cards


def center(p):
    tags = "".join("<i>%s</i>" % E(t) for t in p.get("tags", []))
    lps = "".join("<li><b>%s</b><span>%s</span></li>" % (E(n), E(w)) for n, w in p["lps"])
    arts = "".join("<li>%s</li>" % link(l, u) for l, u in p.get("arts", [])) or "<li>None yet</li>"
    star = "".join('<div class="st"><b>%s</b><p>%s</p></div>' % (k, E(p[k2]))
                   for k, k2 in [("Situation", "S"), ("Task", "T"), ("Action", "A"), ("Result", "R")])
    return ('<section class="pg" id="%s" data-title="%s" data-when="%s">'
            '<div class="top"><div class="mono">%s</div><h2>%s</h2><div class="tags">%s</div></div>'
            '<div class="sumrow"><div class="sum"><div class="mono">Summary</div><p>%s</p></div></div>'
            '<div class="mono lab">STAR</div><div class="star">%s</div>'
            '<div class="pcard"><div class="mono lab">Leadership Principles</div><ul class="lps">%s</ul></div>'
            '%s<div class="pcard"><div class="mono lab">Artifacts</div><ul class="arts">%s</ul></div>'
            '<div class="pager"><button data-d="-1">Previous</button><button data-d="1" class="pri">Next</button></div></section>'
            % (p["id"], E(p["title"], quote=True), E(p["when"]), E(p["span"]), E(p["title"]), tags, E(p["summary"]), star, lps, collab(p), arts))


def small_section(d):
    cards = ""
    for i, w in enumerate(d["small"]):
        links = "".join(link(l, u) for l, u in w.get("links", []))
        cards += ('<div class="win" data-win="%d"><div class="art"></div><div class="tx"><span class="mono">%s</span><b>%s</b><p>%s</p>'
                  '<div class="wl">%s</div></div></div>' % (i, E(w["when"]), E(w["title"]), E(w["text"]), links))
    return ('<section class="pg" id="small" data-title="Small wins" data-when="%s">'
            '<div class="top"><div class="mono">Jan to Dec %s</div><h2>Small wins</h2></div>'
            '<div class="sum big1"><p>%s</p></div><div class="wins">%s</div>'
            '<div class="pager"><button data-d="-1">Previous</button><button data-d="1" class="pri">Next</button></div></section>'
            % (d["year"], d["year"], E(d.get("small_intro", "One card each for work that does not need a full story but shows impact.")), cards))


def home_section(d, n):
    guide = ('<div class="guide">'
             '<div class="gt lime"><span class="gi">%s</span><b>Left: the project list</b><p>Pick any project. Each one has an icon and the months worked on it.</p></div>'
             '<div class="gt pink"><span class="gi">%s</span><b>Right: code review stats</b><p>On a project, the card shows the code reviews and commits behind it. Here it shows the whole year.</p></div>'
             '<div class="gt lilac"><span class="gi">%s</span><b>Start here: back to everything</b><p>Click Start here at the top of the left list, or the button below.</p><button class="pri" id="guideall">Check out all projects</button></div>'
             '</div>' % (ARROW_L, ARROW_R, ICONS["home"]))
    agent = ('<div class="pcard agentbox"><div class="mono lab">Using an AI agent?</div><p>Point your agent at this page and ask for a summary. '
             'The whole review is also available as plain markdown.</p><div class="btnrow"><button class="pri" id="agentcopy">Copy a prompt for my agent</button>'
             '<button id="agentmd">Copy the markdown only</button><button id="agentdl">Download .md</button></div><span class="status" id="agentst"></span></div>')
    return ('<section class="pg" id="home" data-title="Start here" data-when="%s">'
            '<div class="top"><div class="mono">Yearly review %s</div><h2>%s</h2></div><div id="hello"></div>'
            '<div class="sum big1"><p><span id="pcount">%d</span> <span id="pword">projects</span><span id="prange"> from January to December, oldest first</span>. %s</p></div>'
            '%s%s<div class="pager"><span></span><button data-d="1" class="pri">First project</button></div></section>'
            % (d["year"], d["year"], E(d["home_title"]), n, E(d["home_text"]), guide, agent))


def fake_commits(d):
    """Placeholder commits for the stats card: random dates, fake CR ids, no real data."""
    rnd = random.Random(7)
    year = int(d["year"])
    out = []
    for i in range(240):
        day = dt.date(year, 1, 1) + dt.timedelta(days=rnd.randrange(0, 330))
        proj = rnd.choice(d["projects"])
        crs = proj.get("crs") or []
        out.append(dict(date=day.isoformat(), cr=rnd.choice(crs) if crs and rnd.random() < .6 else None,
                        files=rnd.randrange(1, 12), changes=rnd.randrange(5, 400),
                        langs={rnd.choice(["TypeScript", "Python", "Java", "CSS"]): rnd.randrange(5, 300)}, pkg="Package%d" % rnd.randrange(1, 6)))
    return out


def agent_md(d):
    m = "# Yearly review %s: %s\n\n%s\n" % (d["year"], d["owner"], d.get("agent_head", "Projects are listed oldest first. Each has a summary, STAR, Leadership Principles and links."))
    secs = []
    for p in d["projects"]:
        s = "---\n\n## %s (%s)\n\n%s\n\n**Situation.** %s\n\n**Task.** %s\n\n**Action.** %s\n\n**Result.** %s\n\nLeadership Principles: %s\n" % (
            p["title"], p["span"], p["summary"], p["S"], p["T"], p["A"], p["R"], ", ".join(n for n, _ in p["lps"]))
        secs.append(dict(id=p["id"], m=s))
    return dict(head=m, secs=secs)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--template", default=str(HERE.parent / "assets" / "template.html"))
    a = ap.parse_args()
    d = json.loads(pathlib.Path(a.data).read_text())
    P = d["projects"]
    ids = [p["id"] for p in P]
    assert len(ids) == len(set(ids)), "project ids must be unique"
    DATA = {}
    for p in P:
        DATA[p["id"]] = dict(title=p["title"], short=p.get("short", p["title"]), span=p["span"], summary=p["summary"], S=p["S"], T=p["T"], A=p["A"], R=p["R"],
                             lps=[n for n, _ in p["lps"]], crs=p.get("crs", []), rng=p["rng"], whole=False, pkgs=[], note="")
    DATA["small"] = dict(title="Small wins", short="Small wins", span="Jan to Dec " + d["year"], summary="", S="", T="", A="", R="", lps=[], crs=[],
                         rng=[d["year"] + "-01-01", d["year"] + "-12-31"], wins=[w["title"] + ". " + w["text"] for w in d["small"]])
    index = ('<a data-id="small"><span class="ic">%s</span><span class="tx"><span class="t">Small wins<span class="dot"></span></span><span class="n">Jan to Dec</span></span></a>' % ICONS["small"])
    last = None
    for p in P:
        if p["when"] != last:
            last = p["when"]
            index += '<div class="grp">%s</div>' % E(last)
        index += ('<a data-id="%s"><span class="ic">%s</span><span class="tx"><span class="t">%s<span class="dot"></span></span><span class="n">%s</span></span></a>'
                  % (p["id"], ICONS.get(p.get("icon", "app"), ICONS["app"]), E(p["title"]), E(p["span"].replace(" " + d["year"], ""))))
    cards = "".join('<div class="crlinks" id="card-%s"><div class="mono">Code reviews linked (%d)</div><div class="chips">%s</div></div>' % (
        p["id"], len(p.get("crs", [])),
        "".join('<a class="chip lime" href="%s%s" target="_blank" rel="noopener">%s</a>' % (E(d["cr_base"], quote=True), E(c, quote=True), E(c)) for c in p.get("crs", []))
        or '<span class="none">No code reviews for this one.</span>') for p in P)
    wd = dict(year=int(d["year"]), fetched=d["data_as_of_iso"], commits=d.get("commits") or fake_commits(d))
    center_html = home_section(d, len(P)) + small_section(d) + "".join(center(p) for p in P)
    t = pathlib.Path(a.template).read_text()
    subs = {"{{OWNER}}": E(d["owner"]), "{{HANDLE}}": E(d["handle"]), "{{INITIALS}}": E(initials(d["owner"])), "{{YEAR}}": d["year"],
            "{{FEEDBACK_URL}}": E(d["feedback_url"], quote=True), "{{FEEDBACK_LABEL}}": E(d["feedback_label"]), "{{CR_BASE}}": d["cr_base"],
            "{{DATA_AS_OF}}": E(d["data_as_of"]), "{{HOMEICON}}": ICONS["home"], "{{INDEX}}": index, "{{CENTER}}": center_html, "{{CARDS}}": cards,
            "{{REVIEWERS}}": "{}", "{{PHOTOS}}": "{}", "{{DATA}}": json.dumps(DATA), "{{ORDER}}": json.dumps(["home", "small"] + ids),
            "{{WRAPPED}}": json.dumps(wd), "{{AGENT}}": json.dumps(agent_md(d))}
    for k, v in subs.items():
        t = t.replace(k, v)
    left = [x for x in __import__("re").findall(r"\{\{[A-Z_]+\}\}", t)]
    assert not left, "unfilled placeholders: %s" % sorted(set(left))
    pathlib.Path(a.out).write_text(t)
    print("%d projects, %d small wins -> %s (%d KB)" % (len(P), len(d["small"]), a.out, len(t) // 1024))


if __name__ == "__main__":
    main()
