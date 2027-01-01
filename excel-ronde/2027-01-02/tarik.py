"""Tarik listing jam yang tutup di antara LO dan HI (JST), satu penarik. Halaman sebelum LO dilompati (pencarian biner).
python3 tarik2.py keyword.txt keluar.json LO HI (ISO pakai +09:00)"""
import json, re, subprocess, sys, time, urllib.parse, datetime
KW=[k.strip() for k in open(sys.argv[1]) if k.strip()]; OUT=sys.argv[2]
T=datetime.datetime.fromisoformat; LO,HI=T(sys.argv[3]),T(sys.argv[4])
D=json.load(open(OUT)); R=D["R"]; err=D["err"]; req=0; MULAI=D["i"]; NN={}
def halaman(q,b):
    global req
    u=f'https://auctions.yahoo.co.jp/search/search/{urllib.parse.quote(q,safe="")}/23140?s1=end&o1=a&n=100&b={b}'
    if q[0]=='#': u=f'https://auctions.yahoo.co.jp/category/list/{q[1:].split()[0]}/?s1=end&o1=a&n=100&b={b}'  # '#id nama' = satu kategori merek
    for c in range(4):
        time.sleep(1.5+c*8); req+=1
        try:
            s=subprocess.run(['curl','-sSL','-f','-m','40',u],capture_output=True,timeout=60).stdout.decode('utf8','replace')
            m=re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>',s,re.S)
            l=json.loads(m[1])['props']['pageProps']['initialState']['search']['items']['listing']
            return l.get('totalResultsAvailable') or 0,[x for x in l.get('items') or [] if x.get('endTime')]
        except Exception as e: last=repr(e)[:80]
    err.append([q,b,last]); return 0,[]
t0=time.time()
for k,q in enumerate(KW):
    if k<MULAI: continue
    memo={}
    def hal(h):
        if h not in memo: memo[h]=halaman(q,h*100+1)
        return memo[h]
    n,it=hal(0); akhir=max(0,(n-1)//100)
    # halaman pertama yang lot terakhirnya tutup >= LO: melompat dobel dulu, lalu biner
    a,z=0,0
    if it and T(it[-1]['endTime'])<LO and akhir:
        a,z=1,1
        while z<akhir:
            _,y=hal(z)
            if not y or T(y[-1]['endTime'])>=LO: break
            a=z+1; z=min(akhir,z*2)
        while a<z:
            m=(a+z)//2; _,y=hal(m)
            if not y or T(y[-1]['endTime'])>=LO: z=m
            else: a=m+1
    if n>150 and NN.get(n,"")==[x["auctionId"] for x in hal(0)[1]][:20]:
        print(k+1,q,"sama dengan keyword lain, dilewat",flush=True); json.dump({"R":R,"err":err,"i":k+1},open(OUT,"w"),ensure_ascii=False); continue
    NN[n]=[x["auctionId"] for x in hal(0)[1]][:20]
    h=a
    while h<=akhir:
        _,it=hal(h)
        for x in it:
            if LO<=T(x['endTime'])<HI and x['auctionId'] not in R:
                R[x['auctionId']]=[x['title'],x['price'],x['bidCount'],x['endTime'][:16],int(bool(x['seller']['isStore'])),re.sub(r'\?.*','',x['imageUrl']),'>'.join(c['name'] for c in x['categoryPath'][2:]),q,int(bool(x.get('isFixedPrice'))),x['startTime'][:16]]
        if not it or T(it[-1]['endTime'])>=HI: break
        h+=1
    json.dump({'R':R,'err':err,'i':k+1},open(OUT,'w'),ensure_ascii=False)
    print(k+1,q,n,a,h,len(R),req,len(err),int(time.time()-t0),flush=True)
print('SELESAI',flush=True)
