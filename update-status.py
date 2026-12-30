"""Publishes how far the two flagship products are: commit count, first and last day.

Their repositories are private, so the page cannot ask GitHub. This reads the copies on this
machine, writes status.json and pushes it when a number moved. Nothing else leaves the machine:
no commit message, no file name. A scheduled task runs it once a day.
"""
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
META = HERE.parents[2] / "meta_projects"
PRODUCTS = ("design-thinking-platform", "no-slop-code")


def git(folder, *words):
    return subprocess.run(["git", "-C", str(folder), *words], check=True, capture_output=True,
                          text=True, timeout=60, creationflags=0x08000000).stdout.strip()


def main():
    status = {}
    for name in PRODUCTS:
        days = git(META / name, "log", "--format=%cs").splitlines()
        status[name] = {"commits": len(days), "first": min(days), "last": max(days)}
    target = HERE / "status.json"
    text = json.dumps(status, indent=2) + "\n"
    if target.exists() and target.read_text(encoding="utf-8") == text:
        return
    git(HERE, "pull", "--ff-only", "--autostash")
    target.write_text(text, encoding="utf-8")
    git(HERE, "add", "status.json")
    git(HERE, "commit", "-m", "Update the status of the two products", "--", "status.json")
    git(HERE, "push")


if __name__ == "__main__":
    main()
