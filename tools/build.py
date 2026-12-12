"""ドライブの「制作物アーカイブ一覧」から取った値（sheet_raw.json）で index.html を作る。

使い方: python3 build.py sheet_raw.json
公開列が「公開」の行だけを載せる。要確認メモと情報源の列はサイトに出さない。
"""
import json
import re
import sys

src = sys.argv[1] if len(sys.argv) > 1 else "sheet_raw.json"
raw = json.load(open(src))
if isinstance(raw, list):
    raw = json.loads(raw[0]["text"])
rows = raw["values"]

# おきにいりの短い説明（タイトルで対応）
FAV_DESC = {
    "IoTかぎ針（光るかぎ針）": "編み図データから、次に編む色をLEDで知らせるかぎ針。",
    "ミニ筒編み機": "3Dプリント製の小さな筒編み機。完成品とデータを販売中。",
    "手回し式靴下編み機（3Dプリント製）": "19世紀の手回し式靴下編み機を3Dプリンターで再現。",
    "Hatsukeyシリーズ（自作キーボードキット）": "自作キーボードキットのシリーズ。キット化して販売。",
    "巨大トラックボール（ボウリング球）": "5kgのボウリング球を玉にしたトラックボール。",
    "Macintosh SE/30 LEDリュック": "1989年のMacを、LEDで光るリュックに改造。",
    "交通費変形地図": "最安の交通費で、都道府県の位置を変形させた地図。",
    "myBiosphere（Fab Academy最終課題）": "小さな生態系をセンサーで保つ卓上装置。",
    "GeoAnimals（ペーパークラフト型紙サイト）": "ローポリ動物のペーパークラフト型紙を無料配布。",
    "Hello Worldカルタ": "いろいろな言語の「Hello World」を集めたカルタ。",
    "猫のワークショップ": "端材と3Dプリントのゴミで作った、猫キーホルダーのガチャガチャ。",
}
# 一覧には出さず、おきにいりだけに出す行
FAV_ONLY = {"Hatsukeyシリーズ（自作キーボードキット）"}


def cell(r, i):
    return r[i].strip() if len(r) > i and r[i] else ""


def first_url(s):
    for line in s.splitlines():
        line = line.strip()
        if line.startswith("http"):
            return line.replace("http://archive.fabacademy.org/archives/2017/", "https://archive.fabacademy.org/fabacademy2017/")
    return ""


def year_key(y):
    m = re.search(r"(19|20)\d\d", y)
    return int(m.group(0)) if m else None


works = []
for r in rows:
    if cell(r, 13) != "公開":
        continue
    title = cell(r, 1)
    if not title:
        continue
    tags = [t.strip() for t in re.split(r"[、,]", cell(r, 10)) if t.strip()]
    fav = cell(r, 12)
    img = cell(r, 11)
    if img.startswith("http://"):
        img = ""  # 古いhttpの画像は表示されないことが多いので使わない
    works.append({
        "t": title,
        "d": cell(r, 2),
        "u": first_url(cell(r, 3)),
        "y": cell(r, 7),
        "yk": year_key(cell(r, 7)),
        "k": cell(r, 9) or "作品",
        "tags": tags,
        "img": img,
        "fav": int(fav) if fav.isdigit() else None,
        "favDesc": FAV_DESC.get(title, ""),
        "favOnly": title in FAV_ONLY,
    })

tpl = open("template.html", encoding="utf-8").read()
out = tpl.replace("/*__WORKS__*/[]", json.dumps(works, ensure_ascii=False))
open("index.html", "w", encoding="utf-8").write(out)
print(len(works), "件", sum(1 for w in works if w["fav"]), "おきにいり", sum(1 for w in works if w["img"]), "画像あり")
