# Prediksi Gagal Bayar Kartu Kredit

Model risiko kredit untuk memprediksi nasabah kartu kredit yang
berisiko gagal bayar pada bulan berikutnya, dibangun ujung ke
ujung: gudang data BigQuery, rekayasa fitur, tiga lapis model
(Gradient Boosting, scorecard WOE, dan pembanding), evaluasi
kelas perbankan, dan demo inferensi langsung dengan catatan
analis yang dihasilkan LLM dari alasan SHAP.

## Hasil utama (data uji, 9.000 nasabah)

| Ukuran | Nilai |
|---|---|
| AUC model juara | 0,7755 (CI 95%: 0,7632-0,7883) |
| KS | 0,4220 (CI 95%: 0,4012-0,4469) |
| Gini | 0,5510 |
| Skor Brier | 0,1350 |
| AUC scorecard WOE | 0,7354 |

Model juara: Gradient Boosting parameter bawaan pada 25 fitur.
Atribut terlindungi (jenis kelamin, status pernikahan, usia)
dikeluarkan dari masukan model sesudah uji ablasi membuktikan
sumbangannya nol (selisih AUC -0,0002, CI 95%: -0,0019 sampai
0,0018); atribut itu hanya dipakai untuk audit keadilan hasil.

Ambang kebijakan dibekukan dari kurva biaya out-of-fold data
latih: pemantauan ringan mulai probabilitas 0,05 dan tindakan
intensif mulai 0,30.

## Struktur repo

- `notebooks/` seri notebook bersih 01-06 (profil, EDA, model,
  evaluasi, demo)
- `sql/02_cleaning.sql` pembersihan BigQuery dari tabel mentah
  ke tabel bersih
- `kamus-data.md` definisi semua kolom dan kode
- `MODEL_CARD.md` dokumentasi model gaya standar risiko model
- `demo/` aplikasi Streamlit untuk demo inferensi langsung
- `requirements.txt` versi pustaka yang dipakai
- Artefak model terlatih dan indeks split beku ada di
  Release v1.0 repo ini

## Data

Default of Credit Card Clients, UCI Machine Learning
Repository. DOI 10.24432/C55S3H, lisensi CC BY 4.0.
https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients
Data pembayaran nyata 30.000 nasabah kartu kredit sebuah bank
di Taiwan, April sampai September 2005; target adalah gagal
bayar pada Oktober 2005 (laju dasar 22,12 persen).

## Menjalankan demo

Demo langsung: [Streamlit](https://credit-card-default-prediction-rek5ubt7gnfvyzaxhdxddv.streamlit.app)

Demo menerima data mentah nasabah baru, menjalankan fungsi
rekayasa fitur yang sama dengan pelatihan, memprediksi dengan
artefak tersimpan, menghitung alasan SHAP per kasus, dan
menulis catatan analis melalui LLM dengan rantai cadangan
(Groq, lalu Pollinations, lalu templat deterministik).
