"""Download the 32 team logos used by PGL's Singapore Major 2026 page.

Run from any directory. HTTP(S)_PROXY environment variables are respected.
The generated credits.json records both the original and processed asset paths.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
from urllib.parse import urljoin
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "logos_pgl"
ORIGINAL = OUT / "original"
SOURCE_PAGE = "https://www.pglesports.com/cs2/pgl-major-singapore-2026/"
RETRIEVED_AT = "2026-11-29"

ID_MAP = {
    "wildcard": "wildcard",
    "ninjas_in_pyjamas": "nip",
    "falcons": "falcons",
    "heroic": "heroic",
    "nemiga_gaming": "nemiga",
    "astralis": "astralis",
    "natus_vincere": "navi",
    "imperial_esports": "imperial",
    "the_mongolz": "mongolz",
    "lynn_vision_gaming": "lynnvision",
    "chinggis_warriors": "chinggis",
    "flyquest": "flyquest",
    "bb_team": "betboom",
    "mouz": "mouz",
    "9z_globant": "9z",
    "liquid": "liquid",
    "pvision": "parivision",
    "furia": "furia",
    "gosh": "bcgame",
    "vitality": "vitality",
    "faze_clan": "faze",
    "fut_esports": "fut",
    "100_thieves": "thieves",
    "legacy": "legacy",
    "mibr": "mibr",
    "spirit": "spirit",
    "eternal_fire": "eternalfire",
    "dendele": "dendele",
    "aurora_gaming": "aurora",
    "m80": "m80",
    "the_one": "onewin",
    "g2_esports": "g2",
}


def fetch(url: str) -> bytes:
    request = Request(url, headers={"User-Agent": "CS-Major-Sim asset attribution/1.0"})
    with urlopen(request, timeout=60) as response:
        if response.status != 200:
            raise RuntimeError(f"HTTP {response.status}: {url}")
        return response.read()


def main() -> None:
    ORIGINAL.mkdir(parents=True, exist_ok=True)
    html = fetch(SOURCE_PAGE).decode("utf-8")
    script_match = re.search(
        r'src="([^"]*/app/cs2/pgl-major-singapore-2026/page-[^"]+\.js)"', html
    )
    if not script_match:
        raise RuntimeError("Could not find the PGL event page script")
    script_url = urljoin(SOURCE_PAGE, script_match.group(1))
    script = fetch(script_url).decode("utf-8")

    teams_start = script.find("var D=Object.fromEntries")
    teams_end = script.find(",B={", teams_start)
    if teams_start < 0 or teams_end < 0:
        raise RuntimeError("Could not locate the PGL team-name mapping")
    teams_block = script[teams_start:teams_end]
    team_pattern = re.compile(r'("[^"]+"|[A-Za-z0-9_]+):\["([^"]+)","([^"]+)"\]')
    teams = {}
    for match in team_pattern.finditer(teams_block):
        key = match.group(1).strip('"')
        teams[key] = {"tag": match.group(2), "name": match.group(3)}

    set_match = re.search(r"P=new Set\((\[[^\]]*\])\),Z=new Set\((\[[^\]]*\])\)", script)
    if not set_match:
        raise RuntimeError("Could not locate the PGL image-format sets")
    webp_keys = set(json.loads(set_match.group(1)))
    svg_keys = set(json.loads(set_match.group(2)))

    missing = set(ID_MAP) - set(teams)
    if missing:
        raise RuntimeError(f"Missing teams on PGL page: {sorted(missing)}")

    credits = []
    for pgl_key, local_id in ID_MAP.items():
        if pgl_key in svg_keys:
            extension = "svg"
        elif pgl_key in webp_keys:
            extension = "webp"
        else:
            raise RuntimeError(f"No known PGL image format for {pgl_key}")
        filename = f"{pgl_key}.{extension}"
        source_image = urljoin(
            SOURCE_PAGE, f"/images/CS2_events/PglMajorSingapore/teams/{filename}"
        )
        payload = fetch(source_image)
        original_relative = f"assets/logos_pgl/original/{filename}"
        (ROOT / original_relative).write_bytes(payload)
        credits.append(
            {
                "id": local_id,
                "team": teams[pgl_key]["name"],
                "short": teams[pgl_key]["tag"],
                "path": f"assets/logos_pgl/{local_id}.png",
                "originalPath": original_relative,
                "sourcePage": SOURCE_PAGE,
                "sourceImage": source_image,
                "art": "PGL 新加坡 Major 2026 官网队标",
                "retrievedAt": RETRIEVED_AT,
                "processing": "保留原设计与透明通道，裁切透明边缘，等比缩放并居中到 192 × 192 透明 PNG",
                "sha256": hashlib.sha256(payload).hexdigest(),
            }
        )
        print(f"Downloaded {teams[pgl_key]['name']}: {filename} ({len(payload)} bytes)")

    credits_path = ROOT / "assets" / "credits.json"
    credits_path.write_text(json.dumps(credits, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Saved {len(credits)} original logos and {credits_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
