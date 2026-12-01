# GlySense

GlySense adalah aplikasi skrining dini prediabetes dan diabetes melitus tipe 2. Modelnya Hybrid Ensemble: Random Forest dan XGBoost digabung dengan stacking, meta-learner-nya Logistic Regression, dan Cost-Sensitive Learning dipakai untuk menangani data yang tidak seimbang.

Proyek ini Tugas Akhir kami di D3 Teknologi Informasi, Institut Teknologi Del, dengan judul "Optimasi Hybrid Ensemble dengan Cost-Sensitive Learning untuk Deteksi Dini Prediabetes dan Diabetes Melitus Tipe 2 pada Data Tidak Seimbang".

GlySense hanya alat skrining untuk keperluan penelitian dan bukan alat diagnosis. Hasilnya tidak menggantikan pemeriksaan oleh tenaga kesehatan.

## Isi repositori

```
glysense_app/        Aplikasi Flutter (Android, web, desktop)
glysense_backend/    API FastAPI, model, notebook eksperimen, dan tes
  main.py              Titik masuk API
  model/               predict.py (inferensi) dan preprocess.py (umur dan BMI)
  notebooks/           Notebook 01 sampai 18, sudah berisi output
  tests/               Tes otomatis (pytest)
  requirements.txt     Dependensi untuk menjalankan API
  requirements-dev.txt Dependensi tambahan untuk tes
  artifacts/           Model terlatih, tidak ada di git (lihat "Mengunduh model")
  data/                Dataset, tidak ada di git (lihat "Mereproduksi eksperimen")
```

## Cara mencoba

Ada dua jalur, pilih salah satu.

### Jalur A: memakai server kampus

Cara ini paling cepat. Server ada di jaringan kampus (`172.22.44.30`, port 8000), jadi laptop atau HP harus tersambung ke Wi-Fi atau VPN kampus dan servernya harus sedang menyala.

- Untuk mencoba API lewat browser, buka `http://172.22.44.30:8000/docs`, lalu coba `POST /predict` atau `POST /predict/mentah`.
- Untuk mencoba aplikasinya, jalankan dengan `--dart-define=PAKAI_SERVER=true` (lihat bagian Aplikasi Flutter).
- Untuk memastikan server hidup, buka `http://172.22.44.30:8000/health`. Hasilnya `{"status":"ok", ...}`.

### Jalur B: menjalankan sendiri di komputer lokal

Cara ini tidak butuh server kampus.

1. Siapkan Python 3.11 atau lebih baru, lalu clone repositori dan pasang dependensinya.

```bash
git clone https://github.com/JoyMarthinAruan/glysense-project.git
cd glysense-project/glysense_backend

python -m venv venv
# Linux/macOS: source venv/bin/activate
# Windows (cmd):        venv\Scripts\activate
# Windows (PowerShell): .\venv\Scripts\Activate.ps1

pip install -r requirements.txt
```

2. Unduh model (lihat bagian berikutnya) dan taruh di `glysense_backend/artifacts/`.

3. Jalankan API.

```bash
uvicorn main:app --port 8000
```

4. Cek `http://127.0.0.1:8000/health` dan `http://127.0.0.1:8000/docs`.

5. Jalankan aplikasinya (lihat bagian Aplikasi Flutter). Tanpa opsi tambahan, aplikasi otomatis memakai backend lokal.

## Mengunduh model

Model tidak kami simpan di git karena `random_forest_final.joblib` terlalu besar (GitHub membatasi satu file maksimal 100 MB). Modelnya ada di halaman Releases repositori ini:

<https://github.com/JoyMarthinAruan/glysense-project/releases>

Taruh semua berkas berikut di `glysense_backend/artifacts/`.

| Berkas | Fungsi |
|---|---|
| `random_forest_final.joblib` | Model dasar Random Forest |
| `xgboost_final.joblib` | Model dasar XGBoost |
| `meta_logistic_regression.joblib` | Meta-learner untuk stacking |
| `feature_names.joblib` | Urutan 21 fitur masukan |
| `prediabetes_threshold.txt` | Ambang keputusan untuk kelas prediabetes |

Kalau salah satu berkas ini tidak ada, API gagal dimuat saat dijalankan.

## API

| Endpoint | Fungsi |
|---|---|
| `GET /` | Informasi singkat layanan |
| `GET /health` | Status layanan, ambang, versi pustaka, dan uptime |
| `POST /predict` | Prediksi dari 21 fitur BRFSS (`BMI` berupa angka, `Age` berupa kategori 1 sampai 13) |
| `POST /predict/mentah` | Prediksi dari data mentah: `umur_tahun`, `tinggi_cm`, dan `berat_kg`. Umur dan BMI dihitung di server |

Skema lengkap dan halaman untuk mencoba endpoint ada di `/docs`.

Kelas prediksinya `0` untuk tidak diabetes, `1` untuk prediabetes, dan `2` untuk diabetes. Kelas prediabetes ditentukan dengan ambang pada skor kelas 1. Skor ini bukan probabilitas yang terkalibrasi, karena modelnya sengaja dilatih supaya lebih peka terhadap kelas yang jarang muncul.

Variabel lingkungan `GLYSENSE_CORS_ORIGINS` bisa dipakai untuk mengatur asal yang diizinkan oleh CORS (dipisah koma, bawaannya `*`).

## Aplikasi Flutter

```bash
cd glysense_app
flutter pub get
```

| Tujuan | Perintah |
|---|---|
| Backend lokal (emulator Android, web, desktop) | `flutter run` |
| HP Android asli lewat USB, backend lokal | `adb reverse tcp:8000 tcp:8000` lalu `flutter run --dart-define=API_URL=http://localhost:8000` |
| Server kampus | `flutter run --dart-define=PAKAI_SERVER=true` |
| APK untuk server kampus | `flutter build apk --release --dart-define=PAKAI_SERVER=true` |

Aplikasi memakai HTTP, belum HTTPS. Izin internet dan izin HTTP ke server kampus serta alamat lokal diatur di `android/app/src/main/AndroidManifest.xml` dan `android/app/src/main/res/xml/network_security_config.xml`. Kalau alamat server berubah, ubah `_serverUrl` di `lib/services/api_service.dart` dan alamat di file konfigurasi jaringan tadi.

## Tes

```bash
cd glysense_backend
pip install -r requirements-dev.txt
python -m pytest -q
```

Tes API butuh model yang sudah terpasang di `artifacts/`.

## Mereproduksi eksperimen

Semua eksperimen ada di `glysense_backend/notebooks/` dan sudah berisi output, jadi hasilnya bisa langsung dibaca di GitHub tanpa dijalankan ulang.

Datanya dataset Diabetes Health Indicators (BRFSS 2015, berkas `diabetes_012_health_indicators_BRFSS2015.csv`, 253.680 baris, 3 kelas). Unduh dari Kaggle dan taruh di `glysense_backend/data/`. Notebook 02 membagi data dengan `random_state=2026`, stratifikasi, 80% untuk latih dan 20% untuk uji (`train_final.csv` dan `test_final_locked.csv`).

| Notebook | Isi |
|---|---|
| 01 sampai 03 | Pemeriksaan data, pembagian data, bobot kelas |
| 04 sampai 06 | Random Forest, XGBoost, dan perbandingan awal |
| 07, 08 | Penyetelan hiperparameter dengan Random Search |
| 09 | Analisis SHAP |
| 10 | Pelatihan stacking (Hybrid) |
| 11 sampai 13 | Validasi silang, penyetelan ambang, perbandingan kalibrasi |
| 14 | Analisis data (korelasi, duplikat, pola yang berkonflik) |
| 15, 15a | Eksperimen utama skenario A (tanpa CSL) dan B (dengan CSL), serta penyetelan skenario A |
| 16 | Aturan keputusan (argmax, ambang, alpha) dan kalibrasi |
| 17 | Uji final satu kali pada `test_final_locked.csv` |
| 18 | Analisis pelengkap: presisi per kelas, ROC-AUC, PR-AUC, Log Loss, dan Brier |

`test_final_locked.csv` tidak kami pakai di tahap mana pun sebelum notebook 17. Notebook 17 membuat berkas kunci begitu data uji terbaca, lalu menolak dijalankan untuk kedua kalinya. Notebook 02 juga jangan dijalankan lagi di folder yang pembagian finalnya sudah ada.

Notebook 15 menyimpan checkpoint tiap lipatan, jadi bisa dilanjutkan kalau terhenti. Notebook 15a butuh sekitar 25 menit di server 4 inti.

## Hasil dan keterbatasan

Ini hasil validasi silang 5 lipatan (seed 42) pada data latih, untuk konfigurasi kandidat Hybrid berbobot dengan CSL dan ambang berdasarkan G-Mean.

| Metrik | Nilai |
|---|---|
| G-Mean | 0,5175 |
| Recall kelas 0 / 1 / 2 | 0,620 / 0,466 / 0,482 |
| Presisi prediabetes | 0,031 |
| PR-AUC prediabetes (prevalensi 0,018) | 0,032 |
| ROC-AUC makro | 0,776 |

Beberapa hal yang perlu dibaca bersama angka di atas:

- Presisi prediabetes rendah. Dari 100 orang yang ditandai prediabetes, sekitar 3 yang benar-benar prediabetes. Sinyal fitur untuk kelas ini lemah, jadi model lebih cocok dipakai sebagai skrining yang mengutamakan recall, bukan untuk memutuskan.
- Hybrid dan XGBoost setara pada metrik yang tidak bergantung pada aturan keputusan (ROC-AUC dan PR-AUC). Selisihnya kecil dan tidak bermakna (notebook 18).
- Sekitar 12% baris validasi punya kembaran persis di data latih. Efeknya pada G-Mean sekitar 0,006 dan hampir semuanya terjadi di kelas 0. Hasil dengan dan tanpa baris kembar ada di notebook 15 (bagian 11) dan notebook 17 (bagian 10).
- Kalibrasi tidak dipakai. Kalibrasi memperbaiki Log Loss, tetapi G-Mean turun karena recall prediabetes ikut turun. Skor yang ditampilkan adalah skor risiko, bukan peluang sebenarnya.
- Datanya survei BRFSS 2015 dari Amerika Serikat dan berupa laporan responden sendiri, jadi hasilnya belum tentu berlaku untuk populasi lain.

## Status

| Bagian | Status |
|---|---|
| Notebook 01 sampai 16 dan 18 | Selesai dan berisi output |
| Notebook 17 (uji final) | Belum dijalankan, menunggu konfigurasi final disetujui pembimbing |
| Model di API | Masih sementara, dari notebook 10 dengan ambang 0,39. Akan diganti model final dari notebook 17 |

## Tim

Joy Marthin Aruan, Rido Jeremi Siagian, dan Monica Sitanggang. D3 Teknologi Informasi, Institut Teknologi Del.

Dataset: Behavioral Risk Factor Surveillance System (BRFSS) 2015, CDC.
