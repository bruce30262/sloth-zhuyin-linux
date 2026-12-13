"""Prepare a release from the exact deb already verified by test-matrix.py."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile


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
stem = f"fcitx5-sloth_{version}_amd64"
deb = out / (stem + ".deb")
if output("dpkg-deb", "-f", deb, "Version") != version:
    sys.exit("Package version mismatch")
sha = digest(deb)
if f"{sha}  {deb.name}" not in (out / "SHA256SUMS").read_text().splitlines():
    sys.exit("Package hash mismatch")
commit = output("git", "rev-parse", "HEAD")
repo = os.environ.get("GITHUB_REPOSITORY", "bruce30262/sloth-zhuyin-linux")
release = out / "release"
release.mkdir()
shutil.copyfile(deb, release / deb.name)
shutil.copyfile(out / (stem + ".buildinfo"), release / (stem + ".buildinfo"))
info = dict(version=version, commit=commit, package_sha256=sha, **lock)
(release / "build-info.json").write_text(json.dumps(info, indent=2) + "\n")
with tempfile.TemporaryDirectory() as tmp:
    subprocess.run(["dpkg-deb", "-x", deb, tmp], check=True)
    docs = Path(tmp) / "usr/share/doc/fcitx5-sloth"
    with tarfile.open(release / "third-party-licenses.tar.gz", "w:gz") as archive:
        for name in ["copyright", "LICENSE.llama", "DEPENDENCIES.md"]:
            archive.add(docs / name, arcname=f"licenses/{name}")
        for name in ["Apache-2.0", "LGPL-2.1"]:
            archive.add(Path("/usr/share/common-licenses") / name, arcname=f"licenses/{name}")
checks = [f"{digest(path)}  {path.name}\n" for path in sorted(release.iterdir())]
(release / "SHA256SUMS").write_text("".join(checks))
images = "、".join(lock["test_images"])
(out / "notes.md").write_text(f"""## 原生 Fcitx5 社群打包版

Ubuntu {images} amd64 容器已驗證同一份套件。需要 SSE4.2、systemd 使用者工作階段及原生 Fcitx5。Flatpak 版 Fcitx5 無法載入此套件。

內含 12M 注音模型、60M 聯想模型、解碼服務與私有函式庫。安裝時 APT 可能需連網取得系統依賴，使用時可離線。

### 安裝與升級

若曾從原始碼安裝，請先備份設定、停用舊服務並移除舊檔。家目錄的 slothd.service 會蓋過套件設定。下載 .deb 和 SHA256SUMS 到同一目錄後執行

```bash
grep '  {deb.name}$' SHA256SUMS | sha256sum -c -
sudo apt install ./{deb.name}
```

完整登出再登入或重新開機，於 Fcitx5 設定加入「樹懶」。[安裝與移除說明](https://github.com/{repo}/blob/{commit}/downstream/README.md)

### 來源

[上游 Sloth](https://github.com/vieenrose/sloth-zhuyin-linux/tree/{lock['upstream_commit']}) · [本次打包原始碼](https://github.com/{repo}/tree/{commit}) · [依賴及授權紀錄](https://github.com/{repo}/blob/{commit}/downstream/docs/DEPENDENCIES.md)

部分核心程式與資料的散布許可仍待上游確認。build-info.json 記錄模型、建置映像與來源版本。
""")
