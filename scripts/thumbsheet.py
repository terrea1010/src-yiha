import json, sys, os, io, urllib.request, time
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
# usage: python3 -I thumbsheet.py cand.json outdir kind  -> sheets of 48 thumbnails labelled by index
rows = [r for r in json.load(open(sys.argv[1])) if r["kind"] == sys.argv[3]]
rows.sort(key=lambda r: r["end"])
D = sys.argv[2]; os.makedirs(D, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (Macintosh) Chrome/120"}
def get(u):
    for a in range(3):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=20).read()
        except Exception:
            time.sleep(1 + a)
def load(r):
    b = get(r["img"].replace("w=300&h=300", "w=400&h=400"))
    try:
        return Image.open(io.BytesIO(b)).convert("RGB") if b else None
    except Exception:
        return None
with ThreadPoolExecutor(int(os.environ.get("TW","10"))) as ex:
    ims = list(ex.map(load, rows))
try:
    font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 18)
except Exception:
    font = ImageFont.load_default()
S, C, R = 230, 8, 6
index = {}
for p in range(0, len(rows), C * R):
    sheet = Image.new("RGB", (S * C, S * R), "white")
    dr = ImageDraw.Draw(sheet)
    for k, (r, im) in enumerate(zip(rows[p:p + C * R], ims[p:p + C * R])):
        x, y = (k % C) * S, (k // C) * S
        if im:
            im.thumbnail((S - 4, S - 4)); sheet.paste(im, (x + 2, y + 2))
        lab = f"{p+k+1} ¥{r['price']//1000}k"
        dr.rectangle([x + 2, y + 2, x + 12 + 11 * len(lab), y + 24], fill="yellow")
        dr.text((x + 5, y + 3), lab, fill="black", font=font)
        index[p + k + 1] = r["id"]
    sheet.save(f"{D}/{sys.argv[3]}_{p//(C*R)+1:02d}.jpg", quality=80)
json.dump({"index": index, "rows": rows}, open(f"{D}/{sys.argv[3]}_index.json", "w"), ensure_ascii=False)
print(len(rows), "sheets:", (len(rows) + C * R - 1) // (C * R))
