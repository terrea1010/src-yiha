"""Lot satuan yang lolos saringan tapi belum masuk ronde, termasuk yang bid 0.

python3 belum_dilihat.py ../../web/data/2026-12-27.json listing.json [listing2.json ...]

Hamilton Khaki r1257643849 kelewat karena lot tanpa bid tidak dilihat fotonya.
Lihat foto SEMUA lot di daftar ini sebelum ronde dikirim; bid 0 bukan alasan melewati.
Grup 1 = mekanik, grup 2 = sisanya (quartz, TAG, Rado). Hasil tetap memuat sebagian part.
"""
import json
import re
import sys
import unicodedata

from saring_satuan import ok

MEKANIK = r'手巻|自動巻|AUTO|オートマ|機械式|KHAKI|カーキ'
PART = r'純正 ?エー|書籍|洋書|ムック|保証書|風防|尾錠|美錠|ピンバッ|写真集|コマ ?$|ベルト山'
MAKS = 45000


def daftar(ronde, listing):
    ada = {x['id'] for x in ronde}
    hasil = {}
    for x in listing:
        n = ok(x)
        if x[0] in ada or not n or x[2] > MAKS or re.search(PART, n):
            continue
        hasil[x[0]] = (1 if re.search(MEKANIK, n) else 2, x)
    return sorted(hasil.values(), key=lambda g: (g[0], g[1][4]))


if __name__ == '__main__':
    ronde = json.load(open(sys.argv[1]))
    listing = [x for f in sys.argv[2:] for x in json.load(open(f))]
    for grup, x in daftar(ronde, listing):
        print(grup, x[0], x[2], x[3], x[4], unicodedata.normalize('NFKC', x[1])[:80])
