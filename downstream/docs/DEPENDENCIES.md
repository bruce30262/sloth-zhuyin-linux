# Ubuntu amd64 相依項目

[dependencies.lock](../dependencies.lock) 為 JSON，固定 v0.3.0 基準、容器基底、llama.cpp、模型和詞表。APT 套件版本仍隨套件庫更新。

把 downloads 的兩個 URL 依鍵名下載到同一目錄。解壓或載入模型前在 repo 根目錄執行以下指令，任何錯誤都應中止建置。需要 Python 3.11 以上。

```sh
python3 downstream/scripts/verify-dependencies.py /path/to/downloads
```

12M 直接使用 repo 內的檔案。兩個 GGUF 已比對 [LFS SHA256](https://huggingface.co/api/models/Luigi/sloth-ime-models/tree/e7d13c9c451dc01ab9546be53c574f4dbe0fdd54)。更新時需獨立核對來源後才更換鎖定值。

## 2026-12-13 雙版本驗證

0.3.0-2 使用 Ubuntu 24.04、G++ 13、CMake 3.28.3、Fcitx5 5.1.7 建置。產物要求 libc6 ≥ 2.38 和 Fcitx5 函式庫 ≥ 5.1.7。同一份套件通過 Ubuntu 24.04.5 和 26.04.1 乾淨容器的安裝、外掛載入、離線推論和清除測試。實際桌面與 Mint 尚待驗證。

## 2026-12-13 初版建置紀錄（0.3.0-1）

Ubuntu 26.04.1、CMake 4.2.3、G++ 15、Fcitx5 5.1.19。安裝依賴後關閉容器網路，使用 Ninja Release 建置 llama、ggml、ggml-cpu、ggml-base、slothd_slothe 和 Fcitx5 addon。CPU 後端使用 SSE4.2，未啟用 AVX 或 native 最佳化。

- 七個檔案校驗通過，空白 predictor 的測試回傳 1。
- 使用 12M 和 60M 透過 Unix socket 測試，ㄋㄧˇ ㄏㄠˇ 與 ㄊㄞˊ ㄨㄢ 分別得到「你好」「台灣」。「我喜歡」回傳「你、這種、這個、這、吃」。
- 外掛需 pkg-config 和 ECM。暫存安裝產生 usr/lib/x86_64-linux-gnu/fcitx5/libsloth.so。StandardPath 有棄用警告。翻譯檔 fcitx5-chewing.mo 可能與新酷音衝突，打包時需處理。未測桌面載入及套件安裝。

## 公開散布前檢查

| 元件 | 依據與待辦 |
|---|---|
| 12M、60M GGUF | [模型卡](https://huggingface.co/Luigi/sloth-ime-models/blob/e7d13c9c451dc01ab9546be53c574f4dbe0fdd54/README.md) 列出兩者並標示 Apache-2.0。整理授權全文及聲明。 |
| llama.cpp、ggml、JSON | [llama.cpp 根授權](https://github.com/ggml-org/llama.cpp/blob/bc0ef001bc13992e14fa829143eb4bc6cad8d6fd/LICENSE) 與 engine/common/nlohmann/json.hpp 標示 MIT。保留著作權及授權文字，核對最終連入的第三方元件。 |
| Fcitx5 介面 | eim.cpp 和 eim.h 標示 LGPL-2.1-or-later，準備授權及對應原始碼。 |
| assoc_tc.tsv | model/build_assoc.py 使用 [libchewing v0.9.1](https://github.com/chewing/libchewing/tree/v0.9.1#license) 的 data/tsi.src 重建後 SHA256 相符。其 README 對程式碼標示 LGPL-2.1-or-later，需確認對資料的適用範圍。 |
| phonetic_table.tsv | model/build_phonetic_table_tw.py 說明合併 libchewing 與 pypinyin，需補齊資料版本及授權。 |
| 共用核心、daemon、圖示及 JSON 詞表 | v0.3.0 未見根授權，主要核心及 daemon 未見明確 SPDX。須向上游確認各項授權或取得許可後再公開散布。模型卡及前端檔頭不足以涵蓋全部元件。 |
