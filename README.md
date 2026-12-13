# 透析院所地圖工具

從[台灣腎臟醫學會透析院所查詢](https://www.tsn.org.tw/hemodialysis_search.html)抓取全台院所的名稱與地址，
依縣市、行政區篩選並下載 CSV；也可匯入 KML，在 OpenStreetMap 上顯示院所位置。

## 功能

- 一鍵執行爬蟲，抓取全台院所的名稱與地址，並拆出縣市、行政區
- 縣市、行政區可複選，下載成 CSV
- 匯入 KML：以淡黃色星星標示，旁邊顯示名稱
  - 同一座標有多間院所時，合併成一顆星星並標示數量，滑過可看全部名稱
  - 標籤自動避開星星與其他標籤，放不下的會隱藏
- 距離計算：匯入 KML 後，選一個地點作為基準點，計算它與其他所有地點的直線距離
  - 結果由近到遠排序，單位 km，取到小數點後 3 位，可下載成 CSV
- 篩選區可收起，地圖可下載目前畫面的 PNG 截圖

## 使用方式

直接開啟網站：<你的 GitHub Pages 網址>

資料每週自動更新：由 [cron-job.org](https://cron-job.org) 定時呼叫 GitHub API，
觸發 `.github/workflows/update-data.yml`（也可在 Actions 頁面手動執行）。

要在本機更新：

```bash
pip install -r requirements.txt
python tsn_scraper.py
python -m http.server -d docs
```

然後開啟 <http://localhost:8000>。

## 專案結構

```
.github/workflows/  資料更新流程（由外部排程或手動觸發）
tsn_scraper.py      爬蟲，輸出 institutes.json 與 institutes.csv
docs/index.html     前端（Leaflet + OpenStreetMap）
```

## 注意事項

- KML 的地點需要有 `Point` 座標；只有地址的項目會略過。不支援 KMZ。
- 距離為球面上的直線距離（Haversine 公式），不是路徑距離；準確度取決於 KML 座標，
  依地址定位的座標可能只是近似位置。
- 網站為本機使用設計，不建議直接對外公開。
- 爬蟲每頁間隔 1.5 秒。資料來源為台灣腎臟醫學會，請遵守該網站的使用規範，
  公開或商業使用前請先洽詢學會。
- 地圖底圖為 OpenStreetMap，請遵守其
  [圖磚使用政策](https://operations.osmfoundation.org/policies/tiles/)。
- 網站改版時爬蟲可能失效；抓到的筆數過少時，程式會停止並保留舊檔。

## 授權

本專案以 [MIT License](LICENSE) 授權。

作者：chen wei wu