"""Build a round Excel from raw search JSON.

usage: python3 build_excel.py raw.json picks.json out.xlsx [WIB_from WIB_to]
  (run WITHOUT -I: needs Pillow from user site-packages)
  Column A = foto utama listing (imageUrl dari auctionId itu sendiri), cache di out.xlsx dir/.imgcache
  raw.json   : output of search_brand.py
  picks.json : {"<auctionId>": ["Kategori", "Catatan"], ...}  (top picks, hand-checked)
  WIB_from/to: optional 'YYYY-MM-DDTHH:MM' window in WIB
Sheets: Top Pick, Borongan (まとめ), Satuan, Borongan (fashion) = lot judul merek fashion/asorti (cek foto sekilas aja)  -- all filtered candidates, sorted by close time.
"""
import json, re, sys, datetime
import os, io, urllib.request
from concurrent.futures import ThreadPoolExecutor
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.drawing.image import Image as XLImage
from PIL import Image as PILImage

raw = json.load(open(sys.argv[1]))
picks = json.load(open(sys.argv[2]))
out = sys.argv[3]
lo = datetime.datetime.fromisoformat(sys.argv[4]) if len(sys.argv) > 4 else None
hi = datetime.datetime.fromisoformat(sys.argv[5]) if len(sys.argv) > 5 else None

BRANDS = r"ウォルサム|WALTHAM|ロンジン|LONGINES|オメガ|OMEGA|エスカ|ESKA|ユンハンス|ジュンハンス|JUNGHANS|ラドー|RADO|ユニバーサル|UNIVERSAL|ジュベニア|JUVENIA|ブローバ|BULOVA|ハミルトン|HAMILTON|オリス|ORIS|ティソ|TISSOT|エテルナ|ETERNA|ゼニス|ZENITH|モバード|MOVADO|コルム|CORUM|ボーム|BAUME|シーマ|CYMA|ウィットナー|WITTNAUER|サーチナ|CERTINA|ミドー|MIDO|ファーブル|FAVRE|ニバダ|NIVADA|ミルス|MILUS|ヴァルカン|VULCAIN|ドクサ|DOXA|ゾディアック|ZODIAC|ルクルト|LECOULTRE|ジラール|GIRARD|フォルティス|FORTIS|ウルトラクロン|ULTRA.?CHRON|コインウォッチ|レイモンド|RAYMOND|モーリス|MAURICE|タグ ?ホイヤー|タグ・ホイヤー|(?<![A-Z])TAG(?![A-Z])|TAGHEUER|ホイヤー|HEUER|カルティエ|CARTIER|IWC|ジャガー|JAEGER|ヘルソン|HELSON|ポリヨット|POLJOT|エベル|EBEL|フレデリック|FREDERIQUE|エルジン|ELGIN|グリュエン|GRUEN|ベンラス|BENRUS|ロータリー|ROTARY|ルシアン|PICCARD|エニカ|ENICAR|アクアスター|AQUASTAR|エドックス|EDOX|ブライトリング|BREITLING|ブッフェラー|ブヘラ|BUCHERER|アーネストボレル|ERNEST ?BOREL|ギャレット|GALLET|サンドス|SANDOZ|ヴァルジン|VALGINE|フェルサ|FELSA|ロダニア|RODANIA|サビナ|SABINA|ジェニー|JENNY|マラソン|MARATHON|アクトロン|ACCUTRON|アキュトロン|リップ|(?<![A-Z])LIP(?![A-Z])|レビュー ?トーメン|REVUE ?THOMMEN|トーメン|THOMMEN"
BAD = r"アキュトロン|ACCUTRON|音叉|電磁テンプ|ハミルトン.{0,6}エレクトリック|HAMILTON.{0,6}ELECTRIC|新品|未使用|現行|ベルトのみ|ケースのみ|文字盤のみ|ムーブのみ|ムーブメントのみ|箱のみ|替えベルト|ショルダー|ボールペン|キーホルダー|置時計|掛時計|スマート|Apple|G-SHOCK|Gショック|ベビーG|BABY-G|キッズ|子供|広告|額装|ポスター|オマージュ|NO ?LOGO|着物|和服|レプリカ|空箱|付属品のみ|美錠|ディスプレイ|(?<!ドレ)スウォッチ|SWATCH"
BADB = r"空箱|箱のみ|タグ(?!ホイヤー)|巾着|袋|ムーブ|ムーヴ|部品取|ベルト|バンド|尾錠|G-SHOCK|swatch|(?<!ドレ)スウォッチ|スワロ|ディズニー|キャラクター|Q&Q|コレクションケース|カタログ|保証書|ギャランティ|バネ棒|文字盤と針|針セット|対応|純正形状|冊子|証明書|外箱|内箱|付属品|ボックス|BOX|ばらし|はめ込み|裏蓋|リューズのみ|パーツ|部品|風防|パッキン|竜頭|地板|ネックレス|指輪|ブローチ|掛け時計|カード|CATALOG|カタログ|便覧|碇|アンカー|収納抜群"
# 29 Nov feedback: lot yang judulnya cuma nyebut merek fashion / murah, atau seri "asorti" dari store = hampir selalu tanpa hero.
# TIDAK dibuang (hero kadang ngumpet, cth t1253566024 judulnya "ファッションウォッチ"), tapi dipindah ke sheet "Borongan (fashion)".
FASHION = r"ファッションウォッチ|アソート|アクセサリー時計|Q＆Q|SUNLORD|サンロード|niko and|Nattito|ALBA|アルバ|CASIO|カシオ|DIESEL|ディーゼル|マイケルコース|MICHAEL ?KORS|フォリフォリ|FOLLI|DANIEL ?WELLINGTON|REGUNO|レグノ|J-?AXIS|ジェイ ?アクシス|JOYNOUS|ジョイナス|CROTON|CLAUDIO|VALENTINO|PIERRE ?CARDIN|ピエールカルダン|スヌーピー|ミッキー|MINECRAFT|FIFA|SWISS MADE MOVT|ELGIN|エルジン|テクノス|TECHNOS|コムサ|LEOBE|エンリコ|SENOVA|LIEBE|LENEO|GATSBY|VEGA|ZEIT|MILASCHON|UNITY|ETWAS|アクセサリーウォッチ|DAVID ?HICKS|デビットヒックス|FIVE ?NINE|ファイブナイン|ENGLAND ?HOUSE|PAUL ?SMITH|ポール・?スミス|CALVIN ?KLEIN|カルバンクライン|ARMANI|アルマーニ|HENRY ?LONDON|ヘンリーロンドン|NIXON|ニクソン|GUESS|ゲス|VERSACE|ヴェルサーチ"
# 30 Nov: model ini user cari di BORONGAN aja (satuan jauh lebih mahal) -> dibuang dari sheet Satuan
BORONGAN_ONLY = r"クレドール|CREDOR|ロードマチック|LORD ?MATIC|\bLM\b|ドルチェ|DOLCE|ローレル|LAUREL|シャリオ|CHARIOT|エクシード|EXCEED|ラドー|RADO|ダイヤスター|DIASTAR|バルボア|BALBOA|ウルトラソニック|ULTRASONIC|ウォルサム|WALTHAM|マキシム|ダイナックス"
# 30 Nov: model satuan yang user pantau -> skor +3
SATUAN_TARGET = r"トリプルカレンダー|TRIPLE ?CALENDAR|ミステリー|MYSTERY|CAL\.?\s?625|シーマスター|SEAMASTER|インテグレーテッド|INTEGRATED|カーキ|KHAKI|ミリタリー|MILITARY|Z150|Z173|アールデコ|ART ?DECO|ミルス|MILUS|ジュベニア|JUVENIA|エスカ|ESKA|モーリスラクロア|MAURICE|トゥルラー|TURLER|チューラー|ゴールデンウィング|GOLDEN ?WING|エレガンス|ELEGANCE|シーシャーク|SEASHARK|マッハ ?2000|MACH ?2000|2220-3\d{3}|サードオニキス|サードニクス"
# 29 Nov: model Jepang dari referensi IG (tankpalace/skyhigh) boleh masuk Satuan walau bukan brand Swiss
JPMODEL = r"スペシャルカレンダー|7A38|7A28|ジウジアーロ|GIUGIARO|6159|ハイビート|アーチカレンダー|7432|2A22|サードオニキス|クレドール|CREDOR|シャリオ|CHARIOT|ドルチェ|DOLCE|ローレル|LAUREL|エクシード|EXCEED|ロードマチック|LORD ?MATIC|ロードマーベル|キングセイコー|KING ?SEIKO|グランドクオーツ|ノブリア|ルヴァン|LE ?VENT|トレニュー"
STRONG = r"オメガ|OMEGA|ロンジン|LONGINES|ラドー|RADO|ハミルトン|HAMILTON|モバード|MOVADO|ゼニス|ZENITH|ユニバーサル|UNIVERSAL|ホイヤー|HEUER|ルクルト|LECOULTRE|ジャガー|JAEGER|IWC|エテルナ|ETERNA|ジュベニア|JUVENIA|エニカ|ENICAR|アクアスター|AQUASTAR|ブライトリング|BREITLING|ユンハンス|JUNGHANS|オリス|ORIS|コルム|CORUM|カルティエ|CARTIER|アキュトロン|ACCUTRON"
WEAK = r"ティソ|TISSOT|ブローバ|BULOVA|ウォルサム|WALTHAM|シーマ|CYMA|エルジン|ELGIN|サーチナ|CERTINA|テクノス|TECHNOS"
HEROHINT = r"手巻|自動巻|AUTOMATIC|機械式|アンティーク|ヴィンテージ|ビンテージ|VINTAGE|K18|K14|18K|14K|金張|GF|スイス|SWISS(?! MADE MOVT)"
SH = r"タンク|TANK|スクエア|角型|レクタン|長方形|クッション|オクタゴン|八角|トノー|樽|TV|タイガー|オニキス|ラピス|マラカイト|大理石|ストーン|漢字|ギョーシェ|ブレゲ|ローマン|フラッグシップ|FLAGSHIP|ウルトラクロン|ULTRA|コイン|マキシム|MAXIM|ダイナックス|DYNAX|エレガンス|バルボア|BALBOA|ポインター|ムーン|カーキ|KHAKI|ミリタリー|パイロット|ジャンボ|ドーム|カットガラス|ヘキサゴン|六角|変形|ファンシー|木目|ウッド|ドレス|DRESS|ムーンフェイズ|MOON ?PHASE|トリプルカレンダー|スモセコ|スモールセコンド|トゥルラー|TURLER|クロノ|CHRONO|ジャンピング|ジャンプアワー|ジャンピングアワー|デジタル表示|ドクター|ダブルダイヤル|デュオダイヤル|ゴールドストーン|オパール|シェル文字盤|蛇紋|ジャスパー|ソーダライト|アベンチュリン|翡翠|ジェード|孔雀|リップスティック|ペンダント|リング時計|指輪時計|サントス|ゴドロン|リブ|ホブネイル|クルドパリ|クル・ド・パリ|刻み|バーク|ブラウン文字盤|茶文字盤|ボルドー|バーズアイ|グラデーション|チェリーニ|CELLINI|キングマイダス|KING ?MIDAS|11-4230|アシンメトリー|非対称|シャリオ|CHARIOT|2220-3240|UFO|ビッグベン|BIG ?BEN|5P30"
MECH = r"ヴィンテージ|アンティーク|VINTAGE|ANTIQUE|手巻|自動巻|AUTOMATIC|オートマ|機械式|クロノ|CHRONO"
QZ = r"クォーツ|クオーツ|QZ|QUARTZ|電池"
MOD = r"\bT\d{3}\.\d|H\d{5,}|L\d\.\d{3}|正規品|スケルトンバック|裏スケ"
# 30 Nov: user minta jam fullset (ada box) diperhatikan, terutama satuan. 保証書付 dulu dibuang (dikira modern), sekarang jadi tanda fullset
FULLSET = r"箱付|箱/保|保/箱|箱・保|保付|箱有|箱あり|ケース付|BOX付|ボックス付|BOX有|BOX あり|付属品|フルセット|FULL ?SET|保証書|ギャランティ|取説|説明書|外箱|内箱|純正箱|元箱"
NUM = re.compile(r"(\d{1,3})\s*(本|点|個|pcs|PCS)")
DAY = ["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"]

FISHBONE = r"S/EL|S／EL|(?<![ァ-ヶー])セル(?![ァ-ヶー])|セルシリーズ|(?<![A-Z0-9])(?:S(?:0[4-6]|8\d|9\d)[.．]\d{3}|[WC]G1\d{2}[0-9A-Z]|W[TJ]\d{4})"
rows = {"pick": [], "bulk": [], "fashion": [], "single": [], "tag": []}
for k, v in raw.items():
    cat = " ".join(p["name"] for p in v["categoryPath"])
    if "腕時計" not in cat or any(x in cat for x in ["ベルト", "パーツ", "工具", "部品"]):
        continue
    wib = datetime.datetime.fromisoformat(v["endTime"]).replace(tzinfo=None) - datetime.timedelta(hours=2)
    if (lo and wib < lo) or (hi and wib > hi):
        continue
    t = v["title"]; T = t.upper()
    s = v["seller"]
    seller = "Store" if (s.get("isStore") or s.get("type") == "AUC_STORE") else "Individu"
    assert v.get("auctionId", k) == k
    base = dict(img=v.get("imageUrl"), id=k, wib=wib, price=v["price"], bids=v["bidCount"], watch=v.get("watchCount"),
                seller=seller, title=t)
    if k in picks:
        rows["pick"].append(dict(base, kat=picks[k][0], note=picks[k][1]))
    if re.search(BAD, t, re.I):
        continue
    POCKET = re.search(r"懐中", t)  # mixed bulk lots often include pocket watches; reject only for singles
    m = NUM.search(t); n = int(m.group(1)) if m else None
    small_set = bool(n and 2 <= n <= 4 and re.search(BRANDS, T))
    # "セット" saja (tanpa まとめ & tanpa jumlah) = biasanya parts/set dial+jarum, bukan lot
    if not small_set and (re.search(r"まとめ|おまとめ", t) or (n and n >= 3) or (re.search(r"セット", t) and n)):
        # 10 Des malam (user: penjual LM dial warna-warni banyak di borongan) -> longgarin buat lot mekanikal:
        # lot mech boleh 2..100 pcs (dulu 5..45), dan "ベルトなし/部品取り/パーツ取" di lot ga otomatis dibuang
        mechlot = re.search(r"LM|ロードマチック|LORD ?MATIC|自動巻|手巻|機械式|オートマ|AUTOMATIC|ベルマチック|スポーツマチック|セイコーマチック|ハイビート|5スポーツ|セイコー ?5|SEIKO ?5|キングセイコー|KING ?SEIKO", T)
        tb = re.sub(r"ベルト(?:なし|無し|無|付き?|社外品?|劣化|切れ|難|欠品|交換|不良)|社外ベルト|新品ベルト|部品取り?(?:に|用)?|パーツ取り?(?:に|用)?", "", t)
        nlo, nhi = (2, 100) if mechlot else (5, 60)
        if re.search(BADB, tb, re.I) or (n and not nlo <= n <= nhi) or v["price"] > 90000:
            continue
        b = re.search(BRANDS.replace("|エルジン|ELGIN", ""), T)
        weight = re.search(r"\d{2,4}\s*g(?![a-z])|約?\d+(\.\d+)?\s*(kg|㎏|ｋｇ)", t, re.I)  # lot dijual per berat = asorti
        # feedback screening 29 Nov: lot >=2kg = gambling (cuma lapisan atas keliatan) -> buang
        kg = re.search(r"約?(\d+(?:\.\d+)?)\s*(?:kg|㎏|ｋｇ|キロ)", t, re.I)  # 4 Des: "約4.3キロ" lolos
        if kg and float(kg.group(1)) >= 2:
            continue
        # JP premium (LM/KS/GS/King-Grand Quartz/Speedtimer/Dolce dll) = user anggap layak walau tanpa hero Swiss
        jpprem = re.search(JPMODEL + r"|キングクオーツ|KING ?QUARTZ|グランドセイコー|GRAND ?SEIKO|スピードタイマー|SPEED ?TIMER|ベルマチック|BELL ?MATIC|LM|ロードマチック|5スポーツ|スーペリア|SUPERIOR|ウィスパー|ギャランテ|GALANTE|シチズン.*クロノメーター|ムーンフェイズ|ムーンフェイス|MOON ?PHASE|ムーン", T)  # 10 Des: moonphase Seiko/Citizen = OK di borongan (bukan satuan)
        movt = re.search(r"MOVT", T)  # "SWISS MADE MOVT" = jam fashion pakai mesin Swiss, bukan Swiss beneran
        fashion = not b and not jpprem and (weight or movt or (re.search(FASHION, t, re.I) and not re.search(HEROHINT, T)))
        # 29 Nov feedback #2: seri seller ini 13+5 lot dicek, hampir semua no hero -> tetap tampil, tapi diberi tanda
        series = re.search(r"1104[DU]\d+|10本セット - -文字盤", t)
        ladies_only = re.search(r"レディース|LADIES", T) and not re.search(r"メンズ|MEN'?S|ボーイズ", T)
        note = (f"{n} pcs" if n else "") + (" | brand di judul" if b else "") + (" | ⚠ seri seller, jarang hero" if series else "") + (" | ⚠ ladies semua?" if ladies_only else "") + (" | JP premium" if jpprem else "") + (" | Rado/borongan-target" if re.search(r"ラドー|RADO|ダイヤスター|バルボア|クレドール|ロードマチック|ドルチェ", T) and not jpprem else "")
        rows["fashion" if fashion else "bulk"].append(dict(base, kat="まとめ", note=note))
    else:
        jp = re.search(JPMODEL, T)
        # 30 Nov: aturan fullset bikin aksesoris/paperwork lolos -> buang kalau judulnya cuma barang pendukung
        if re.search(r"冊子|カードのみ|カード$|ギャランティ.{0,6}カード|保証書.{0,4}カード|証明書$|ピンバッジ|ワッペン|マグカップ|ネームタグ|充電器|純正パーツ|ムーブメント\s*文字盤|ムーブメント$|文字盤\d点|ベルト ?ブレス|ブレス ?コマ|ベルトのみ|コマ.{0,3}幅|タグのみ|ギフトボックス|時計ケース|ウォッチケース|非売品|外箱 付属品|針/ケン|裏押さえ|外装パーツ|社外(?:部品|パーツ|互換)|修理交換用|カタログ|ハンカチ|駒のみ|ストラップ|ベゼルインサート|^[^腕]*保証書$|保証書 / |国際保証書$|ギャランティー◆|純正革ブレス|ではありま", T):
            continue
        # 5 Des malam: "社外ベルト/ベルト社外品" = jam asli, strap aftermarket -> JANGAN dibuang (c1254622248 Rado Royal Elegance kelewat).
        # 社外品 tanpa konteks strap & tanpa tanda jam beneran = parts.
        if re.search(r"社外品", re.sub(r"(ベルト|ブレス|尾錠|ストラップ|バンド|レザー)[^ ]{0,4}社外品?|社外(製|品)?\s*(ベルト|ブレス|ストラップ|レザー|SS)", "", T)) and not re.search(r"文字盤|手巻|自動巻|クォーツ|QZ|稼働|稼動|動作", T):
            continue
        # 5 Des: sampah yang bocor di ronde Sabtu (katalog seri "280/", crown lepasan, end piece, manual, dial lepasan, case kosong, strap kompatibel)
        if re.search(r"CATALOG|価格表|PRICE ?LIST|(?:用|SS|ビンテージ)\s*リューズ|(?<!純正)竜頭$|式竜頭|\d\.\d竜頭|エンドピース|弓かん|(?:取扱い|操作|取り扱い)説明書|BOX&付属品|付属品一式|時計文字盤|文字盤\s*時計\s*パーツ|ギャランティ.{0,30}GUARANTEE|ブック|互換|ボディケース|外装ケース|ブレーキレバー|PICTOGRAMS|カード\s", T):
            continue
        # 4 Des: parts/aksesoris yang bocor di ronde Jumat (巻真, 日回し車, kancing manset, tag harga, buku, rider tab)
        # 5 Des malam: bocor dari search brand prioritas (buku, parts ditempel "検）ハミルトン", movement lepas, amplop, sendok Bucherer)
        if re.search(r"図鑑|検[）)]|ムーブメント\s+動作品|CAL\.?\d+\s*ムーブメント|封筒|スプーン|ノベルティ|パーツ$", T):
            continue
        if re.search(r"巻真|日回し車|カフス|カフリンクス|タイピン|商品タグ|デザインブック|ライダータブ|ローター", T):
            continue
        # 1 Des: parts/paperwork yang masih lolos (コマ Polaris, pin+pipe, ギャランティー lama, box TAG kosong, manual, pusher, movement)
        if re.search(r"ピン\+パイプ|ジェネリックパーツ|古いギャランティ|ギャランティーケース|取扱説明書|内箱 外箱|ボックス ケース|キャリバー 部品|延長コマ|プライスタグ|プッシャー|国内保証書|腕時計用", T):
            continue
        if re.search(r"コマ|駒|尾錠|\d+MM\s*TYPE", T) and not re.search(r"文字盤|ダイヤル|自動巻|手巻|クォーツ|クオーツ|QZ|稼働|稼動|動作", T):
            continue
        # 3 Des: skor TAG bikin merchandise/parts TAG ikut lolos -> buang
        if re.search(r"キャップ|帽子|ステッカー|STICKER|(?<!回転)(?<!ゴールド)(?<!レア)ベゼル(?!文字)|バネ|写真集|洋書|バッグ|BAG|用紙|輸送用|ソフトケース|ケース・箱|ボックス・ケース|時計用ケース|箱\s|ストップウォッチ|STOPWATCH|バックル|ラバーベルト|ステンレスベルト|純正ベルト|コネクテッド|CONNECTED|ワランティ|ランダム|ロゴ", T) and not re.search(r"文字盤|ダイヤル|DIAL", T):
            continue
        if re.search(BORONGAN_ONLY, T) and not re.search(SATUAN_TARGET, T):
            continue
        # 13 Des (user): TAG bracelet "fishbone" (S/el & Link lama WT/WJ) = low demand, skip di satuan (termasuk chrono S/el). Link modern CAT/CJF/WAT tetap.
        if re.search(r"タグ|TAG|ホイヤー|HEUER", T) and re.search(FISHBONE, T):
            continue
        if POCKET or not (re.search(BRANDS, T) or jp) or (re.search(MOD, T) and not re.search(FULLSET + r"|ベンチュラ|VENTURA|クロノ(?!ス)|CHRONO(?!S)", T)) or v["price"] > (200000 if re.search(r"クロノ(?!ス)|CHRONO(?!S)|スピードマスター|SPEEDMASTER", T) else 80000):  # 13 Des: chrono berapa pun harganya (#15), dibatasi 200k biar ga banjir;  # 5 Des: ref modern + box/chrono = boleh (aturan box & chrono = lolos)
            continue
        if re.search(r"ロンジン|LONGINES|オメガ|OMEGA", T) and re.search(QZ, T) and not re.search(r"手巻|自動巻|AUTOMATIC", T) and not re.search(r"レクタン|タンク|TANK|スクエア|角型|長方形|トノー|クッション|オクタゴン|八角|ムーン|MOON|トリプルカレンダー|カレンダー|パーペチュアル|PERPETUAL", T):  # 10 Des: + moonphase/kalender boleh. 4 Des: quartz bentuk = boleh
            continue
        # 29 Nov feedback #2: ladies satuan dial silver/standar = ditolak (10 lot). Yang lolos cuma yg dial/fitur khas
        # (Juvenia tiger-eye, Omega navy, Rado Balboa, Rado dial gold, Movado Turler). Ladies tetap boleh di borongan.
        ladies = re.search(r"レディース|LADIES|LADY|婦人", T) and not re.search(r"メンズ|MENS|MEN'S|紳士|ユニセックス|UNISEX|ボーイズ|BOYS", T)  # 10 Des: "メンズ レディース" = unisex, jangan dibuang (Oris f1255153633 kelewat)
        # 3 Des (feedback Selasa 1 Des): ladies satuan = TOLAK walau dial navy/biru/model target (Juvenia navy, Longines Flagship,
        # Omega Genève, Eska St. Moritz semua ditolak "karena ladies"). Pengecualian tersisa: coin watch Eska (30 Nov).
        # 3 Des sore: ladies + box/fullset = boleh (Longines cushion ladies + box l1254621882 diterima user "karena ada box")
        if ladies and not re.search(r"(エスカ|ESKA).*コイン|コイン.*(エスカ|ESKA)", T) and not re.search(FULLSET, T):
            continue
        # harga buy-out / start tinggi tanpa bid = dealer jual ke end user -> skip (8 lot ditolak, semua ¥14k–40k bid 0)
        if v["bidCount"] == 0 and v["price"] > 12000:
            continue
        # brand "lemah" di satuan (Tissot, Bulova, Waltham, Cyma, Elgin, Certina): user lebih suka dapet di borongan
        if re.search(WEAK, T) and not re.search(STRONG, T) and not jp and not re.search(r"ミリタリー|A-1[17]", T) and not re.search(r"アールデコ|ART ?DECO|レクタン|タンク|TANK|角型|長方形", T) and not (v["price"] <= 5000 and re.search(r"スモセコ|スモールセコンド|A28\d|マキシム|MAXIM|タイガー", T)):
            continue
        fs = re.search(FULLSET, T)
        # 3 Des: quartz "barang borongan" (Junghans/Cyma/Enicar/Sandoz/Benrus/Seiko/Cornavin quartz polos) = skip di satuan,
        # KECUALI ada box/fullset (Junghans Meister, Sandoz, Benrus, Movado ESQ + box semua lolos) atau chrono.
        if re.search(QZ, T) and re.search(r"ユンハンス|ジュンハンス|JUNGHANS|シーマ|CYMA|エニカ|ENICAR|サンドス|SANDOZ|ベンラス|BENRUS|セイコー|SEIKO|コルナヴァン|CORNAVIN|コインウォッチ", T) and not fs and not re.search(r"クロノ(?!ス)|CHRONO(?!S)", T):  # 10 Des: moonphase cuma brand ternama (user), Seiko/Junghans QZ moon tetap skip
            continue
        sc = len(set(re.findall(SH, T))) * 2 + (1 if re.search(MECH, T) else 0) + (2 if jp else 0) + (2 if fs else 0) + (3 if re.search(SATUAN_TARGET, T) else 0) + (3 if re.search(r"ロンジン|LONGINES|ボーム|BAUME|ミルス|MILUS|ジュベニア|JUVENIA|ハミルトン|HAMILTON|モーリス|MAURICE|ファーブル|FAVRE|ブッフェラー|ブヘラ|BUCHERER|オリス|ORIS|レビュー ?トーメン|REVUE|THOMMEN|エテルナ|ETERNA|エドックス|EDOX|(?<![A-Z])LIP(?![A-Z])|リップ", T) else 0) + (3 if re.search(r"タグ ?ホイヤー|TAG ?HEUER|ホイヤー|HEUER|クロノ(?!ス)|CHRONO(?!S)|スピードマスター|SPEEDMASTER", T) else 0)  # 13 Des: suku TAG/chrono ini sempet ketelen komentar sejak 10 Des -> TAG tanpa box kebuang. Jangan taruh komentar di tengah baris ini
        ichien = seller == "Store" and re.search(r"1円スタート|1円～|1円〜", t)  # seri store 1円 = sumber WL paling banyak (8/10 WL satuan)
        if sc < 2:
            continue
        # 3 Des: TAG & chrono modern dipisah ke sheet sendiri biar sheet Satuan isinya brand referensi IG
        tagk = "tag" if (re.search(r"タグ ?ホイヤー|タグ・ホイヤー|(?<![A-Z])TAG(?![A-Z])|TAGHEUER|ホイヤー|HEUER", T) or (re.search(r"クロノ(?!ス)|CHRONO(?!S)|スピードマスター|SPEEDMASTER", T) and not re.search(SATUAN_TARGET + "|" + SH.replace("|クロノ|CHRONO", ""), T))) else "single"
        rows[tagk].append(dict(base, kat=f"Set {n} pcs" if small_set else "Satuan", note=("📦 FULLSET | " if fs else "") + ("★1円 store | " if ichien else "") + ("ladies | " if ladies else "") + ", ".join(sorted(set(re.findall(SH + "|" + MECH, T))))[:80]))

CACHE = os.path.join(os.path.dirname(os.path.abspath(out)), ".imgcache")
os.makedirs(CACHE, exist_ok=True)
TH = 110  # px

def fetch(r):
    p = os.path.join(CACHE, r["id"] + ".png")
    if os.path.exists(p) or not r.get("img"):
        return
    try:
        req = urllib.request.Request(r["img"], headers={"User-Agent": "Mozilla/5.0"})
        im = PILImage.open(io.BytesIO(urllib.request.urlopen(req, timeout=20).read())).convert("RGB")
        im.thumbnail((TH, TH))
        im.save(p)
    except Exception as e:
        print("img fail", r["id"], e)

allrows = {r["id"]: r for key in rows for r in rows[key]}
with ThreadPoolExecutor(12) as ex:
    list(ex.map(fetch, allrows.values()))

wb = openpyxl.Workbook()
hdr = ["Foto", "Tutup (WIB)", "Hari", "Kategori", "Link", "Harga now (¥)", "Bid", "Watch", "Seller", "Catatan", "Judul"]
gold = PatternFill("solid", fgColor="FFF2CC")
for name, key in [("Top Pick", "pick"), ("Borongan (まとめ)", "bulk"), ("Satuan", "single"), ("TAG & chrono", "tag"), ("Borongan (fashion)", "fashion")]:
    ws = wb.active if key == "pick" else wb.create_sheet()
    ws.title = name
    ws.append(hdr)
    for r in sorted(rows[key], key=lambda r: (r["wib"], r["seller"] != "Individu")):
        url = f"https://auctions.yahoo.co.jp/jp/auction/{r['id']}"
        ws.append(["", r["wib"].strftime("%d %b %H:%M"), DAY[r["wib"].weekday()], r["kat"], url,
                   r["price"], r["bids"], r["watch"], r["seller"], r["note"], r["title"]])
        ws.cell(ws.max_row, 5).hyperlink = url
        p = os.path.join(CACHE, r["id"] + ".png")
        if os.path.exists(p):
            xi = XLImage(p)
            ws.add_image(xi, f"A{ws.max_row}")
        ws.row_dimensions[ws.max_row].height = TH * 0.75 + 4
        for c in ws[ws.max_row]:
            c.alignment = Alignment(vertical="center", wrap_text=c.column >= 10)
        if key != "pick" and r["id"] in picks:
            for c in ws[ws.max_row]:
                c.fill = gold
    for c in ws[1]:
        c.font = Font(bold=True)
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    for col, w in zip("ABCDEFGHIJK", [17, 14, 6, 12, 46, 12, 6, 7, 9, 45, 60]):
        ws.column_dimensions[col].width = w
if os.environ.get("DUMP"):
    json.dump({k: [dict(r, wib=r["wib"].isoformat()) for r in v] for k, v in rows.items()}, open(os.environ["DUMP"], "w"), ensure_ascii=False)
wb.save(out)
print(out, {k: len(v) for k, v in rows.items()})
missing = [k for k in picks if k not in {r["id"] for r in rows["pick"]}]
if missing:
    print("picks not in window / gone:", missing)
