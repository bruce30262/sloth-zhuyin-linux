# 同步上游與發布 Fcitx5 套件

原作者 repo 使用 upstream，自己的 fork 使用 origin。main 保持上游鏡像，套件與 CI 放在 downstream。以下命令使用 Bash，在 repo 根目錄執行。同步檢查需要 Git 2.38 以上和 Python 3。

## 檢查新版本

新 clone 的工作區若還沒有 upstream，執行一次 `git remote add upstream https://github.com/vieenrose/sloth-zhuyin-linux.git`。

```bash
git switch downstream
git pull --ff-only origin downstream
git status --short
./downstream/scripts/check-upstream.sh
```

檢查器更新 upstream/main 及 v* 標籤，從已合併至上游 main 的 vX.Y.Z 正式標籤挑選最新版。也可指定標籤，例如 `./downstream/scripts/check-upstream.sh v0.3.0`。它不修改本機分支、工作目錄或遠端 repo。

- 顯示 Already synchronized 時，鎖定的上游版本已一致，無需發布。
- 若列出差異及一個 tree ID，代表模擬合併成功。仍需檢查變動和實測。
- 較舊或分岔的版本、標籤衝突和合併衝突會回傳非零狀態。查明原因後再繼續，避免覆蓋 upstream 標籤。

## 準備同步分支

先提交或收好本機修改。將下方 tag 替換成檢查過的正式版本。上游 main 可能有尚未發版的程式，因此 downstream 只合併指定標籤。

```bash
tag=v0.4.0
git switch main
git merge --ff-only upstream/main
git push origin main
git switch downstream
git switch -c "sync/upstream-$tag"
git merge --no-ff "$tag"
```

遇到衝突可在同步分支解決，或用 `git merge --abort` 取消尚未完成的合併。檢查 addon、daemon 參數、資料檔路徑、相依元件、模型版本和原始碼授權。用 `git rev-parse "$tag^{commit}"` 取得完整上游 commit，更新 downstream/dependencies.lock 的 upstream_commit。比對模型原始來源後再更新 SHA256 和 bytes，避免直接接受未知變更。

## 建置、測試及合併

編輯 downstream/debian/changelog。新上游版本從 X.Y.Z-1 開始，包裝修正只遞增最後一碼。同步調整 README 的套件檔名。使用以下命令測試，並檢查暫存區只含預期檔案。

```bash
./downstream/scripts/build-deb.sh
version=$(dpkg-parsechangelog -l downstream/debian/changelog -S Version)
python3 downstream/tests/test-matrix.py "downstream/out/fcitx5-sloth_${version}_amd64.deb"
git add downstream
git diff --cached --check
git diff --cached --stat
git commit -m "Package $tag for native Fcitx5"
git push -u origin HEAD
```

在自己的 fork 建立 PR，base 選 downstream。確認相容性測試通過，並在 VM 檢查桌面輸入與升級。用 merge commit 或 fast-forward 保留上游祖先關係。Squash 或 rebase 若移除上游 merge，發版的 ancestry 檢查可能失敗。

## 正式發版

僅在需要公開發版時執行。先檢查 changelog 和將發布的 commit，再推送單一新標籤。

```bash
git switch downstream
git pull --ff-only origin downstream
git log -1 --oneline
version=$(dpkg-parsechangelog -l downstream/debian/changelog -S Version)
git tag -a "deb-v$version" -m "Sloth IME Fcitx5 $version"
git push origin "refs/tags/deb-v$version"
```

[發版 workflow](../../.github/workflows/deb-release.yml) 會重新建置一次、測試該份套件，在兩個容器皆通過後才建立 GitHub Release。一般 push 只跑相容性驗證。發版使用 GitHub Actions 內建權限，沒有額外的發版金鑰。可從 [Actions](https://github.com/bruce30262/sloth-zhuyin-linux/actions) 檢查進度。

下載全部五份發版檔案到同一目錄，執行 `sha256sum -c SHA256SUMS`，再比對 build-info.json 的 commit 和套件版本。若只有暫時性下載問題且尚未發布，可重跑失敗的工作。若需修正已發布的檔案，請遞增套件修訂號並建立新標籤，保留舊版本可追溯性。

## 演練結果

2026-12-13 於隔離 clone 以 v0.2.2 為基底，套用下游打包檔並將 upstream_commit 指向舊版。模擬及實際合併 v0.3.0 均無衝突。更新鎖定檔後，除新增檢查器外，整棵工作樹與 deb-v0.3.0-4 一致。七項雜湊校驗通過，重複檢查顯示已同步，指定舊版時被拒絕。這是歷史版本演練，沒有更動遠端 main。
