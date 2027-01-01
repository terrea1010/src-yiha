"""borongan yang judulnya memuat merek tapi tidak lolos aturan -> bor_luar.txt (dikasih label, bukan disembunyiin)"""
import json,re
from merek import norm
ok={l.split('|')[0] for l in open('bor_ok.txt')}
P=r'ムー[ブヴ]メント(?!.*腕時計 [0-9])|冊子|説明書|バネ棒|純正部品|割ピン|巻き芯|尾錠|コマ|リューズ|純正ブレス|針[0-9]|[0-9]166 CAL|ケース 金張り|部品\(|FORTNITE|CAL[0-9]{3}|メンズ 秒針|修理用|ヴィンテージムーブメント|指輪|手提げ袋|ベルト山|エンブレム.*バッケル|テンプスタッフ|キャップジュエル|付属品 \d点|バラシ部品'
B=[(i,h,v) for i,h,v in json.load(open('bor_merek.json')) if i not in ok]
o=[x for x in B if not re.search(P,norm(x[2][0]))]
open('bor_luar.txt','w').write(''.join(f"{i}|Di luar aturan|Ada {', '.join(h)}, tapi nggak lolos aturan borongan. Ditampilin biar nggak ada yang kelewat|{','.join(h)}\n" for i,h,v in o))
print(len(B),len(o))
for x in o: print(x[0],x[2][1],x[2][0][:60])
print('--- part');[print(x[0],x[2][1],x[2][0][:60]) for x in B if x not in o and x[2][1]>3000]
