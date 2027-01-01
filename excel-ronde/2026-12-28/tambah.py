"""Borongan susulan 28 Des siang: sisipkan setelah borongan terakhir di rows.json, tulis ids.json"""
import json
B='Borongan'; L,W='LOLOS','MUNGKIN'
T=[
('t1257568270',L,'2 Seiko pria: chrono 7T92-0DW0 dial hitam bersih rantai ori + AGS Spirit dial silver. Belum dites.'),
('e1257976203',W,'WL. 7 jam, yang menarik chrono Alba AKA dial oranye + Seiko Dolce segi delapan gold mesh. Sebagian besar MATI dan rantai AKA nggak bisa kepasang bener.'),
('d1256385855',W,'WL. 5 Seiko/Wired pria: Kinetic Auto Relay, biru day-date, 3 chrono. Belum dites. Kalau murah oke, dibuka ¥15.000.'),
('1253992423',W,'WL. 10 Seiko/Pulsar/Alba: Actus, 2 Scuba 200m, Pulsar diver, Alba Spoon, 1 jam saku. Ditulis buat part, dibuka ¥29.800.'),
('b1248817615',W,'WL. 2 Citizen Crystal Seven automatic, jalan. Yang 27 jewels dialnya lumayan bersih, yang 21 jewels pinggir dialnya aging.'),
('r1250724130',W,'WL. 11 Seiko/Alba + 3 dial lepas, yang menarik Seiko 5 gradasi cokelat dan quartz dial cokelat rantai ori. Sisanya kecil atau kepala doang. Dibuka ¥19.500.'),
('v1255920903',W,'WL. 4 Seiko/Alba quartz pria: day-date silver, Spirit two-tone, bantal mesh, chrono Field Gear. Yang bantal pinggir dialnya kotor.'),
('t1236708246',W,'WL. 8 quartz pria: 2 ana-digi (Casio, Vega), Casio kotak, 2 Elgin kotak, Elgin altimeter. Belum dites, plating altimeter aus. Dibuka ¥15.000.'),
('b1257652343',W,'WL. 11 jam campur, yang menarik Citizen quartz mesh romawi + 2 kotak dial hitam + chrono. 3 ladies. Kalau murah oke.'),
('1257645640',W,'WL. ±12 jam campur: Orient, Alba, Enicar, Swatch Irony, ana-digi. Beberapa ladies. Foto gelap, kalau murah oke.'),
('h1257517719',W,'WL. 10 Citizen/Alba quartz pria, kebanyakan rantai ori. Belum dites, bezel gold beberapa kusam. Kalau murah oke.'),
('x1257655466',W,'WL. 10 jam solar: Citizen Eco-Drive titanium biru, chrono, romawi, sisanya Q&Q. Beberapa ladies. Belum dites, kalau murah oke.'),
('d1257760063',W,'WL. 13 quartz Seiko/Alba/Casio: 2 Seiko kotak, digital, sisanya campur ladies. Ditulis buat part, kalau murah oke.'),
]
rows=[r for r in json.load(open('rows.json')) if r[0] not in {t[0] for t in T}]
k=max(n for n,r in enumerate(rows) if r[1]==B)
lolos=max(n for n,r in enumerate(rows) if r[1]==B and r[2]==L)
a=[[i,B,v,c] for i,v,c in T]
rows=rows[:lolos+1]+a[:1]+rows[lolos+1:k+1]+a[1:]+rows[k+1:]
assert len({r[0] for r in rows})==len(rows)
json.dump(rows,open('rows.json','w'),ensure_ascii=False)
json.dump([r[0] for r in rows],open('ids.json','w'))
from collections import Counter
print(len(rows),Counter((r[1],r[2]) for r in rows))
