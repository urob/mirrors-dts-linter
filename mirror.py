# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "httpx",
# ]
# ///

import json
import subprocess
from pathlib import Path

import httpx


def get_latest_npm_version(package: str) -> str:
    r = httpx.get(f"https://registry.npmjs.org/{package}/latest", timeout=30)
    r.raise_for_status()
    return r.json()["version"]


def get_current_version() -> str:
    return json.loads(Path("package.json").read_text())["version"]


def update_package_json(version: str) -> None:
    pkg = json.loads(Path("package.json").read_text())
    pkg["version"] = version
    Path("package.json").write_text(json.dumps(pkg, indent=2) + "\n")


def replace_in_file(file: str, old: str, new: str) -> None:
    path = Path(file)
    text = path.read_text()
    if old not in text:
        raise SystemExit(f"{old!r} not found in {file}")
    path.write_text(text.replace(old, new))


def git(*args: str) -> None:
    subprocess.run(["git", *args], check=True)


def main() -> None:
    current = get_current_version()
    latest = get_latest_npm_version("dts-linter")

    if current == latest:
        print(f"No change v{current}")
        return

    print(f"Updating {current} -> {latest}")
    update_package_json(latest)
    replace_in_file("README.md", f"v{current}", f"v{latest}")
    replace_in_file(".pre-commit-hooks.yaml", f"dts-linter@{current}", f"dts-linter@{latest}")

    tag = f"v{latest}" if not latest.startswith("v") else latest
    git("add", "package.json", "README.md", ".pre-commit-hooks.yaml")
    git("commit", "-m", f"Mirror {tag}")
    git("tag", "-a", tag, "-m", f"Mirror {tag}")


if __name__ == "__main__":
    main()
