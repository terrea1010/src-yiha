import re,sys,os
from desk import teks
seen=set(open('cekL.sudah').read().split()) if os.path.exists('cekL.sudah') else set()
K=r'欠品|欠け|欠損|取れ|固着|不良|不可|不動|止ま|故障|破損|劣化|変色|腐食|シミ|くすみ|リダン|リダイヤル|再仕上|再生|書き直|塗り|オーバーホール|OH|日差|空回|非純正|純正|歪|ヒビ|割れ|汚れ|ダメージ'
UM=r'個人差|ご了承|ご理解|保証|発送|配送|落札|返品|入札|場合|ください|下さい|ご連絡|可能性|自動延長|かねます'
for k in ('sat1','sat2','tag','rado'):
    for l in open(f'r_{k}.txt'):
        if not l.strip():continue
        i,v,c=l.strip().split('|')
        if not v.startswith('LOLOS') or i in seen: continue
        seen.add(i)
        S=[x.strip() for x in re.split(r'[。\n■◆●・※★【]',teks(i) or '') if re.search(K,x) and not re.search(UM,x)]
        print(i,v[-1],c[:22],'||',' / '.join(x[:60] for x in S)[:260])
open('cekL.sudah','w').write(' '.join(seen))
