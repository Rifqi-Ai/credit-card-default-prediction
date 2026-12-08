# Kamus Data: proyek-kredit (BigQuery proyek-kredit.kredit)

Sesi 2 selesai 8 Des 2026. Sumber: Default of Credit Card Clients,
UCI, DOI 10.24432/C55S3H.

## Tabel

- nasabah_raw: data dari berkas UCI sesudah baris kode X dibuang
  dan baris nama kolom dipakai sebagai header (25 kolom, 30.000
  baris). Ini bentuk ter-parse dari berkas asli, bukan salinan
  byte-for-byte. Kolom target masih bernama "default payment
  next month" (ber-spasi, dirujuk dengan backtick).
- nasabah_bersih: hasil skrip cleaning 02_cleaning (tersimpan di
  BigQuery project proyek-kredit). Skema tetap 25 kolom, target
  berganti nama target_default, kode tak terdokumentasi sudah
  digabung ke kategori lainnya.

## Kolom nasabah_bersih

| Kolom | Arti | Catatan |
| --- | --- | --- |
| ID | Nomor identitas nasabah | Unik, tanpa duplikat |
| LIMIT_BAL | Limit kredit total (NT$), termasuk limit keluarga pendamping | 10.000 sampai 1.000.000 |
| SEX | Jenis kelamin | 1 = laki-laki, 2 = perempuan |
| EDUCATION | Tingkat pendidikan | 1 = pascasarjana, 2 = sarjana, 3 = SMA, 4 = lainnya |
| MARRIAGE | Status pernikahan | 1 = menikah, 2 = lajang, 3 = lainnya |
| AGE | Umur (tahun) | 21 sampai 79 |
| PAY_0 | Status pembayaran September 2005 (terbaru) | Lihat kode PAY |
| PAY_2 | Status pembayaran Agustus 2005 | Tidak ada PAY_1 di dataset asli |
| PAY_3 | Status pembayaran Juli 2005 | |
| PAY_4 | Status pembayaran Juni 2005 | |
| PAY_5 | Status pembayaran Mei 2005 | |
| PAY_6 | Status pembayaran April 2005 (terlama) | |
| BILL_AMT1 | Jumlah tagihan September 2005 (NT$) | Negatif = bayar lebih |
| BILL_AMT2 | Jumlah tagihan Agustus 2005 (NT$) | |
| BILL_AMT3 | Jumlah tagihan Juli 2005 (NT$) | |
| BILL_AMT4 | Jumlah tagihan Juni 2005 (NT$) | |
| BILL_AMT5 | Jumlah tagihan Mei 2005 (NT$) | |
| BILL_AMT6 | Jumlah tagihan April 2005 (NT$) | |
| PAY_AMT1 | Jumlah pembayaran September 2005 (NT$) | |
| PAY_AMT2 | Jumlah pembayaran Agustus 2005 (NT$) | |
| PAY_AMT3 | Jumlah pembayaran Juli 2005 (NT$) | |
| PAY_AMT4 | Jumlah pembayaran Juni 2005 (NT$) | |
| PAY_AMT5 | Jumlah pembayaran Mei 2005 (NT$) | |
| PAY_AMT6 | Jumlah pembayaran April 2005 (NT$) | |
| target_default | Target: gagal bayar bulan berikutnya | 1 = gagal bayar, 0 = tidak; 6.636 bernilai 1 (22,12 persen) |

## Kode PAY (status pembayaran)

- -2: kartu tidak dipakai bulan itu
- -1: lunas dibayar penuh
- 0: memakai kredit bergulir (membayar sebagian)
- 1 sampai 9: jumlah bulan keterlambatan pembayaran

Provenance kode: kamus asli UCI hanya mendefinisikan -1 dan
1 sampai 9. Arti -2 dan 0 berasal dari klarifikasi penulis
dataset yang beredar di komunitas, bukan dokumen asli; dicatat
di sini supaya tidak terbaca sebagai fakta UCI. Literatur juga
mencatat ketidakcocokan internal dataset ini: sebagian nasabah
bersaldo tagihan nol tercatat berkode terlambat.

## Keputusan cleaning (skrip 02_cleaning)

- EDUCATION bernilai 0, 5, 6 (345 baris) digabung ke 4 (lainnya),
  mengikuti klarifikasi penulis dataset.
- MARRIAGE bernilai 0 (54 baris) digabung ke 3 (lainnya).
- Kolom target berganti nama dari "default payment next month"
  menjadi target_default.
- Tidak ada baris dibuang: 30.000 baris sebelum dan sesudah.

## Urutan kanonis v1.1

Sejak rilis v1.1, urutan baris kanonis adalah urutan berkas
UCI asli: ID 1 sampai 30.000 berurutan sesuai posisi berkas,
sehingga indeks split beku memetakan ke posisi berkas
(posisi = ID - 1). Di v1.0 indeks mengacu pada urutan hasil
baca BigQuery tanpa ORDER BY dan tidak bisa dipetakan kembali
ke berkas publik; itulah alasan v1.1 dibangun. Isi data kedua
versi identik, hanya urutan baris yang berbeda.

## Verifikasi sesi 2 (dari BigQuery)

- nasabah_raw: COUNT = 30.000.
- nasabah_bersih EDUCATION: 1 = 10.585, 2 = 14.030, 3 = 4.917,
  4 = 468; total 30.000; kategori 4 menyerap tepat 345 baris
  tak terdokumentasi (468 = 123 asli + 345 gabungan).
