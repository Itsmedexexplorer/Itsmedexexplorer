"""Saves the public contribution calendar and keeps the number in the README's alt text current."""
import json, os, pathlib, re, urllib.request
here = pathlib.Path(__file__).parent
q = '{user(login:"%s"){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount contributionLevel date weekday}}}}}}' % os.environ.get("GITHUB_REPOSITORY_OWNER", "Itsmedexexplorer")
r = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": q}).encode(), {"Authorization": "bearer " + os.environ["GITHUB_TOKEN"]})
cal = json.load(urllib.request.urlopen(r, timeout=30))["data"]["user"]["contributionsCollection"]["contributionCalendar"]
assert cal["weeks"]
(here / "cal.json").write_text(json.dumps(cal, separators=(",", ":")))
md = here.parent / "README.md"
md.write_text(re.sub(r"\d+ contributions in the past year", f"{cal['totalContributions']} contributions in the past year", md.read_text()))
print(cal["totalContributions"], "contributions")
