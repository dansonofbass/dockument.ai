import json
import urllib.request
from pathlib import Path

repos = {
    "checkout": "actions/checkout",
    "setup-python": "actions/setup-python",
    "setup-node": "actions/setup-node",
}
result = {}
for name, repo in repos.items():
    d = json.load(urllib.request.urlopen(f"https://api.github.com/repos/{repo}/commits/main"))
    result[name] = d["sha"]
Path("reports/ci-action-pins.json").write_text(json.dumps(result, indent=2))
print(json.dumps(result))
