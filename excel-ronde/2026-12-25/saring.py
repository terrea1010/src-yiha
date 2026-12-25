"""Saring ulang ronde 25 Des pakai feedback user 25 Des pagi (Kalibrasi #23).

Jalankan dari root repo: python3 excel-ronde/2026-12-25/saring.py
"""
import json, pathlib

HARGA = json.loads(pathlib.Path("excel-ronde/2026-12-25/harga-25des-1040.json").read_text())
DATA = pathlib.Path("web/data/2026-12-25.json")

# Feedback user
OKE = "k1256778645 g1256785378 j1256716714 d1256783801".split()
WL = """f1257407747 v1257409704 d1256984041 k1256983358 l1256986147 x1257400330 s1257415767
k1257275364 g1257289610""".split()
TOLAK = """1256450304 s1257292734 p1244527799 q1254957226 e1247337807 o1257295967 n1257238647 m1241446625
g1246385977 b1253090933 q1253096561 w1253586621 t1257274285 s1256959270 c1257276340 s1256992012 g1257278060
c1257281044 p1257289851 h1240931795 e1257153229 x1256891840 j1257423209 s1257291647 g1256677718 m1257142354
u1256792552 q1257279120 e1257287580 x1256772073 g1242368736 s1256788350 p1256771095 m1253342265 k1257292805
k1245919927""".split()

# Borongan yang belum dinilai user: cuma ini yang isinya jelas bernilai
BORONGAN = """t1257115953 1257247968 n1257264820 e1256696660 s1256720815 j1257219753 l1257284164
d1257267396 p1241207461 s1256773647""".split()

# Satuan dan TAG yang gugur: dial/kaca/crown/strap rusak, cuma kepala, ladies, atau open di atas harga laku
GUGUR = """b1256690237 n1257162272 l1256786084 q1257275745 f1257276146 f1256778109 l1257005125 d1257285878 u1255858859 g1211471967 s1229430095
f1242624039 f1253951514 b1255844165 f1247717081 n1257260001 d1257285389 p1257280690 b1256767268
d1234564747 j1254355616 l1255269560 u1253584072 u1255929659 p1256648343 1255833502 q1257148187
l1240635731 j1255095060 j1257294200 r1257282368 k1257391247 f1251128202 m1256781203 1257028566 x1257280197 r1254942145 q1254930224 m1233634527""".split()

TURUN = {  # turun peringkat, alasannya sudah ada di catatan
    "n1257264820": "LOLOS", "k1257275364": "LOLOS", "m1257412426": "MUNGKIN",
    "t1257115953": "MUNGKIN", "e1256696660": "MUNGKIN", "s1256720815": "MUNGKIN", "j1257219753": "MUNGKIN",
    "v1256778031": "LOLOS", "v1257281875": "MUNGKIN", "c1256335945": "MUNGKIN", "e1257292712": "MUNGKIN",
    "g1257289610": "MUNGKIN",
}

NAIK = {"d1257267396": 1}  # jadi pilihan, KS-nya dial bersih

# Catatan dikoreksi setelah semua foto dizoom dan dicek Google Lens
CATATAN = {
    "t1257115953": "24 Seiko. Dial KS Hi-Beat RUSAK (noda melingkar dari jam 6 sampai 12). Lord Marvel berbintik dan plating-nya kena, Sportsman Calendar kaca retak + dial bernoda. Yang masih bagus: 3 chrono, Lord Quartz, Dolce, LM Special, Type II, SilverWave ana-digi. Tanpa KS dan Lord Marvel cuma oke kalau tetap murah ±¥797/jam",
    "e1256696660": "3 Longines quartz gold: Presence bulat dial-nya BERBINTIK parah, cushion Romawi dial bersih, 1 ladies model wavy. Junk, belum dites. Yang benar-benar layak cuma si cushion ±¥2.200/jam",
    "s1256720815": "Omega Seamaster De Ville auto date, dial bersih, tapi jendela tanggalnya besar jadi KEMUNGKINAN ukuran ladies dan seller nggak nulis ukuran. Plus De Ville quartz cushion gold. Junk, belum dites ±¥11.000/jam",
    "j1257219753": "38 Seiko semua, ada beberapa ladies: Lord Matic 5606/5216, Sportsmatic, Crown, chrono, dial hijau, beberapa box. Beberapa dial bernoda ±¥1.117/jam",
    "d1257267396": "10 Seiko: hero KS Hi-Beat, dial BERSIH pas dizoom, tapi cuma kepala dan belum dites. Ada Seiko 5 navy + rantai. Cuma 3-4 yang pria, sisanya ladies, jadi hitung harganya dari KS-nya aja. Rata-rata laku KS 5626 ¥36.014 (341 lot) ±¥340/jam",
    "v1256778031": "TAG 1000 ref 980.018N diver hitam, UKURAN BOYS, rantai two-tone utuh. Baterai habis. Rata-rata laku ¥19.200 (15 lot)",
    "m1257412426": "Technos Tiger Borazon auto dial tiger eye. Plating rantai banyak ngelupas, body lecet. Seller: goyang jalan. Rata-rata laku ¥7.752 (119 lot)",
    "1257247968": "6 pcs. Hero dicek Lens: Casio Timber Cruiser TIC-100 ana-digi, dial bersih (rata-rata laku ¥11.349, 36 lot). Di judul nggak disebut modelnya. Citizen Crystal Seven gold-nya ada karat di pinggir dial. Belum dites jalan",
    "d1257261325": "Revue Thommen Airspeed 6110004 (dicek Lens) pointer date auto, JALAN tapi ada bunyi lepas di dalam. Tanpa strap, foto dial cuma 1. Rata-rata laku ¥55.421 (24 lot)",
}

lots = json.loads(DATA.read_text())
ada = {x["id"] for x in lots}
for x in [*OKE, *WL, *TOLAK, *BORONGAN, *GUGUR, *TURUN]:
    if x not in ada:
        print("nggak ada di data:", x)

hasil = []
for x in lots:
    i = x["id"]
    if i not in OKE + WL:
        if i in TOLAK + GUGUR or x["verdict"] == "TOLAK nyaris":
            continue
        if x["sheet"] == "Borongan" and i not in BORONGAN:
            continue
    x["verdict"] = TURUN.get(i, x["verdict"])
    if i in OKE and "⭐" not in x["verdict"]:
        x["verdict"] = "LOLOS"
    x["catatan"] = CATATAN.get(i, x["catatan"])
    x["harga"], x["bid"] = HARGA.get(i, (x["harga"], x["bid"]))
    if i in NAIK:
        x["verdict"], x["pilihan"] = "LOLOS ⭐", NAIK[i]
    if "⭐" not in x["verdict"]:
        x["pilihan"] = 0
    hasil.append(x)
for n, x in enumerate(sorted((x for x in hasil if x["pilihan"]), key=lambda x: x["pilihan"]), 1):
    x["pilihan"] = n
DATA.write_text("[\n" + ",\n".join(json.dumps(x, ensure_ascii=False) for x in hasil) + "\n]\n")
print(len(lots), "->", len(hasil))
