"""Verify PGL logo provenance, processed files and the offline HTML embedding."""

from __future__ import annotations

import base64
import hashlib
import json
from pathlib import Path
import re
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SOURCE_PAGE = "https://www.pglesports.com/cs2/pgl-major-singapore-2026/"


def main() -> None:
    credits = json.loads((ROOT / "assets" / "credits.json").read_text(encoding="utf-8"))
    assert len(credits) == 32, f"Expected 32 credits, got {len(credits)}"
    ids = [item["id"] for item in credits]
    assert len(set(ids)) == 32, "Duplicate internal IDs"
    assert len({item["sourceImage"] for item in credits}) == 32, "Duplicate source images"

    for item in credits:
        assert item["sourcePage"] == SOURCE_PAGE
        assert item["sourceImage"].startswith(
            "https://www.pglesports.com/images/CS2_events/PglMajorSingapore/teams/"
        )
        original = ROOT / item["originalPath"]
        assert original.is_file(), original
        assert hashlib.sha256(original.read_bytes()).hexdigest() == item["sha256"], item["id"]
        processed = ROOT / item["path"]
        assert processed.is_file(), processed
        with Image.open(processed) as image:
            assert image.size == (192, 192), (item["id"], image.size)
            assert image.mode == "RGBA", (item["id"], image.mode)

    html = (ROOT / "dist" / "CS-Major-模拟器.html").read_text(encoding="utf-8")
    match = re.search(r"window\.TEAM_LOGOS = (\{.*?\});", html, re.DOTALL)
    assert match, "Missing window.TEAM_LOGOS"
    embedded = json.loads(match.group(1))
    assert set(embedded) == set(ids), "Embedded IDs do not match credits.json"
    for item in credits:
        prefix = "data:image/png;base64,"
        assert embedded[item["id"]].startswith(prefix), item["id"]
        payload = base64.b64decode(embedded[item["id"]][len(prefix):])
        assert payload == (ROOT / item["path"]).read_bytes(), item["id"]

    for item in credits:
        team_match = re.search(
            r"\{ id: '" + re.escape(item["id"]) +
            r"',\s+name: '([^']*)',\s+short: '([^']*)'", html
        )
        assert team_match, f"Missing team definition: {item['id']}"
        assert team_match.group(1) == item["team"], f"Wrong display name: {item['id']}"
        assert team_match.group(2) == item["short"], f"Wrong abbreviation: {item['id']}"

    meta_match = re.search(r"window\.TEAM_LOGO_META = (\{.*?\});", html, re.DOTALL)
    assert meta_match, "Missing TEAM_LOGO_META"
    expected_meta = {key: {"dark": True} for key in ("liquid", "mongolz", "spirit", "thieves")}
    assert json.loads(meta_match.group(1)) == expected_meta, "Outdated logo metadata"

    for legacy in ("logos_downloaded", "logos_v2", "logos_src"):
        assert not (ROOT / "assets" / legacy).exists(), f"Legacy directory still exists: {legacy}"
    assert (ROOT / "THIRD_PARTY.md").is_file()
    print("Verified: 32 official sources, hashes, PNGs, HTML embeds, official names and abbreviations")


if __name__ == "__main__":
    main()
