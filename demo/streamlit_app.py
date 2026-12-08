import hashlib
import os
import time

import joblib
import numpy as np
import pandas as pd
import requests
import shap
import streamlit as st

# Model juara diunduh dari Release v1.1 repo GitHub proyek ini.
# Hash SHA-256 diverifikasi sebelum model dimuat; unduhan yang
# tidak cocok dibatalkan dengan pesan error yang jelas.
URL_MODEL = ("https://github.com/Rifqi-Ai/credit-card-default-prediction"
             "/releases/download/v1.1/model_juara.v1.1.joblib")
SHA256_MODEL = "4631770e3bdc64627d696803b63b325465476cb60fd8e0774568d17518fd925e"
BERKAS_MODEL = "model_juara.joblib"


def unduh_model():
    r = requests.get(URL_MODEL, timeout=120)
    r.raise_for_status()
    with open(BERKAS_MODEL, "wb") as f:
        f.write(r.content)


def hash_model():
    with open(BERKAS_MODEL, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


@st.cache_resource
def muat_model():
    if not os.path.exists(BERKAS_MODEL):
        unduh_model()
    if hash_model() != SHA256_MODEL:
        # Berkas lama dari versi sebelumnya bisa tertinggal di
        # server; unduh ulang sekali sebelum menyerah.
        unduh_model()
    if hash_model() != SHA256_MODEL:
        raise RuntimeError("Hash artefak model tidak cocok dengan SHA-256 yang tercatat; model tidak dimuat.")
    return joblib.load(BERKAS_MODEL)


model = muat_model()


def buat_fitur(df):
    d = df.copy()
    pay_cols = ["PAY_0", "PAY_2", "PAY_3", "PAY_4", "PAY_5", "PAY_6"]
    bill_cols = ["BILL_AMT1", "BILL_AMT2", "BILL_AMT3", "BILL_AMT4", "BILL_AMT5", "BILL_AMT6"]
    pay_amt_cols = ["PAY_AMT1", "PAY_AMT2", "PAY_AMT3", "PAY_AMT4", "PAY_AMT5", "PAY_AMT6"]
    d["utilisasi"] = d["BILL_AMT1"] / d["LIMIT_BAL"]
    total_tagihan = d[bill_cols].sum(axis=1)
    total_bayar = d[pay_amt_cols].sum(axis=1)
    d["rasio_bayar"] = np.where(total_tagihan > 0, total_bayar / total_tagihan, 0)
    d["telat_maks"] = d[pay_cols].clip(lower=0).max(axis=1)
    d["jumlah_bulan_telat"] = (d[pay_cols] >= 1).sum(axis=1)
    d["rata2_tagihan"] = d[bill_cols].mean(axis=1)
    return d


fitur_bersih = ["LIMIT_BAL", "EDUCATION", "PAY_0", "PAY_2", "PAY_3", "PAY_4", "PAY_5", "PAY_6",
                "BILL_AMT1", "BILL_AMT2", "BILL_AMT3", "BILL_AMT4", "BILL_AMT5", "BILL_AMT6",
                "PAY_AMT1", "PAY_AMT2", "PAY_AMT3", "PAY_AMT4", "PAY_AMT5", "PAY_AMT6",
                "utilisasi", "rasio_bayar", "telat_maks", "jumlah_bulan_telat", "rata2_tagihan"]

penjelas = shap.TreeExplainer(model)
keluarga_telat = {"PAY_0", "PAY_2", "PAY_3", "PAY_4", "PAY_5", "PAY_6", "jumlah_bulan_telat", "telat_maks"}


def nilai_nasabah(baris_mentah):
    d = buat_fitur(pd.DataFrame([baris_mentah]))
    X_satu = d[fitur_bersih]
    proba = model.predict_proba(X_satu)[0, 1]
    shap_satu = penjelas.shap_values(X_satu)[0]
    urutan = np.argsort(-np.abs(shap_satu))
    pendorong = [(fitur_bersih[i], float(d.iloc[0][fitur_bersih[i]]), float(shap_satu[i])) for i in urutan if shap_satu[i] > 0.05]
    pelindung = [(fitur_bersih[i], float(d.iloc[0][fitur_bersih[i]]), float(shap_satu[i])) for i in urutan if shap_satu[i] < -0.05]
    pelindung = [p for p in pelindung if not (p[0] in keluarga_telat and p[1] > 0)]
    return proba, pendorong, pelindung


def fmt(n):
    return f"{int(n):,}".replace(",", ".")


def frasa_alasan(nama_f, nilai):
    if nama_f == "PAY_0":
        return "status pembayaran bulan terakhir lancar" if nilai <= 0 else f"pembayaran bulan terakhir terlambat {int(nilai)} bulan"
    if nama_f in ["PAY_2", "PAY_3", "PAY_4", "PAY_5", "PAY_6"]:
        return "salah satu riwayat pembayaran lama lancar" if nilai <= 0 else f"salah satu riwayat pembayaran lama terlambat {int(nilai)} bulan"
    if nama_f == "telat_maks":
        return f"keterlambatan terpanjang {int(nilai)} bulan dalam 6 bulan terakhir"
    if nama_f == "jumlah_bulan_telat":
        return f"telat membayar pada {int(nilai)} dari 6 bulan terakhir"
    if nama_f == "LIMIT_BAL":
        return f"limit kredit NT${fmt(nilai)}"
    if nama_f == "utilisasi":
        return f"pemanfaatan limit {nilai * 100:.0f} persen"
    if nama_f == "rasio_bayar":
        return f"rasio pembayaran {nilai * 100:.0f} persen dari total tagihan"
    if nama_f == "rata2_tagihan":
        return f"rata-rata tagihan bulanan NT${fmt(nilai)}"
    if nama_f.startswith("BILL_AMT"):
        return f"salah satu tagihan bulanan sebesar NT${fmt(nilai)}"
    if nama_f.startswith("PAY_AMT"):
        return f"salah satu pembayaran bulanan sebesar NT${fmt(nilai)}"
    if nama_f == "EDUCATION":
        peta_e = {1: "pendidikan pascasarjana", 2: "pendidikan sarjana", 3: "pendidikan SMA", 4: "pendidikan kategori lain"}
        return peta_e.get(int(nilai), "pendidikan tidak terpetakan")
    return f"{nama_f} bernilai {nilai}"


def catatan_templat(proba, pendorong, pelindung):
    teks = f"Probabilitas gagal bayar nasabah ini {proba * 100:.1f} persen. "
    if pendorong:
        teks += "Faktor pendorong risiko utama: " + "; ".join(frasa_alasan(n, v) for n, v, s in pendorong[:3]) + ". "
    if pelindung:
        teks += "Faktor pelindung: " + "; ".join(frasa_alasan(n, v) for n, v, s in pelindung[:3]) + "."
    return teks.strip()


def ambil_kunci_groq():
    try:
        kunci = st.secrets.get("GROQ_API_KEY", "")
    except Exception:
        kunci = ""
    if not kunci:
        kunci = os.environ.get("GROQ_API_KEY", "")
    return str(kunci).strip()


def panggil_groq(prompt):
    api_key = ambil_kunci_groq()
    if not api_key:
        return None
    for percobaan in range(3):
        try:
            r = requests.post("https://api.groq.com/openai/v1/chat/completions",
                headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                json={"model": "qwen/qwen3.8-27b", "messages": [{"role": "user", "content": prompt}], "temperature": 0.3}, timeout=60)
            if r.status_code == 200:
                return r.json()["choices"][0]["message"]["content"]
            print("Groq gagal:", r.status_code, r.text[:200])
        except Exception as e:
            print("Groq error:", e)
        time.sleep(5)
    return None


def panggil_pollinations(prompt):
    try:
        r = requests.get("https://text.pollinations.ai/" + requests.utils.quote(prompt, safe=""), timeout=60)
        if r.status_code == 200 and len(r.text.strip()) > 20:
            return r.text
        print("Pollinations gagal:", r.status_code)
    except Exception as e:
        print("Pollinations error:", e)
    return None


def buat_catatan(baris_mentah):
    proba, pendorong, pelindung = nilai_nasabah(baris_mentah)
    keputusan = "Tindakan intensif" if proba >= 0.3 else ("Pemantauan ringan" if proba >= 0.05 else "Tanpa tindakan")
    daftar_dorong = "; ".join(frasa_alasan(n, v) for n, v, s in pendorong[:4]) or "tidak ada pendorong kuat"
    daftar_lindung = "; ".join(frasa_alasan(n, v) for n, v, s in pelindung[:4]) or "tidak ada pelindung kuat"
    prompt = (f"Kamu analis kredit. Tulis catatan penilaian nasabah dalam Bahasa Indonesia, 3 sampai 5 kalimat, profesional. "
              f"Gunakan HANYA data berikut, jangan mengarang angka atau fakta baru. "
              f"Probabilitas gagal bayar bulan depan: {proba * 100:.1f} persen. Keputusan kebijakan: {keputusan}. "
              f"Limit kredit: NT${fmt(baris_mentah['LIMIT_BAL'])}. "
              f"Faktor pendorong risiko: {daftar_dorong}. Faktor pelindung: {daftar_lindung}.")
    catatan = panggil_groq(prompt)
    sumber = "Groq"
    if catatan is None:
        catatan = panggil_pollinations(prompt)
        sumber = "Pollinations"
    if catatan is None:
        catatan = catatan_templat(proba, pendorong, pelindung)
        sumber = "Templat"
    return proba, keputusan, catatan, sumber


# Contoh isian awal: nasabah uji berisiko tertinggi pada split
# beku v1.1 (posisi 2425), probabilitas terverifikasi 85,8 persen.
m = {"LIMIT_BAL": 20000, "EDUCATION": 1,
     "PAY_0": 3, "PAY_2": 2, "PAY_3": 2, "PAY_4": 7, "PAY_5": 7, "PAY_6": 7,
     "BILL_AMT1": 2400, "BILL_AMT2": 2400, "BILL_AMT3": 2400,
     "BILL_AMT4": 2400, "BILL_AMT5": 2400, "BILL_AMT6": 2400,
     "PAY_AMT1": 0, "PAY_AMT2": 0, "PAY_AMT3": 0,
     "PAY_AMT4": 0, "PAY_AMT5": 0, "PAY_AMT6": 0}

st.set_page_config(page_title="Prediksi Gagal Bayar Kartu Kredit")
st.title("Prediksi Gagal Bayar Kartu Kredit")
st.markdown("Masukkan data nasabah baru; model menghitung probabilitas, alasan utama, dan catatan analis. Formulir terisi contoh satu nasabah uji berisiko tinggi.")

kol1, kol2 = st.columns(2)
limit_bal = kol1.number_input("Limit kredit (NT$)", value=int(m["LIMIT_BAL"]), step=1000)
education = kol2.number_input("Pendidikan (1 pascasarjana, 2 sarjana, 3 SMA, 4 lain)", value=int(m["EDUCATION"]), step=1)

st.markdown("**Status pembayaran 6 bulan terakhir** (-1 lancar, 0 minimum, 1-9 telat sekian bulan)")
kol = st.columns(6)
label_pay = ["Bulan terakhir", "2 bulan lalu", "3 bulan lalu", "4 bulan lalu", "5 bulan lalu", "6 bulan lalu"]
kunci_pay = ["PAY_0", "PAY_2", "PAY_3", "PAY_4", "PAY_5", "PAY_6"]
pay = [kol[i].number_input(label_pay[i], value=int(m[kunci_pay[i]]), step=1) for i in range(6)]

st.markdown("**Tagihan 6 bulan terakhir (NT$)**")
kol = st.columns(6)
kunci_bill = ["BILL_AMT1", "BILL_AMT2", "BILL_AMT3", "BILL_AMT4", "BILL_AMT5", "BILL_AMT6"]
bill = [kol[i].number_input(label_pay[i], value=int(m[kunci_bill[i]]), step=1000, key=f"bill{i}") for i in range(6)]

st.markdown("**Pembayaran 6 bulan terakhir (NT$)**")
kol = st.columns(6)
kunci_pamt = ["PAY_AMT1", "PAY_AMT2", "PAY_AMT3", "PAY_AMT4", "PAY_AMT5", "PAY_AMT6"]
pamt = [kol[i].number_input(label_pay[i], value=int(m[kunci_pamt[i]]), step=1000, key=f"pamt{i}") for i in range(6)]

if st.button("Nilai Nasabah"):
    mentah = {"LIMIT_BAL": limit_bal, "EDUCATION": education}
    for i, k in enumerate(kunci_pay):
        mentah[k] = pay[i]
    for i, k in enumerate(kunci_bill):
        mentah[k] = bill[i]
    for i, k in enumerate(kunci_pamt):
        mentah[k] = pamt[i]
    with st.spinner("Menilai nasabah..."):
        proba, keputusan, catatan, sumber = buat_catatan(mentah)
    st.text_input("Probabilitas gagal bayar", value=f"{proba * 100:.1f}%")
    st.text_input("Keputusan kebijakan", value=keputusan)
    st.text_area("Catatan analis", value=catatan, height=160)
    st.text_input("Sumber catatan", value=sumber)
