"""Menampilkan semua hasil notebook 17 dalam satu layar.

Pemakaian (dari folder glysense_backend, venv aktif):
    python lihat_hasil_17.py                          -> hasil uji cepat (angka palsu)
    python lihat_hasil_17.py hasil_eksperimen/17_uji_final   -> hasil uji final
Skrip ini hanya MEMBACA berkas hasil. Tidak menyentuh data uji.
"""
import json
import os
import sys

import pandas as pd

folder = sys.argv[1] if len(sys.argv) > 1 else "hasil_eksperimen/17_uji_cepat"
pd.set_option("display.width", 250)
pd.set_option("display.max_columns", 40)


def baca(nama):
    p = os.path.join(folder, nama)
    return pd.read_csv(p) if os.path.exists(p) else None


print("Folder:", folder)
print("Berkas kunci SUDAH_DIPAKAI.lock ada:", os.path.exists(os.path.join(folder, "SUDAH_DIPAKAI.lock")))

cfg = os.path.join(folder, "konfigurasi_final.json")
if os.path.exists(cfg):
    c = json.load(open(cfg, encoding="utf-8"))
    print("Sumber uji     :", c.get("sumber_uji"))
    print("Mode uji cepat :", c.get("uji_cepat"))
    k = c.get("konfigurasi", {})
    print("Konfigurasi    :", k.get("skenario"), k.get("model"), "kalibrasi", k.get("kalibrasi"),
          k.get("aturan"), "parameter", k.get("parameter_aturan"))

h = baca("hasil_uji_final.csv")
if h is not None:
    print("\n=== 1. STK-B pada data uji (dengan interval kepercayaan 95% dan perbandingan CV) ===")
    print(h.drop(columns=["Sumber_Uji"], errors="ignore").round(4).to_string(index=False))

s = baca("sensitivitas_kembaran_uji.csv")
if s is not None:
    print("\n=== 2. STK-B: semua baris vs tanpa baris kembaran ===")
    print(s.round(4).to_string(index=False))

cm = baca("confusion_matrix_uji.csv")
if cm is not None:
    print("\n=== 3. Confusion matrix STK-B (baris = asli, kolom = prediksi) ===")
    print(cm.to_string(index=False))

p = baca("hasil_uji_pembanding.csv")
if p is not None:
    kol = ["Model", "Parameter", "Recall_0", "Recall_1", "Recall_2", "Precision_1", "Macro_F1",
           "G_Mean", "Balanced_Acc", "PR_AUC_1", "ROC_AUC_macro", "Persen_diprediksi_1"]
    for aturan in ("argmax", "thr_gmean"):
        for sub in ("semua", "tanpa_kembaran"):
            d = p[(p.Aturan == aturan) & (p.Subset == sub)]
            print(f"\n=== 4. Pembanding | aturan {aturan} | baris uji: {sub} (N = {int(d.N_Baris.iloc[0]) if len(d) else '-'}) ===")
            print(d[[x for x in kol if x in d.columns]].round(4).to_string(index=False))

js = os.path.join(folder, "confusion_matrix_pembanding.json")
if os.path.exists(js):
    cms = json.load(open(js, encoding="utf-8"))
    print("\n=== 5. Confusion matrix pembanding (aturan thr_gmean, semua baris) ===")
    for kunci, m in cms.items():
        if kunci.endswith("|thr_gmean|semua"):
            print(kunci.split("|")[0])
            for baris in m:
                print("   ", baris)

print("\nBerkas gambar:", [f for f in sorted(os.listdir(folder)) if f.endswith('.png')])
print("Folder model  :", os.path.join(folder, "artefak_kandidat"))
