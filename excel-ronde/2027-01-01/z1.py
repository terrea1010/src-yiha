"""z1.py keluar sel kolom id[:x0,y0,x1,y1] ... : potongan foto (pecahan 0-1) diperbesar"""
import sys,os,json,subprocess
from PIL import Image,ImageOps,ImageDraw,ImageFont
img=json.load(open('img.json'));S=int(sys.argv[2]);K=int(sys.argv[3]);A=sys.argv[4:];F=ImageFont.load_default(20)
o=Image.new('RGB',(K*S,-(-len(A)//K)*S));d=ImageDraw.Draw(o)
for q,a in enumerate(A):
    i,_,c=a.partition(':');f=f'fz/{i}.jpg'
    if not os.path.exists(f): subprocess.run(['curl','-sSf','-m','30','-o',f,img[i]])
    im=ImageOps.exif_transpose(Image.open(f)).convert('RGB');w,h=im.size
    if c: x=[float(z) for z in c.split(',')];im=im.crop((int(x[0]*w),int(x[1]*h),int(x[2]*w),int(x[3]*h)))
    im=ImageOps.contain(im,(S-3,S-3));x,y=q%K*S,q//K*S;o.paste(im,(x,y));d.text((x+4,y+2),i,fill='red',font=F)
o.save(sys.argv[1],quality=88)
