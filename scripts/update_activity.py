"""Generate the profile's public GitHub metrics as a repository-local SVG."""
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import quote

USER = "abhishekyadav77"
OUT = Path(__file__).resolve().parents[1] / "assets" / "activity.svg"

def get(path):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "AY-profile-dashboard"}
    if os.getenv("GITHUB_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    with urlopen(Request("https://api.github.com" + path, headers=headers), timeout=30) as response:
        return json.load(response)

def render(values=None):
    values = values or ["—", "—", "—"]
    labels = ["PUBLIC REPOSITORIES", "PUBLIC REPO STARS", "FOLLOWERS"]
    cols = ["#38D9F5", "#A78BFA", "#40E0A0"]
    cards = ""
    for i, (value, label, color) in enumerate(zip(values, labels, cols)):
        x = 23 + i * 310
        cards += f'<rect x="{x}" y="60" width="294" height="104" rx="12" fill="#111D2A" stroke="#283A4C"/><text x="{x+18}" y="112" fill="{color}" font-size="38" font-weight="700">{value}</text><text x="{x+18}" y="139" fill="#B3C4D7" font-size="13" font-family="monospace">{label}</text>'
    status = "DATA / PUBLIC GITHUB PROFILE" if values[0] != "—" else "RUN UPDATE PROFILE METRICS TO FETCH DATA"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="960" height="188" viewBox="0 0 960 188" role="img" aria-label="Public GitHub repositories, repository stars and followers">
<title>GitHub public profile metrics</title>
<rect x="1" y="1" width="958" height="186" rx="16" fill="#0C1420" stroke="#283A4C"/>
<g font-family="sans-serif"><text x="24" y="33" fill="#38D9F5" font-size="15" font-weight="600" font-family="monospace">GITHUB / PUBLIC METRICS</text><text x="936" y="33" text-anchor="end" fill="#9CB0C4" font-size="12" font-family="monospace">{status}</text>{cards}</g>
</svg>'''

if __name__ == "__main__":
    import sys
    if "--placeholder" in sys.argv:
        OUT.write_text(render(), encoding="utf-8")
    else:
        user = quote(USER)
        profile = get(f"/users/{user}")
        stars = 0
        repos = 0
        for page in range(1, 101):
            batch = get(f"/users/{user}/repos?type=owner&per_page=100&page={page}")
            repos += len(batch)
            stars += sum(repo["stargazers_count"] for repo in batch)
            if len(batch) < 100:
                break
        else:
            raise RuntimeError("Pagination bound reached; metrics were not updated.")
        OUT.write_text(render([str(repos), str(stars), str(profile["followers"])]), encoding="utf-8")
