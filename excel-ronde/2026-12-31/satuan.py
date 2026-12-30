import json,re,sys,os,unicodedata
pass
sys.argv=[sys.argv[0]]+sys.argv[1:]
from saring_satuan import ok,ok2
from aturan_satuan import batas
sudah=set(json.load(open('sat_sudah.json'))) if os.path.exists('sat_sudah.json') else set()
bor=set(json.load(open('bd.json')))
PART=r'純正 ?エー|書籍|洋書|ムック|保証書|風防|尾錠|美錠|ピンバッ|写真集|コマ ?$|ベルト山|針のみ|ケース ?のみ|付属品|ワランティ|純正ベルト|革ベルト|リューズ|海外 即決|ブレス ?(?:のみ|単体)|コマ|タグ OMEGA|商品タグ|MOON|ミッション|オーバーホール'
d=json.load(open('masuk.json'));o=[]
MURAH=[]
for x in d:
    n=ok(x);baru=0
    if not n: n=ok2(x);baru=bool(n)
    if not n or x[0] in sudah or x[0] in bor or re.search(PART,n) or x[2]>(int(os.environ.get("MAKS","45000"))): continue
    if re.search(r'ベルト|パーツ|アクセサリー|雑誌|部品|チョーカー|懐中|ネックレス',x[6]) and '腕時計' not in x[6]: continue
    b=batas(x[1])
    if b=='TOLAK': continue
    if b=='MUNGKIN' and x[3]==0 and x[2]>=15000: MURAH.append(x[0]);continue
    o.append(x+[b or '',baru])
M=r'手巻|自動巻|AUTO|オートマ|機械式|KHAKI|カーキ'
o.sort(key=lambda x:(x[10],x[9]=='MUNGKIN', not re.search(M,unicodedata.normalize('NFKC',x[1]).upper()), x[4]))
json.dump([x[0] for x in o],open('sp.json','w'))
print('dilewat quartz/Rado bid0 >=15rb',len(MURAH));print(len(d),len(o),sum(x[3]>0 for x in o))
for k,x in enumerate(o):print(k,x[0],x[2],x[3],x[4][8:],'S' if x[5] else 'I','F' if x[7] else '',x[9][:1],'?' if x[10] else '',x[1][:70])
