import json,re,unicodedata,sys,os
SK=r'[SC]部品\d|用巻真|オーリング|本セット□|O-RING|^\d{3} (?:レディース|メンズ)|ペアウォッチ|カレンダー ロレックス|世界の腕時計|G-SHOCK .*検索|処分品|アクセサリー ?ウォッチ|管Y\d|冊子|説明書|商品タグ|ギャラ|保証書 付属品|NATTI|即決/送料無料|送料無料G\d|\bAB-\d{4}|バネ棒|割ピン|巻き芯|純正部品|空箱|尾錠|リューズ|コマ \d|香水|ショッパー|チャーム|掛け?時計|(?:ムーブメント|ムーヴメント).*\d|天真|歯車|部品\(|FUNKO|ROLEX 】|保存ケース|サイバー|MINECRAFT'
d=json.load(open('bo.json'));old=set(json.load(open('bq_sudah.json'))) if os.path.exists('bq_sudah.json') else set()
n=lambda t:unicodedata.normalize('NFKC',t).upper()
L=[x for x in d if not re.search(SK,n(x[1]))]
B=[x[0] for x in L if x[0] not in old]
json.dump(B,open(sys.argv[1]+'.json','w'));json.dump(sorted(old|set(B)),open('bq_sudah.json','w'));print(len(d),len(L),'baru',len(B))
with open(sys.argv[1]+'.txt','w') as f:
    for k,i in enumerate(B):
        x=next(y for y in L if y[0]==i);print(k,i,x[2],x[3],x[4][8:],x[1][:100],file=f)
