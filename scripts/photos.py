import re,json,sys,os,urllib.request,io,time
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
UA={'User-Agent':'Mozilla/5.0 (Macintosh) Chrome/120'}
D=sys.argv[1];ids=json.load(open(sys.argv[2]));os.makedirs(D+'/sheets',exist_ok=True)
meta={}
def get(u):
  for a in range(3):
    try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read()
    except Exception: time.sleep(2+a*3)
def one(i):
  h=get('https://auctions.yahoo.co.jp/jp/auction/'+i)
  if not h: return
  h=h.decode('utf-8','ignore')
  imgs=[];
  for u in re.findall(r'https://auctions\.c\.yimg\.jp/images\.auctions\.yahoo\.co\.jp/image/[^"\\\s]+?\.jpg',h):
    if u not in imgs and 'i-img' in u: imgs.append(u)
  big=[u for u in imgs if re.search(r'i-img(1[0-9]{3}|[6-9][0-9]{2})x',u)] or imgs
  big=big[:10]
  d=re.search(r'"descriptionHtml"\s*:\s*"((?:[^"\\]|\\.)*)"',h)
  desc=re.sub(r'<[^>]+>|\\[nrt]',' ',d.group(1))[:1500] if d else ''
  meta[i]={'imgs':big,'desc':desc}
  tiles=[]
  for u in big:
    b=get(u)
    if not b: continue
    try: im=Image.open(io.BytesIO(b)).convert('RGB');im.thumbnail((600,450));t=Image.new('RGB',(600,450),'white');t.paste(im,((600-im.width)//2,(450-im.height)//2));tiles.append(t)
    except Exception: pass
  if not tiles: return
  rows=(len(tiles)+2)//3;sh=Image.new('RGB',(1800,450*rows),'white')
  for k,t in enumerate(tiles): sh.paste(t,((k%3)*600,(k//3)*450))
  sh.thumbnail((1000,1000));sh.save(f'{D}/sheets/s_{i}.jpg',quality=85)
with ThreadPoolExecutor(3) as ex: list(ex.map(one,ids))
json.dump(meta,open(D+'/meta.json','w'),ensure_ascii=False);print(len(meta))
