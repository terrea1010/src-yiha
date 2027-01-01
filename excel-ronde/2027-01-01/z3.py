"""z3.py ids.json idx,.. awalan : foto penuh tanpa dipotong, 3 kolom x 520, 9 per lembar"""
import json,sys,os,subprocess
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageOps,ImageFont
ids=json.load(open(sys.argv[1]));img=json.load(open('img.json'));ix=[int(a) for a in sys.argv[2].split(',')]
os.makedirs('fz',exist_ok=True)
def get(n):
    f=f'fz/{ids[n]}.jpg'
    if not os.path.exists(f): subprocess.run(['curl','-sSf','-m','30','--retry','2','-o',f,img[ids[n]]],stderr=subprocess.DEVNULL)
with ThreadPoolExecutor(6) as p:list(p.map(get,ix))
F=ImageFont.load_default(20);S=520
for s in range(0,len(ix),9):
    L=ix[s:s+9];o=Image.new('RGB',(3*S,-(-len(L)//3)*S));d=ImageDraw.Draw(o)
    for q,n in enumerate(L):
        x,y=q%3*S,q//3*S
        try:o.paste(ImageOps.contain(ImageOps.exif_transpose(Image.open(f'fz/{ids[n]}.jpg')).convert('RGB'),(S-3,S-3)),(x,y))
        except Exception:d.text((x+5,y+60),'GAGAL',fill='red',font=F)
        d.rectangle((x,y,x+48,y+22),fill='yellow');d.text((x+2,y),str(n),fill='black',font=F)
    o.save(f'{sys.argv[3]}{s//9}.jpg',quality=86)
