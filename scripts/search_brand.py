import re,json,sys,os,urllib.request,urllib.parse,time
UA="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"
LO,HI=sys.argv[2],sys.argv[3]
# usage: python3 -I search_brand.py out.json LO HI   (JST, e.g. 2026-11-28T00:00 2026-11-29T01:56)
BULK=["腕時計 まとめ","時計 まとめ売り","腕時計 おまとめ","腕時計 まとめ ヴィンテージ","腕時計 まとめ アンティーク","時計 遺品 まとめ","セイコー まとめ","SEIKO まとめ","シチズン まとめ","腕時計 自動巻き まとめ","腕時計 手巻き まとめ","オリエント まとめ",
  # 10 Des malam: lot LM/mekanikal (user: LM dial warna banyak di borongan)
  "ロードマチック まとめ","LM まとめ","SEIKO LM","セイコー LM","LORD MATIC","LORDMATIC","セイコー 自動巻き まとめ","セイコー5 まとめ","セイコー 手巻き まとめ","シチズン 自動巻き まとめ","機械式 腕時計 まとめ","機械式 まとめ","腕時計 大量","腕時計 ジャンク まとめ","時計 ジャンク まとめ","腕時計 セット 自動巻き","腕時計 セット 手巻き","メンズ 腕時計 まとめ","ベルマチック","スポーツマチック","セイコーマチック","キングセイコー まとめ","ハイビート まとめ","カラー文字盤 まとめ","オリエント 自動巻き まとめ"]
Q=BULK+["ウォルサム","WALTHAM","ロンジン","LONGINES","オメガ","エスカ","ESKA","ジュンハンス","ラドー","ユニバーサル","ジュベニア","ブローバ","ハミルトン","オリス","ティソ","エテルナ","ゼニス","モバード","コルム","ボームメルシエ","BAUME","ボーム&メルシエ","ボーム＆メルシエ","MILUS","ミルス 腕時計","JUVENIA","シーマ","ウィットナー","サーチナ","ミドー","ファーブルルーバ","ニバダ","ミルス","ヴァルカン","ドクサ","ゾディアック","ルクルト","ジラールペルゴ","フォルティス","ウルトラクロン","コインウォッチ","レイモンドウェイル","モーリスラクロア","タグホイヤー","ユンハンス","リュクルト","フレデリックコンスタント","FREDERIQUE CONSTANT","エルジン","グリュエン","ベンラス","ロータリー","ルシアンピカール","エニカ","コンコルド","サンドス",
   # 29 Nov: model Jepang target dari referensi IG
   "セイコー スペシャルカレンダー","セイコー 7432","セイコー 2A22","サードオニキス","クレドール","セイコー シャリオ","セイコー ドルチェ","セイコー ローレル","シチズン エクシード","ロードマチック",
   "ジャンピングアワー","ヘルブロス","タイガーアイ 腕時計","天然石 文字盤","アクアスター","エドックス","ブライトリング","ブッフェラー","セイコー 7A38","クロノグラフ まとめ",
   # 4 Des: dari pembelian user (LIP Mach 2000, Revue Thommen, Longines Golden Wing, Rado Elegance, Tissot art deco)
   "リップ 腕時計","LIP","レビュートーメン","REVUE THOMMEN","ゴールデンウィング","ラドー エレガンス","ティソ アールデコ","ティソ Z173","TISSOT Z173",
   # 5 Des: brand prioritas user (Maurice Lacroix, Hamilton, Longines, Milus, Favre-Leuba, B&M, Bucherer) + varian nulis
   "HAMILTON","MAURICE LACROIX","モーリス・ラクロア","モーリス ラクロア","FAVRE LEUBA","FAVRE-LEUBA","ファーブル・ルーバ","ファーブル ルーバ","BAUME&MERCIER","BAUME MERCIER","ボーム メルシエ","ブヘラ","BUCHERER","カールFブヘラ",
   # 6 Des: incaran user Revue Thommen Sport 30/50 + brand yang kelewat di Minggu
   "レビュー スポーツ","REVUE SPORT","レビュー トーメン","レヴュー トーメン","REVUE 腕時計","レビュー 腕時計","ENICAR","GRUEN","BENRUS","WITTNAUER","ウィットナー","EDOX","ETERNA","DOXA","ミドー","MIDO","グリシン","GLYCINE","ティトニ","ローマー","ウエストエンド","WEST END",
   # 10 Des: acuan desain user (Cellini, King Midas, Chariot, Big Ben)
   "キングマイダス","セイコー 11-4230","セイコー 変形","セイコー アシンメトリー","ビッグベン 腕時計","セイコー 5P30","セイコー スクエア 手巻き","セイコー クッション","シチズン スクエア 手巻き","シチズン 変形","チェリーニ","ゴドロン 腕時計","ホブネイル 腕時計","木目 文字盤","ブルーグラデーション 腕時計","ジュベニア スクエア","ミルス スクエア","タグホイヤー フォーミュラ","セイコー ツナ","ディスコボランテ","セイコー シャリオ","ロイキング","シルバー925 腕時計 手巻き","ユニバーサル ジュネーブ 角型","ユニバーサル トゥルラー","セイコー 4205 ダイバー","セイコー ボーイズ ダイバー","ダリ 腕時計","溶ける 時計","コンコルド サラトガ","アンギュラーモーメンタム"]  # 4 Des: Z173 = incaran utama user
DIR=os.environ.get("DIR","a")  # 3 Des: DIR=d -> urut dari yang paling akhir tutup (buat ronde H-3 ke atas)
if len(sys.argv)>4: Q=sys.argv[4].split(",")  # optional: custom comma-separated queries
import os, http.client
out=json.load(open(sys.argv[1])) if os.path.exists(sys.argv[1]) else {}
donef=sys.argv[1]+".done"; done=set(open(donef).read().split("\n")) if os.path.exists(donef) else set()
def fetch(url):
  # 30 Nov: retry halaman yang sama (dulu error -> halaman di-skip, data hilang); IncompleteRead -> pakai data parsial
  for t in range(4):
    try: return urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":UA,"Accept-Language":"ja"}),timeout=60).read().decode('utf-8','ignore')
    except http.client.IncompleteRead as e:
      if t==3: return e.partial.decode('utf-8','ignore')
    except Exception: pass
    time.sleep(3*(t+1))
  return ""
for q in Q:
  if q in done: continue
  last=""
  for b in range(1,30000,100):  # Yahoo allows paging past 3000; stop when endTime > HI
    url="https://auctions.yahoo.co.jp/search/search?"+urllib.parse.urlencode({"p":q,"s1":"end","o1":DIR,"n":100,"b":b,"auccat":"23140"})  # 30 Nov: kategori jam aja -> listing 93k->22k, 0 kandidat hilang (dites ke data Senin)
    s=fetch(url)
    if not s:  # 13 Des: keblok/gagal -> stop, jangan tandai done (hasil 0 palsu)
      json.dump(out,open(sys.argv[1],'w'),ensure_ascii=False); print('!! FETCH GAGAL di query',q,'b',b,'-> berhenti, jalanin ulang buat resume',flush=True); sys.exit(2)
    m=re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>',s,re.S)
    try: items=json.loads(m.group(1))['props']['pageProps']['initialState']['search']['items']['listing']['items']
    except Exception: break
    if items: last=items[-1]['endTime']
    for it in items:
      if LO<=it['endTime']<=HI: out.setdefault(it['auctionId'],it)
    time.sleep(0.4)
    if len(items)<100 or (items and (items[-1]['endTime']>HI if DIR=='a' else items[-1]['endTime']<LO)): break
  if last and (last<HI if DIR=='a' else last>LO) and len(items)==100: print("  !! WARNING: query",q,"stopped at",last,"before HI -> results truncated",flush=True)
  print(q,len(out),flush=True)
  json.dump(out,open(sys.argv[1],'w'),ensure_ascii=False); open(donef,"a").write(q+"\n")  # simpan per query -> bisa resume
json.dump(out,open(sys.argv[1],'w'),ensure_ascii=False)
