import json,os,sys
R={}
for f in ('tes.json','tarik28.json'):
    if os.path.exists(f): R.update(json.load(open(f))['R'])
json.dump([[i,v[0],v[1],v[2],v[3],v[4],v[6],v[8],v[9]] for i,v in R.items()],open('masuk.json','w'),ensure_ascii=False)
json.dump({i:v[5] for i,v in R.items()},open('img.json','w'))
