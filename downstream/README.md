# 樹懶輸入法 Sloth IME｜Fcitx5

支援繁體中文注音與英文混打。套件已包含模型與詞庫，安裝後可離線使用，無須自行編譯。

請依桌面正在使用的 Fcitx5 選擇一種安裝方式。

- 原生 Fcitx5（Ubuntu 24.04、26.04 amd64）請下載 `.deb`，依下方步驟安裝。
- Flatpak 版 Fcitx5（x86_64）請下載 `.flatpak`，依 [Flatpak 安裝說明](docs/FLATPAK.md) 操作。

曾從原始碼安裝的使用者，請先查看[舊版處理方式](docs/DEPENDENCIES.md#從原始碼安裝過樹懶)。

## 安裝或升級

1. 開啟 [最新版本的下載頁面](https://github.com/bruce30262/sloth-zhuyin-linux/releases/latest)，在 **Assets** 下載檔名為 `fcitx5-sloth_版本號_amd64.deb` 的檔案。兩個 Ubuntu 版本共用同一份套件。
2. 在下載資料夾開啟終端機，確認資料夾裡只有一份樹懶的 `.deb`，再執行以下指令。

   ```bash
   sudo apt install ./fcitx5-sloth_*_amd64.deb
   ```

3. 登出桌面後重新登入。首次使用時，開啟 **Fcitx 5 設定**，搜尋「樹懶」，將它加入輸入法清單並套用。

切換到「樹懶」，輸入 `su3cl3`（ㄋㄧˇ ㄏㄠˇ）再按 Enter。看到「你好」就表示可以正常輸入。輕按 Shift 可切換中英文模式。

[系統需求、下載驗證與疑難排解](docs/DEPENDENCIES.md)

## 移除

先切換到其他輸入法，再執行以下指令。移除後請重新登入。個人設定和學習資料會保留在家目錄。

```bash
systemctl --user stop slothd.service
sudo apt purge fcitx5-sloth
```
