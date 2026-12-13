"""Prepare a release from the two verified build artifacts."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys


def output(*args):
    return subprocess.check_output(args, text=True).strip()


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


root = Path(__file__).resolve().parents[1]
out = root / "out"
lock = json.loads((root / "dependencies.lock").read_text())
version = output("dpkg-parsechangelog", "-l", root / "debian/changelog", "-S", "Version")
if sys.argv[1:] != [f"deb-v{version}"] or not re.fullmatch(r"\d+\.\d+\.\d+-\d+", version):
    sys.exit("Release tag must match deb-vX.Y.Z-N in debian/changelog")
deb = f"fcitx5-sloth_{version}_amd64.deb"
bundle = f"fcitx5-sloth_{version}_x86_64.flatpak"
inputs = out / "inputs"
if output("dpkg-deb", "-f", inputs / "deb" / deb, "Version") != version:
    sys.exit("Package version mismatch")
checksums = []
for kind, name in [("deb", deb), ("flatpak", bundle)]:
    folder = inputs / kind
    if {p.name for p in folder.iterdir()} != {name, "SHA256SUMS"}:
        sys.exit(f"Unexpected {kind} artifacts")
    line = f"{digest(folder / name)}  {name}\n"
    if (folder / "SHA256SUMS").read_text() != line:
        sys.exit(f"{kind} hash mismatch")
    checksums.append(line)

release = out / "release"
release.mkdir()
shutil.copyfile(inputs / "deb" / deb, release / deb)
shutil.copyfile(inputs / "flatpak" / bundle, release / bundle)
(release / "SHA256SUMS").write_text("".join(checksums))
commit = output("git", "rev-parse", "HEAD")
repo = os.environ.get("GITHUB_REPOSITORY", "bruce30262/sloth-zhuyin-linux")
docs = f"https://github.com/{repo}/blob/{commit}/downstream"
images = "、".join(lock["test_images"])
(out / "notes.md").write_text(f"""## 樹懶輸入法 · Fcitx5 社群打包版

請依桌面正在使用的 Fcitx5 選擇一份套件。兩者皆需 x86_64 和 SSE4.2，內含注音與聯想模型，可離線輸入。

| 使用環境 | 下載檔案 | 說明 |
|---|---|---|
| 原生 Fcitx5，Ubuntu {images} | `{deb}` | [安裝與移除]({docs}/README.md) |
| Flatpak Fcitx5 stable | `{bundle}` | [安裝與移除]({docs}/docs/FLATPAK.md) |

將所選套件與同版 `SHA256SUMS` 放在同一目錄，執行 `sha256sum --ignore-missing -c SHA256SUMS`，確認所選檔名顯示 OK 再安裝。

Flatpak 已在 X11 測試。GNOME、KDE Plasma 的 Wayland 桌面整合仍待驗證。首次安裝後請重新啟動 Fcitx5，並在設定加入「樹懶」。

[上游 Sloth](https://github.com/vieenrose/sloth-zhuyin-linux/tree/{lock['upstream_commit']}) · [打包原始碼](https://github.com/{repo}/tree/{commit})

部分核心程式與資料的散布許可仍待上游確認。
""")
