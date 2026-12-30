"""Make the result table from results/DATE: python3 summary.py results/2026-12-30"""
import re
import sys
from pathlib import Path

folder = Path(sys.argv[1])
rows = [line.split() for line in Path(__file__).with_name("targets.txt").read_text().splitlines() if line.strip()]
print("| Package and version | Calls that worked | Hosts other than our node | Key in a request |\n|---|---|---|---|")
for target, version, *_ in rows:
    registry, name = target.split(":", 1)
    base = f"{registry}_{name.replace('/', '_').replace('@', '')}@{version}"
    try:
        text, calls = (folder / f"{base}.txt").read_text(), (folder / f"{base}.calls.txt").read_text()
    except FileNotFoundError:
        print(f"| {registry} `{name}` {version} | not run | | |")
        continue
    worked, failed = len(re.findall("^CALL ok", calls, re.M)), len(re.findall("^CALL failed", calls, re.M))
    hosts = re.search(r"^Other hosts: (.*)$", text, re.M)[1]
    result = re.search(r"^RESULT: (.*)$", text, re.M)[1]
    answer = {"key not seen in the calls we made": "No", "key sent to the node you configured": "**Yes, to the node**"}.get(result, "**Yes, to another host**")
    if not re.search(r"^CALL ok +(?!load$|new client$)", calls, re.M):
        answer = "not valid, no call worked"
    print(f"| {registry} `{name}` {version} | {worked} of {worked + failed} | {hosts} | {answer} |")
