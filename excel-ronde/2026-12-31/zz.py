"""zz.py idsfile idx,idx.. awalan [kolom sel per] : foto utama resolusi penuh dari hasil search"""
import json,sys,os,subprocess
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageOps,ImageFont
ids=json.load(open(sys.argv[1]));pre=sys.argv[3];img=json.load(open('img.json'))
ix=[int(a) for a in sys.argv[2].split(',')]
os.makedirs('fz',exist_ok=True);K,S,per=5,390,25
def get(n):
    f=f'fz/{ids[n]}.jpg'
    if not os.path.exists(f): subprocess.run(['curl','-sSf','-m','30','--retry','2','-o',f,img[ids[n]]],stderr=subprocess.DEVNULL)
with ThreadPoolExecutor(6) as p:list(p.map(get,ix))
F=ImageFont.load_default(18);sz=[]
for s in range(0,len(ix),per):
    L=ix[s:s+per];o=Image.new('RGB',(K*S,-(-len(L)//K)*S));d=ImageDraw.Draw(o)
    for q,n in enumerate(L):
        x,y=q%K*S,q//K*S
        try:
            a=ImageOps.exif_transpose(Image.open(f'fz/{ids[n]}.jpg')).convert('RGB');sz.append(a.size)
            w,h=a.size;m=min(w,h);c=.86;a=a.crop((int((w-m*c)/2),int((h-m*c)/2),int((w+m*c)/2),int((h+m*c)/2)));o.paste(a.resize((S-2,S-2)),(x,y))
        except Exception as e:d.text((x+5,y+60),'GAGAL',fill='red',font=F)
        d.rectangle((x,y,x+44,y+20),fill='yellow');d.text((x+2,y),str(n),fill='black',font=F)
    o.save(f'{pre}{s//per}.jpg',quality=87)
print(len(ix),sz[:4])
