import subprocess,urllib.parse,re,time,html,sys
for q in sys.argv[1:]:
    for c in range(3):
        time.sleep(1.5+c*5)
        s=subprocess.run(['curl','-sSLf','-m','30','https://auctions.yahoo.co.jp/closedsearch/closedsearch?p='+urllib.parse.quote(q)+'&n=50'],capture_output=True).stdout.decode('utf8','replace')
        if s: break
    t=re.sub(r'\s+',' ',html.unescape(re.sub(r'<(script|style)[^>]*>.*?</\1>|<[^>]+>',' ',s,flags=re.S)))
    m=re.search(r'最安.{0,120}',t); k=re.search(r'約?[\d,]+\s*件',t)
    print(q,'|','KOSONG' if '一致する商品はありません' in t or not s else '',k and k[0],'|',m and m[0][:110])
