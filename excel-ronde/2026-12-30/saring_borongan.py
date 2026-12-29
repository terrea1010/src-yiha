"""Saringan borongan: python3 saring_borongan.py masuk.json keluar.json (format baris sama dengan saring_satuan.py).

Judul ladies TIDAK dibuang (permintaan user 29 Des): ditandai L, nilainya dari foto semua jam + deskripsi.
Contoh: 1257900973, judul ladies, isinya Hamilton Contour 6176."""
LADIES=r'^(?!.*(?:メンズ|MENS|紳士|男性)).*(?:レディース|レディス|LADIES|婦人|女性)'
import json, re, sys, unicodedata
d=json.load(open(sys.argv[1]));R=[]
BAD=r'空箱|箱のみ|ベルトのみ|替え?ベルト|ムーブメントのみ|文字盤のみ|文字盤と針|針セット|パーツセット|部品セット|カタログ|^(?!.*腕時計).*懐中時計|置時計|掛時計|目覚|スマート|APPLE ?WATCH|収納|ディスプレイ|工具|バネ棒|裏蓋|風防のみ|リューズのみ|G-?SHOCK|Gショック|BABY-?G|キッズ|ポケモン|ディズニー|SWATCH|(?<![レー])スウォッチ|新品|KG|キロ|㎏|ブレスのみ|コマのみ|ノベルティ|^(?!.*(?:腕時計|時計本体)).*1円スタート.*ベルト|バングル|ネックレス|SMART'
for x in d:
    i,t,p,b,e,st,c,fx,s=x;n=unicodedata.normalize('NFKC',t).upper()
    if '腕時計' not in c or 'キャラ' in c: continue
    if re.search(BAD,n) or p>250000: continue
    m=[int(a) for a in re.findall(r'(\d{1,3})\s*(?:本|点|個|PCS|品)(?!限)',n)]
    q=max(m) if m else 0
    mt='まとめ' in n or '大量' in n or '複数' in n or '福袋' in n or 'コレクション' in n and q>1
    if not(mt or q>=2): continue
    if q>60: continue
    if fx and not b and p/max(q,2)>12000: continue
    R.append(x+[q,mt])
R.sort(key=lambda x:x[4])
json.dump(R,open(sys.argv[2],'w'),ensure_ascii=False)
print(len(R))
for k,x in enumerate(R):print(k,x[0],x[2],x[3],'S' if x[5] else 'I','F' if x[7] else '','L' if re.search(LADIES,unicodedata.normalize('NFKC',x[1]).upper()) else '',x[1][:95])
