# Flatpak 版樹懶輸入法

這是給 Flatpak 版 Fcitx 5 使用的 x86_64 套件。模型和解碼器都在套件內，可離線輸入。安裝前請確認電腦支援 SSE4.2，桌面使用的是 Flatpak 版 Fcitx 5。

已在 X11 驗證輸入、聯想和圖示。GNOME 與 KDE Plasma 的 Wayland 桌面整合仍待驗證。

## 安裝與升級

1. 執行以下指令查看 Fcitx 5 的安裝範圍，並確認執行中的應用程式包含 `org.fcitx.Fcitx5`。

   ```bash
   flatpak list --app --columns=application,installation
   flatpak ps
   ```

2. 從[下載頁面](https://github.com/bruce30262/sloth-zhuyin-linux/releases/latest)取得 `.flatpak` 和同版 `SHA256SUMS`，放在同一個目錄。只保留一個版本的樹懶安裝檔，在該目錄執行 `sha256sum --ignore-missing -c SHA256SUMS`，確認 **.flatpak 檔名** 旁顯示 `OK` 或「成功」。
3. 依 Fcitx 5 的安裝範圍選一條指令。升級時直接使用新版安裝檔。

   | 安裝範圍 | 指令 |
   |---|---|
   | system | `flatpak install --system ./fcitx5-sloth_*_x86_64.flatpak` |
   | user | `flatpak install --user ./fcitx5-sloth_*_x86_64.flatpak` |

4. 重新啟動 Flatpak 版 Fcitx 5。首次使用時，開啟 Fcitx 5 設定，搜尋「樹懶」並加入輸入法清單。切換到樹懶後輸入 `su3cl3` 並按 Enter，應顯示「你好」。

若找不到樹懶，請再次執行 `flatpak ps`。若桌面自動啟動了原生 Fcitx 5，請先退出原生版，再執行 `flatpak run org.fcitx.Fcitx5`。套件不會修改登入設定。

## 移除

先切換到其他輸入法，從 Fcitx 5 設定移除樹懶，退出 Fcitx 5。依原安裝範圍選一條指令，完成後重新啟動 Fcitx 5。

| 安裝範圍 | 指令 |
|---|---|
| system | `flatpak uninstall --system org.fcitx.Fcitx5.Addon.Sloth` |
| user | `flatpak uninstall --user org.fcitx.Fcitx5.Addon.Sloth` |
