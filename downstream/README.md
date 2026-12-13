# Sloth IME 原生 Fcitx5 套件

此目錄維護 Ubuntu 24.04、26.04 amd64 的社群打包版本。請從 [Releases](https://github.com/bruce30262/sloth-zhuyin-linux/releases) 下載 .deb。核心、詞表及圖示等散布許可仍待確認。詳見[依賴與授權紀錄](docs/DEPENDENCIES.md)。

## 建置

在 repo 根目錄執行。建置端需要 Linux amd64、Bash、Python 3、Docker Engine 及網路。編譯器和 Debian 工具都裝在容器。預設平行工作數為 8，記憶體有限時可調低。

```bash
JOBS=4 ./downstream/scripts/build-deb.sh
(cd downstream/out && sha256sum -c SHA256SUMS)
```

腳本以 [dependencies.lock](dependencies.lock) 指定的映像安裝工具，下載固定版本的 llama.cpp 與 60M 模型至 downstream/out/cache。內容符合雜湊時可重用快取。第二個容器關閉網路，再次驗證七個輸入，從原始碼編譯，使用 debhelper 產出套件。APT 依賴未鎖版，兩次建置的套件雜湊可能不同。套件版本取自 [debian/changelog](debian/changelog)。上游 install.sh 不參與此流程。

## 建置與支援政策

維護者請參閱[同步上游與正式發版](docs/MAINTENANCE.md)。

以 Ubuntu 24.04 amd64 編譯一次，對同一份 .deb 平行執行 24.04、26.04 容器驗收。每個容器都會核對系統版本及同一個 SHA256。任一版本失敗，整體驗收也會失敗。要新增測試版本，請在 dependencies.lock 的 test_images 加入固定 digest 的映像。build.ubuntu 指定其中的建置基底。

[下游 CI](../.github/workflows/deb-build.yml) 在 PR 至 downstream、push 至 downstream 或手動觸發時執行。在同一個 runner 執行建置與測試，不上傳 .deb。上游 ci.yml 另有自己的觸發條件。只有推送與 changelog 一致的 deb-v* 標籤才會觸發[發版流程](../.github/workflows/deb-release.yml)。

預計 2028 年 11 月重新評估最低支援版本。若 Fcitx5 API、工具鏈、安全更新或相容性需求改變則提前評估。新 LTS 先加入測試，單一套件無法相容時再考慮分開建置。

## 容器驗收

```bash
python3 downstream/tests/test-matrix.py downstream/out/fcitx5-sloth_0.3.0-4_amd64.deb
```

各版本的測試紀錄放在 downstream/out/ 下。單獨重測可執行 `./downstream/tests/test-deb.sh 套件路徑 26.04`。

測試會建立一次性 Ubuntu 容器，透過 APT 安裝本機套件與執行依賴，檢查無編譯工具後再加入測試用 Python。Ubuntu 容器預設略過翻譯檔，測試在容器內允許安裝 Sloth 的繁中翻譯與鎖定檔，並逐一驗證安裝後的模型及資料雜湊。

斷網後以一般使用者載入外掛、檢查圖示快取與使用者服務啟用連結，再依 unit 的 ExecStart 啟動 daemon，測試注音轉換和次詞預測，最後清除套件。測試沒有圖形桌面或完整登入工作階段，不能驗證實際面板、按鍵及登入啟動。這些項目由桌面 VM 另測。

## 桌面安裝

適用於 Ubuntu 24.04、26.04 amd64、支援 SSE4.2 的 CPU、systemd 使用者工作階段和原生 Fcitx5。套件內含模型，安裝時 APT 可能需要連網取得系統依賴。Linux Mint 22.2 Cinnamon / X11 已用 0.3.0-3 完成 VM 測試。Flatpak 版 Fcitx5 無法使用此原生 addon。

若曾用原始碼安裝，先備份個人資料並依舊安裝清單移除舊版。特別注意 ~/.config/systemd/user/slothd.service 會遮蔽套件提供的同名服務。請先確認沒有舊 daemon 正在執行。套件不會自行刪除使用者家目錄的檔案。

```bash
sudo apt install ./fcitx5-sloth_0.3.0-4_amd64.deb
```

確認桌面已使用原生 Fcitx5，安裝或升級後完整登出再登入（若有其他工作階段持續執行，可重新開機），在 Fcitx5 設定中加入「樹懶」。systemd 會為使用者工作階段啟用服務。可用以下指令查看實際執行路徑與狀態。

```bash
systemctl --user status slothd.service
systemctl --user cat slothd.service
```

daemon 及私有函式庫位於 /usr/lib/sloth-ime，模型與詞表在 /usr/share/sloth。外掛和翻譯使用 libsloth.so 與 fcitx5-sloth.mo，不覆蓋新酷音的翻譯。套件透過 hicolor 主題的 dpkg trigger 更新快取。

## 移除

先切換到其他輸入法，在目前工作階段停止服務。若另有其他使用者登入，請一併結束其 Sloth 工作階段。

```bash
systemctl --user stop slothd.service
sudo apt purge fcitx5-sloth
```

重新登入以卸載已載入的外掛。個人學習資料保留在使用者目錄。
