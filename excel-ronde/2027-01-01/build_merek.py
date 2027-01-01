"""python3 build_merek.py YYYY-MM-DD "Jumat 1 Jan" "1 Jan HH:MM" <folder web> ; satuan.json + bor_ok.txt (id|verdict|catatan) -> web/data"""
import json,sys,re,datetime as D,pathlib,os
import importlib.util
from merek import merek,NAMA
from rakit_merek import R,label
RONDE,NAMAR,PER,WEB=sys.argv[1:5];WEB=pathlib.Path(WEB)
GAMBAR='https://auc-pctr.c.yimg.jp/i/auctions.c.yimg.jp/images.auctions.yahoo.co.jp/image/'
def gbr(u):
    assert u.startswith(GAMBAR),u
    return u[len(GAMBAR):]
def lot(i,h,v,**k):
    t=D.datetime.fromisoformat(v[3]+':00+09:00').astimezone(D.timezone(D.timedelta(hours=7)))
    assert t.date().isoformat()==RONDE,(i,t)
    return {'id':i,'pilihan':0,'verdict':'','merek':h,'tutup':t.strftime('%Y-%m-%dT%H:%M:00+07:00'),'harga':v[1],'bid':v[2],'seller':('Store' if v[4] else 'Individu')+(', harga pas' if v[8] else ''),'catatan':'','judul':re.sub(r'\s+',' ',v[0]).strip(),'gambar':gbr(v[5]),'sheet':'Satuan',**k}
bor={}
if os.path.exists('bor_ok.txt'):
    for l in open('bor_ok.txt'):
        if l.strip(): a=l.rstrip('\n').split('|');bor[a[0]]=a
out=[]
for i,(_,vd,c,*m) in bor.items():
    v=R[i];h=[x for x in (m[0].split(',') if m and m[0] else merek(v[0])) if x]
    assert all(x in NAMA for x in h),h
    out.append(lot(i,h,v,verdict=vd,catatan=c,sheet='Borongan'))
for i,h,c,l,v in json.load(open('satuan.json')):
    if i in bor: continue
    o=lot(i,h,v,catatan=c)
    if l:o['ladies']=1
    out.append(o)
out.sort(key=lambda o:o['tutup'])
assert len({o['id'] for o in out})==len(out)
(WEB/'data'/f'{RONDE}.json').write_text('[\n'+',\n'.join(json.dumps(o,ensure_ascii=False,separators=(',',':')) for o in out)+'\n]\n')
d=WEB/'data'/'ronde.json';s=[x for x in json.loads(d.read_text()) if x['id']!=RONDE]
s.append({'id':RONDE,'nama':NAMAR,'dataPer':PER,'mode':'merek'});s.sort(key=lambda x:x['id'],reverse=True)
d.write_text(json.dumps(s,ensure_ascii=False,indent=1)+'\n')
print(len(out),sum(o['sheet']=='Borongan' for o in out))
