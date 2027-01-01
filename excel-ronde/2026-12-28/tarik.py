"""Tarik listing jam yang tutup sampai HI (JST), satu penarik, jeda 2 detik. python3 tarik.py keyword.txt keluar.json HI"""
import json, re, subprocess, sys, time, urllib.parse, datetime
KW=[k.strip() for k in open(sys.argv[1]) if k.strip()]; OUT=sys.argv[2]; HI=datetime.datetime.fromisoformat(sys.argv[3])
R={}; err=[]; req=0
def halaman(q,b):
    global req
    u=f'https://auctions.yahoo.co.jp/search/search/{urllib.parse.quote(q,safe="")}/23140?s1=end&o1=a&n=100&b={b}'
    for c in range(4):
        time.sleep(1.5+c*8); req+=1
        try:
            s=subprocess.run(['curl','-sSL','-f','-m','40',u],capture_output=True,timeout=60).stdout.decode('utf8','replace')
            m=re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>',s,re.S)
            l=json.loads(m[1])['props']['pageProps']['initialState']['search']['items']['listing']
            return l.get('totalResultsAvailable') or 0,[x for x in l.get('items') or [] if x.get('endTime')]
        except Exception as e: last=repr(e)[:80]
    err.append([q,b,last]); return 0,[]
T=datetime.datetime.fromisoformat
t0=time.time()
for k,q in enumerate(KW):
    b=1
    while True:
        n,it=halaman(q,b)
        for x in it:
            if T(x['endTime'])<HI and x['auctionId'] not in R:
                R[x['auctionId']]=[x['title'],x['price'],x['bidCount'],x['endTime'][:16],int(bool(x['seller']['isStore'])),re.sub(r'\?.*','',x['imageUrl']),'>'.join(c['name'] for c in x['categoryPath'][2:]),q,int(bool(x.get('isFixedPrice'))),x['startTime'][:16]]
        if not it or T(it[-1]['endTime'])>=HI or b+100>n: break
        b+=100
    json.dump({'R':R,'err':err,'i':k+1},open(OUT,'w'),ensure_ascii=False)
    print(k+1,q,len(R),req,len(err),int(time.time()-t0),flush=True)
print('SELESAI',flush=True)
