"""Rakit ronde 26 Des buat web app dari rows.py, harga.json, dan 6 screenshot lembar foto.

python3 build.py lembar1.jpg lembar2.jpg lembar3.jpg lembar4.jpg lembar5.jpg lembar6.jpg "26 Des HH:MM"
Lembar foto: 8 kolom x 5 baris sel 187x195 px pada viewport 1500x1000, urutan sama dengan ROWS.
Isi tiap lembar ada di ISI; empat lembar terakhir berisi lot susulan.
"""
import datetime, json, pathlib, sys
from PIL import Image, ImageOps
from rows import ROWS

RONDE, NAMA = '2026-12-26', 'Sabtu 26 Des'
WEB = pathlib.Path(__file__).resolve().parents[2] / 'web'
KOLOM, LEBAR, TINGGI = 10, 144, 151
lembar = [Image.open(p).convert('RGB') for p in sys.argv[1:7]]
ISI = [40, 33, 13, 12, 37, 40]
SEL = [(l, k) for l, isi in enumerate(ISI) for k in range(isi)]
harga = json.load(open('harga.json'))  # id: [harga, bid, tutup JST, status, toko, kategori, judul]
WIB = datetime.timezone(datetime.timedelta(hours=7))

lots, foto, no = [], [], 0
for n, (i, sheet, verdict, catatan) in enumerate(ROWS):
    p, b, tutup, status, toko, _, judul = harga[i]
    assert status == 'open', (i, status)
    t = datetime.datetime.fromisoformat(tutup).astimezone(WIB)
    assert t.date().isoformat() == RONDE, (i, t)
    if verdict == 'LOLOS ⭐':
        no += 1
    l, sel = SEL[n]
    im = lembar[l]
    s = im.width / 1500
    k, r = sel % 8, sel // 8
    kotak = [round(v * s) for v in (k * 187, r * 195, k * 187 + 184, r * 195 + 192)]
    foto.append(ImageOps.pad(im.crop(kotak), (LEBAR, TINGGI), color='white'))
    lots.append({
        'id': i, 'pilihan': no if verdict == 'LOLOS ⭐' else 0, 'verdict': verdict,
        'tutup': t.strftime('%Y-%m-%dT%H:%M:00+07:00'),
        'kategori': {'Borongan': 'まとめ', 'Satuan': 'Satuan'}.get(sheet, 'TAG/chrono'),
        'harga': p, 'bid': b, 'seller': 'Store' if toko else 'Individu',
        'catatan': catatan, 'judul': judul.strip(), 'foto': n, 'sheet': sheet})

baris = -(-len(foto) // KOLOM)
out = Image.new('RGB', (KOLOM * LEBAR, baris * TINGGI), 'white')
for n, im in enumerate(foto):
    out.paste(im, (n % KOLOM * LEBAR, n // KOLOM * TINGGI))
out.save(WEB / 'foto' / f'{RONDE}.jpg', quality=88)
isi = ',\n'.join(json.dumps(x, ensure_ascii=False) for x in lots)
(WEB / 'data' / f'{RONDE}.json').write_text(f'[\n{isi}\n]\n')
d = WEB / 'data' / 'ronde.json'
semua = [x for x in json.loads(d.read_text()) if x['id'] != RONDE]
semua.append({'id': RONDE, 'nama': NAMA, 'dataPer': sys.argv[7], 'barisFoto': baris})
semua.sort(key=lambda x: x['id'], reverse=True)
d.write_text(json.dumps(semua, ensure_ascii=False, indent=1) + '\n')
print(len(lots), no, {v: sum(x['verdict'] == v for x in lots) for v in {x['verdict'] for x in lots}})
