"""Ubah Excel ronde jadi data dan foto buat web app.

python3 web/build.py "Screening Jumat 25 Des.xlsx" 2026-12-25 --nama "Jumat 25 Des" --data-per "24 Des 17:25"
"""
import argparse, datetime, io, json, pathlib, re
import openpyxl
from PIL import Image, ImageOps

WEB = pathlib.Path(__file__).parent
KOLOM, LEBAR, TINGGI = 10, 144, 151  # semua foto satu ronde digabung jadi satu lembar
BULAN = {b: i for i, b in enumerate("Jan Feb Mar Apr Mei Jun Jul Agu Sep Okt Nov Des".split(), 1)}


def jam_tutup(teks, tahun, bulan_ronde):
    """'25 Des 20:26' (WIB) jadi ISO dengan offset +07:00."""
    tgl, bln, jam = teks.split()
    bulan = BULAN[bln]
    if bulan < bulan_ronde:  # ronde akhir Desember yang tutup di Januari
        tahun += 1
    t = datetime.datetime.strptime(f"{tahun}-{bulan}-{tgl} {jam}", "%Y-%m-%d %H:%M")
    return t.strftime("%Y-%m-%dT%H:%M:00+07:00")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("xlsx")
    ap.add_argument("ronde", help="tanggal ronde, YYYY-MM-DD")
    ap.add_argument("--nama", required=True)
    ap.add_argument("--data-per", required=True, help="kapan harga dan bid ditarik (WIB)")
    a = ap.parse_args()
    ronde = datetime.date.fromisoformat(a.ronde)

    (WEB / "foto").mkdir(exist_ok=True)
    (WEB / "data").mkdir(exist_ok=True)
    lots, gambar = {}, []
    for ws in openpyxl.load_workbook(a.xlsx):
        foto = {im.anchor._from.row + 1: im for im in ws._images}
        kolom = [c.value for c in ws[1]]
        for n, nilai in enumerate(ws.iter_rows(min_row=2, values_only=True), 2):
            r = dict(zip(kolom, nilai))
            if not r.get("Link"):
                continue
            lot_id = r["Link"].rstrip("/").split("/")[-1]
            if not re.fullmatch(r"[a-z]?\d+", lot_id):
                raise SystemExit(f"ID lot aneh di {ws.title} baris {n}: {lot_id}")
            lot = lots.setdefault(lot_id, {"id": lot_id, "pilihan": 0})
            if ws.title == "Pilihan terkuat":
                lot["pilihan"] = n - 1  # urutan di sheet
            else:
                lot["sheet"] = ws.title
            lot.update(
                verdict=r["Verdict"], tutup=jam_tutup(r["Tutup (WIB)"], ronde.year, ronde.month),
                kategori=r["Kategori"], harga=r["Harga (¥)"], bid=r["Bid"], seller=r["Seller"],
                catatan=(r["Catatan"] or "").strip(), judul=(r["Judul"] or "").strip(),
            )
            if n in foto and "foto" not in lot:
                lot["foto"] = len(gambar)
                im = Image.open(io.BytesIO(foto[n]._data())).convert("RGB")
                gambar.append(ImageOps.pad(im, (LEBAR, TINGGI), color="white"))

    baris_foto = max(1, -(-len(gambar) // KOLOM))
    lembar = Image.new("RGB", (KOLOM * LEBAR, baris_foto * TINGGI), "white")
    for i, im in enumerate(gambar):
        lembar.paste(im, (i % KOLOM * LEBAR, i // KOLOM * TINGGI))
    lembar.save(WEB / "foto" / f"{a.ronde}.jpg", quality=88)

    baris = ",\n".join(json.dumps(x, ensure_ascii=False) for x in lots.values())
    (WEB / "data" / f"{a.ronde}.json").write_text(f"[\n{baris}\n]\n")

    daftar = WEB / "data" / "ronde.json"
    semua = json.loads(daftar.read_text()) if daftar.exists() else []
    semua = [x for x in semua if x["id"] != a.ronde]
    semua.append({"id": a.ronde, "nama": a.nama, "dataPer": a.data_per, "barisFoto": baris_foto})
    semua.sort(key=lambda x: x["id"], reverse=True)
    daftar.write_text(json.dumps(semua, ensure_ascii=False, indent=1) + "\n")
    print(f"{len(lots)} lot, {len(gambar)} foto")


if __name__ == "__main__":
    main()
