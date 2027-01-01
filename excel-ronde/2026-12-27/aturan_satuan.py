"""Batas verdict lot Satuan, dari feedback user 27 Des (127 lot).

batas(judul, catatan) mengembalikan verdict tertinggi yang boleh dipakai:
'TOLAK' (jangan dimasukin), 'MUNGKIN' (maksimal WL), atau None (bebas).
Kondisi dial tidak bisa dibaca dari judul, jadi tetap harus dizoom sendiri.
Belum berlaku buat sheet Borongan dan TAG & chrono: feedback-nya belum ada.
"""
import re

QUARTZ = r'クォーツ|クオーツ|QZ|QUARTZ|電池|V\.?H\.?P|シンボル|SYMBOL'
MEKANIK = r'自動巻|手巻|オートマ|AUTOMATIC|MANUAL|\bAUTO\b'
# quartz yang tetap dapat Oke: DolceVita, moonphase, dial salmon, Santos, Seamaster 120m
QUARTZ_BOLEH = r'ドルチェヴィータ|DOLCE ?VITA|ムーンフェイ[ズス]|MOONPHASE|SALMON|サントス|SANTOS|シーマスター ?120'
MESIN_RIBET = r'音叉|エレクトロニック|ELECTRONIC|TUNING FORK|F300'
RADO = r'RADO|ラドー'
RADO_BOLEH = r'チューラー|T[ÜU]?RLER'
LEBIH_COCOK_BORONGAN = r'ウッドウォッチ|WOOD WATCH|溶ける時計|SOFT ?WATCH|ソフトウォッチ'


def batas(judul, catatan=''):
    t = f'{judul} {catatan}'.upper()
    if re.search(MESIN_RIBET, t):
        return 'TOLAK'
    if re.search(RADO, t):
        return None if re.search(RADO_BOLEH, t) else 'MUNGKIN'
    if re.search(LEBIH_COCOK_BORONGAN, t):
        return 'MUNGKIN'
    if re.search(QUARTZ, t) and not re.search(MEKANIK, t) and not re.search(QUARTZ_BOLEH, t):
        return 'MUNGKIN'
    return None


def cek(rows, harga):
    """Lot Satuan yang verdict-nya lebih tinggi dari batas."""
    urut = {'TOLAK': 0, 'MUNGKIN': 1, 'LOLOS': 2, 'LOLOS ⭐': 3}
    for i, sheet, verdict, catatan in rows:
        b = batas(harga[i][-1], catatan) if sheet == 'Satuan' else None
        if b and urut[verdict] > urut[b]:
            yield i, verdict, b
