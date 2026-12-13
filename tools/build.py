"""ドライブの「制作物アーカイブ一覧」から取った値（sheet_raw.json）で index.html を作る。

使い方: python3 build.py sheet_raw.json
公開列が「公開」の行だけを載せる。おきにいりの説明はO列「おきにいり説明」から読む。
シートは A〜O 列（A2から）を取ること。要確認メモと情報源の列はサイトに出さない。
"""
import json
import re
import sys

src = sys.argv[1] if len(sys.argv) > 1 else "sheet_raw.json"
raw = json.load(open(src))
if isinstance(raw, list):
    raw = json.loads(raw[0]["text"])
rows = raw["values"]

# 情報源が「まとめ」で始まる行は、おきにいりだけに出す（一覧には個別の行を出す）


def cell(r, i):
    return r[i].strip() if len(r) > i and r[i] else ""


def first_url(s):
    for line in s.splitlines():
        line = line.strip()
        if line.startswith("http"):
            return line.replace("http://archive.fabacademy.org/archives/2017/", "https://archive.fabacademy.org/fabacademy2017/")
    return ""


import os
# サイトに載せない画像（作品と違う写真・他人の写真など）。シートで差し替えたら外す
BLOCK_IMG = {
    "1V2xaWWoLWDSsv4QyYJnDHeuI0g8kd0KY",  # 射出成形キーキャップ：関係ない風景写真
    "1N-lsMmmUJPerncw5OQ1o8x5wZ5LS7ec8",  # OddBall：犬とペンギンの写真
    "1pSmyqjUIKl7WuESOukSoPI3IOfTtWtsk",  # 未来ネイル：ティラノサウルスのペーパークラフト
    "1W1dmdUNtzC1jyuIbbiL61AyT6eyVD75L",  # nomoredame：象の写真
    "1_9RDHWJrFGaU8aaSh6tLLhJ7ta2IExxU",  # カリンピア：ストックフォト（透かし入り）
}


# ドライブの写しが作れなかった画像の代わり（10MBを超えてダウンロードできないもの）
FALLBACK_IMG = {
    "1kiFK0iiK7IK2XbMFc7OLb6W32xhC5BVb": "https://cdn-ak.f.st-hatena.com/images/fotolife/i/interestor/20211120/20211120111243.jpg",  # Hatsukeyシリーズ
}


def resolve_img(u):
    """ドライブの画像は images/<ファイルID>.jpg（動く画像は .gif）の写しを使う。写しがなければ載せない。"""
    m = re.search(r"drive\.google\.com/(?:uc\?(?:export=\w+&)?id=|file/d/|open\?id=)([\w-]+)", u)
    if m:
        fid = m.group(1)
        if fid in BLOCK_IMG:
            return ""
        for ext in (".jpg", ".gif"):
            path = "images/" + fid + ext
            if os.path.exists(path):
                return path
        return FALLBACK_IMG.get(fid, "")
    return u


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
    img = resolve_img(img)
    if img.startswith("http://"):
        img = ""  # 古いhttpの画像は表示されないことが多いので使わない
    works.append({
        "o": len(works),
        "t": title,
        "d": cell(r, 2),
        "u": first_url(cell(r, 3)),
        "y": cell(r, 7),
        "yk": year_key(cell(r, 7)),
        "k": cell(r, 9) or "作品",
        "tags": tags,
        "img": img,
        "fav": int(fav) if fav.isdigit() else None,
        "favDesc": cell(r, 14),
        "favOnly": cell(r, 8).startswith("まとめ"),
    })

tpl = open("template.html", encoding="utf-8").read()
out = tpl.replace("/*__WORKS__*/[]", json.dumps(works, ensure_ascii=False))
open("index.html", "w", encoding="utf-8").write(out)
print(len(works), "件", sum(1 for w in works if w["fav"]), "おきにいり", sum(1 for w in works if w["img"]), "画像あり")
