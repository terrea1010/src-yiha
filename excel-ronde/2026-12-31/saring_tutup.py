"""buang lot yang tanggal tutupnya sudah mundur (terpasang ulang)"""
import json,datetime as D
r=json.load(open('rows.json'));h=json.load(open('harga.json'));W=D.timezone(D.timedelta(hours=7))
k=[x for x in r if D.datetime.fromisoformat(h[x[0]][2]).astimezone(W).date().isoformat()=='2026-12-31']
json.dump(k,open('rows.json','w'),ensure_ascii=False);print(len(r),len(k))
