# Model Card: Prediksi Gagal Bayar Kartu Kredit

Dokumentasi mengikuti sembilan bagian Mitchell dkk. ditambah
daftar periksa risiko model kredit gaya SR 11-7 (dicatat:
SR 11-7 digantikan SR 26-2 per 17 April 2026).

## 1. Rincian model

- Nama: Juara Gradient Boosting fitur bersih v1.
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

Data uji 9.000 nasabah (split acak terstratifikasi, benih 42):
AUC 0,7755 (CI bootstrap 95%: 0,7632-0,7883); KS 0,4220 (CI:
0,4012-0,4469); Gini 0,5510; Brier 0,1350; kalibrasi intersep
-0,0095 dan slope 0,9829. Pembanding pada fitur yang sama:
Logistic Regression AUC 0,7487; Random Forest 0,7528;
scorecard WOE 0,7354.

## 5. Data evaluasi

UCI Default of Credit Card Clients (DOI 10.24432/C55S3H,
CC BY 4.0): 30.000 nasabah bank Taiwan, April-September 2005.
Target: gagal bayar Oktober 2005, laju dasar 22,12 persen.
Kode tak terdokumentasi ditangani eksplisit: EDUCATION 0/5/6
(345 baris) dipetakan ke 4; MARRIAGE 0 (54 baris) ke 3.
Duplikat baris penuh tanpa ID: 35; kelompok profil identik
berlabel bertentangan: 21; baris uji yang profilnya juga ada
di latih: 20 (0,22 persen). Semua diungkapkan, tidak dibuang,
karena dataset rujukan mendefinisikan 30.000 nasabah.

## 6. Data pelatihan

21.000 baris latih dari split yang sama. Semua transformasi
(WOE, binning) dipelajari dari data latih saja. Ambang
kebijakan diturunkan dari prediksi out-of-fold data latih,
bukan dari data uji.

## 7. Analisis kuantitatif

- Ablasi atribut terlindungi: AUC bersih 0,7755 melawan penuh
  0,7757; selisih berpasangan -0,0002 (CI: -0,0019 sampai
  0,0018). Atribut terlindungi tidak menyumbang kinerja.
- Probe tuning (24 kombinasi, CV 3 lipatan, hanya latih):
  tuned 0,7892 melawan default 0,7890; di bawah bar adopsi
  0,005, jadi parameter bawaan dipertahankan.
- Keadilan pada ambang 0,30 (audit hasil): celah recall SEX
  0,0233 dan FPR 0,0254; EDUCATION celah recall 0,1224 dan
  FPR 0,0605 antar kelompok terbaca dengan paritas AUC
  (celah 0,0049), konsisten dengan perbedaan laju dasar;
  pita usia 50-60 AUC 0,7354, lebih rendah dari pita lain.
  Kelompok sel kecil (n di bawah 100 atau kejadian di bawah
  30) ditandai dan tidak dibaca sebagai bukti.
- Subpopulasi belum telat (PAY_0 <= 0, n 6.993): AUC 0,6742
  dan recall pada 0,30 hanya 0,1576. Model kuat membaca
  nasabah yang sudah telat dan jauh lebih lemah sebagai
  peringatan dini; 90,4 persen negatif palsu model penuh
  berasal dari kelompok ini.
- Scorecard PDO: faktor 28,8539, offset 487,1229 (skor 600
  pada odds baik 50:1, PDO 20). Skor uji rata-rata 529,0,
  rentang 444,6-568,6; tidak ada nasabah mencapai 600 karena
  profil teraman pun membawa PD model sekitar 5,6 persen.
  Tarif gagal bayar per pita skor OOF monoton: 0,7917;
  0,6025; 0,1581; 0,0776.
- Kesepakatan alasan: faktor utama scorecard masuk 4 besar
  SHAP model penentu pada 54,5 persen dari 200 nasabah
  sampel. Penyebabnya struktural: sinyal telat model penentu
  terbelah ke tiga fitur berkorelasi dan keduanya berbeda
  pendapat tentang pembayar baik berlimit rendah.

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
- Tabel BigQuery sandbox kedaluwarsa 60 hari; SQL dan
  dokumentasi ini adalah bukti permanennya.
- Kunci API LLM demo harus kunci khusus lingkungan demo,
  bukan kunci yang pernah terekspos.

## Rencana pemantauan (bila dipakai berkelanjutan)

PSI fitur dan skor: di bawah 0,10 stabil; 0,10-0,20 selidiki;
di atas 0,20 validasi ulang. Pantau peluruhan AUC/Gini,
kalibrasi per segmen, dan pergeseran celah keadilan tiap
periode pelaporan; validasi ulang wajib bila salah satu
ambang terlampaui.
