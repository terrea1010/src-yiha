{
const $ = id => document.getElementById(id);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
const V = ['LOLOS ⭐', 'LOLOS', 'MUNGKIN', 'TOLAK nyaris'];
const JENIS = ['Pilihan', 'Semua', 'Borongan', 'Satuan', 'TAG & chrono'];
// Ronde mode merek: tombol atas = nama merek, isinya semua satuan tanpa saringan + borongan yang memuat merek itu
const MEREK = ['Baume & Mercier', 'Oris', 'TAG Heuer', 'Omega', 'Maurice Lacroix', 'Hamilton', 'Tissot', 'Movado', 'Bulova', 'Bucherer', 'Marathon', 'Yema', 'Rado', 'Mido', 'Raymond Weil', 'Eterna', 'Longines', 'Zodiac', 'Vulcain', 'Corum', 'Revue Thommen', 'Frederique Constant', 'Milus', 'Eska', 'Juvenia'];
const TIPE = { '': () => true, Satuan: l => l.sheet === 'Satuan', Borongan: l => l.sheet === 'Borongan', 'Ada bid': l => l.bid > 0, 'Bid 0': l => !l.bid };
// Borongan yang memuat nama merek tapi gugur di aturan borongan cuma muncul di tombol mereknya
const LUAR = 'Di luar aturan', lolos = l => l.sheet === 'Borongan' && l.verdict !== LUAR;
const PER_LAYAR = 60, GAMBAR = 'https://auc-pctr.c.yimg.jp/i/auctions.c.yimg.jp/images.auctions.yahoo.co.jp/image/';
const NILAI = { oke: 'Oke', wl: 'WL', tolak: 'Tolak' };
const KUNCI = 'sourcing-feedback';
const jamWib = new Intl.DateTimeFormat('id-ID', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit', timeZone: 'Asia/Jakarta' });

let ronde = [], lots = [], jenis = 'Pilihan', verdict = '', batas = PER_LAYAR;
const rondeIni = () => ronde.find(x => x.id === $('ronde').value);
const modeMerek = () => rondeIni()?.mode === 'merek';
// Juvenia baru ikut dicari mulai ronde 2 Jan, jadi tombolnya nggak muncul di ronde sebelumnya
const merekRonde = () => MEREK.filter(m => m !== 'Juvenia' || rondeIni().id >= '2027-01-02');
// Feedback per lot: { status, komentar, ronde, judul, diubah }
let feedback = {};
const tertunda = new Set(), jeda = {}, sedang = {}, gagal = new Set();
let db = null, siap = false;

/* ---------- penyimpanan ---------- */

const bacaLokal = () => { try { return JSON.parse(localStorage.getItem(KUNCI)) || {}; } catch { return {}; } };

function pakaiLokal(pesan) {
  feedback = bacaLokal();
  siap = true;
  $('simpan').textContent = pesan;
  gambar();
}

async function mulaiSimpan() {
  const biasa = 'Feedback cuma tersimpan di browser ini. Buat ngirim ke Claude, salin lalu tempel di chat.';
  if (!window.claude?.use) return pakaiLokal(biasa);
  $('simpan').textContent = 'Menyambungkan penyimpanan feedback…';
  db = await window.claude.use('db').catch(() => null);
  if (!db) return pakaiLokal(biasa);
  const lama = setTimeout(() => { if (!siap) $('simpan').textContent = 'Penyimpanan feedback belum nyambung. Cek koneksi, lalu buka ulang halaman ini.'; }, 10000);
  db.collection('feedback').limit(1000).onSnapshot(snap => {
    if (snap.metadata?.fromCache && !siap) return;
    clearTimeout(lama);
    const baru = {};
    snap.docs.forEach(d => { baru[d.id] = d.data(); });
    for (const id of tertunda) baru[id] = feedback[id];
    feedback = baru;
    if (!siap) {
      siap = true;
      $('simpan').textContent = 'Feedback tersimpan online dan bisa dibaca Claude waktu nyiapin ronde berikutnya.';
      gambar();
    } else document.querySelectorAll('article').forEach(segarkan);
  }, () => {
    clearTimeout(lama);
    $('simpan').textContent = 'Penyimpanan feedback putus. Buka ulang halaman ini sebelum lanjut menilai.';
  });
}

// Satu tulisan per lot dalam satu waktu; perubahan selama menunggu ditulis sesudahnya.
async function kirim(id) {
  clearTimeout(jeda[id]);
  if (sedang[id]) { sedang[id] = 'lagi'; return; }
  sedang[id] = 'ya';
  try {
    if (db) await db.doc('feedback/' + id).set(feedback[id]);
    else localStorage.setItem(KUNCI, JSON.stringify({ ...bacaLokal(), [id]: feedback[id] }));
    gagal.delete(id);
    if (sedang[id] === 'ya') tertunda.delete(id);
  } catch { gagal.add(id); }
  const lagi = sedang[id] === 'lagi';
  delete sedang[id];
  const el = document.querySelector(`article[data-id="${id}"]`);
  if (el) segarkan(el);
  if (lagi) kirim(id);
}

function ubah(id, isi, tunggu) {
  const lot = lots.find(l => l.id === id);
  feedback[id] = { status: '', komentar: '', ...feedback[id], ...isi, ronde: $('ronde').value, judul: lot.judul, diubah: new Date().toISOString() };
  tertunda.add(id);
  clearTimeout(jeda[id]);
  if (tunggu) jeda[id] = setTimeout(kirim, 800, id); else kirim(id);
}
const kirimSemua = () => tertunda.forEach(id => kirim(id));
addEventListener('pagehide', kirimSemua);
document.addEventListener('visibilitychange', () => { if (document.hidden) kirimSemua(); });

/* ---------- waktu ---------- */

function sisa(lot) {
  const m = Math.ceil((new Date(lot.tutup) - Date.now()) / 60000);
  if (m <= 0) return { teks: 'Sudah tutup', tutup: true };
  const h = Math.floor(m / 60), hari = Math.floor(h / 24);
  const teks = hari ? `${hari} hari ${h % 24} jam lagi` : h ? `${h} jam ${m % 60} mnt lagi` : `${m} mnt lagi`;
  return { teks, dekat: m <= 60 };
}

function detak() {
  document.querySelectorAll('article').forEach(el => {
    const s = sisa(lots.find(l => l.id === el.dataset.id)), t = el.querySelector('.sisa');
    t.textContent = s.teks;
    t.classList.toggle('dekat', !!s.dekat);
    el.classList.toggle('tutup', !!s.tutup);
  });
  const nanti = lots.filter(l => !sisa(l).tutup).sort((a, b) => a.tutup.localeCompare(b.tutup));
  $('berikut').textContent = nanti.length ? `${nanti.length} lot masih buka, yang pertama tutup ${sisa(nanti[0]).teks}` : 'Semua lot di ronde ini sudah tutup';
}

/* ---------- tampilan ---------- */

// Semua foto satu ronde ada di satu lembar, 10 per baris
function foto(l) {
  if (l.gambar) return '';
  if (l.foto == null) return '';
  const r = rondeIni(), i = Number(l.foto), y = r.barisFoto - 1;
  return `background-image:url('foto/${esc(r.id)}.jpg?v=${encodeURIComponent(r.dataPer)}');background-size:1000% ${r.barisFoto * 100}%;background-position:${i % 10 / 9 * 100}% ${y ? Math.floor(i / 10) / y * 100 : 0}%`;
}

function kartu(l) {
  const f = feedback[l.id] || {}, mati = siap ? '' : 'disabled', url = 'https://auctions.yahoo.co.jp/jp/auction/' + l.id;
  return `<article data-id="${esc(l.id)}">
<a href="${esc(url)}" target="_blank" rel="noopener" tabindex="-1" aria-hidden="true"><span class="foto" style="${foto(l)}">${l.gambar ? `<img src="${esc(GAMBAR + l.gambar)}?w=300&amp;h=300&amp;up=0" alt="" loading="lazy" decoding="async" referrerpolicy="no-referrer">` : ''}</span></a>
<div><p class="atas"><b>${esc(l.verdict || l.merek.join(', '))}</b><span>${esc(l.sheet)}</span></p>
<p class="harga">¥${Number(l.harga).toLocaleString('id-ID')} <small>${Number(l.bid)} bid</small></p>
<p class="sisa"></p><p class="meta">Tutup ${esc(jamWib.format(new Date(l.tutup)))} WIB</p><p class="meta">Seller ${esc(l.seller.toLowerCase())}</p></div>
${l.catatan ? `<p class="penuh">${esc(l.catatan)}</p>` : ''}
<p class="penuh judul" lang="ja">${esc(l.judul)}</p>
<div class="aksi">${Object.entries(NILAI).map(([k, n]) => `<button type="button" data-v="${k}" aria-pressed="${f.status === k}" ${mati}>${n}</button>`).join('')}<a href="${esc(url)}" target="_blank" rel="noopener">Yahoo</a></div>
<textarea id="k-${esc(l.id)}" rows="1" placeholder="Komentar" aria-label="Komentar" ${mati}>${esc(f.komentar)}</textarea>
<div class="simpan"><button type="button" class="kirim" ${mati}>Simpan</button><span class="status" role="status"></span></div></article>`;
}

function segarkan(el) {
  const id = el.dataset.id, f = feedback[id] || {}, t = el.querySelector('textarea');
  el.querySelectorAll('.aksi button').forEach(b => b.setAttribute('aria-pressed', f.status === b.dataset.v));
  if (t !== document.activeElement) t.value = f.komentar || '';
  const s = el.querySelector('.status');
  const teks = gagal.has(id) ? 'Belum kesimpan, pencet Simpan lagi' : tertunda.has(id) ? 'Menyimpan…' : f.status || f.komentar ? 'Tersimpan ✓' : '';
  if (s.textContent !== teks) s.textContent = teks;
  s.classList.toggle('gagal', gagal.has(id));
}

function gambar() {
  const q = $('cari').value.normalize('NFKC').toLowerCase().trim().split(/\s+/).filter(Boolean), n = $('nilai').value;
  const mm = modeMerek();
  $('ukuran').hidden = !mm;
  // Jumlah di tombol mengikuti saringan lain
  const saring = l => {
    if (mm && $('ukuran').value && l.ladies) return false;
    if (!mm && (jenis === 'Pilihan' ? !l.pilihan : jenis !== 'Semua' && l.sheet !== jenis)) return false;
    if ($('buka').checked && sisa(l).tutup) return false;
    const s = feedback[l.id]?.status || '';
    if (n && (n === 'belum' ? s : s !== n)) return false;
    const teks = `${l.id} ${l.judul} ${l.catatan}`.normalize('NFKC').toLowerCase();
    return q.every(k => teks.includes(k));
  };
  const cocok = lots.filter(saring);
  const dasar = mm && MEREK.includes(jenis) ? cocok.filter(l => l.merek.includes(jenis)) : mm && jenis === 'Borongan' ? cocok.filter(lolos) : cocok;
  const tombol = (nilai, label, aktif) => `<button type="button" data-n="${esc(nilai)}" aria-pressed="${aktif}">${esc(label)}</button>`;
  const isi = (x, daftar) => { if ($(x).innerHTML !== daftar) $(x).innerHTML = daftar; };
  if (mm) {
    const hitung = {};
    cocok.forEach(l => l.merek.forEach(m => { hitung[m] = (hitung[m] || 0) + 1; }));
    isi('jenis', merekRonde().map(m => tombol(m, `${m} ${hitung[m] || 0}`, m === jenis)).join('')
      + tombol('Borongan', `Semua borongan ${cocok.filter(lolos).length}`, jenis === 'Borongan') + tombol('Semua', `Semua ${cocok.length}`, jenis === 'Semua'));
    isi('verdict', Object.entries(TIPE).filter(([t]) => jenis !== 'Borongan' || !['Satuan', 'Borongan'].includes(t))
      .map(([t, f]) => tombol(t, `${t || 'Semua'} ${dasar.filter(f).length}`, t === verdict)).join(''));
  } else {
    isi('jenis', JENIS.map(j => tombol(j, j, j === jenis)).join(''));
    isi('verdict', [['', 'Semua'], ...V.map(v => [v, v])]
      .map(([v, t]) => tombol(v, `${t} ${dasar.filter(l => !v || l.verdict === v).length}`, v === verdict)).join(''));
  }

  const tutup = (a, b) => a.tutup.localeCompare(b.tutup);
  const urut = {
    tutup, verdict: (a, b) => V.indexOf(a.verdict) - V.indexOf(b.verdict) || tutup(a, b),
    murah: (a, b) => a.harga - b.harga || tutup(a, b), mahal: (a, b) => b.harga - a.harga || tutup(a, b), bid: (a, b) => b.bid - a.bid || tutup(a, b),
  }[$('urut').value];
  // Urut harga harus murni harga, jadi borongan nggak diangkat ke atas
  const angkat = mm && !['murah', 'mahal'].includes($('urut').value);
  const borongan = l => lolos(l) ? 0 : l.sheet === 'Borongan' ? 1 : 2;
  const hasil = dasar.filter(mm ? TIPE[verdict] : l => !verdict || l.verdict === verdict)
    .sort(angkat ? (a, b) => borongan(a) - borongan(b) || urut(a, b) : urut);
  const layar = mm ? hasil.slice(0, batas) : hasil;
  $('jumlah').textContent = `${hasil.length} lot` + (angkat && hasil.some(l => borongan(l) < 2) && jenis !== 'Borongan' ? ', borongan ditaruh paling atas' : '');
  $('lagi').hidden = layar.length === hasil.length;
  $('lagi').textContent = `Tampilin ${Math.min(PER_LAYAR, hasil.length - layar.length)} lagi (sisa ${hasil.length - layar.length})`;
  $('daftar').innerHTML = layar.map(kartu).join('') || (mm && jenis !== 'Semua' && !lots.some(l => l.merek.includes(jenis) || l.sheet === jenis) ? `<p>Nggak ada lot ${esc(jenis)} yang tutup di ronde ini.</p>` : '<p>Nggak ada lot yang cocok. Coba longgarin saringannya.</p>');
  document.querySelectorAll('article').forEach(segarkan);
  detak();
}

async function muat() {
  const r = ronde.find(x => x.id === $('ronde').value);
  kirimSemua();
  const jawab = await fetch(`data/${r.id}.json?v=${encodeURIComponent(r.dataPer)}`);
  if (!jawab.ok) throw Error(jawab.status);
  lots = await jawab.json();
  verdict = '';
  batas = PER_LAYAR;
  if (modeMerek() !== [...merekRonde(), 'Borongan'].includes(jenis)) jenis = modeMerek() ? MEREK[0] : 'Pilihan';
  $('info').textContent = `Harga dan bid per ${r.dataPer} WIB, cek lagi di Yahoo sebelum bid`;
  gambar();
}
const gagalMuat = () => { $('daftar').innerHTML = '<p>Data ronde gagal dimuat. Cek koneksi, lalu buka ulang halaman ini.</p>'; };

/* ---------- interaksi ---------- */

for (const [id, set] of [['jenis', v => { jenis = v; if (modeMerek()) verdict = ''; }], ['verdict', v => { verdict = v; }]])
  $(id).addEventListener('click', e => {
    const b = e.target.closest('button');
    if (!b) return;
    const geser = $(id).scrollLeft;
    set(b.dataset.n);
    batas = PER_LAYAR;
    gambar();
    $(id).scrollLeft = geser;
    if ($('bar').getBoundingClientRect().top <= 0) document.querySelector('main').scrollIntoView();
  });
const ulang = () => { batas = PER_LAYAR; gambar(); };
for (const id of ['nilai', 'urut', 'buka', 'ukuran']) $(id).addEventListener('change', ulang);
$('cari').addEventListener('input', ulang);
$('lagi').addEventListener('click', () => { batas += PER_LAYAR; gambar(); });
$('ronde').addEventListener('change', () => muat().catch(gagalMuat));

$('daftar').addEventListener('click', e => {
  const b = e.target.closest('button'), el = e.target.closest('article');
  if (!b || !el) return;
  const id = el.dataset.id;
  if (b.classList.contains('kirim')) { if (tertunda.has(id)) kirim(id); return; }
  ubah(id, { status: feedback[id]?.status === b.dataset.v ? '' : b.dataset.v });
  segarkan(el);
});
$('daftar').addEventListener('input', e => {
  if (!e.target.matches('textarea')) return;
  const el = e.target.closest('article');
  ubah(el.dataset.id, { komentar: e.target.value }, true);
  segarkan(el);
});
$('daftar').addEventListener('focusout', e => {
  const id = e.target.closest('article')?.dataset.id;
  if (e.target.matches('textarea') && tertunda.has(id)) kirim(id);
});

$('salin').addEventListener('click', async () => {
  const r = $('ronde').value;
  const teks = Object.entries(feedback).filter(([, f]) => f.ronde === r && (f.status || f.komentar))
    .map(([id, f]) => `${id}: ${[NILAI[f.status], f.komentar].filter(Boolean).join(', ')}`).join('\n');
  const b = $('salin');
  if (!teks) b.textContent = 'Belum ada feedback di ronde ini';
  else try { await navigator.clipboard.writeText(`Feedback ronde ${r}\n${teks}`); b.textContent = 'Tersalin'; }
  catch { $('hasil').hidden = false; $('hasil').value = teks; $('hasil').select(); b.textContent = 'Salin manual dari kotak di bawah'; }
  setTimeout(() => { b.textContent = 'Salin semua feedback'; }, 2500);
});

(async () => {
  ronde = await (await fetch('data/ronde.json', {cache: 'no-cache'})).json();
  $('ronde').innerHTML = ronde.map(r => `<option value="${esc(r.id)}">${esc(r.nama)}</option>`).join('');
  await muat();
})().catch(gagalMuat);
mulaiSimpan();
setInterval(detak, 30000);
}
