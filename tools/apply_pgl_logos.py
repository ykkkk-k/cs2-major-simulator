"""Embed the processed PGL logos into the offline single-file simulator."""

from __future__ import annotations

import base64
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
CREDITS = ROOT / "assets" / "credits.json"
HTML = ROOT / "dist" / "CS-Major-模拟器.html"


def main() -> None:
    credits = json.loads(CREDITS.read_text(encoding="utf-8"))
    logos = {}
    for item in credits:
        path = ROOT / item["path"]
        payload = base64.b64encode(path.read_bytes()).decode("ascii")
        logos[item["id"]] = "data:image/png;base64," + payload
    if len(logos) != 32:
        raise RuntimeError(f"Expected 32 logos, got {len(logos)}")

    source = HTML.read_text(encoding="utf-8")
    replacement = "window.TEAM_LOGOS = " + json.dumps(logos, separators=(",", ":")) + ";"
    updated, count = re.subn(
        r"window\.TEAM_LOGOS = \{.*?\};", lambda _: replacement, source, count=1, flags=re.DOTALL
    )
    if count != 1:
        raise RuntimeError("Could not find the window.TEAM_LOGOS assignment")
    HTML.write_text(updated, encoding="utf-8")
    print(f"Embedded {len(logos)} PGL logos into {HTML.name}")


if __name__ == "__main__":
    main()
