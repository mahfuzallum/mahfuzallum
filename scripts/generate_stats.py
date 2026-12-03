"""Renders the GitHub stats cards for the profile README.

Runs in GitHub Actions (see .github/workflows/profile-stats.yml) with the
workflow's own GITHUB_TOKEN, so there is no third-party stats service to go
down or rate-limit. Standard library only.

    GITHUB_TOKEN=... python scripts/generate_stats.py --user mahfuzallum --out dist
    python scripts/generate_stats.py --fixture data.json --out dist   # offline
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
import urllib.request
from collections import OrderedDict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from svgkit import THEMES, document, esc, frame, text, width  # noqa: E402

W = 1200
QUERY = """
query($login: String!) {
  user(login: $login) {
    login
    createdAt
    followers { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false,
                 orderBy: {field: PUSHED_AT, direction: DESC}) {
      totalCount
      nodes {
        name
        stargazerCount
        forkCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      totalPullRequestReviewContributions
      totalRepositoryContributions
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""


def fetch(login: str, token: str) -> dict:
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "profile-stats-generator"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        payload = json.load(r)
    if payload.get("errors"):
        raise SystemExit(f"GraphQL error: {payload['errors']}")
    return payload["data"]["user"]


# ------------------------------------------------------------------ metrics
def summarise(user: dict, skip_repos: set[str]) -> dict:
    cc = user["contributionsCollection"]
    days = [d for w in cc["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    days.sort(key=lambda d: d["date"])
    today = dt.date.today().isoformat()
    days = [d for d in days if d["date"] <= today]

    # streaks
    longest = run = 0
    for d in days:
        run = run + 1 if d["contributionCount"] > 0 else 0
        longest = max(longest, run)
    current = 0
    tail = list(reversed(days))
    if tail and tail[0]["contributionCount"] == 0:
        tail = tail[1:]  # today not counted yet
    for d in tail:
        if d["contributionCount"] > 0:
            current += 1
        else:
            break

    # last 12 calendar months
    months: "OrderedDict[str, int]" = OrderedDict()
    for d in days:
        months[d["date"][:7]] = months.get(d["date"][:7], 0) + d["contributionCount"]
    month_list = list(months.items())[-12:]

    repos = [r for r in user["repositories"]["nodes"] if r["name"].lower() not in skip_repos]
    langs: dict[str, list] = {}
    for r in repos:
        for e in r["languages"]["edges"]:
            n = e["node"]["name"]
            langs.setdefault(n, [0, e["node"]["color"]])[0] += e["size"]
    total_bytes = sum(v[0] for v in langs.values()) or 1
    lang_list = sorted(((n, v[0] / total_bytes, v[1]) for n, v in langs.items()), key=lambda x: -x[1])

    return {
        "total": cc["contributionCalendar"]["totalContributions"],
        "commits": cc["totalCommitContributions"],
        "prs": cc["totalPullRequestContributions"],
        "issues": cc["totalIssueContributions"],
        "reviews": cc["totalPullRequestReviewContributions"],
        "repos": user["repositories"]["totalCount"],
        "stars": sum(r["stargazerCount"] for r in user["repositories"]["nodes"]),
        "followers": user["followers"]["totalCount"],
        "current_streak": current,
        "longest_streak": longest,
        "active_days": sum(1 for d in days if d["contributionCount"] > 0),
        "since": days[0]["date"] if days else today,
        "until": days[-1]["date"] if days else today,
        "months": month_list,
        "languages": lang_list,
    }


def fmt(n: int) -> str:
    return f"{n / 1000:.1f}k".replace(".0k", "k") if n >= 10000 else f"{n:,}"


def nice_date(iso: str) -> str:
    d = dt.date.fromisoformat(iso)
    return d.strftime("%b %d, %Y").replace(" 0", " ")


# ------------------------------------------------------------------ glyphs
def glyph(kind: str, x, y, col) -> str:
    """16px line icons, drawn here so no icon font or service is needed."""
    s = f'fill="none" stroke="{col}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"'
    g = {
        "commits": f'<circle cx="8" cy="8" r="3.2" {s}/><path d="M0 8h4.8M11.2 8H16" {s}/>',
        "prs": f'<circle cx="3.5" cy="3" r="2" {s}/><circle cx="3.5" cy="13" r="2" {s}/><circle cx="12.5" cy="13" r="2" {s}/>'
               f'<path d="M3.5 5v6M12.5 11V6.5a2.5 2.5 0 0 0-2.5-2.5H7" {s}/><path d="M8.5 2.2 6.8 4l1.7 1.8" {s}/>',
        "issues": f'<circle cx="8" cy="8" r="6.5" {s}/><circle cx="8" cy="8" r="1.4" fill="{col}"/>',
        "repos": f'<path d="M3 13.5V2.8A1.8 1.8 0 0 1 4.8 1H13v11H4.8A1.8 1.8 0 0 0 3 13.8 1.7 1.7 0 0 0 4.7 15.5H13" {s}/>',
        "stars": f'<path d="m8 1.2 2.1 4.3 4.7.7-3.4 3.3.8 4.7L8 12l-4.2 2.2.8-4.7L1.2 6.2l4.7-.7z" {s}/>',
        "followers": f'<circle cx="8" cy="5" r="3" {s}/><path d="M2 15a6 6 0 0 1 12 0" {s}/>',
        "streak": f'<path d="M8 15c3 0 5-2 5-5 0-3.5-3-5-3.5-8.5C7 3 5.5 5 5.8 7.5 4.7 7 4.2 6 4.1 5 3.3 6 3 7.4 3 10c0 3 2 5 5 5z" {s}/>',
    }[kind]
    return f'<g transform="translate({x:g} {y:g}) scale(1.375)">{g}</g>'


# ------------------------------------------------------------------ cards
def stats_card(m: dict, theme: str) -> str:
    t = THEMES[theme]
    H = 360
    defs, body = frame(W, H, t, blobs=[(160, 60, 200, "amber", 140, 18), (1080, 340, 220, "cobalt", -170, 21)])
    defs += (
        f'<linearGradient id="big" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t["amber"]}"/>'
        f'<stop offset="0.6" stop-color="{t["coral"]}"/><stop offset="1" stop-color="{t["cobalt"]}"/></linearGradient>'
    )
    # hero number
    body += text(44, 66, "CONTRIBUTIONS · LAST 12 MONTHS", "m4", 13, t["muted"], ls=1.6)
    body += text(40, 178, fmt(m["total"]), "d7", 112, "url(#big)", ls=-4)
    body += text(44, 214, f"{nice_date(m['since'])}  →  {nice_date(m['until'])}", "m4", 14, t["sub"])
    # streak row
    for i, (lab, val) in enumerate([("current streak", m["current_streak"]), ("longest streak", m["longest_streak"])]):
        y = 258 + i * 50
        col = t["coral"] if i == 0 else t["amber"]
        unit = "day" if val == 1 else "days"
        body += (
            f'<rect x="44" y="{y}" width="370" height="40" rx="12" fill="{t["panel"]}" fill-opacity="0.85" stroke="{t["line"]}"/>'
            + glyph("streak", 58, y + 9, col)
            + text(92, y + 26, lab.upper(), "m4", 12, t["muted"], ls=1.4)
            + text(398, y + 27, f"{val} {unit}", "d7", 18, t["text"], "end")
        )
    # metric tiles 3 x 2
    tiles = [("commits", "Commits", m["commits"], "amber"), ("prs", "Pull requests", m["prs"], "coral"),
             ("issues", "Issues", m["issues"], "cobalt"), ("repos", "Public repos", m["repos"], "amber"),
             ("stars", "Stars earned", m["stars"], "coral"), ("followers", "Followers", m["followers"], "cobalt")]
    tx0, ty0, tw, th, g = 456, 44, 222, 128, 16
    for i, (k, lab, val, col) in enumerate(tiles):
        x = tx0 + (i % 3) * (tw + g)
        y = ty0 + (i // 3) * (th + g)
        c = t[col]
        body += (
            f'<rect x="{x}" y="{y}" width="{tw}" height="{th}" rx="16" fill="{t["panel"]}" fill-opacity="0.9" stroke="{t["line"]}"/>'
            f'<rect x="{x + 20}" y="{y + 20}" width="38" height="38" rx="11" fill="{c}" fill-opacity="0.12"/>'
            + glyph(k, x + 28, y + 28, c)
            + text(x + tw - 20, y + 47, "last 12 mo" if k in ("commits", "prs", "issues") else "all time", "m4", 11, t["faint"], "end")
            + text(x + 20, y + 100, fmt(val), "d7", 38, t["text"], ls=-1)
            + text(x + 20 + width(fmt(val), "d7", 38, -1) + 10, y + 100, lab.upper(), "m4", 11.5, t["muted"], ls=1.2)
        )
    label = (f"GitHub stats: {m['total']} contributions in the last 12 months, {m['commits']} commits, {m['prs']} pull requests, "
             f"{m['issues']} issues, {m['repos']} public repositories, {m['stars']} stars, {m['followers']} followers. "
             f"Current streak {m['current_streak']} days, longest {m['longest_streak']} days.")
    return document(W, H, label, body, defs)


def languages_card(m: dict, theme: str) -> str:
    t = THEMES[theme]
    langs = m["languages"][:6]
    other = sum(p for _, p, _ in m["languages"][6:])
    if other > 0.001:
        langs = langs + [("Other", other, None)]
    rows = (len(langs) + 2) // 3
    H = 150 + rows * 52
    defs, body = frame(W, H, t, blobs=[(1000, 0, 180, "coral", -120, 20)])
    body += text(44, 62, "TOP LANGUAGES · BY CODE SIZE ACROSS PUBLIC REPOS", "m4", 13, t["muted"], ls=1.6)
    bx, by, bw, bh = 44, 88, W - 88, 18
    defs += f'<clipPath id="bar"><rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="9"/></clipPath>'
    seg = f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" fill="{t["panel2"]}"/>'
    x = bx
    for i, (name, p, col) in enumerate(langs):
        w = max(bw * p, 3)
        seg += f'<rect x="{x:.1f}" y="{by}" width="{w + 0.5:.1f}" height="{bh}" fill="{col or t["faint"]}"/>'
        x += w
    seg += (
        f'<rect x="{bx - 160}" y="{by}" width="160" height="{bh}" fill="{t["text"]}" fill-opacity="0.18">'
        f'<animate attributeName="x" values="{bx - 160};{bx + bw};{bx + bw}" keyTimes="0;0.5;1" dur="6s" repeatCount="indefinite"/></rect>'
    )
    body += f'<g clip-path="url(#bar)">{seg}</g>'
    colw = (W - 88) / 3
    for i, (name, p, col) in enumerate(langs):
        x = 44 + (i % 3) * colw
        y = 152 + (i // 3) * 52
        body += (
            f'<rect x="{x}" y="{y - 26}" width="{colw - 16:.0f}" height="40" rx="12" fill="{t["panel"]}" fill-opacity="0.85" stroke="{t["line"]}"/>'
            f'<circle cx="{x + 22}" cy="{y - 6}" r="6" fill="{col or t["faint"]}"/>'
            + text(x + 38, y, name, "d5", 17, t["text"])
            + text(x + colw - 32, y, f"{p * 100:.1f}%", "m4", 15, t["muted"], "end")
        )
    if not langs:
        body += text(W / 2, 140, "No language data yet", "m4", 15, t["muted"], "middle")
    label = "Top languages by code size: " + ", ".join(f"{n} {p * 100:.1f}%" for n, p, _ in langs)
    return document(W, H, label, body, defs)


def activity_card(m: dict, theme: str) -> str:
    t = THEMES[theme]
    H = 380
    defs, body = frame(W, H, t, blobs=[(200, 380, 220, "amber", 160, 19), (1050, 20, 200, "cobalt", -150, 22)])
    defs += (
        f'<linearGradient id="barg" gradientUnits="userSpaceOnUse" x1="0" y1="306" x2="0" y2="96"><stop offset="0" stop-color="{t["amber"]}"/>'
        f'<stop offset="0.6" stop-color="{t["coral"]}"/><stop offset="1" stop-color="{t["cobalt"]}"/></linearGradient>'
    )
    months = m["months"]
    best = max(months, key=lambda kv: kv[1]) if months else ("", 0)
    body += text(44, 62, "CONTRIBUTION ACTIVITY · MONTH BY MONTH", "m4", 13, t["muted"], ls=1.6)
    best_lab = dt.date.fromisoformat(best[0] + "-01").strftime("%b %Y") if best[0] else "-"
    summary = [("ACTIVE DAYS", str(m["active_days"])), ("BEST MONTH", f"{best_lab} · {best[1]}")]
    x = W - 44
    for lab, val in reversed(summary):
        vw = width(val, "d7", 18)
        lw = width(lab, "m4", 12, 1.4)
        body += text(x, 62, val, "d7", 18, t["text"], "end")
        body += text(x - vw - 10, 61, lab, "m4", 12, t["muted"], "end", ls=1.4)
        x -= vw + lw + 44
    cx0, cy0, cw, ch = 84, 96, W - 128, 210  # keep in sync with #barg (y 96..306)
    top = max([v for _, v in months] + [1])
    # nice ceiling for gridlines
    step = max(1, -(-top // 4))
    ceil = step * 4
    for gi in range(5):
        gy = cy0 + ch - ch * gi / 4
        body += f'<line x1="{cx0}" y1="{gy:.1f}" x2="{cx0 + cw}" y2="{gy:.1f}" stroke="{t["line"]}" stroke-dasharray="{"0" if gi == 0 else "3 6"}"/>'
        body += text(cx0 - 14, gy + 4, str(step * gi), "m4", 12, t["faint"], "end")
    n = max(len(months), 1)
    slot = cw / n
    bw = min(56, slot * 0.58)
    for i, (ym, v) in enumerate(months):
        x = cx0 + i * slot + (slot - bw) / 2
        h = ch * v / ceil
        y = cy0 + ch - h
        lab = dt.date.fromisoformat(ym + "-01").strftime("%b")
        is_best = (ym, v) == best and v > 0
        body += f'<rect x="{x:.1f}" y="{cy0}" width="{bw:.1f}" height="{ch}" rx="10" fill="{t["panel"]}" fill-opacity="0.55"/>'
        if v > 0:
            body += (
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{max(h, 6):.1f}" rx="10" fill="url(#barg)" fill-opacity="{1 if is_best else 0.78}">'
                f'<animate attributeName="fill-opacity" values="{1 if is_best else 0.78};{0.55 if not is_best else 0.85};{1 if is_best else 0.78}" dur="4s" begin="{i * 0.25:.2f}s" repeatCount="indefinite"/></rect>'
                + text(x + bw / 2, y - 10, str(v), "m7", 13, t["text"] if is_best else t["sub"], "middle")
            )
        body += text(x + bw / 2, cy0 + ch + 28, lab.upper(), "m4", 12, t["text"] if is_best else t["muted"], "middle", ls=1.2)
    body += text(44, H - 22, f"{m['total']} contributions · updated {dt.date.today().strftime('%b %d, %Y').replace(' 0', ' ')}", "m4", 12, t["faint"])
    label = "Contribution activity by month: " + ", ".join(
        f"{dt.date.fromisoformat(k + '-01').strftime('%b %Y')} {v}" for k, v in months)
    return document(W, H, label, body, defs)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--user", default=os.environ.get("GITHUB_REPOSITORY_OWNER", "mahfuzallum"))
    ap.add_argument("--out", default="dist")
    ap.add_argument("--fixture", help="read a saved GraphQL `user` object instead of calling the API")
    args = ap.parse_args()

    if args.fixture:
        user = json.loads(Path(args.fixture).read_text(encoding="utf-8"))
    else:
        token = os.environ.get("GITHUB_TOKEN")
        if not token:
            raise SystemExit("GITHUB_TOKEN is not set")
        user = fetch(args.user, token)

    # the profile repo itself is tooling, not a project: keep it out of language stats
    m = summarise(user, skip_repos={args.user.lower()})
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for theme in THEMES:
        (out / f"stats-{theme}.svg").write_text(stats_card(m, theme), encoding="utf-8", newline="\n")
        (out / f"languages-{theme}.svg").write_text(languages_card(m, theme), encoding="utf-8", newline="\n")
        (out / f"activity-{theme}.svg").write_text(activity_card(m, theme), encoding="utf-8", newline="\n")
    public = {k: v for k, v in m.items()}
    (out / "stats.json").write_text(json.dumps(public, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in m.items() if k not in ("months", "languages")}))


if __name__ == "__main__":
    main()
