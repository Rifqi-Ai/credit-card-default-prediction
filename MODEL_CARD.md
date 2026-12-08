# Model Card: Prediksi Gagal Bayar Kartu Kredit

Dokumentasi mengikuti sembilan bagian Mitchell dkk. ditambah
daftar periksa risiko model kredit gaya SR 11-7 (dicatat:
SR 11-7 digantikan SR 26-2 per 17 April 2026).

Riwayat versi: v1.0 (8 Desember 2026) split dari urutan baca
BigQuery; v1.1 (8 Desember 2026) split dibangun ulang dari
urutan berkas UCI publik supaya seluruh angka bisa
direproduksi pihak ketiga. Metodologi kedua versi sama.

## 1. Rincian model

- Nama: Juara Gradient Boosting fitur bersih v1.1.
- Jenis: GradientBoostingClassifier (sklearn 1.6.1), parameter
  bawaan, random_state 42.
- Masukan: 25 fitur (lihat kamus data). Keluaran: probabilitas
  gagal bayar bulan berikutnya.
- Model penentu yang dinyatakan: model ini. Scorecard WOE
  adalah penantang pembanding, bukan penentu; semua alasan
  keputusan berasal dari model penentu.
- Pemilik/pengembang: Muhamad Rifqi Salim (proyek portofolio).

## 2. Penggunaan yang dimaksudkan

Penilaian risiko portofolio dan prioritas tindak lanjut
nasabah kartu kredit: pemantauan ringan mulai probabilitas
0,05, tindakan intensif mulai 0,30. Bukan untuk keputusan
kredit produksi, bukan penentu persetujuan otomatis, dan
tidak tervalidasi untuk populasi di luar data pengembangan.

## 3. Faktor

Faktor evaluasi: jenis kelamin, pendidikan, pita usia (audit
hasil saja). Faktor masukan tidak mencakup atribut
terlindungi: SEX, MARRIAGE, dan AGE dikeluarkan sesudah
ablasi (bagian 7).

## 4. Metrik

Data uji 9.000 nasabah (split acak terstratifikasi dari
urutan berkas UCI, benih 42): AUC 0,7813 (CI bootstrap 95%:
0,7690-0,7929); KS 0,4257 (CI: 0,4059-0,4522); Gini 0,5626;
Brier 0,1350; kalibrasi intersep -0,0191 dan slope 0,9814.
Pembanding pada fitur yang sama: Logistic Regression AUC
0,7531; Random Forest 0,7577; scorecard WOE 0,7417. Selisih
AUC Gradient Boosting melawan Random Forest +0,0235 (CI
berpasangan: 0,0164 sampai 0,0308).

## 5. Data evaluasi

UCI Default of Credit Card Clients (DOI 10.24432/C55S3H,
CC BY 4.0): 30.000 nasabah bank Taiwan, April-September 2005.
Target: gagal bayar Oktober 2005, laju dasar 22,12 persen.
Kode tak terdokumentasi ditangani eksplisit: EDUCATION 0/5/6
(345 baris) dipetakan ke 4; MARRIAGE 0 (54 baris) ke 3.
Duplikat baris penuh tanpa ID: 35; kelompok profil identik
berlabel bertentangan: 21; baris uji yang profil lengkapnya
juga ada di latih: 14 (0,16 persen). Semua diungkapkan, tidak
dibuang, karena dataset rujukan mendefinisikan 30.000
nasabah.

## 6. Data pelatihan

21.000 baris latih dari split yang sama. Semua transformasi
(WOE, binning) dipelajari dari data latih saja. Ambang
kebijakan diturunkan dari prediksi out-of-fold data latih,
bukan dari data uji. Pada kurva biaya v1.1, ambang intensif
0,30 berbiaya 1,86 persen di atas optimum 0,35 pada biaya
kontak termahal; tingkat 0,05 dan 0,30 dipertahankan sebagai
kebijakan dan selisihnya diungkapkan di sini.

## 7. Analisis kuantitatif

- Ablasi atribut terlindungi: AUC bersih 0,7813 melawan
  penuh 0,7826; selisih berpasangan -0,0013 (CI: -0,0028
  sampai 0,0001), di bawah bar adopsi 0,005 yang dinyatakan
  sebelum hasil dilihat. Atribut terlindungi tidak
  menyumbang kinerja.
- Probe tuning (24 kombinasi, CV 3 lipatan, hanya latih,
  dijalankan pada data dan fitur yang sama): selisih tuned
  melawan default +0,0002, di bawah bar adopsi 0,005, jadi
  parameter bawaan dipertahankan di v1.1.
- Keadilan pada ambang 0,30 (audit hasil): celah recall SEX
  0,0104 dan FPR 0,0248 dengan AUC 0,7688 dan 0,7896;
  EDUCATION celah recall 0,0572 dan FPR 0,0739 antar kelompok
  terbaca, AUC kelompok 3 lebih rendah (0,7469); pita usia
  terbaca rapat (celah AUC 0,0130) dan dicelup usia 50-60
  yang tercatat di v1.0 tidak muncul lagi, konsisten dengan
  pola segmen yang bergerak mengikuti split. Kelompok sel
  kecil (n di bawah 100 atau kejadian di bawah 30) ditandai
  dan tidak dibaca sebagai bukti: EDUCATION 4 (n 120,
  kejadian 8) dan usia 60-80 (n 94, kejadian 27).
- Subpopulasi belum telat (PAY_0 <= 0, n 6.993): AUC 0,6891
  dan recall pada 0,30 hanya 0,1436. Model kuat membaca
  nasabah yang sudah telat dan jauh lebih lemah sebagai
  peringatan dini; 91,8 persen negatif palsu model juara
  berasal dari kelompok ini.
- Analisis kesalahan pada 0,30: TP 1.068, FN 923, FP 937.
  Eksposur tagihan September penunggak tertangkap
  NT$54.982.489; estimasi kerugian yang bisa dihindari
  NT$33.836.223 pada asumsi LGD 61,54 persen, sebagai batas
  atas dengan asumsi dinyatakan.
- Scorecard PDO: faktor 28,8539, offset 487,1229 (skor 600
  pada odds baik 50:1, PDO 20). Skor uji rata-rata 528,9,
  rentang 447,1-559,0; tidak ada nasabah mencapai 600 karena
  profil teraman pun membawa PD model sekitar 7,7 persen.
  Tarif gagal bayar per pita skor OOF monoton: 0,7355;
  0,6103; 0,1570; 0,0849.
- Kesepakatan alasan (diukur pada v1.0, karakteristik
  struktural yang sama): faktor utama scorecard masuk 4
  besar SHAP model penentu pada 54,5 persen dari 200 nasabah
  sampel. Penyebabnya struktural: sinyal telat model penentu
  terbelah ke tiga fitur berkorelasi dan keduanya berbeda
  pendapat tentang pembayar baik berlimit rendah.
- Kepentingan SHAP global model juara: PAY_0 0,3299;
  telat_maks 0,2760; jumlah_bulan_telat 0,1642; utilisasi
  0,1489; BILL_AMT1 0,1362.

## 8. Pertimbangan etis

Atribut terlindungi berada di luar jalur keputusan dan hanya
dipakai untuk audit hasil agregat. Di rezim seperti ECOA/Reg B
AS, jenis kelamin dan status pernikahan terlarang sebagai
masukan skoring; di Uni Eropa penilaian kelayakan kredit
adalah penggunaan AI berisiko tinggi. Model ini artefak
portofolio di atas data historis 2005, bukan sistem produksi.

## 9. Peringatan dan rekomendasi

- Tidak ada validasi out-of-time: dataset tidak mempunyai
  tanggal observasi per baris.
- Keputusan fitur berasal dari EDA data penuh; validasi ketat
  akan menanamnya di dalam CV.
- Stabilitas kode alasan antar latih ulang belum diuji.
- Tabel BigQuery sandbox kedaluwarsa 60 hari; sejak v1.1
  notebook membaca langsung berkas UCI publik, jadi
  kedaluwarsa itu tidak lagi memengaruhi reproduksi. SQL dan
  dokumentasi ini adalah bukti permanen lapisan gudangnya.
- Kunci API LLM demo harus kunci khusus lingkungan demo,
  bukan kunci yang pernah terekspos.

## Rencana pemantauan (bila dipakai berkelanjutan)

PSI fitur dan skor: di bawah 0,10 stabil; 0,10-0,20 selidiki;
di atas 0,20 validasi ulang. Pantau peluruhan AUC/Gini,
kalibrasi per segmen, dan pergeseran celah keadilan tiap
periode pelaporan; validasi ulang wajib bila salah satu
ambang terlampaui.
