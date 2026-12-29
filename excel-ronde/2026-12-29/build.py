"""Rakit ronde 29 Des buat web app dari rows.json, harga.json, dan foto listing.

python3 build.py <folder foto, isi <id>.jpg> "29 Des HH:MM"
"""
import datetime, json, pathlib, sys
from PIL import Image, ImageOps

RONDE, NAMA = '2026-12-29', 'Selasa 29 Des'
SINI = pathlib.Path(__file__).resolve().parent
WEB = SINI.parents[1] / 'web'
KOLOM, LEBAR, TINGGI = 10, 144, 151
folder = pathlib.Path(sys.argv[1])
rows = json.loads((SINI / 'rows.json').read_text())
harga = json.loads((SINI / 'harga.json').read_text())  # id: [harga, bid, tutup JST, status, toko, judul]
WIB = datetime.timezone(datetime.timedelta(hours=7))
SEKARANG = datetime.datetime.now(WIB)

lots, foto, no = [], [], 0
for n, (i, sheet, verdict, catatan) in enumerate(rows):
    p, b, tutup, status, toko, judul = harga[i]
    t = datetime.datetime.fromisoformat(tutup).astimezone(WIB)
    assert status == 'open' or t < SEKARANG, (i, status)
    assert t.date().isoformat() == RONDE, (i, t)
    if verdict == 'LOLOS ⭐':
        no += 1
    im = ImageOps.exif_transpose(Image.open(folder / f'{i}.jpg')).convert('RGB')
    foto.append(ImageOps.pad(im, (LEBAR, TINGGI), color='white'))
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
semua.append({'id': RONDE, 'nama': NAMA, 'dataPer': sys.argv[2], 'barisFoto': baris})
semua.sort(key=lambda x: x['id'], reverse=True)
d.write_text(json.dumps(semua, ensure_ascii=False, indent=1) + '\n')
print(len(lots), no, {v: sum(x['verdict'] == v for x in lots) for v in {x['verdict'] for x in lots}})
