-- 02_cleaning.sql
-- Pembersihan tabel mentah menjadi tabel bersih.
-- Proyek: proyek-kredit, dataset: kredit (BigQuery).
-- Aturan yang diterapkan:
--   EDUCATION kode tak terdokumentasi 0, 5, 6 dipetakan ke 4 (lainnya).
--   MARRIAGE kode tak terdokumentasi 0 dipetakan ke 3 (lainnya).
--   Kolom target diganti nama menjadi target_default.
-- Hasil terverifikasi: 30.000 baris; distribusi EDUCATION bersih
-- 1: 10.585, 2: 14.030, 3: 4.917, 4: 468; MARRIAGE bersih
-- 1: 13.659, 2: 15.964, 3: 377; tidak ada kode 0 tersisa.

CREATE OR REPLACE TABLE `proyek-kredit.kredit.nasabah_bersih` AS
SELECT
  ID,
  LIMIT_BAL,
  SEX,
  CASE WHEN EDUCATION IN (0, 5, 6) THEN 4 ELSE EDUCATION END AS EDUCATION,
  CASE WHEN MARRIAGE = 0 THEN 3 ELSE MARRIAGE END AS MARRIAGE,
  AGE,
  PAY_0, PAY_2, PAY_3, PAY_4, PAY_5, PAY_6,
  BILL_AMT1, BILL_AMT2, BILL_AMT3, BILL_AMT4, BILL_AMT5, BILL_AMT6,
  PAY_AMT1, PAY_AMT2, PAY_AMT3, PAY_AMT4, PAY_AMT5, PAY_AMT6,
  `default payment next month` AS target_default
FROM `proyek-kredit.kredit.nasabah_raw`;
