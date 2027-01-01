"""Rakit satuan per merek dari t*.json: python3 rakit_merek.py -> satuan.json, buangpart.txt
Tanpa aturan selera (harga, quartz, ladies, kondisi semua ikut). Yang keluar cuma: bukan jam tangan utuh, dan borongan (disaring terpisah)."""
import json,glob,re,collections,sys
from merek import *
R={}
for f in sorted(glob.glob('t*.json')):
    if f in('tc.json','td.json'): continue
    R.update(json.load(open(f))['R'])
JAM=r'腕時計|時計本体|稼[働動]|不動|動作|手巻|自動巻|ジャンク(?!パーツ)|WATCH'
# bagian/aksesoris: dibuang kalau judulnya jelas barang itu sendiri
PART=(r'腕時計用 ?(?:文字盤|ダイ[ヤア]ル|ベルト|ムーブメント|空箱|箱|BOX|針|尾錠|バックル)|箱のみ|空箱|空き箱|BOXのみ|ボックスのみ|ケースのみ(?!.*(?:ダイ[ヤア]ル|巻き))|外箱のみ|ベルトのみ|バンドのみ|ブレスのみ|コマのみ|文字盤のみ|針のみ|ムーブメントのみ|バックルのみ|尾錠のみ|リューズのみ|ベゼルのみ|風防のみ|裏蓋のみ|付属品のみ|保証書のみ|冊子のみ|パーツのみ|部品のみ|本体(?:なし|無し)|時計(?:なし|無し|は付属しません)'
 r'|カタログ(?!.*付)|価格表|プライスリスト|パンフレット(?!.*付)|商品タグ|オーバーホール(?!.*(?:済|歴|推奨))|修理(?:受付|承|します|サービス)|時計修理|分解洗浄(?!済)|電池交換(?:キット|工具)|ポスター|雑誌|MAGAZINE|キーホルダー|キーリング|ボールペン|灰皿|ノベルティ|ステッカー|メタルチャーム|巻真|巻き真|ピンバッジ|カフス|ネクタイ|キャップ 帽|置き?時計|掛け?時計|目覚まし|クロック(?!.*腕時計)|ストップウォッチ(?!.*腕時計)|スマホ|充電器|充電ケーブル|互換|フィルム(?!.*(?:剥|付|時計|箱))|DVD|ミニカー')
AKHIR=r'(?:尾錠|バックル|ベルト|ストラップ|ブレスレット|ブレス|バンド|コマ|駒|余りコマ|文字盤|ダイヤル|ムーブメント|リューズ|竜頭|風防|ガラス|裏蓋|ベゼル|針|ケース|箱|BOX|ボックス|冊子|説明書|取扱説明書|保証書|ギャランティ|カード|パーツ|部品)'
DEPAN=r'純正 ?(?:尾錠|バックル|Dバックル|ベルト|革ベルト|レザーベルト|ラバーベルト|ストラップ|ブレス|コマ|駒|文字盤|ムーブメント|リューズ|箱|BOX|ボックス|ケース|ベゼル|針)|(?:\d+|[一二三])コマ|ラグ幅.*用|MM用|(?:尾錠|バックル|ベルト|コマ|駒) ?\d+(?:\.\d+)? ?(?:MM|ミリ)'
KAT=r'時計用|ベルト、バンド|工具|時計用ケース|カタログ|アクセサリー(?!、時計)'
# barang lepas yang nyasar di kategori jam (ditambah 1 Jan setelah lihat daftar harga rendah)
LEPAS=(r'時計広告|広告!|純正部品|稀少品.*部品|長期保管品.*(?:CAL|天真|歯車|ゼンマイ|ネジ|機械式時計)|裏押[さえ]|オシドリ|日回し車|ツヅミ車|歯車|天真|巻芯|SETTING LEVER|STAFF|(?:保証書|ギャランティー?|説明書|ブックレット|冊子|証明書)[^付]{0,14}(?:#|№|NO\.?)\d+|(?:古い|小)冊子|冊子:|ハンドブック|腕時計用 ?(?:プラ|風防|取扱|古い|保証|小冊)|(?:BOX|ボックス|箱)&付属品|時計用(?:BOX|ボックス|箱)|トラベルケース|ショッパー|ショップ袋|紙袋|携帯 ?ポーチ|クリーニング.*拭き|トランプ|スプーン|ライター|タグのみ'
 r'|純正尾錠.*(?:用|取付)|尾錠 ?(?:◆|幅|取付|尾錠)|尾錠.*(?:FOR|用 )|用 ?尾錠|尾錠 ?バックル|(?:予備|調整用|余り)コマ|\d ?コマ .*(?:幅|用)|(?:コマ|駒).{0,12}(?:\d+(?:\.\d+)?(?:MM|ミリ)幅|※)|◆コマ◆|クリックバネ|文字盤.{0,8}径\d|リューズ◆|風防[. ]*(?:少し|窓|\d|純正|$)|平ガラス|カットガラス\.|パッキン|部品取り パーツ|裏蓋 パーツ|エンドピース|シリアルタグ|腕時計部品|クラスプ |修理用パーツ|社外部品|ベゼルインサート|ジェネリックパーツ|固定コマ|(?:ベルト|バンド).{0,25}\d\d?(?:MM)?-\d\d?(?:MM)? |ムーブメント(?:部品| 部品取り)|交換部品|ケースバック|ウォッチパーツ|部品取り用|MESH BRACELET|LEATHER ?STRAP|ラグ幅\d+MM[】 ]*.{0,20}ベルト|メンテナンスセット|国内保証書|ギャランティ ?カード|純正付属品|文字盤\+針|ケース類のみ|留め具のみ|アンティーク尾錠|純正茶革ベルト|弓管')
def part(t,k):
    n=norm(t)
    if re.search(KAT,k.split('>')[0]): return 'kategori'
    if re.search('パーツ|付属品|ベルト、',k.split('>')[-1]) and re.search('ベルト|ブレス|BRACELET|バンド|コマ|駒|クロコ|ゼンマイ|カ-フ|ストラップ|リューズ|冊子|針一式|箱|BOX|記章|ムーブメント|ボタン|宝石広場|ギャランティ|尾錠|文字盤',n): return 'subkategori'
    if re.search(PART,n): return 'judul'
    if re.search(LEPAS,n): return 'lepas' if re.search('広告|冊子|(?:証明書|保証書|カード).{0,16}[№#]|純正部品|長期保管品',n) or not re.search(r'稼[働動]|自動巻|手巻|クォーツ|クオーツ|ジャンク|不動|動作|箱説|レディース 腕時計(?!用)|\d\dMM 腕時計|クロノグラフ',n) else None
    if re.search(JAM,n): return
    if re.search(DEPAN,n) and not re.search(r'純正(?:ベルト|ブレス|箱|BOX|ボックス|ケース|バックル|尾錠)?(?:・|、|＆|&)?.{0,8}付|メンズ|レディース|クォーツ|クオーツ',n): return 'part'
    if re.search(AKHIR+r'[ 　!！★☆◆■]*(?:[A-Z0-9\-]+)?$',n) and not re.search(r'クォーツ|クオーツ|QUARTZ|(?<![A-Z])(?:AT|QZ)(?![A-Z])|オートマ|AUTOMATIC|メンズ|レディース|付|デイト|\d+針|REF',n): return 'akhir'
# ditambah ronde 2 Jan: katalog berbahasa Inggris, strap, onderdil
LEPAS2=(r'CATALOG|PRICE LIST|STYLE BOOK|PRESS INFO|JEWELRY TIMEPIECES|SPIRIT LIVES|CHRONOS FEMME|クロノスファム|^280/|リーフレット|総\d+頁|プライスカード|ギャランティーほか|^(?!.*(?:付|時計 )).*保証書|ハンカチ|封筒|スペアパーツ|純正パーツ|REVERSING WHEEL|PRESSURE SPRINGS|ビニール袋|収納ケース|時計ケース♪|ディスプレー|対応ラバーベルト|専用(?:設計)?ラバーベルト|ベルト 片側|(?<!革)尾錠 |ネジ|文字盤 ムーブメント パーツ|ムーブメント 手巻|手巻きムーブメント|ノート 未|広告|BUCKLE|替えベルト|交換用? ?(?:ベルト|バンド)'
 r'|交換用ラバー|ピクトグラム カード|弓環|ポロシャツ|パーツ コマ|時計BOX|用アルミ製BOX|セッティング レバー|(?:^|\W)昔の|昭和\.? ラドー|^☆ ラドー|手帳|NATO ストラップ|ブレス コマ|コマ \d駒|LES COLLECTIONS LONGINES|動作確認用機器|二つ折り財布|財布|駒 コマ|コマ 駒|\d+コマ|選べるバックル|タイクリップ|バネ棒|受石|竜頭|腕時計コマ|ベルト コマ|バックル付きベルト|ツール|筒型|用 ?コマ|文庫|腕時計 パーツ|ガラス\.|風防|HIRSCH|ヨークスプリング|純正 SSブレス|ムーブメント 文字盤 裏蓋|未使用(?!.*ウォッチ).*レザーベルト|純正ベルト 両|レザーベルト \d+MM|^ロンジン.*ロゴ入り')
def part2(v):
    n=norm(v[0])
    if v[1]<40000 and re.search(r'クロコベルト|時計ベルト|(?:ミラネーゼ )?メッシュ ?ブレス \d|ミラネーゼ メッシュ|中留|コマ[・ ]駒|連コマ|時針車|パーツボックス|サテン ベルト|メッシュブレス ベルト',n) and not re.search(r'稼[働動]|不動|QZ|クォーツ|クオーツ|自動巻|手巻|レディース 腕時計 ',n): return 'lepas2'
    if v[1]>=12000 or re.search(r'稼[働動](?!.*機器)|不動|自動巻き? |\d針|QZ',n) and not re.search('CATALOG|^280/',n): return
    return 'lepas2' if re.search(LEPAS2,n) else None
def selamat(p,v):
    """jam utuh yang harganya jelas harga jam jangan kebuang gara-gara kata di judul"""
    n=norm(v[0])
    if p=='judul' and re.search('(?:ケース|尾錠)のみ',n) and re.search('自動巻|手巻|クォーツ|クオーツ|不動|ダイヤル',n): return True  # kepala jam tanpa rantai
    if v[1]<30000: return False
    if p=='judul': return not re.search(r'見積|ボールペン|ノベルティ|栓抜|インサート|アラームクロック|置き?時計|ライター|ストップウォッチ|ムーブメントのみ',n)
    return p=='kategori' and bool(re.search('時計用ベルト',v[6].split('>')[0]) and re.search('自動巻|ダイヤル|クォーツ|クオーツ|文字盤|腕時計',n) and not re.search('コマ|腕時計 ?(?:用|ベルト|バンド)|替え|ストラップ',n))
def multi(t):
    n=re.sub(r'(?:ダイ[ヤア]モンド ?\d+ ?PCS)|(?:限定|世界|本数|コマ|駒|バネ棒|ダイ[ヤア](?:モンド)?)[^ ]{0,6}?\d+ ?(?:本|個)|\d{3,} ?本(?:限定|世界)?','',norm(t))
    m=[int(a) for a in re.findall(r'(\d{1,3}) ?(?:本|点|個|PCS|品)(?!限|入|セ?ット?付|目)',n)]
    m=[a for a in m if 2<=a<=200]
    return bool(re.search('まとめ|大量|複数|福袋',n)) or bool(m)
def label(t,k):
    n=norm(t+' '+k);o=[]
    L=bool(re.search('レディ[ーィ]?ス|LADIES|LADY|婦人|女性用',n)) and not re.search('メンズ|MENS|MEN\'S|紳士|ボーイズ|ユニセックス|男女',n)
    if L:o.append('Ladies')
    elif 'ボーイズ' in n:o.append('Boys')
    o+= ['Auto'] if re.search('自動巻|オートマ|AUTOMATIC',n) else ['Manual'] if re.search('手巻|手動巻',n) else ['Quartz'] if re.search('クォーツ|クオーツ|QUARTZ|電池',n) else []
    if re.search('クロノグラフ|CHRONOGRAPH',n):o.append('chrono')
    o+= ['mati'] if re.search('不動(?!産)',n) else ['dijual junk'] if 'ジャンク' in n else ['belum dites'] if re.search('動作未確認|動作未チェック|未稼[働動]',n) else ['jalan'] if re.search('(?<![非不未])稼[働動](?!し?て?い?ません)|動作品|動作確認済|動作良好|可動品',n) else []
    return ', '.join(o),L
if __name__=='__main__':
    S=[];B=[];P=open('buangpart.txt','w');C=collections.Counter()
    for i,v in R.items():
        h=merek(v[0],v[6])
        if not h: C['bukan merek']+=1;continue
        p=part(v[0],v[6])
        if p in('akhir','lepas','part') and v[1]>=50000 or selamat(p,v): p=None
        p=p or part2(v)
        if p: C['part '+p]+=1;print(p,i,v[1],v[6].split('>')[0],v[0][:110],sep='|',file=P);continue
        if multi(v[0]): C['borongan?']+=1;B.append([i,h,v]);continue
        c,l=label(v[0],v[6]);S.append([i,h,c,l,v])
    json.dump(S,open('satuan.json','w'),ensure_ascii=False);json.dump(B,open('bor_merek.json','w'),ensure_ascii=False)
    m=collections.Counter(a for s in S for a in s[1]);print(len(R),len(S),dict(C));print({k:m[k] for k in NAMA});print(collections.Counter(s[4][6].split('>')[0] for s in S))
