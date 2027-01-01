// Tarik semua listing jam yang tutup di satu ronde. Jalankan di tab auctions.yahoo.co.jp.
// Isi KEYWORD (array), LO dan HI (ISO, JST). Hasil di window.R, progres di window.P.
window.R = window.R || {}; window.P = { i: 0, req: 0, err: [], selesai: false };
const tidur = ms => new Promise(r => setTimeout(r, ms));
async function halaman(q, b) {
  for (let coba = 0; coba < 4; coba++) {
    await tidur(1050 + coba * 5000); P.req++;
    try {
      const r = await fetch(`/search/search?p=${encodeURIComponent(q)}&auccat=23140&s1=end&o1=a&n=100&b=${b}`);
      if (!r.ok) continue;
      const m = (await r.text()).match(/<script id="__NEXT_DATA__"[^>]*>(.*?)<\/script>/s);
      const l = JSON.parse(m[1]).props.pageProps.initialState.search.items.listing;
      return { n: l.totalResultsAvailable || 0, it: (l.items || []).filter(x => x.endTime) };
    } catch (e) { P.akhir = String(e); }
  }
  P.err.push([q, b]); return { n: 0, it: [] };
}
async function keyword(q) {
  const lo = Date.parse(LO), hi = Date.parse(HI), T = x => Date.parse(x.endTime);
  let hal = await halaman(q, 1), total = hal.n, b = 1;
  if (!hal.it.length) return;
  // cari halaman yang memuat LO: interpolasi, dijepit antara kiri (sebelum LO) dan kanan (sudah lewat LO)
  if (T(hal.it.at(-1)) < lo && total > 100) {
    let kiri = 101, kanan = total, t0 = T(hal.it[0]), b0 = 1, t1 = T(hal.it.at(-1)), b1 = 100;
    for (let k = 0; k < 9 && kanan - kiri > 0; k++) {
      let g = k < 5 ? Math.round(b0 + (lo - t0) / Math.max(1, (t1 - t0) / (b1 - b0)) - 40) : Math.round((kiri + kanan) / 2) - 50;
      g = Math.max(kiri, Math.min(g, Math.max(kiri, kanan - 50)));
      hal = await halaman(q, g); b = g;
      if (!hal.it.length) { kanan = g - 1; continue; }
      if (T(hal.it.at(-1)) < lo) { kiri = g + 100; b0 = g; t0 = T(hal.it[0]); b1 = g + hal.it.length - 1; t1 = T(hal.it.at(-1)); }
      else if (T(hal.it[0]) >= lo && g > kiri) { kanan = g; b1 = g; t1 = T(hal.it[0]); }
      else break;
    }
    if (hal.it.length && T(hal.it[0]) >= lo && b > kiri) { b = kiri; hal = await halaman(q, b); }
  }
  for (;;) {
    for (const x of hal.it) if (T(x) >= lo && T(x) < hi && !R[x.auctionId])
      R[x.auctionId] = [x.title, x.price, x.bidCount, x.endTime.slice(0, 16), +x.seller.isStore, x.imageUrl.replace(/\?.*/, ''), x.categoryPath.map(c => c.name).slice(2).join('>'), q, +!!x.isFixedPrice, x.startTime.slice(0, 16)];
    if (!hal.it.length || T(hal.it.at(-1)) >= hi || b + 100 > total) break;
    b += 100; hal = await halaman(q, b);
  }
}
(async () => { for (const q of KEYWORD) { await keyword(q); P.i++; } P.selesai = true; })();
