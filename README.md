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
  notebooks/           Notebook 01 sampai 18 dan 09b (lihat catatan notebook 17)
  tests/               Tes otomatis (pytest)
  hasil_eksperimen/    Hasil uji final (notebook 17) dan SHAP kelas Diabetes (notebook 09b)
  konfigurasi_terkunci.json  Parameter yang dikunci sebelum uji final
  requirements.txt     Dependensi untuk menjalankan API
  requirements-dev.txt Dependensi tambahan untuk tes
  artifacts/           Model terlatih; hanya random_forest_final.joblib yang tidak ada di git; berkasnya ada di Releases sebagai zip (lihat "Mengunduh model")
  data/                Dataset, tidak ada di git (lihat "Mereproduksi eksperimen")
```

## Cara mencoba

Ada dua jalur, pilih salah satu.

### Jalur A: memakai server kampus

Cara ini paling cepat. Server ada di jaringan kampus (`172.22.44.30`, port 8000), jadi laptop atau HP harus tersambung ke Wi-Fi atau VPN kampus dan servernya harus sedang menyala.

- Untuk mencoba API lewat browser, buka `http://172.22.44.30:8000/docs`, lalu coba `POST /predict` atau `POST /predict/mentah`.
- Untuk mencoba aplikasinya, jalankan atau bangun dengan `--dart-define=PAKAI_SERVER=true` (lihat bagian Aplikasi Flutter).
- Untuk memastikan server hidup, buka `http://172.22.44.30:8000/health`. Hasilnya `{"status":"ok", ...}`.

### Jalur B: menjalankan sendiri di komputer lokal

Cara ini tidak butuh server kampus.

1. Siapkan Python 3.14 (kami memakai 3.14.10; versi paket di `requirements.txt` dikunci sesuai versi itu), lalu clone repositori dan pasang dependensinya.

```bash
git clone https://github.com/JoyMarthinAruan/glysense-project.git
cd glysense-project/glysense_backend

python -m venv venv
# Linux/macOS: source venv/bin/activate
# Windows (cmd):        venv\Scripts\activate
# Windows (PowerShell): .\venv\Scripts\Activate.ps1

pip install -r requirements.txt
```

2. Unduh model Random Forest (lihat bagian berikutnya), ekstrak, dan pastikan `random_forest_final.joblib` berada di `glysense_backend/artifacts/`.

3. Jalankan API.

```bash
uvicorn main:app --port 8000
```

4. Cek `http://127.0.0.1:8000/health` dan `http://127.0.0.1:8000/docs`.

5. Jalankan aplikasinya (lihat bagian Aplikasi Flutter). Tanpa mengubah apa pun, aplikasi memakai backend lokal: emulator Android lewat `10.0.2.2:8000`, web dan desktop lewat `127.0.0.1:8000`.

## Mengunduh model

Model tidak kami simpan seluruhnya di git karena `random_forest_final.joblib` terlalu besar (sekitar 1,1 GB, sedangkan GitHub membatasi satu file di repositori maksimal 100 MB). Berkas itu kami kompres menjadi `random_forest_final.zip` (sekitar 281 MB) dan diletakkan di halaman Releases repositori ini (rilis `model-v1`):

<https://github.com/JoyMarthinAruan/glysense-project/releases/tag/model-v1>

Unduh `random_forest_final.zip`, lalu ekstrak ke `glysense_backend/artifacts/` supaya `random_forest_final.joblib` berada di folder itu. Dari folder utama proyek:

```bash
# Windows (PowerShell)
Expand-Archive random_forest_final.zip -DestinationPath glysense_backend\artifacts

# Linux/macOS
unzip random_forest_final.zip -d glysense_backend/artifacts/
```

Berkas lainnya sudah ikut saat `git clone`.

| Berkas | Fungsi | Asal |
|---|---|---|
| `random_forest_final.joblib` | Model dasar Random Forest | Ekstrak dari `random_forest_final.zip` di Releases |
| `xgboost_final.joblib` | Model dasar XGBoost | Sudah ada di git |
| `meta_logistic_regression.joblib` | Meta-learner untuk stacking | Sudah ada di git |
| `feature_names.joblib` | Urutan 21 fitur masukan | Sudah ada di git |
| `prediabetes_threshold.txt` | Ambang keputusan untuk kelas prediabetes (0,39) | Sudah ada di git |

Pastikan berkas yang diunduh utuh dengan memeriksa ukuran dan hash SHA-256-nya.

| Berkas | Ukuran | SHA-256 |
|---|---|---|
| `random_forest_final.zip` | 295.044.562 byte | `27524E75397FC7BA16967CF295E2FD9187C29D39C6D62F1BEE699F31622B0C3E` |
| `random_forest_final.joblib` (setelah diekstrak) | 1.100.137.697 byte | `67A0A08C587677E5E198BC0B39CFFA7CA1BCFE800462833648B53B14C2AF2F77` |

```bash
# Windows (PowerShell)
Get-FileHash random_forest_final.zip -Algorithm SHA256
Get-FileHash glysense_backend\artifacts\random_forest_final.joblib -Algorithm SHA256

# Linux/macOS
sha256sum random_forest_final.zip
sha256sum glysense_backend/artifacts/random_forest_final.joblib
```

Kalau berkas ini tidak ada atau hash-nya berbeda, API gagal dimuat atau memberi hasil yang salah.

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

Alamat backend dipilih lewat opsi `--dart-define=PAKAI_SERVER=...` saat `flutter run` atau `flutter build`; nilainya dibaca di `lib/services/api_service.dart`:

- `false` (bawaan, tanpa opsi): backend lokal. Emulator Android memakai `http://10.0.2.2:8000`, web dan desktop memakai `http://127.0.0.1:8000`.
- `true`: server kampus di alamat `_serverUrl` (`http://172.22.44.30:8000`). Server hanya bisa dijangkau dari jaringan kampus (Wi-Fi atau VPN).

| Tujuan | Langkah |
|---|---|
| Emulator Android, backend lokal | Nyalakan emulator, lalu `flutter run -d emulator-5554` (tambahkan `--release` untuk versi rilis) |
| Web (Chrome), backend lokal | `flutter run -d chrome --web-port 5000` |
| HP Android asli di Wi-Fi yang sama dengan laptop | Jalankan backend dengan `uvicorn main:app --host 0.0.0.0 --port 8000`, ubah `_serverUrl` menjadi `http://IP-LAPTOP:8000`, lalu `flutter run --dart-define=PAKAI_SERVER=true` |
| Server kampus | `flutter run --dart-define=PAKAI_SERVER=true` (perangkat harus tersambung ke jaringan kampus) |
| APK rilis | `flutter build apk --release` (backend lokal) atau `flutter build apk --release --dart-define=PAKAI_SERVER=true` (server kampus); hasilnya di `build/app/outputs/flutter-apk/app-release.apk` |

Aplikasi memakai HTTP, belum HTTPS. Izin internet dan izin HTTP (`usesCleartextTraffic`) diatur di `android/app/src/main/AndroidManifest.xml`. Kalau alamat server berubah, ubah `_serverUrl` di `lib/services/api_service.dart`.

## Tes

```bash
cd glysense_backend
pip install -r requirements-dev.txt
python -m pytest -q
```

Tes API butuh model yang sudah terpasang di `artifacts/`.

## Mereproduksi eksperimen

Semua eksperimen ada di `glysense_backend/notebooks/`. Notebook 01 sampai 16, 18, dan 09b sudah berisi output, jadi hasilnya bisa langsung dibaca di GitHub tanpa dijalankan ulang. Notebook 17 sengaja disimpan tanpa output karena hanya boleh dijalankan satu kali; hasilnya ada di `glysense_backend/hasil_eksperimen/17_uji_final/`.

Datanya dataset Diabetes Health Indicators (BRFSS 2015, berkas `diabetes_012_health_indicators_BRFSS2015.csv`, 253.680 baris, 3 kelas). Unduh dari Kaggle dan taruh di `glysense_backend/data/`. Notebook 02 membagi data dengan `random_state=2026`, stratifikasi, 80% untuk latih dan 20% untuk uji (`train_final.csv` dan `test_final_locked.csv`).

| Notebook | Isi |
|---|---|
| 01 sampai 03 | Pemeriksaan data, pembagian data, bobot kelas |
| 04 sampai 06 | Random Forest, XGBoost, dan perbandingan awal |
| 07, 08 | Penyetelan hiperparameter dengan Random Search |
| 09 | Analisis SHAP untuk probabilitas prediabetes |
| 09b | Analisis SHAP untuk kelas diabetes dan prediabetes pada stacking |
| 10 | Pelatihan stacking (Hybrid) |
| 11 sampai 13 | Validasi silang, penyetelan ambang, perbandingan kalibrasi |
| 14 | Analisis data (korelasi, duplikat, pola yang berkonflik) |
| 15, 15a | Eksperimen utama skenario A (tanpa CSL) dan B (dengan CSL), serta penyetelan skenario A |
| 16 | Aturan keputusan (argmax, ambang, alpha) dan kalibrasi |
| 17 | Uji final satu kali pada `test_final_locked.csv` (sudah dijalankan; hasil di `hasil_eksperimen/17_uji_final/`) |
| 18 | Analisis pelengkap: presisi per kelas, ROC-AUC, PR-AUC, Log Loss, dan Brier |

`test_final_locked.csv` tidak kami pakai di tahap mana pun sebelum notebook 17. Sebelum uji final, ambang dan hiperparameter dikunci di `glysense_backend/konfigurasi_terkunci.json` (SHA-256 `0776d3423403977624886192c0ee2d3717a07a08b3b3d6b69ed42d4fe85418d4`, commit `bb10c33`). Notebook 17 membuat berkas kunci begitu data uji terbaca, lalu menolak dijalankan untuk kedua kalinya, dan sudah dijalankan satu kali. Notebook 02 juga jangan dijalankan lagi di folder yang pembagian finalnya sudah ada.

Notebook 15 menyimpan checkpoint tiap lipatan, jadi bisa dilanjutkan kalau terhenti. Notebook 15a butuh sekitar 25 menit di server 4 inti.

## Hasil dan keterbatasan

Ini hasil validasi silang 5 lipatan (seed 42) pada data latih, untuk konfigurasi kandidat Hybrid berbobot dengan CSL dan ambang berdasarkan G-Mean. Hasil uji final pada data uji (satu kali pelaksanaan, dengan selang kepercayaan bootstrap 95%) ada di `glysense_backend/hasil_eksperimen/17_uji_final/`.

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
- Analisis SHAP menunjukkan faktor yang paling memengaruhi prediksi model adalah kesehatan umum, tekanan darah tinggi, BMI, usia, dan kolesterol tinggi. Fitur gaya hidup seperti aktivitas fisik, konsumsi buah dan sayur, serta merokok berkontribusi kecil. Ini pola yang dipelajari model, bukan hubungan sebab-akibat.
- Datanya survei BRFSS 2015 dari Amerika Serikat dan berupa laporan responden sendiri, jadi hasilnya belum tentu berlaku untuk populasi lain.
