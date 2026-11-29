"""Build the portable Windows x64 Electron distribution."""

from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[1]
MIRROR = "https://npmmirror.com/mirrors/electron/"


def download(version: str, destination: Path) -> None:
    cache = ROOT / "tmp" / "electron-cache"
    script = (
        "const {downloadArtifact}=require('@electron/get');"
        "downloadArtifact({version:process.argv[1],artifactName:'electron',"
        "platform:'win32',arch:'x64',cacheRoot:process.argv[2]})"
        ".then(path=>console.log(path)).catch(error=>{console.error(error);process.exit(1)})"
    )
    node = os.environ.get("npm_node_execpath") or shutil.which("node") or "node"
    result = subprocess.run(
        [node, "-e", script, version, str(cache)],
        cwd=ROOT,
        env={**os.environ, "ELECTRON_MIRROR": MIRROR},
        capture_output=True,
        text=True,
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or result.stdout.strip())
    downloaded = Path(result.stdout.strip().splitlines()[-1])
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(downloaded, destination)


def main() -> None:
    package = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
    electron_version = package["devDependencies"]["electron"].lstrip("^~")
    archive = ROOT / "tmp" / f"electron-v{electron_version}-win32-x64.zip"
    if not archive.is_file():
        download(electron_version, archive)
    if not zipfile.is_zipfile(archive):
        raise RuntimeError(f"Invalid Electron archive: {archive}")

    output = ROOT / "release" / "Major-Simulator-win32-x64"
    if output.exists():
        shutil.rmtree(output)
    output.mkdir(parents=True)
    with zipfile.ZipFile(archive) as electron_zip:
        electron_zip.extractall(output)

    (output / "electron.exe").replace(output / "Major-Simulator.exe")
    default_app = output / "resources" / "default_app.asar"
    if default_app.exists():
        default_app.unlink()

    app = output / "resources" / "app"
    (app / "electron").mkdir(parents=True)
    (app / "dist").mkdir()
    runtime_package = {
        key: package[key] for key in ("name", "version", "description", "main", "license")
    }
    (app / "package.json").write_text(
        json.dumps(runtime_package, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    for name in ("main.cjs", "icon.ico", "icon.png"):
        shutil.copy2(ROOT / "electron" / name, app / "electron" / name)
    shutil.copy2(ROOT / "dist" / "CS-Major-模拟器.html", app / "dist" / "CS-Major-模拟器.html")
    for name in ("LICENSE", "THIRD_PARTY.md"):
        shutil.copy2(ROOT / name, output / name)

    (output / "使用说明.txt").write_text(
        "Major 模拟器 · CS2 Major 赛程 / Pick'Em\n\n"
        "双击 Major-Simulator.exe 运行。\n"
        "无需安装或连接网络，请保留 EXE 同目录下的其他运行文件。\n"
        "赛果与 Pick'Em 数据只保存在本机。\n",
        encoding="utf-8",
    )
    print(f"Built: {output / 'Major-Simulator.exe'}")


if __name__ == "__main__":
    main()
