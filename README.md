# 拚豆產生器

輸入文字或圖片，產生拚豆（2.6 mm 迷你豆）的排列圖、顏色和數量清單。

- 文字：每個字預設 16 × 16 顆，可改成 8～48 格（點陣字來自 GNU Unifont，16、32、48 格；其他大小用手機字型）。
- 圖片：預設 29 × 29 顆，寬和高都能自己設定（4～150），配到「豆子顏色」裡勾選的顏色。
- 拍照：用手機或電腦相機拍照，拍完直接排好。
- 圖庫：58 個原創點陣圖案（18×18 小圖；自然風景和大動物 29×29，剛好一片板子），每個圖案有簡單、精細、超精細三種，精細版是重新畫的，不是放大。
- 可以手動修改格子、下載排列圖 PNG、用 1:1 實際大小列印（每格 2.6 mm）。

網址：https://konguly.github.io/bead-pattern/

## 檔案
- `index.html`、`style.css`、`js/`：網頁本體
- `font/u*.bin`：16×16 點陣字資料（每檔 1024 個字），授權見 `font/LICENSE.txt`
- `tools/build_font.py`：從 Unifont 轉出字型資料
- `tools/make_icons.py`：產生 App 圖示
- `tools/gallery_art.py`：圖庫的畫法；`tools/make_gallery.py`：產生 `js/gallery.js`、`js/gallery-x2.json`、`js/gallery-x3.json`，並檢查留白、置中、豆子相連（加 `--preview` 會輸出預覽圖）
- `version.txt`：每次更新加一，網頁會自動換成新版
