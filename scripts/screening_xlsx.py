"""Excel screening foto per batch.

usage: python3 screening_xlsx.py rows.json verdicts.json out.xlsx  (tanpa -I, butuh Pillow)
  rows.json     : DUMP dari build_excel.py (metadata lot)
  verdicts.json : {"bulk": [[id, "LOLOS|MUNGKIN|TOLAK", "catatan", "fullset?"], ...], "single": [...], "sheetdirs": ["fb1/sheets", ...]}
Kolom A = contact sheet semua foto listing (dari photos.py). Kolom "Verdict user" kosong buat koreksi.
"""
import json, sys, os, datetime
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.drawing.image import Image as XLImage
from PIL import Image
from openpyxl.drawing.spreadsheet_drawing import TwoCellAnchor, AnchorMarker

rows = json.load(open(sys.argv[1]))
V = json.load(open(sys.argv[2]))
out = sys.argv[3]
base = os.path.dirname(os.path.abspath(sys.argv[2]))
meta = {r["id"]: r for k in rows for r in rows[k]}
tmp = os.path.join(os.path.dirname(os.path.abspath(out)), ".screencache"); os.makedirs(tmp, exist_ok=True)
# opsional: env USERV=file.json {id: "verdict user"} buat ngisi ulang kolom Verdict user
USERV = json.load(open(os.environ["USERV"])) if os.environ.get("USERV") else {}
FILL = {"LOLOS": "C6EFCE", "MUNGKIN": "FFEB9C", "TOLAK": "FFC7CE"}
ORDER = {"LOLOS": 0, "MUNGKIN": 1, "TOLAK": 2}
DAY = ["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"]

def sheetimg(i):
    for d in V["sheetdirs"]:
        p = os.path.join(base, d, f"s_{i}.jpg")
        if os.path.exists(p):
            q = os.path.join(tmp, f"{i}.jpg")
            im = Image.open(p); im.thumbnail((420, 420)); im.save(q, quality=85)
            return q, im.height

wb = openpyxl.Workbook()
hdr = ["Foto (semua foto listing)", "Tutup (WIB)", "Link", "Harga ¥", "Bid", "Seller", "Verdict Claude", "Fullset", "Catatan Claude (dari foto)", "Verdict user", "Judul"]
for n, (name, key) in enumerate([("Borongan", "bulk"), ("Satuan", "single"), ("TAG & chrono", "tag")]):
    ws = wb.active if n == 0 else wb.create_sheet()
    ws.title = name
    ws.append(hdr)
    items = sorted(V.get(key, []), key=lambda x: (ORDER[x[1]], meta.get(x[0], {}).get("wib", "")))
    for i, verdict, note, fs in items:
        m = meta.get(i, {})
        wib = datetime.datetime.fromisoformat(m["wib"]) if m else None
        url = f"https://auctions.yahoo.co.jp/jp/auction/{i}"
        ws.append(["", f"{DAY[wib.weekday()]} {wib:%d %b %H:%M}" if wib else "", url, m.get("price"), m.get("bids"), m.get("seller"),
                   verdict, fs, note, USERV.get(i, ""), m.get("title", "")])
        r = ws.max_row
        ws.cell(r, 3).hyperlink = url
        ws.cell(r, 7).fill = PatternFill("solid", fgColor=FILL[verdict])
        if fs:
            ws.cell(r, 8).fill = PatternFill("solid", fgColor="BDD7EE")
        img = sheetimg(i)
        h = 60
        if img:
            # twoCell = foto ikut pindah kalau baris di-sort/filter di Excel
            xi = XLImage(img[0]); h = img[1]
            xi.anchor = TwoCellAnchor(editAs="twoCell", _from=AnchorMarker(col=0, row=r - 1), to=AnchorMarker(col=1, row=r))
            ws.add_image(xi)
        ws.row_dimensions[r].height = h * 0.75 + 4
        for c in ws[r]:
            c.alignment = Alignment(vertical="center", wrap_text=c.column in (9, 11))
    for c in ws[1]:
        c.font = Font(bold=True)
    ws.freeze_panes = "B2"
    ws.auto_filter.ref = ws.dimensions  # filter/sort per kolom (Verdict, Fullset, Tutup, dll)
    for col, w in zip("ABCDEFGHIJK", [60, 14, 44, 9, 6, 9, 11, 10, 55, 22, 50]):
        ws.column_dimensions[col].width = w
wb.save(out)
print(out, {k: len(V.get(k, [])) for k in ("bulk", "single", "tag")})
