"""Generate a self-contained SVG from real GitHub public profile and contribution data."""
import datetime as dt
import html
import json
import os
import urllib.request
from pathlib import Path

USER = os.environ["PROFILE_USER"]
TOKEN = os.environ["GH_TOKEN"]

def request(url, data=None):
    headers = {"Authorization": f"Bearer {TOKEN}", "Accept": "application/vnd.github+json",
               "User-Agent": "nikvibedev-profile-workflow"}
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=json.dumps(data).encode() if data is not None else None, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.load(response)

query = """query($login:String!) { user(login:$login) {
  contributionsCollection { contributionCalendar { totalContributions weeks {
    contributionDays { date contributionCount }
  } } }
} }"""
result = request("https://api.github.com/graphql", {"query": query, "variables": {"login": USER}})
if result.get("errors") or not result.get("data", {}).get("user"):
    raise RuntimeError("Contribution calendar unavailable; refusing to publish invented data")
calendar = result["data"]["user"]["contributionsCollection"]["contributionCalendar"]
profile = request("https://api.github.com/users/" + USER)
out = Path("profile-output")
out.mkdir(exist_ok=True)
escape = html.escape
base = '<svg xmlns="http://www.w3.org/2000/svg" width="900" height="210" viewBox="0 0 900 210" role="img">'
bg = '<rect x="1" y="1" width="898" height="208" rx="14" fill="#0d1620" stroke="#344552"/>'
def label(x, y, text, size=14, color="#a6b5c5"):
    return f'<text x="{x}" y="{y}" font-family="monospace" font-size="{size}" fill="{color}">{escape(str(text))}</text>'
stats = [base, bg, "<title>GitHub profile activity</title>", label(24, 32, "GITHUB / PROFILE ACTIVITY", 16, "#79e5b4")]
for x, name, count in [(24, "Public repositories", profile["public_repos"]), (320, "Followers", profile["followers"]), (610, "Calendar contributions", calendar["totalContributions"])]:
    stats += [label(x, 88, name), label(x, 139, count, 38, "#f4f8fb")]
stats += [label(24, 181, "Source: GitHub API / current contribution calendar", 12), "</svg>"]
(out / "activity.svg").write_text("".join(stats), encoding="utf-8")
colors = ["#22313e", "#174d39", "#237b50", "#35ad70", "#79e5b4"]
days = [d for w in calendar["weeks"] for d in w["contributionDays"]]
peak = max((d["contributionCount"] for d in days), default=0)
weeks = calendar["weeks"][-54:]
graph = [base, bg, "<title>Animated GitHub contribution calendar</title>", label(24, 30, "CONTRIBUTIONS / LAST YEAR", 16, "#79e5b4")]
for i, week in enumerate(weeks):
    for day in week["contributionDays"]:
        date = dt.date.fromisoformat(day["date"])
        row = (date.weekday() + 1) % 7
        count = day["contributionCount"]
        level = 0 if count == 0 else min(4, 1 + (3 * count // max(1, peak)))
        x, y = 25 + i * 15, 48 + row * 16
        graph.append(f'<rect x="{x}" y="{y}" width="12" height="12" rx="2" fill="{colors[level]}"><title>{date}: {count} contributions</title></rect>')
# Animated scanning outline; calendar cells and counts remain unmodified.
if weeks:
    end = 25 + (len(weeks) - 1) * 15
    graph.append(f'<rect x="25" y="46" width="14" height="112" rx="3" fill="none" stroke="#b3f6d4" opacity=".75"><animate attributeName="x" from="25" to="{end}" dur="12s" repeatCount="indefinite"/></rect>')
graph += [label(24, 185, f'{calendar["totalContributions"]} contributions / GitHub calendar', 13), "</svg>"]
(out / "contributions.svg").write_text("".join(graph), encoding="utf-8")

# A serpentine animated trace over the real calendar. Cells are never modified.
snake = [base, bg, "<title>Contribution calendar snake trace</title>", label(24, 30, "CONTRIBUTIONS / SNAKE TRACE", 16, "#79e5b4")]
points = []
for i, week in enumerate(weeks):
    ordered = sorted(week["contributionDays"], key=lambda d: (dt.date.fromisoformat(d["date"]).weekday() + 1) % 7, reverse=bool(i % 2))
    for day in ordered:
        date = dt.date.fromisoformat(day["date"])
        row = (date.weekday() + 1) % 7
        count = day["contributionCount"]
        level = 0 if count == 0 else min(4, 1 + (3 * count // max(1, peak)))
        x, y = 25 + i * 15, 48 + row * 16
        points.append((x + 6, y + 6))
        snake.append(f'<rect x="{x}" y="{y}" width="12" height="12" rx="2" fill="{colors[level]}"><title>{date}: {count}</title></rect>')
if len(points) > 1:
    path = "M " + " L ".join(f"{x} {y}" for x,y in points)
    snake.append(f'<path d="{path}" pathLength="1000" fill="none" stroke="#a8ffcf" stroke-width="3" stroke-linecap="round" stroke-dasharray="18 982"><animate attributeName="stroke-dashoffset" from="1000" to="0" dur="24s" repeatCount="indefinite"/></path>')
snake += [label(24, 185, "Animated traversal / actual contribution cells", 13), "</svg>"]
(out / "snake.svg").write_text("".join(snake), encoding="utf-8")

# Isometric calendar columns. Height is square-root scaled to keep spikes legible.
iso = ['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="300" viewBox="0 0 900 300" role="img">', '<rect x="1" y="1" width="898" height="298" rx="14" fill="#0d1620" stroke="#344552"/>', "<title>Isometric contribution calendar</title>", label(24, 30, "CONTRIBUTIONS / ISOMETRIC VIEW", 16, "#79e5b4")]
columns = []
for i, week in enumerate(weeks):
    for day in week["contributionDays"]:
        date = dt.date.fromisoformat(day["date"])
        row = (date.weekday()+1) % 7
        columns.append((i, row, date, day["contributionCount"]))
for i,row,date,count in sorted(columns,key=lambda c:(c[0]*2+c[1]*8,c[0])):
    x = 64 + i*14 - row*5
    y = 116 + i*1.2 + row*8
    h = 2 + (int(60*(count/max(1,peak))**0.5) if count else 0)
    level = 0 if count == 0 else min(4, 1 + 3*count//max(1,peak))
    top = y-h
    iso.append(f'<g><title>{date}: {count}</title><path d="M{x} {top} l11 1 -5 6 -11 -1 Z" fill="{colors[level]}"/><path d="M{x-5} {top+6} l11 1 v{h} l-11 -1 Z" fill="#1d6147" opacity="{0.85 if count else 0.3}"/><path d="M{x+6} {top+7} l5 -6 v{h} l-5 6 Z" fill="#184532" opacity="{0.85 if count else 0.3}"/></g>')
iso += [label(24, 270, "Actual calendar counts / square-root scaled column heights", 13), "</svg>"]
(out / "isometric.svg").write_text("".join(iso), encoding="utf-8")

# Public repositories only; report source-code bytes, not personal proficiency.
language_query = """query($login:String!) { user(login:$login) { repositories(first:100, privacy:PUBLIC, ownerAffiliations:[OWNER], isFork:false) { nodes { languages(first:20,orderBy:{field:SIZE,direction:DESC}) { edges { size node { name } } } } } } }"""
lang_response = request("https://api.github.com/graphql", {"query": language_query, "variables": {"login": USER}})
if lang_response.get("errors") or not lang_response.get("data", {}).get("user"):
    raise RuntimeError("Public language data unavailable")
totals = {}
for repository in lang_response["data"]["user"]["repositories"]["nodes"]:
    for edge in repository["languages"]["edges"]:
        name = edge["node"]["name"]
        totals[name] = totals.get(name, 0) + edge["size"]
total = sum(totals.values())
top_languages = sorted(totals.items(), key=lambda x: (-x[1], x[0]))[:5]
language_svg = [base, bg, "<title>Public repository language distribution</title>", label(24, 30, "PUBLIC REPOSITORY LANGUAGE BYTES", 16, "#79e5b4")]
for i,(name,size) in enumerate(top_languages):
    y = 54 + i*26
    pct = 100*size/max(1,total)
    language_svg.extend([label(24,y+13,name,12), f'<rect x="180" y="{y}" width="570" height="12" rx="4" fill="#22313e"/>',f'<rect x="180" y="{y}" width="{570*pct/100:.1f}" height="12" rx="4" fill="#79e5b4"/>',label(770,y+12,f"{pct:.1f}%",12)])
if not top_languages:
    language_svg.append(label(24,85,"No public language data",14))
language_svg += [label(24,198,"Top five / up to 100 owned non-fork public repositories",11),"</svg>"]
(out / "languages.svg").write_text("".join(language_svg), encoding="utf-8")
