"""Synchronize display names and abbreviations with PGL's official event page."""

from __future__ import annotations

import json
from pathlib import Path
import re
from urllib.parse import urljoin

from fetch_pgl_logos import ID_MAP, ROOT, SOURCE_PAGE, fetch

DARK_LOGOS = {"mongolz", "liquid", "spirit", "thieves"}
SHORT_OVERRIDES = {"liquid": "TL"}


def official_teams() -> dict[str, dict[str, str]]:
    html = fetch(SOURCE_PAGE).decode("utf-8")
    script_match = re.search(
        r'src="([^"]*/app/cs2/pgl-major-singapore-2026/page-[^"]+\.js)"', html
    )
    if not script_match:
        raise RuntimeError("Could not find the PGL event page script")
    script = fetch(urljoin(SOURCE_PAGE, script_match.group(1))).decode("utf-8")
    start = script.find("var D=Object.fromEntries")
    end = script.find(",B={", start)
    if start < 0 or end < 0:
        raise RuntimeError("Could not locate the PGL team-name mapping")
    pattern = re.compile(r'("[^"]+"|[A-Za-z0-9_]+):\["([^"]+)","([^"]+)"\]')
    return {
        match.group(1).strip('"'): {"short": match.group(2), "name": match.group(3)}
        for match in pattern.finditer(script[start:end])
    }


def main() -> None:
    teams = official_teams()
    credits_path = ROOT / "assets" / "credits.json"
    credits = json.loads(credits_path.read_text(encoding="utf-8"))
    by_id = {item["id"]: item for item in credits}
    html_path = ROOT / "dist" / "CS-Major-模拟器.html"
    source = html_path.read_text(encoding="utf-8")

    for pgl_key, local_id in ID_MAP.items():
        official = teams[pgl_key]
        official["short"] = SHORT_OVERRIDES.get(local_id, official["short"])
        by_id[local_id]["team"] = official["name"]
        by_id[local_id]["short"] = official["short"]
        pattern = re.compile(
            r"(?P<prefix>\{ id: '" + re.escape(local_id) +
            r"',\s+name: ')(?P<name>[^']*)(?P<middle>',\s+short: ')(?P<short>[^']*)(?P<suffix>')"
        )
        match = pattern.search(source)
        if not match:
            raise RuntimeError(f"Could not find team definition for {local_id}")
        old_name, old_short = match.group("name"), match.group("short")
        replacement = (
            match.group("prefix") + official["name"] + match.group("middle") +
            official["short"] + match.group("suffix")
        )
        source, count = pattern.subn(replacement, source, count=1)
        if count != 1:
            raise RuntimeError(f"Could not update team definition for {local_id}")
        if (old_name, old_short) != (official["name"], official["short"]):
            print(f"{local_id}: {old_name} / {old_short} -> {official['name']} / {official['short']}")

    credits_path.write_text(json.dumps(credits, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    metadata = {team_id: {"dark": True} for team_id in sorted(DARK_LOGOS)}
    source, count = re.subn(
        r"window\.TEAM_LOGO_META = \{.*?\};",
        "window.TEAM_LOGO_META = " + json.dumps(metadata, separators=(",", ":")) + ";",
        source,
        count=1,
        flags=re.DOTALL,
    )
    if count != 1:
        raise RuntimeError("Could not update TEAM_LOGO_META")
    html_path.write_text(source, encoding="utf-8")
    print(f"Updated {len(ID_MAP)} official names, abbreviations and current logo metadata")


if __name__ == "__main__":
    main()
