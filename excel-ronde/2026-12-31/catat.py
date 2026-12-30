"""gabung p1/p2/p3/pb jadi r_*.txt: catatan kondisi toko dari deskripsi, batas verdict, dan buangan"""
import json,re,sys,os
from desk import teks
pass
m={r[0]:r for r in json.load(open('masuk.json'))}
V={'S':'LOLOS ⭐','L':'LOLOS','M':'MUNGKIN'}
BUANG=set(open('buang.txt').read().split())
TURUN=dict(l.split() for l in open('turun.txt') if l.strip())
LAKU=dict(l.strip().split('|') for l in open('laku.txt') if l.strip())
T=[('時間合わせ不可','jam nggak bisa disetel'),('文字盤曲がり','posisi dial miring'),('裏蓋社外','tutup belakang bukan ori'),('文字盤劣化','DIAL'),('内部腐食','KOROSI'),('文字盤汚れ','DIAL'),('リューズ取れ','crown copot'),('リューズ欠損','crown hilang'),('リューズ欠け','crown gompal'),('リューズ固着','crown macet'),('リューズ少々固着','crown agak seret'),('リューズ空回り','crown muter kosong'),('回転ベゼル欠損','bezel ada yang hilang'),('ねじ込み不良','crown nggak bisa dikunci'),('リューズ操作不良','crown bermasalah'),('リューズ不良','crown rusak'),('クロノ不良','chrono rusak'),('ボタン不良','tombol rusak'),('デイト不良','date rusak'),('ラグ破損','lug patah'),('ベルト欠損','tanpa strap'),('ベゼル不良','bezel bermasalah'),('ベゼル回らず','bezel nggak muter'),('時刻ずれ','jarum nggak pas'),('バックル不良','buckle nggak nutup'),('クラスプロゴ','logo clasp hilang'),('風防傷','kaca baret'),('風防小傷','kaca baret tipis')]
BERAT=('crown copot','crown hilang','crown macet','crown bermasalah','lug patah','posisi dial miring')
out={k:[] for k in('bor','sat1','rado','sat2','tag')};lewat=[]
n={}
for f,s in [(f'p{q}.txt',f's{q}.json') for q in range(1,60) if os.path.exists(f'p{q}.txt')]:
    S=json.load(open(s))
    for l in open(f):
        if not l.strip(): continue
        a,v,c=l.strip().split('|');i=S[int(a)];r=m[i];t=teks(i) or '';ju=r[1]
        tag=i!='u1240314006' and bool(re.search(r'TAG|HEUER|タグ|ホイヤー|クロノグラフ|CHRONOGRAPH|クロノ(?!メ)',ju,re.I))
        if i in BUANG or not t: lewat.append((i,'buang' if t else 'tanpa detail',v,ju[:40]));continue
        v=TURUN.get(i,v)
        k=re.search(r'ランク ?【([0-9０-９\-.]+)】((?:(?!新古).){0,120}?)サイズ',t)
        ex=[]
        if k:
            x=[]
            for j,w in T:
                if j in k[2] and w not in x: x.append(w)
            if 'DIAL' in x or 'KOROSI' in x: lewat.append((i,k[2],v,ju[:40]));continue
            if v in 'SL' and any(b in x for b in BERAT): v='M'
            if r[3]==0 and False: pass
            rk=k[1].translate(str.maketrans('０１２３４５','012345'))
            ex.append('Toko: rank %s dari 5%s'%(rk,' (junk)' if rk=='1' else '')+(', '+', '.join(x) if x else ''))
        d=json.load(open(f'det/{i}.json'));p=d.get('taxinPrice') or d['price']
        if v=='M' and r[3]==0 and p>=35000: lewat.append((i,'bid 0 mahal',v,ju[:40]));continue
        w=re.findall(r'(?:ケース|横幅?|径|幅)[^0-9。]{0,18}?([0-9]{2}(?:\.[0-9])?) ?(?:mm|㎜|ｍｍ|ミリ)',t)
        w=[float(z) for z in w if 26<=float(z)<=46 ]
        jalan='Jalan' if re.search(r'稼[働動]|動作品|動作良好|可動品',ju) and not re.search('不稼|非稼|未稼',ju) else 'Mati' if re.search('不動',ju) else 'Kondisi jalan nggak ditulis di judul'
        note=c.rstrip('.')+'. '+(LAKU.get(i,'')+' ' if i in LAKU else '')+jalan+'. '+(' '.join(e+'.' for e in ex))+((' Lebar %g mm.'%w[0]) if w else '')
        if re.search(r'トップのみ|フェイスのみ',ju) and 'kepala' not in note: note+=' Kepala doang.'
        if v=='M': note='WL. '+note
        q='tag' if tag else 'rado' if 'ラドー' in ju else 'sat1' if f=='p1.txt' else 'sat2'
        out[q].append((i,V[v],re.sub(' +',' ',note).strip()));n[i]=1
for l in open('pb.txt'):
    if not l.strip(): continue
    i,v,c=l.strip().split('|');out['bor'].append((i,V[v],c))
for k,L in out.items():
    ids=[x[0] for x in L];assert len(ids)==len(set(ids))
    open(f'r_{k}.txt','w').write('\n'.join('|'.join(x) for x in L)+'\n');print(k,len(L))
print(len(lewat));[print(*x) for x in lewat]
