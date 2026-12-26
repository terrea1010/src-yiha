// Tarik listing baru (mulai sejak SEJAK) yang tutup di antara LO dan HI. Isi KEYWORD, SEJAK, LO, HI (ISO, JST).
// Jalankan di tab auctions.yahoo.co.jp. Hasil di window.R, progres di window.P.
window.R = {}; window.P = { i: 0, req: 0, err: [], selesai: false };
(async () => {
  const T = Date.parse;
  for (const q of KEYWORD) {
    for (let b = 1; b < 2000; b += 100) {
      let it = null;
      for (let coba = 0; coba < 4 && !it; coba++) {
        await new Promise(r => setTimeout(r, 1050 + coba * 5000)); P.req++;
        try {
          const r = await fetch(`/search/search?p=${encodeURIComponent(q)}&auccat=23140&s1=new&o1=d&n=100&b=${b}`);
          if (!r.ok) continue;
          const m = (await r.text()).match(/<script id="__NEXT_DATA__"[^>]*>(.*?)<\/script>/s);
          it = (JSON.parse(m[1]).props.pageProps.initialState.search.items.listing.items || []).filter(x => x.endTime);
        } catch (e) { P.akhir = String(e); }
      }
      if (!it) { P.err.push([q, b]); break; }
      for (const x of it) if (T(x.startTime) >= T(SEJAK) && T(x.endTime) >= T(LO) && T(x.endTime) < T(HI))
        R[x.auctionId] = [x.title, x.price, x.bidCount, x.endTime.slice(0, 16), +x.seller.isStore, x.imageUrl.replace(/\?.*/, ''), x.categoryPath.map(c => c.name).slice(2).join('>'), q, +!!x.isFixedPrice, x.startTime.slice(0, 16)];
      if (it.length < 100 || T(it.at(-1).startTime) < T(SEJAK)) break;
    }
    P.i++;
  }
  P.selesai = true;
})();
