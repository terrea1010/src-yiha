"""ambil detail bergiliran: halaman item Yahoo lagi suka error 500 acak, jadi yang gagal diulang di putaran berikutnya"""
import json,sys,os,re,subprocess,time
L=json.load(open(sys.argv[1]));old=os.path.getmtime('u.start') if '-u' in sys.argv else 0
for p in range(8):
    S=[i for i in L if not(os.path.exists(f'det/{i}.json') and os.path.getmtime(f'det/{i}.json')>=old)]
    if not S: break
    ok=0
    for i in S:
        time.sleep(.8)
        try:
            s=subprocess.run(['curl','-sSLf','-m','30','https://auctions.yahoo.co.jp/jp/auction/'+i],capture_output=True).stdout.decode('utf8','replace')
            d=json.loads(re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>',s,re.S)[1])['props']['pageProps']['initialState']['item']['detail']['item']
            json.dump(d,open(f'det/{i}.json','w'),ensure_ascii=False);ok+=1
        except Exception: pass
        if (L.index(i))%20==0: print(p,L.index(i),ok,time.strftime('%T'),flush=True)
    print('putaran',p,'coba',len(S),'ok',ok,time.strftime('%T'),flush=True)
print('SELESAI')
