import json,os,datetime
S={'bor':'Borongan','sat1':'Satuan','rado':'Satuan','sat2':'Satuan','tag':'TAG & chrono'}
O={'LOLOS ⭐':0,'LOLOS':1,'MUNGKIN':2};U=['Borongan','Satuan','TAG & chrono'];R=[]
for f,s in S.items():
    for l in open(f'r_{f}.txt'):
        if l.strip(): i,v,c=l.strip().split('|');R.append([i,s,v,c])
R.sort(key=lambda r:(U.index(r[1]),O[r[2]]))
H={};old=os.path.getmtime('u.start');lama=[]
m={x[0]:x for x in json.load(open('masuk.json'))}
for r in R:
    d=json.load(open(f'det/{r[0]}.json'))
    if os.path.getmtime(f'det/{r[0]}.json')<old: lama.append(r[0])
    H[r[0]]=[d.get('taxinPrice') or d['price'],d['bids'],d['endTime'],d['status'],bool(m[r[0]][5]),d['title']]
    if d['status']!='open' or not '2026-12-29T00:00'<=d['endTime'][:16]<'2026-12-30T02:00': print('CEK',r[0],d['status'],d['endTime'])
json.dump(H,open('harga.json','w'),ensure_ascii=False)
json.dump(R,open('rows.json','w'),ensure_ascii=False)
json.dump(lama,open('lama.json','w'));print(len(R),'belum segar',len(lama))
for r in R:
    if 'LOLOS' in r[2]: print(r[0],r[2][-1]=='⭐' and '⭐' or '',H[r[0]][:2],r[3][:50])
