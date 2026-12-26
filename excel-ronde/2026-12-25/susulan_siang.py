"""Cek listing baru 25 Des siang: update harga dan tambah 2 Omega WL. Jalankan setelah saring.py, dari root repo.

python3 excel-ronde/2026-12-25/susulan_siang.py contact-sheet.jpg
"""
import json, pathlib, sys
from PIL import Image, ImageOps

DATA, FOTO = pathlib.Path("web/data/2026-12-25.json"), pathlib.Path("web/foto/2026-12-25.jpg")
HARGA = {"d1256783801": (3873, 4), "v1256778031": (1209, 4), "g1256785378": (6750, 19), "k1256778645": (6690, 15),
         "u1240005832": (8600, 0), "l1257247578": (9750, 4), "c1256335945": (5588, 14), "v1257533795": (5600, 1),
         "k1256738897": (21, 3), "l1257288694": (24200, 17), "j1257290025": (30250, 45)}
BARU = [  # id, tutup WIB, harga, bid, catatan, judul, slot foto kosong atau bekas lot yang dibuang, kotak di contact sheet
    ("v1257590272", "20:28", 8550, 9, "BARU. Omega Speedmaster Triple Calendar 3521.80 navy, JALAN, box + dokumen, seller janji OH dulu (±14 hari kerja baru dikirim). Rata-rata laku ¥204.305 (12 lot), dipasang mulai ¥1 jadi kemungkinan besar naik jauh → WL",
     "★極美品 OMEGA オメガ スピードマスター トリプルカレンダー3521.8000 バルジューCal.7751 ネイビー デイデイト★", 207, (206, 432, 407, 584)),
    ("u1257600978", "20:46", 1200, 3, "BARU. Omega Seamaster Aqua Terra Co-Axial 2504.30 silver 36 mm, JALAN, box + dokumen, seller janji OH dulu (±14 hari kerja baru dikirim). Model modern, dipasang mulai ¥1 jadi kemungkinan besar naik jauh → WL",
     "★極美品 激レア OMEGA オメガ シーマスター アクアテラ コーアクシャル シルバ－ 2504.3000 自動巻 Cal.2500 綺麗！★", 209, (0, 432, 202, 584)),
]
lots = json.loads(DATA.read_text())
sheet, lembar = Image.open(sys.argv[1]).convert("RGB"), Image.open(FOTO).convert("RGB")
for x in lots:
    x["harga"], x["bid"] = HARGA.get(x["id"], (x["harga"], x["bid"]))
for i, jam, harga, bid, catatan, judul, slot, kotak in BARU:
    assert all(x["id"] != i and x.get("foto") != slot for x in lots), (i, slot)
    lembar.paste(ImageOps.pad(sheet.crop(kotak), (144, 151), color="white"), (slot % 10 * 144, slot // 10 * 151))
    lots.append({"id": i, "pilihan": 0, "sheet": "Satuan" if "Aqua" in catatan else "TAG & chrono", "verdict": "MUNGKIN",
                 "tutup": f"2026-12-25T{jam}:00+07:00", "kategori": "Satuan" if "Aqua" in catatan else "TAG/chrono",
                 "harga": harga, "bid": bid, "seller": "Individu", "catatan": catatan, "judul": judul, "foto": slot})
lembar.save(FOTO, quality=88)
DATA.write_text("[\n" + ",\n".join(json.dumps(x, ensure_ascii=False) for x in lots) + "\n]\n")
print(len(lots))
