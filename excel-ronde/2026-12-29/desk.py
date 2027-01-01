import html,json,re,os,sys
def teks(i):
    if not os.path.exists(f'det/{i}.json'): return None
    d=json.load(open(f'det/{i}.json'));t=html.unescape(re.sub(r'<[^>]+>',' ',str(d.get('descriptionHtml') or d['description'])))
    return re.sub(r'\s+',' ',t)
if __name__=='__main__':
    L=json.load(open(sys.argv[1]));n=int(sys.argv[2]);a,b=int(sys.argv[3]),int(sys.argv[4])
    for i in L[a:b]:
        t=teks(i)
        if not t: print(i,'-');continue
        k=re.search(r'(ランク|状態|コンディション|サイズ|ケース)',t);m=re.search(r'ランク ?【[0-9SＳ０-９.]+】(?=(?:(?!新古).){0,200}?(サイズ|付属))',t)
        s=t[:n] if not m else re.split(r'※サイズの|重要',t[m.start():])[0].replace('画像一式','')
        print(i,'|',s)

