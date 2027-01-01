"""zoom.py daftar.json awalan kolom sel nfoto : n foto pertama tiap lot, tanpa query = resolusi penuh"""
import json,sys,os,subprocess
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageOps,ImageFont
ids=json.load(open(sys.argv[1]));pre=sys.argv[2];K=int(sys.argv[3]);S=int(sys.argv[4]);N=int(sys.argv[5])
per=int(sys.argv[6]) if len(sys.argv)>6 else 12
os.makedirs('fu',exist_ok=True)
J=[]
for n,i in enumerate(ids):
    f=f'det/{i}.json'
    if not os.path.exists(f): print('belum',i);continue
    for k,m in enumerate(json.load(open(f))['img'][:N]): J.append((n,i,k,m['image']))
def get(j):
    n,i,k,u=j;f=f'fu/{i}_{k}.jpg'
    if not os.path.exists(f): subprocess.run(['curl','-sSf','-m','30','--retry','2','-o',f,u],stderr=subprocess.DEVNULL)
with ThreadPoolExecutor(6) as p:list(p.map(get,J))
F=ImageFont.load_default(18)
for s in range(0,len(J),per):
    B=-(-len(J[s:s+per])//K);o=Image.new('RGB',(K*S,B*S),'white');d=ImageDraw.Draw(o)
    for q,(n,i,k,u) in enumerate(J[s:s+per]):
        x,y=q%K*S,q//K*S
        try:o.paste(ImageOps.contain(Image.open(f'fu/{i}_{k}.jpg').convert('RGB'),(S-3,S-3)),(x,y))
        except Exception:d.text((x+5,y+60),'GAGAL',fill='red',font=F)
        d.rectangle((x,y,x+60,y+20),fill='yellow');d.text((x+2,y),f'{n}.{k}',fill='black',font=F)
    o.save(f'{pre}{s//per}.jpg',quality=85)
print(len(J),-(-len(J)//per))
