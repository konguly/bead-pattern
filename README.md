# 拚豆產生器

輸入文字或圖片，產生拚豆（2.6 mm 迷你豆）的排列圖、顏色和數量清單。

- 文字：每個字 16 × 16 顆（點陣字來自 GNU Unifont，也可以用手機字型）。
- 圖片：29 × 29 顆（也可選 58 × 58，2 × 2 片），配到「我的豆子顏色」裡勾選的顏色。
- 可以手動修改格子、下載排列圖 PNG、用 1:1 實際大小列印（每格 2.6 mm）。

網址：https://konguly.github.io/bead-pattern/

## 檔案
- `index.html`、`style.css`、`js/`：網頁本體
- `font/u*.bin`：16×16 點陣字資料（每檔 1024 個字），授權見 `font/LICENSE.txt`
- `tools/build_font.py`：從 Unifont 轉出字型資料
- `tools/make_icons.py`：產生 App 圖示
- `version.txt`：每次更新加一，網頁會自動換成新版
