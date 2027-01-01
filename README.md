# src-yiha

Script sourcing jam vintage dari Yahoo! Auctions Japan. Script aslinya ada di `scripts/`, web app versi pertama ada di `web/`.

## web/

Halaman statis buat buka hasil ronde di HP: foto, saringan, hitung mundur jam tutup (WIB), dan feedback Oke / WL / Tolak plus komentar. Belum menarik data dari Yahoo, isinya dari Excel ronde.

Dibuka lewat GitHub Pages: https://terrea1010.github.io/src-yiha/ (Settings > Pages > Deploy from a branch, folder `/ (root)`).

Tambah ronde baru dari Excel:

```
python3 web/build.py "Screening Jumat 25 Des.xlsx" 2026-12-25 --nama "Jumat 25 Des" --data-per "24 Des 17:25"
```

Buka di komputer: `python3 -m http.server -d web`, lalu buka `http://localhost:8000`.

Feedback: kalau dibuka sebagai Artifact di claude.ai, tersimpan online di koleksi `feedback` (ID dokumen = ID lot). Di tempat lain cuma tersimpan di browser yang dipakai.

## scripts/

Urutan pakainya:

| Script | Fungsi | Cara jalanin |
|---|---|---|
| `search_brand.py` | Tarik listing per keyword (kategori jam, 23140) | `python3 search_brand.py raw.json LO HI` (jam JST, contoh `2026-12-25T00:00`) |
| `filter_round.py` | Saringan awal versi sederhana | `python3 filter_round.py raw.json cand.json` |
| `thumbsheet.py` | Contact sheet foto utama kandidat | `python3 thumbsheet.py cand.json outdir bulk` (atau `single`) |
| `photos.py` | Semua foto dan deskripsi per lot | `python3 photos.py outdir ids.json` |
| `build_excel.py` | Saringan lengkap (merek, model, parts, ladies, fullset) lalu Excel | `python3 build_excel.py raw.json picks.json out.xlsx [WIB_dari WIB_sampai]` |
| `screening_xlsx.py` | Excel screening dengan verdict | `python3 screening_xlsx.py rows.json verdicts.json out.xlsx` |

`picks.json` boleh `{}`. Set `DUMP=rows.json` waktu menjalankan `build_excel.py` untuk dapat hasilnya sebagai JSON, bentuk yang paling gampang dipakai web app.

Install: `pip install -r requirements.txt`

## excel-ronde/

Pembuat Excel ronde 23, 24, dan 25 Desember 2026. Ini arsip buat acuan format dan catatan. Belum bisa dijalanin ulang dari repo ini, karena butuh screenshot dan file data (misalnya `hist.json`) yang tidak ikut tersimpan.

## Cara tarik data yang dipakai sekarang

Ronde terbaru tidak pakai `search_brand.py`, tapi JavaScript yang dijalankan langsung di tab browser. Kodenya ada di `excel-ronde/2026-12-26/tarik.js` (isi `KEYWORD`, `LO`, `HI` dulu), dan `tarik_susulan.js` buat listing yang baru muncul sejak tarikan terakhir (tambah `SEJAK`). Hasil tarikan disaring pakai `saring_satuan.py` dan `saring_borongan.py`; kategori ladies ikut disaring karena jam kotak sering ditaruh di situ. Mulai ronde 26 Des hasilnya langsung ke web app lewat `rows.py` dan `build.py` di folder yang sama, tanpa Excel. Alurnya:

1. Dari tab `auctions.yahoo.co.jp`, fetch `/search/search?p=<keyword>&auccat=23140&s1=end&o1=a&n=100&b=<offset>`.
2. Parse `<script id="__NEXT_DATA__">`, ambil `props.pageProps.initialState.search.items.listing.items`.
3. Satu request per 1,1 detik, tanpa paralel. Tiga request paralel kena HTTP 500.
4. Detail lot: `/jp/auction/<id>`, ambil `initialState.item.detail.item` (foto dan `descriptionHtml`). Jeda 2-3 detik.
5. Harga laku 180 hari: `/closedsearch/closedsearch?p=<ref>&n=50`.

## Catatan buat web app

- Halaman web di domain lain tidak bisa fetch Yahoo langsung dari browser (CORS), jadi penarikan data perlu backend, browser extension, atau proses terpisah yang hasilnya di-upload.
- Aturan saringan ada di `scripts/build_excel.py`. Aturan "bid 0 dan harga di atas ¥12.000 dibuang" di situ sudah tidak dipakai di ronde terbaru.
- Waktu Yahoo adalah JST, WIB = JST - 2 jam.
