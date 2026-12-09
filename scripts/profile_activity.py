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
