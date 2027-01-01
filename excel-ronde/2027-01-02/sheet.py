"""sheet.py ids.json awalan kolom baris sel : contact sheet foto utama (resize kecil)"""
import json,sys,os,subprocess
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageOps,ImageFont
ids=json.load(open(sys.argv[1]));pre=sys.argv[2];K,B,S=map(int,sys.argv[3:6]);img=json.load(open('img.json'))
os.makedirs('th',exist_ok=True)
def get(i):
    f=f'th/{i}.jpg'
    if not os.path.exists(f):
        subprocess.run(['curl','-sSf','-m','30','--retry','2','-o',f,img[i]+'?w=400&h=400&up=0'],stderr=subprocess.DEVNULL)
with ThreadPoolExecutor(6) as p:list(p.map(get,ids))
F=ImageFont.load_default(18);per=K*B
for s in range(0,len(ids),per):
    L=ids[s:s+per];o=Image.new('RGB',(K*S,-(-len(L)//K)*S),'white');d=ImageDraw.Draw(o)
    for q,i in enumerate(L):
        x,y=q%K*S,q//K*S
        try:
            a=ImageOps.exif_transpose(Image.open(f'th/{i}.jpg')).convert('RGB');o.paste(ImageOps.contain(a,(S-3,S-3)),(x,y))
        except Exception:d.text((x+5,y+60),'GAGAL',fill='red',font=F)
        d.rectangle((x,y,x+44,y+20),fill='yellow');d.text((x+2,y),str(s+q),fill='black',font=F)
    o.save(f'{pre}{s//per}.jpg',quality=85)
print(len(ids),-(-len(ids)//per))
