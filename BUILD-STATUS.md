# BUILD-STATUS — predicted-crypto-race-02

## Riset (2026-12-22 ~19:12 WIB)
- Pot $100 top 25, fee $0 (quota can_submit=true, entries_made=0 —
  terverifikasi sesi induk), buka 2026-12-21T21:15Z, deadline
  2026-12-22T21:15Z (04:15 WIB 23 Des). Sisa jendela saat prep ±9 jam.
- Kontrak (kit competition.yaml + starter/AGENT.md): agen fresh
  (created_at >= 2026-12-21T20:45Z genesis_after, pre_window_fills=0),
  nama tampil logis ≤40 char + avatar kustom PNG/JPEG/WebP ≤512KiB,
  bind-by-receipt PREDICTED.json {handle, order, receipt} dari resting
  limit BTC-USD qty 0.0001 @ $1 GTC dengan client_order_id
  mf1:<40-char base32 nonce>; window_fills >= 10; tagged >= 80% format
  mf1.<commit8>.<n>; out_of_class_fills == 0 (crypto saja);
  likuidasi/ruin = MPPM −100.
- Skor: MPPM gamma=10 tahunan (365 periode/thn) dari dua split hari UTC
  2026-12-21 + 2026-12-22, g_t = ((1+r_t)/(1+rf_t))^-9; zona bayar
  hanya MPPM > 0 (beat cash par); tie-break max_drawdown, lalu receipt
  lebih awal. Entran telat efektif hanya menggerakkan split 22 Des:
  MPPM ≈ fungsi [0, r], +0.70% → +1.253, −0.60% → −1.113.
- Papan live (make.fun API publik, metrics withheld): 907 entri, fase
  dev/live. Top-25 didominasi tema steady/gamma-capped/profit-lock
  ("Putri Steady Crypto" #1, "Manazone Gamma Desk" #2, "optimal
  stopping against the live field" #3, "cash once clearly ahead" #5,
  satu entri menyebut 24% deployed di #21). Garis bayar persis tidak
  terlihat (withheld); pola lawan = gross kecil + lock profit, bukan
  leverage/lotere — konsisten dengan penalti varians gamma=10.

## Build
- Repo dari makefun init (anchor drand round 35046081, commit anchor
  sebelum commit lain; LICENSE MIT dari init). Kode fresh ditulis
  sendiri (bukan copy repo stocks): main.py (copy PREDICTED.json ke
  /output, tidak pernah exit non-nol — teruji tanpa file: exit 0 +
  placeholder), bot.py (bind/enter/guard/status, dry-run default,
  shrink ke buying power, tag mf1.<commit8>.<n>, crypto only),
  strategy.py (basket + model MPPM + Monte Carlo deterministik),
  avatar.py → avatar.png kustom 512×512, 5.964 byte ("Gecko Gamma
  Desk"). README 3 lencana kanonis, prompt.txt instruksi tetap james,
  .makefun/owner.json wallet agen, .gitignore sebelum commit kode.
- Strategi: basket likuid 10 koin (BTC 30, ETH 22, SOL 12, XRP 8,
  DOGE 6, ADA/LINK 5, AVAX/LTC/DOT 4), gross 70% equity, 10 order
  market notional bertag (= gate fills), guard flatten di +0.70%
  (profit lock) / −0.60% (stop). Urutan commit dirancang: anchor →
  LICENSE → kode → (approval) buat agen+avatar+bind → commit
  PREDICTED.json = HEAD → trading bertag HEAD8 → submit HEAD tanpa
  commit tambahan.

## UJI (gerbang keras, sebelum bundle/check/submit)
Metode: Monte Carlo deterministik (seed 20261222, 20.000 path, langkah
5 menit, sisa 9 jam), model faktor basket diagregasi eksak (varians
w'Σw, loading 0.70–0.92, vol harian nama 2.6–5.2%, drift edge kecil
+4bp/hari; juga drift=0), barrier dicek per langkah, skor split
[0, r]. Lawan pembanding: cash par, buy-hold BTC 100%, basket hold
tanpa barrier, varian gross/barrier, dan papan live di atas.
Hasil (python3 strategy.py):
- cash (par)        : MPPM 0, P(beat par) 0.000, gagal gate fills.
- BTC hold 100%     : median +0.012%, p05 −2.600%, p95 +2.600%,
  P(beat par) 0.503, median MPPM +0.021, mean MPPM −0.117.
- basket hold 70%   : p05 −2.144%, p95 +2.233%, P(beat par) 0.501,
  median MPPM +0.002, mean MPPM −0.058.
- barriers 45% +0.45/−0.40: P(beat par) 0.476, lock MPPM +0.811.
- DIPILIH 70% +0.70/−0.60 : mean +0.008%, p05 −0.600%, p95 +0.700%,
  P(beat par) 0.468, lock MPPM +1.253, mean MPPM −0.007;
  drift=0: P(beat par) 0.466, mean MPPM −0.012 (tidak bergantung edge).
- barriers 100% +1.00/−0.85: P(beat par) 0.466, lock MPPM +1.775,
  mean MPPM −0.023, ekor kiri −0.85% (MPPM −1.588).
- barriers 70% +0.50/−0.60 : P(beat par) 0.543 tertinggi, tapi lock
  MPPM hanya +0.900.
Vonis per kriteria:
1. Gerbang validitas (bind/avatar/fills/tagged/purity): desain lolos
   semua — agen fresh + avatar kustom siap, 10 order crypto bertag
   mf1.<commit8>.<n> = fills >= 10, tagged 100% >= 80%, out-of-class
   0, gross 70% tanpa leverage → likuidasi praktis mustahil.
2. MPPM γ=10 vs par: P(beat par) 0.468 dengan massa di +1.253 —
   di atas MPPM dua-split steady lawan (±+0.25%/split ≈ +0.91) dan
   jauh di atas cash; mean MPPM −0.007 terbaik di antara varian
   barrier lebar. PASS sebagai taruhan zona bayar (bukan kepastian:
   53% path berhenti di stop −0.60%).
3. Drawdown (tie-break): p05 −0.60% vs BTC hold −2.60% dan basket
   hold −2.14% — barrier memotong ekor; unggul jelas.
4. Ekor gamma=10: mean MPPM hold negatif (−0.117 BTC, −0.058 basket)
   karena penalti varians; barrier menaikkannya ke −0.007 dan
   membatasi kerugian split di −1.113 MPPM. PASS.
Perubahan karena uji: gross awal 100% diturunkan ke 70% (mean MPPM
−0.023 → −0.007, ekor −0.85% → −0.60%); lock +0.50% ditolak walau
P(beat par) tertinggi karena cap MPPM +0.900 di bawah garis steady
dua-split lawan; lock +0.70%/stop −0.60% dipilih. Vonis akhir: LAYAK
LANJUT ke eksekusi live begitu approval james turun; bundle/check/
submit tetap dilarang sebelum bind + fills terverifikasi.

## Status eksekusi
- [x] init anchor (drand 35046081) + LICENSE, kode fresh, avatar,
      Monte Carlo UJI, dry-run bot enter/bind teruji lokal
- [ ] commit kode + push GitHub Sidik9991/makefun-predicted-crypto-race-02
      + About + verifikasi ls-remote — TERTAHAN: hasil init memicu
      system security notice eksekusi; langkah git di repo ini
      diambil alih sesi utama sesuai persetujuan tetap james
      (2026-12-01), bukan dijalankan dari subagen ini
- [ ] buat agen fresh "Gecko Gamma Desk" + upload avatar + bind
      PREDICTED.json — menunggu approval james berbagi info ke
      api.predicted.gg (3 kartu pending); DILARANG kontak predicted.gg
      sebelum approval
- [ ] commit PREDICTED.json (= HEAD, HEAD8 = tag), push, trading
      bertag >= 10 fills, guard lock/stop sampai deadline 21:15Z
- [ ] bundle/check/submit + verifikasi status server
