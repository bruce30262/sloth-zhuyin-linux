# 系統需求與疑難排解

本頁適用於原生 Fcitx5 的 `.deb`。使用 Flatpak 版請看 [Flatpak 安裝說明](FLATPAK.md)。APT 會處理系統相依套件，可能需要連網。注音轉換、次詞聯想模型和推論所需的函式庫都已內含，無須另裝 AI 工具。

## 安裝前檢查

| 項目 | 需求 | 檢查方式 |
|---|---|---|
| 系統 | Ubuntu 24.04 或 26.04 | 執行 `lsb_release -ds` |
| 架構 | amd64 | 執行 `dpkg --print-architecture` |
| 處理器 | 支援 SSE4.2 | 執行 `grep -m1 -ow sse4_2 /proc/cpuinfo`，應顯示 `sse4_2` |
| 輸入法 | 桌面使用原生 Fcitx5 | 執行 `fcitx5 -v` 查看版本。Flatpak 版無法載入 `.deb` 內的外掛 |
| 背景服務 | systemd 使用者工作階段 | 在桌面終端機執行 `systemctl --user status`，確認可連上使用者服務 |

## 驗證下載檔案（選用）

從[同一個發行版本](https://github.com/bruce30262/sloth-zhuyin-linux/releases/latest)下載 `SHA256SUMS`，與該版本的 `.deb` 放在同一資料夾。在該資料夾執行以下指令。

```bash
sha256sum --ignore-missing -c SHA256SUMS
```

確認 **目標 .deb 檔名** 旁顯示 `OK` 或「成功」後，再依[安裝步驟](../README.md#安裝或升級)操作。若驗證失敗或沒有列出該檔案，請重新下載同一版本的兩個檔案。

## 從原始碼安裝過樹懶

先備份個人設定與詞庫。執行 `systemctl --user cat slothd.service` 查看服務來源。若服務來自家目錄的 `~/.config/systemd/user/slothd.service`，請先完成步驟 1 和 2，避免它覆蓋新版設定。若沒有這個檔案，直接從步驟 3 開始。

1. 執行 `systemctl --user disable --now slothd.service` 停用舊服務。
2. 將家目錄中的舊服務檔移到備份位置，再執行 `systemctl --user daemon-reload`。
3. 依原建置目錄的 `install_manifest.txt` 核對舊版安裝檔，只移除確認屬於手動安裝的檔案。保留其他輸入法共用的檔案。
4. 回到[安裝步驟](../README.md#安裝或升級)安裝新版。

## 找不到「樹懶」或無法選字

- **找不到輸入法** — 確認桌面正在使用原生 Fcitx5。開啟 Fcitx 5 設定，取消「只顯示目前語言」篩選後再搜尋「樹懶」。
- **可以輸入注音，但沒有候選字** — 執行 `systemctl --user status slothd.service`。正常狀態為 `active (running)`。若服務未啟動，執行 `systemctl --user restart slothd.service` 後再試。
- **升級後仍使用舊版** — 完整登出所有桌面工作階段再登入，或重新開機。若仍有問題，執行 `systemctl --user cat slothd.service`，確認啟動的程式是 `/usr/lib/sloth-ime/slothd_slothe`。

若問題持續，可執行 `journalctl --user -u slothd.service -b -n 20 --no-pager` 查看最近的錯誤訊息。分享紀錄前請移除個人資料與輸入內容。

## 元件來源與授權

[模型](https://huggingface.co/Luigi/sloth-ime-models)標示 Apache-2.0，[llama.cpp](https://github.com/ggml-org/llama.cpp/blob/bc0ef001bc13992e14fa829143eb4bc6cad8d6fd/LICENSE) 與 nlohmann/json 標示 MIT，Fcitx5 介面檔案標示 LGPL-2.1-or-later。部分核心程式、詞表與圖示的散布授權仍待確認。安裝後可在 `/usr/share/doc/fcitx5-sloth/` 查看授權說明和相依元件版本。
