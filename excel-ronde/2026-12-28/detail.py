"""python3 detail.py ids.json : ambil detail item satu-satu, jeda 1,5 detik, simpan det/<id>.json"""
import json,sys,os,re,subprocess,time,html
os.makedirs('det',exist_ok=True)
for i in json.load(open(sys.argv[1])):
    f=f'det/{i}.json'
    if os.path.exists(f) and '-u' not in sys.argv: continue
    for c in range(3):
        time.sleep(1.2+c*6)
        try:
            s=subprocess.run(['curl','-sSLf','-m','30','https://auctions.yahoo.co.jp/jp/auction/'+i],capture_output=True).stdout.decode('utf8','replace')
            d=json.loads(re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>',s,re.S)[1])['props']['pageProps']['initialState']['item']['detail']['item']
            json.dump(d,open(f,'w'),ensure_ascii=False);break
        except Exception as e: err=e
    else: print('GAGAL',i,repr(err)[:80])
print('ok')
