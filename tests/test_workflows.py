"""Check that only release-site.yml can change the public site, and only by hand.

    python tests/test_workflows.py

A workflow can publish if it uses deploy-pages, may write to Pages, contents or
deployments, or names the github-pages environment.
"""
import re
import sys
from pathlib import Path

import yaml

FOLDER = Path(__file__).resolve().parents[1] / ".github" / "workflows"
RELEASE = "release-site.yml"


def check(name: str, text: str) -> list[str]:
    data = yaml.safe_load(text)
    events = data.get("on", data.get(True))              # YAML 1.1 reads the key "on" as true
    events = {events} if isinstance(events, str) else set(events)
    jobs = data.get("jobs", {}).values()
    problems = []
    for where in [data, *jobs]:
        rights = where.get("permissions")
        if rights is None:
            if where is data:
                problems.append("no permissions block, so it gets the repository default")
            continue
        writes = [k for k, v in rights.items() if v == "write"] if isinstance(rights, dict) else [rights]
        if writes and (name != RELEASE or where is data or set(writes) != {"pages", "id-token"}):
            problems.append(f"write permission: {', '.join(writes)}")
    uses = [s["uses"] for j in jobs for s in j.get("steps", []) if "uses" in s] + [j["uses"] for j in jobs if "uses" in j]
    problems += [f"action not pinned to a commit: {u}" for u in uses if not re.search(r"@[0-9a-f]{40}$", u)]
    if name == RELEASE:
        if events != {"workflow_dispatch"}:
            problems.append(f"must start by hand only, not on {sorted(events)}")
        deploy = data["jobs"]["deploy"]
        if deploy.get("environment", {}).get("name") != "github-pages":
            problems.append("the deploy job does not use the github-pages environment")
        if data["jobs"]["build"].get("needs") != "gate" or deploy.get("needs") != "build":
            problems.append("the order gate, build, deploy is broken")
        if deploy.get("if") != "github.run_attempt == 1":
            problems.append("a repeated run could deploy without the gate")
        if not any("check_approvals.py" in s.get("run", "") and "--list" not in s["run"] for s in data["jobs"]["build"]["steps"]):
            problems.append("the approvals of the documents are not checked")
        build = " ".join(s.get("run", "") for s in data["jobs"]["build"]["steps"])
        if not re.search(r"assemble_site\.py [^\n]*--only released\.txt", build) or "--released released.txt" not in build:
            problems.append("the site is not limited to the approved documents")
        problems += previous_problems(data["jobs"]["build"]["steps"])
    else:
        if any("deploy-pages" in u for u in uses) or any("environment" in j for j in jobs):
            problems.append("can deploy; only release-site.yml may")
        if "pull_request_target" in events:
            problems.append("pull_request_target runs foreign code with repository rights")
    return problems


def previous_problems(steps: list[dict]) -> list[str]:
    """Published versions never change: the build must carry over the site as deployed now.

    A step before the assembly takes the latest rollback point of an approved release, checks it
    against its list, and the assembly gets it as --previous (docs/publication/rollback.md)."""
    runs = [s.get("run", "") for s in steps]
    take = next((i for i, r in enumerate(runs) if "restore_site.py --latest" in r and "gh release download" in r), None)
    build = next((i for i, r in enumerate(runs) if "assemble_site.py" in r), None)
    if take is None:
        return ["the site as deployed now is not taken, so version folders are not protected"]
    problems = []
    if steps[take].get("if") != "inputs.restore == ''":
        problems.append("the site as deployed now is not taken for every release")
    if not re.search(r'restore_site\.py "previous-archive/\$name\.tar\.gz" "\$name" previous', runs[take]):
        problems.append("the site as deployed now is not checked against its list before it is used")
    deployed = runs[take].find("name=$(python publication/tools/check_deployed.py)")
    if deployed < 0 or deployed > runs[take].find("gh release download"):
        problems.append("the rollback point is not compared with the site deployed now (check_deployed.py) before it is used")
    for i, r in enumerate(runs):
        if "SHA256SUMS" in r and "sha256sum" in r and ("assemble_site.py" in r or "restore_site.py" in r):
            if "! -path ./site-manifest.sha256" not in r or "site/site-manifest.sha256" not in r:
                problems.append(f"step {i + 1} does not give the site its manifest (site-manifest.sha256), "
                                "so the next release cannot see which rollback point is deployed")
    if build is None or build < take:
        problems.append("the site as deployed now is taken after the assembly")
    elif not re.search(r"assemble_site\.py [^\n]*\"\$\{previous\[@\]\}\"", runs[build]) or "previous=(--previous previous)" not in runs[build]:
        problems.append("the assembly does not get the site as deployed now (--previous)")
    elif "[ -d previous ] ||" not in runs[build]:
        problems.append("the assembly does not stop when a rollback point exists but was not taken")
    return problems


def main() -> int:
    files = sorted([*FOLDER.glob("*.yml"), *FOLDER.glob("*.yaml")])
    found = [f"{f.name}: {p}" for f in files for p in check(f.name, f.read_text(encoding="utf-8"))]
    print("\n".join(found) or f"OK: {len(files)} workflows; only {RELEASE} can publish, and only by hand")
    return 1 if found or RELEASE not in {f.name for f in files} else 0


if __name__ == "__main__":
    sys.exit(main())
