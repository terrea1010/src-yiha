"""gal.py keluar.jpg kolom sel id:n [id:n ...] : foto detail tiap lot"""
import json,sys,os,subprocess
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageOps,ImageDraw,ImageFont
out,K,S=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);J=[]
for a in sys.argv[4:]:
    i,r=a.split(':');p,q=map(int,r.split('-'))
    if os.path.exists(f'det/{i}.json'):
        for n,x in enumerate(json.load(open(f'det/{i}.json'))['img'][p:q],p): J.append((i,n,x['image']))
os.makedirs('dz',exist_ok=True)
def g(j):
    f=f'dz/{j[0]}_{j[1]}.jpg'
    if not os.path.exists(f): subprocess.run(['curl','-sSf','-m','30','--retry','2','-o',f,j[2]])
with ThreadPoolExecutor(6) as p: list(p.map(g,J))
F=ImageFont.load_default(18);o=Image.new('RGB',(K*S,-(-len(J)//K)*S));d=ImageDraw.Draw(o)
for q,(i,n,_) in enumerate(J):
    x,y=q%K*S,q//K*S
    try: o.paste(ImageOps.contain(ImageOps.exif_transpose(Image.open(f'dz/{i}_{n}.jpg')).convert('RGB'),(S-3,S-3)),(x,y))
    except Exception as e: print(i,n,e)
    d.rectangle((x,y,x+150,y+20),fill='yellow');d.text((x+2,y),f'{i}_{n}',fill='black',font=F)
o.save(out,quality=86)
