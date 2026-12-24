# -*- coding: utf-8 -*-
import json, re, sys
# usage: python3 -I filter_round.py watches.json out.json
d = json.load(open(sys.argv[1]))

BRANDS = r"ウォルサム|WALTHAM|ロンジン|LONGINES|オメガ|OMEGA|エスカ|ESKA|ユンハンス|ジュンハンス|JUNGHANS|ラドー|RADO|ユニバーサル|UNIVERSAL|ジュベニア|JUVENIA|ブローバ|BULOVA|ハミルトン|HAMILTON|オリス|ORIS|ティソ|TISSOT|エテルナ|ETERNA|ゼニス|ZENITH|モバード|MOVADO|コルム|CORUM|ボーム|BAUME|シーマ|CYMA|ウィットナー|WITTNAUER|サーチナ|CERTINA|ミドー|MIDO|ファーブル|FAVRE|ニバダ|NIVADA|ミルス|MILUS|ヴァルカン|VULCAIN|ドクサ|DOXA|ゾディアック|ZODIAC|ルクルト|LECOULTRE|ジラール|GIRARD|フォルティス|FORTIS|ウルトラクロン|ULTRA.?CHRON|コインウォッチ|レイモンド|RAYMOND|モーリス|MAURICE|タグ|TAG|ホイヤー|HEUER|カルティエ|CARTIER|IWC|ジャガー|JAEGER|ヘルソン|HELSON|ポljot|ポリヨット|POLJOT|エベル|EBEL|ギャラン|ロイヤル|レビュー|レヴュー|トーメン|REVUE|THOMMEN|エニカ|ENICAR|グリュエン|GRUEN|ベンラス|BENRUS|エドックス|EDOX|ブライトリング|BREITLING|エルジン|ELGIN|グリシン|GLYCINE|ティトニ|TITONI|ローマー|ROAMER|サンドス|SANDOZ|ブヘラ|BUCHERER|リップ|\bLIP\b|ウエストエンド|WEST ?END|アーネスト|ERNEST|レマニア|LEMANIA|ウェンガー|ガロ|GALLET|ヴィットナー"
STYLE = r"タンク|スクエア|角型|レクタン|長方形|クッション|オクタゴン|八角|トノー|樽|テレビ|TV|タイガーアイ|オニキス|ラピス|マラカイト|大理石|ストーン|漢字|ギョーシェ|ブレゲ|ローマン|手巻|自動巻|AUTOMATIC|オートマ|クロノ|CHRONO|ムーン|ポインターデイト|K18|18K|14K|K14|金張|GF|フラッグシップ|FLAGSHIP|デビル|DE ?VILLE|コンステ|シーマスター|カーキ|KHAKI|ミリタリー|アンティーク|ヴィンテージ|ビンテージ|VINTAGE|70|60|80年代|リバーソ|反転|スモセコ|スモールセコンド|ジュネーブ|ジュネーヴ|GENEVE|機械式|スポーツ|SPORT|アドミラル|ADMIRAL|コンクエスト|ウルトラソニック|ダイナミック|コスミック|SEAMASTER|CONSTELLATION|カレンダー|ムーンフェイズ"
BAD = r"新品|未使用|現行|ベルトのみ|ケースのみ|文字盤のみ|ムーブのみ|ムーブメントのみ|箱のみ|替えベルト|ショルダー|ボールペン|キーホルダー|置時計|掛時計|懐中|スマート|Apple|G-SHOCK|Gショック|ベビーG|BABY-G|キッズ|子供"
QZ = r"クォーツ|クオーツ|QZ|QUARTZ|電池"
NUM = re.compile(r"(\d{1,3})\s*(本|点|個|pcs|PCS)")

rows = []
for k, v in d.items():
    t = v["title"]
    T = t.upper()
    if re.search(BAD, t, re.I):
        continue
    m = NUM.search(t)
    n = int(m.group(1)) if m else None
    is_bulk = bool(re.search(r"まとめ|おまとめ|セット", t)) or (n and n >= 3)
    brand = re.search(BRANDS, T)
    style = re.findall(STYLE, T)
    seller = v["seller"]
    store = seller.get("isStore") or seller.get("type") == "AUC_STORE"
    price = v["price"]
    reason = []
    if is_bulk:
        if n and (n < 4 or n > 50):
            continue
        if price > 90000:
            continue
        kind = "bulk"
        score = 2 + (2 if brand else 0) + len(style) * 0.5
        if re.search(r"ジャンク", t): score += 0.5
    else:
        if not brand:
            continue
        if price > 80000:
            continue
        # avoid Longines/Omega quartz
        if re.search(r"ロンジン|LONGINES|オメガ|OMEGA", T) and re.search(QZ, T) and not re.search(r"手巻|自動巻|AUTOMATIC", T):
            continue
        if not style:
            continue
        kind = "single"
        score = 1 + len(set(style))
    rows.append(dict(id=k, kind=kind, n=n, title=t, price=price, bids=v["bidCount"],
                     watch=v.get("watchCount"), end=v["endTime"], store=bool(store),
                     img=v["imageUrl"], score=score))

rows.sort(key=lambda r: (-r["score"]))
json.dump(rows, open(sys.argv[2], "w"), ensure_ascii=False)
import collections
print(len(rows), collections.Counter(r["kind"] for r in rows))
print(collections.Counter((r["kind"], r["end"][:10]) for r in rows))
