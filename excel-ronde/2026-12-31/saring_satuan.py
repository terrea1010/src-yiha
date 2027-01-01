"""Saringan satuan dan TAG & chrono: python3 saring_satuan.py masuk.json keluar.json

Baris masuk: [id, judul, harga, bid, tutup, toko, kategori, fixed, mulai].
Kategori レディース腕時計 TIDAK dibuang: jam kotak (Eska, Yema, Longines) sering ditaruh di situ.
Harga dan bid juga tidak dipakai buat membuang; itu dinilai belakangan terhadap harga laku.
"""
import json, pathlib, re, sys, unicodedata
src=open(pathlib.Path(__file__).resolve().parents[2] / 'scripts/build_excel.py').read()
ns={'re':re}
for n in 'BAD BADB BRANDS MOD QZ FULLSET FISHBONE MECH SH SATUAN_TARGET'.split():
    m=re.search(r'^'+n+r' = (r".*?")(?:\s*#.*)?$',src,re.M)
    if m: ns[n]=eval(m[1])
PARTS=r'280/|パンフ|プライスリスト|価格表|MOOK|ピン パイプ|バウハウス|タグのみ|ギャラ(?!.*付)|BOX&|クラスプ|\\bスライド|エンドピース|天真|リンク A|^(?!.*腕時計).*バックル |(?<!純正)尾錠 (?!.*(?:腕時計|メンズ))|尾錠幅|ステンレスベルト|金属ベルト|クリスタル(?:ガラス)|MAGAZINE|楕円ガラス|風防$|巻芯|竜頭 \\d|リューズ 直径|ゼンマイ CAL|ガンギ|エンブレム|USJ|ユニバーサルスタジオ|ストップウォッチ|カフリンクス|ムーブメント NO|ベルト3本|ブレス \\d{4} 取付|純正 ?箱(?!付)|純正 ボックス|時計文字盤|金属ディスプレー|ボックス ケース|BOX /|ACCUTRON|アキュトロン|パテック|ベルトのみ|ケースのみ|文字盤のみ|パーツ(?!取)|部品(?!取)|ムーブメント(?!.*稼|.*動作)|リューズ$|用竜頭|風防$|風防のみ|^(?!.*(?:稼働|稼動|動作|腕時計)).*(?:コマ|駒)(?!.*付)|(?<!純正)尾錠$|バックル$|ストラップ$|^(?!.*腕時計).*冊子|カタログ|説明書$|保証書$|ギャランティ$|空箱|箱のみ|BOXのみ|ベゼルのみ|ベゼル ?(?:無|な)し|^(?!.*(?:文字盤|腕時計|稼働|稼動)).*ベゼル|(?<!黒)(?<!白)針と|カード$|カードのみ|キーホルダー|ポスター|広告|雑誌|ノベルティ|オマージュ|ノーロゴ|NO ?LOGO|懐中|置時計|掛時計|目覚|互換|(?<!発送)(?<!インボイス)対応|(?<!ズ)(?<!性)用 |輸送|(?<!ハーフ)(?<!マイクロ)ローター(?!.*(?:稼|動作|腕時計))|裏蓋|替え|社外 ?(?:ベルト|ブレス)$|ウィンドウ|ペンダント|カフス|リューズ \\d|灰皿|トレー|トラベル(?:ケース|クロック|ウォッチ)|ポーチ|ネクタイ|MOONSWATCH|(?<![A-Z\x27])SWATCH|(?<![レー])スウォッチ|レプリカ|ボックス$|(?<!.付)BOX$|ブレスレット$|ブレス$|純正ベルト$|バンド$|正規品 .*用|電池交換キット|ルーペ|クロック|ジッポ'
JP=r'SEIKO|セイコー|CITIZEN|シチズン|ORIENT|オリエント|CASIO|カシオ|ALBA|アルバ|RICOH|リコー|TIMEX|G-SHOCK|クレドール|CREDOR'
FASH=r'ディーゼル|DIESEL|アルマーニ|ARMANI|GUCCI|グッチ|コーチ|COACH|DOLCE ?& ?GABBANA|フォッシル|FOSSIL|マイケル|MICHAEL|ウェリントン|SKAGEN|テンデンス|インビクタ|INVICTA|ノット|KNOT|\bCK\b|カルバン|ポリス|POLICE|ROSEMONT|オロビアンコ|テクノス|TECHNOS|エルジン|ELGIN|グランドール|ウォルサム|WALTHAM|アニエス|BURBERRY|バーバリー'
# merek yang dicari lewat keyword tapi belum ada di BRANDS
EKSTRA=r'ローマー|ROAMER|ティトニ|TITONI|コンコルド|CONCORD|ダンヒル|DUNHILL|グリシン|GLYCINE|キングマイダス|ヘルブロス|HELBROS|イエマ|YEMA|ロイキング|ROYKING|チェリーニ|ゴドロン|サードオニキス|ジャンピングアワー|タイガーアイ|天然石|木目|ディスコボランテ|溶ける|ダリ |アンギュラー|HERBELIN|エルブラン|ULYSSE|ユリスナルダン|ユリス・ナルダン|EBERHARD|エベラール|OLMA|オルマ|LANCO|ランコ|BUREN|ビューレン|MARVIN|マーヴィン|TITUS|タイタス|BOREL|ボレル|STOWA|ストーヴァ|\bLACO\b|KIENZLE|キンツレ|POLJOT|ポレオット|RAKETA|ラケタ|VOSTOK|ボストーク|アルピナ|ALPINA|アンジェラス|ANGELUS|DELMA|デルマ|CANDINO|SICURA|\bBWC\b|ジャケ・?ドロー|JAQUET'
def ok(x):
    i,t,p,b,e,st,c,fx,s=x;n=unicodedata.normalize('NFKC',t).upper()
    if re.search(JP,n) or re.search(FASH,n) or re.search(PARTS,n+' ') : return
    if re.search(r'レディース|LADIES|LADY|婦人',n) and not re.search(r'メンズ|MENS|MEN\'S|紳士|ボーイズ|BOYS',n): return
    if re.search(r'(?<!電池)(?<!ベルト)(?<!交換)新品(?!同様|電池|バッテリー|革?ベルト)|未使用|現行',n): return
    if not re.search(ns['BRANDS']+'|'+EKSTRA,n): return
    return n
def ok2(x):
    n=unicodedata.normalize('NFKC',x[1]).upper()
    if ok(x) or re.search(ns['BRANDS']+'|'+EKSTRA,n): return
    if not re.search(r'手巻|自動巻|オートマ|機械式|AUTOMATIC|HAND ?WIND|MANUAL',n): return
    y=list(x);y[1]=x[1]+' ORIS'
    if re.search(FASH2+r'|ワイン[ダデ]|巻き?上げ機|収納|ケース 木製|木製時計|ウォッチボックス',n): return
    return ok(y)
FASH2=r'新品|中国|チャイナ|スケルトン|トゥールビヨン|パイロット風|PAGANI|パガーニ|SAN MARTIN|INVICTA|フルスケルトン|ROLEX|ロレックス|チューダー|TUDOR|NH35|シースルー|パネライ|ウブロ|カルティエ|CARTIER|ブルガリ|BVLGARI|IWC|HERMES|エルメス|ショパール|フランク|G-?SHOCK|オーデマ|ヴァシュロン|ブレゲ|ピアジェ'
if __name__=='__main__':
    d=json.load(open(sys.argv[1]));o=[]
    for x in d:
        n=ok(x)
        if n:o.append(x)
    from collections import Counter
    print(len(o),sum(x[3]>0 for x in o))
    json.dump(o,open(sys.argv[2],'w'),ensure_ascii=False)
