"""抓取台灣腎臟醫學會透析院所（機構名稱、地址）
安裝: pip install requests beautifulsoup4
執行: python tsn_scraper.py
"""
import csv
import json
import re
import time
from pathlib import Path

import requests
from bs4 import BeautifulSoup

OUT = Path(__file__).parent / "docs"
URL = "https://www.tsn.org.tw/hemodialysis_search.html"
CITIES = ("臺北市 基隆市 新北市 宜蘭縣 新竹市 新竹縣 桃園市 苗栗縣 臺中市 彰化縣 南投縣 "
          "嘉義市 嘉義縣 雲林縣 臺南市 高雄市 澎湖縣 金門縣 屏東縣 臺東縣 花蓮縣 連江縣 桃園縣").split()
CODE = re.compile(r"^[A-Z]?\d{3,5}$")


def normalize(address):
    address = re.sub(r"^\d{3,6}\s*", "", address.strip())  # 去郵遞區號
    return re.sub(r"^台(?=[北中南東])", "臺", address)


def split_area(address):
    city = next((c for c in CITIES if address.startswith(c)), "")
    if not city:
        return "", ""
    suffix = "區" if city.endswith("市") else "[鄉鎮市]"
    m = re.match(rf".{{1,3}}?{suffix}", address[len(city):])
    return city, m.group() if m else ""


def parse(html):
    s = list(BeautifulSoup(html, "html.parser").stripped_strings)
    # 每筆資料順序: 學會代碼、機構名稱、地址
    return [(s[i], s[i + 1], normalize(s[i + 2]))
            for i in range(len(s) - 2)
            if CODE.match(s[i]) and normalize(s[i + 2]).startswith(tuple(CITIES))]


def main():
    session = requests.Session()
    session.headers["User-Agent"] = "Mozilla/5.0"
    found = {}
    for page in range(0, 501):
        r = session.get(URL, params={"page": page, "cityId": "",
                                     "peridialysisEndDate": "", "keyword": ""}, timeout=30)
        r.raise_for_status()
        new = [row for row in parse(r.text) if row[0] not in found]
        if not new:
            break
        for code, name, address in new:
            city, district = split_area(address)
            found[code] = {"name": name, "address": address,
                           "city": city, "district": district}
        print(f"第 {page + 1} 頁，累計 {len(found)} 筆")
        time.sleep(1.5)

    # 筆數過少代表網站改版或抓取失敗，不覆蓋舊檔
    if len(found) <= 10:
        raise SystemExit(f"只抓到 {len(found)} 筆，請檢查網頁結構，未寫入檔案")

    rows = list(found.values())
    OUT.mkdir(exist_ok=True)
    with open(OUT / "institutes.json", "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=2)
    with open(OUT / "institutes.csv", "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"完成，共 {len(rows)} 筆")


if __name__ == "__main__":
    main()
