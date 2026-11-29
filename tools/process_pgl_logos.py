"""Convert downloaded PGL SVG/WebP logos to trimmed 192 x 192 transparent PNGs.

Chrome or Edge is required because Pillow does not rasterize SVG files.
"""

from __future__ import annotations

import base64
import html as html_lib
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
CREDITS = ROOT / "assets" / "credits.json"
OUT = ROOT / "assets" / "logos_pgl"


def find_browser() -> str:
    for command in ("chrome", "msedge"):
        found = shutil.which(command)
        if found:
            return found
    candidates = [
        Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
        Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
    ]
    for candidate in candidates:
        if candidate.exists():
            return str(candidate)
    raise RuntimeError("Chrome or Edge is required to rasterize SVG logos")


def main() -> None:
    credits = json.loads(CREDITS.read_text(encoding="utf-8"))
    items = [
        {"id": item["id"], "src": "../" + item["originalPath"]}
        for item in credits
    ]
    script = r"""
const items = __ITEMS__;
function rasterize(item) {
  return new Promise((resolve, reject) => {
    const img = new Image();
    img.onload = () => {
      try {
        const source = document.createElement('canvas');
        source.width = img.naturalWidth;
        source.height = img.naturalHeight;
        const sourceCtx = source.getContext('2d', {willReadFrequently: true});
        sourceCtx.drawImage(img, 0, 0);
        const pixels = sourceCtx.getImageData(0, 0, source.width, source.height).data;
        let left = source.width, top = source.height, right = -1, bottom = -1;
        for (let y = 0; y < source.height; y++) {
          for (let x = 0; x < source.width; x++) {
            if (pixels[(y * source.width + x) * 4 + 3] > 8) {
              left = Math.min(left, x); top = Math.min(top, y);
              right = Math.max(right, x); bottom = Math.max(bottom, y);
            }
          }
        }
        if (right < left || bottom < top) throw new Error('Image has no visible pixels');
        const cropWidth = right - left + 1, cropHeight = bottom - top + 1;
        const scale = Math.min(168 / cropWidth, 168 / cropHeight);
        const width = Math.max(1, Math.round(cropWidth * scale));
        const height = Math.max(1, Math.round(cropHeight * scale));
        const output = document.createElement('canvas');
        output.width = 192; output.height = 192;
        const outputCtx = output.getContext('2d');
        outputCtx.imageSmoothingEnabled = true;
        outputCtx.imageSmoothingQuality = 'high';
        outputCtx.drawImage(
          source, left, top, cropWidth, cropHeight,
          Math.round((192 - width) / 2), Math.round((192 - height) / 2), width, height
        );
        resolve({id: item.id, data: output.toDataURL('image/png')});
      } catch (error) { reject(error); }
    };
    img.onerror = () => reject(new Error('Could not load ' + item.src));
    img.src = item.src;
  });
}
Promise.all(items.map(rasterize)).then(results => {
  document.getElementById('output').textContent = JSON.stringify({results});
}).catch(error => {
  document.getElementById('output').textContent = JSON.stringify({error: String(error)});
});
""".replace("__ITEMS__", json.dumps(items, ensure_ascii=False))
    document = "<!doctype html><meta charset='utf-8'><pre id='output'></pre><script>" + script + "</script>"

    with tempfile.TemporaryDirectory(prefix="cs-major-logo-") as temp:
        temp_path = Path(temp)
        converter = ROOT / "tools" / "_convert_logos.html"
        converter.write_text(document, encoding="utf-8")
        try:
            command = [
                find_browser(), "--headless=new", "--disable-gpu", "--no-sandbox",
                "--allow-file-access-from-files", f"--user-data-dir={temp_path / 'profile'}",
                "--virtual-time-budget=30000", "--dump-dom", converter.as_uri(),
            ]
            result = subprocess.run(command, capture_output=True, text=True, timeout=90, cwd=temp_path)
        finally:
            converter.unlink(missing_ok=True)
    if result.returncode != 0:
        raise RuntimeError(result.stderr[-2000:])
    match = re.search(r'<pre id="output">(.*?)</pre>', result.stdout, re.DOTALL)
    if not match:
        raise RuntimeError("Browser did not return converted images: " + result.stdout[-1000:])
    payload = json.loads(html_lib.unescape(match.group(1)))
    if "error" in payload:
        raise RuntimeError(payload["error"])

    results = {item["id"]: item["data"] for item in payload["results"]}
    for item in credits:
        data_url = results[item["id"]]
        prefix = "data:image/png;base64,"
        if not data_url.startswith(prefix):
            raise RuntimeError(f"Unexpected data URL for {item['id']}")
        png = base64.b64decode(data_url[len(prefix):])
        path = OUT / f"{item['id']}.png"
        path.write_bytes(png)
        with Image.open(path) as image:
            if image.size != (192, 192) or image.mode != "RGBA":
                raise RuntimeError(f"Invalid output for {item['id']}: {image.size} {image.mode}")
        print(f"Saved {path.relative_to(ROOT)} ({len(png)} bytes)")
    print(f"Processed {len(results)} PGL logos")


if __name__ == "__main__":
    main()
