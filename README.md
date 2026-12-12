# Sistem Monitoring Mahasiswa Teknik Informatika UHO

Prototipe penelitian Kelompok 4 Data Science, **bukan layanan resmi UHO**. Website full-stack tanpa Lovable: Python/FastAPI, SQLite, HTML/Jinja2, CSS, JavaScript dan SVG. Semua aset UI lokal, tidak memakai CDN. Logo terbaru dari pengguna. Tema biru-putih, ikon navigasi, banner, gradasi, aksen emas dan card responsif. Font Poppins jika terpasang di perangkat; fallback Segoe UI/Arial.

## Repository GitHub — V4

**Sebelum menjalankan instalasi baru dari repository:** salin dua CSV simulasi asli ke folder `data/` (lihat [data/README.md](data/README.md)). CSV, database, file akun, kunci sesi dan model asli tidak disertakan dalam paket repository. Gunakan repository **Private**. Jangan mengunggah data lokal, password, atau file akun. Lihat [Panduan GitHub](PANDUAN_GITHUB.md) untuk langkah unggah, clone, kolaborasi dan update.

GitHub menyimpan source code; GitHub Pages tidak menjalankan backend FastAPI/SQLite. Untuk demonstrasi online, jalankan aplikasi pada komputer yang dipercaya dan gunakan akses terbatas. Jangan memakai data akademik aktual atau menjadikan prototipe sebagai layanan resmi.

## Jalankan di Windows (VS Code)

**Cara cepat:** setelah menginstal Python dan mengekstrak ZIP, klik dua kali `JALANKAN_WINDOWS.bat`. Setelah server aktif, buka alamat lokal dan file akun sebagaimana di bawah. Cara manual melalui terminal:

1. Ekstrak ZIP. Buka folder `monitoring-ti-uho` di VS Code (File → Open Folder).
2. Instal Python 3.11–3.13 jika belum ada; centang Add Python to PATH. Buka Terminal → New Terminal. Pastikan terminal berada di folder yang memuat `app.py`.
3. Jalankan:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

4. Buka http://127.0.0.1:8000 pada browser. Jangan membuka file HTML langsung.
5. Saat pertama berjalan, database SQLite dibuat dari kedua CSV (874 baris) dan **tiga akun demo lokal** dibuat secara otomatis. Buka file `instance/AKUN_DEMO.txt` di VS Code: terdapat ID dan sandi acak Dosen (`DOSEN-DEMO`) serta NIM dan sandi Mahasiswa yang menjadi bimbingannya. Akun Admin (`ADMIN-DEMO`) dan sandinya disimpan terpisah di `instance/AKUN_ADMIN.txt`. Pilih peran yang tepat di halaman login. Jaga kerahasiaan file akun tersebut. Jangan memasukkan sandi asli kampus.
6. Hentikan server dengan Ctrl+C. Data catatan, akun dan status pendampingan tetap tersimpan.

Linux/macOS: `python3 -m venv .venv`, `.venv/bin/python -m pip install -r requirements.txt`, `.venv/bin/python app.py`.

Internet hanya diperlukan untuk menginstal dependensi; website dan model JSON bekerja lokal. Jika port 8000 sedang digunakan: `.\.venv\Scripts\python.exe -m uvicorn app:app --host 127.0.0.1 --port 8001`.

## Upgrade dari versi dua portal (tanpa kehilangan data)

1. Hentikan server lama (Ctrl+C). Cadangkan seluruh folder project lama, terutama `instance/` (database, akun, kunci sesi dan catatan).
2. Ekstrak ZIP versi Admin. Salin file source dari folder `monitoring-ti-uho` baru ke folder project lama dan timpa file source yang sama. Salin juga `templates/admin.html` dan `tests/test_admin.py`. Jangan hapus folder `instance/`, `.venv/`, atau `model/original_model.json` jika sudah ada.
3. Jalankan kembali `JALANKAN_WINDOWS.bat` atau `app.py`. Database yang sudah berisi mahasiswa tidak diinisialisasi ulang; akun Admin dibuat otomatis jika belum ada.
4. Buka `instance/AKUN_ADMIN.txt`, gunakan pilihan Admin di halaman login dan ID `ADMIN-DEMO` beserta sandi acak dari file tersebut. Jika akun admin telah ada, sandinya tidak direset. Bila lupa, reset secara lokal dengan `manage.py admin --login ADMIN-DEMO`.

Alternatif: ekstrak ZIP ke folder baru dan jalankan sebagai instalasi baru (database kosong akan diisi ulang dari CSV, tidak membawa riwayat lama).

## Akun tambahan / pemulihan sandi

Tidak ada pendaftaran publik. Hanya pengelola komputer lokal dapat membuat atau mereset akun. NIP/NIDN asli tidak ada di dataset; ID dosen demo/ID buatan pengelola bukan NIP resmi. Gunakan nama `Dosen_PA` persis seperti CSV.

```powershell
.\.venv\Scripts\python.exe manage.py list
.\.venv\Scripts\python.exe manage.py admin --login ADMIN-DEMO
.\.venv\Scripts\python.exe manage.py dosen "Nama Dosen PA persis" --login DOSEN-02
.\.venv\Scripts\python.exe manage.py mahasiswa E1E125001
```

Masukkan sandi baru atau biarkan kosong agar dibuat otomatis. Perintah sama untuk reset sandi. ID akun lain belum disediakan otomatis demi menghindari sandi bersama.

## Penggunaan

**Admin:** dashboard seluruh mahasiswa dan dosen PA, daftar dosen dengan jumlah mahasiswa, risiko dan status akun portal, daftar seluruh mahasiswa dengan filter dosen/angkatan/kelas/prediksi, grafik monitoring semester, detail akademik, hasil prediksi, seluruh peringatan dini, rekap status dan jumlah catatan bimbingan per PA, laporan CSV, serta pengaturan sandi. Data CSV awal berisi 874 mahasiswa, 20 nama PA berbeda, dan 338 mahasiswa tanpa PA. Admin bersifat baca-saja untuk nilai akademik dan isi bimbingan, dengan hak menjalankan prediksi; pembuatan/reset akun dilakukan melalui `manage.py`. Admin dapat menjalankan prediksi massal seluruh mahasiswa yang memenuhi syarat, tetapi tidak mengubah status peringatan dosen dan tidak membaca isi catatan bimbingan, termasuk catatan yang dibagikan. Mahasiswa berisiko tanpa PA terlihat lewat filter khusus, bukan dikirim ke dosen sembarang. Daftar dosen berasal dari CSV, belum berarti setiap dosen mempunyai akun login. Admin dapat memantau semua dosen tanpa harus login satu per satu.


**Dosen:** dashboard, mahasiswa bimbingan (pencarian, filter, pagination, urutan IPK, ekspor CSV), monitoring semester, detail mahasiswa dengan tab, prediksi massal/individu, peringatan dini, tindak lanjut, bimbingan, notifikasi, laporan, pengaturan kata sandi dan panduan. Dosen hanya mengakses mahasiswa dengan `Dosen_PA` yang sama. Mahasiswa tanpa dosen PA tetap tersimpan tetapi tidak muncul pada akun dosen yang tidak berhak. Untuk laporan, klik Siapkan cetak, lalu Cetak semua hasil filter; ekspor CSV mencakup seluruh hasil filter, bukan hanya halaman tabel.

**Mahasiswa:** dashboard akademik pribadi, profil, perkembangan IPS/IPK/SKS, riwayat nilai, prediksi pribadi, bimbingan yang dibagikan oleh dosen, notifikasi, pengaturan akun. Catatan internal dosen tidak terlihat oleh mahasiswa.

**Peringatan dini:** risiko >= 0,5 memicu peringatan kepada PA, tidak duplikat untuk mahasiswa/model yang sama. Peringatan dihitung dari model, bukan dari label historis. Status pendampingan terpisah dari probabilitas risiko; penyelesaian bimbingan tidak berarti risiko hilang. Klik Tindak lanjut untuk menulis rekomendasi dan jadwal; centang Bagikan jika ingin terlihat mahasiswa. Peringatan/notifikasi berada di dalam website, bukan email/WhatsApp/push.

## Data dan model: penting untuk presentasi penelitian

- CSV pengguna 2018–2024 (671 data) dan 2025–2026 (203 data), total 874. Label historis 536 LULUS, 135 TIDAK, 203 tanpa label. Data simulasi, bukan bukti kelulusan aktual. Nilai kosong tetap NULL, bukan 0. Mata kuliah yang tersedia 8, nilai numerik 0–100. Target SKS 144 hanya ilustrasi, perlu verifikasi kurikulum.
- Notebook penelitian menggunakan dua Excel berbeda, bukan CSV ini. Model final notebook Logistic Regression dengan sepuluh fitur termasuk `jml_mk_mengulang`. Artefak `model_sem4_prototipe.joblib` tidak disertakan dalam upload; CSV tidak memiliki fitur jumlah MK mengulang. Tidak boleh diisi nol atau angka perkiraan.
- Agar aplikasi dapat didemonstrasikan, **model demo CSV terpisah** dilatih ulang dengan sembilan fitur tersedia (empat IPS, IPK4, SKS4, nilai Algoritma/Pemrograman, TI, AI). Median, RobustScaler, Logistic Regression C=0,1 dengan class_weight balanced, kalibrasi sigmoid temporal. Training hanya angkatan 2018–2021 yang memiliki IPS4/IPK4/SKS4, evaluasi holdout 2022 dan 2023–2024. Model demo bukan replikasi hasil penelitian, tidak boleh memakai metrik notebook sebagai metriknya. Prediksi demo hanya untuk angkatan setelah 2021 dengan status semester 4 dan IPS4/IPK4/SKS4 tersedia; 2022–24 bersifat retrospektif. Data 2025–26 belum memenuhi syarat. `model/demo_model.json` berisi parameter model nyata yang digunakan oleh backend Python, termasuk evaluasi terpisah untuk dokumentasi internal. Metrik teknis tidak ditampilkan pada dashboard.
- Hasil evaluasi demo (bukan final penelitian) 2022 n=148: AP 0,4980; ROC-AUC 0,7525; accuracy 0,7973; recall 0,3333. 2023–2024 n=157: AP 0,5474; ROC-AUC 0,7389; accuracy 0,8408; recall 0,4516. Recall relatif rendah: tidak cocok sebagai satu-satunya dasar keputusan pendampingan. Tidak ada klaim efektivitas nyata.

### Reproduksi model demo (opsional)

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-model.txt
.\.venv\Scripts\python.exe train_model.py
```

Jalankan prediksi ulang setelah model berubah; prediksi lama yang berbeda hash disembunyikan. 

### Hubungkan model asli penelitian (opsional, belum dapat diuji pada artefak asli)

Unduh `model_sem4_prototipe.joblib` dari hasil eksekusi notebook (tahap 16). Gunakan artefak tepercaya milik sendiri; joblib dapat menjalankan kode ketika dibuka. Sesuaikan versi scikit-learn dengan `requirements_model.txt` hasil Colab. Hentikan server, lalu konversi:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-model.txt
.\.venv\Scripts\python.exe export_original.py "C:\path\model_sem4_prototipe.joblib" --trust-local-joblib
```

Skrip memvalidasi jenis pipeline, urutan fitur, label kelas dan kesesuaian probabilitas dengan pipeline asli pada probe. Jika berhasil akan menghasilkan `model/original_model.json`, yang otomatis diprioritaskan backend. Jalankan ulang server; prediksi demo lama disembunyikan. Pada detail mahasiswa → tab Prediksi, dosen mengisi jumlah MK mengulang hanya berdasarkan catatan terverifikasi, kemudian jalankan prediksi ulang. Jangan mengisi asal untuk sekadar mendapatkan hasil. Model asli tetap model simulasi, bukan model tervalidasi dunia nyata. Untuk kembali ke demo, pindahkan `model/original_model.json` keluar folder dan mulai ulang.

## Struktur file

```
app.py                 Routing, autentikasi, hak akses, halaman & tindakan
 db.py                 SQLite, seed CSV, penyimpanan dan akun
 model_runtime.py      Inferensi numerik & validasi model
 train_model.py        Pelatihan demonstrasi yang dapat direproduksi
 export_original.py    Konverter model final notebook
 manage.py             Pengelolaan akun lokal
 templates/            HTML/Jinja2 (login, layout, halaman dan komponen)
 static/               CSS, JavaScript, logo WebP
 data/                 Kedua CSV asli
 model/                Parameter JSON demo
 tests/                Uji integrasi backend
 instance/             Dibuat otomatis saat dijalankan (database/akun/sesi)
```

## Pengujian dan batasan

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-test.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Backend diuji dengan TestClient: login tiga peran, semua halaman, penolakan akses silang, CSRF, ekspor, prediksi, peringatan dan berbagi catatan. JavaScript diperiksa sintaks; tampilan HTML dari backend dirender di Chromium dan pemilihan peran, tombol lihat sandi, tab detail, serta navigasi mobile diuji tanpa error JavaScript. Akses URL localhost langsung dari browser diblokir lingkungan pengujian, sehingga pengujian browser menggunakan HTML hasil TestClient dan aset inline, bukan navigasi end-to-end melalui server. Framework yang dipakai FastAPI (Flask tidak tersedia di lingkungan pengujian); keduanya Python dan mendukung template HTML. Grafik dibuat SVG/JavaScript lokal, bukan Chart.js. Aplikasi ini tidak memiliki deployment publik, SSO, email reset otomatis, pengelolaan akun lewat web, impor CSV melalui UI, sinkronisasi sistem kampus, audit keamanan produksi, atau pengelolaan nilai akademik bebas. Dua CSV dimuat otomatis hanya saat database pertama dibuat; perubahan dataset harus melalui proses pengelola, tidak otomatis masuk ke database lama. Untuk mengulang demo dari awal, hentikan server, **backup** lalu pindahkan folder `instance` (catatan/sandi akan hilang dari database aktif); server membuat ulang akun dan data dari CSV. Jangan lakukan untuk data asli.

Gunakan hanya di localhost dan jangan unggah ZIP/CSV ke hosting publik. Untuk produksi perlu persetujuan kampus, validasi data dan model, HTTPS, pembatasan percobaan login, kebijakan akun, pengelolaan data akademik terverifikasi, audit keamanan, backup dan uji penerimaan pengguna.

## V3 — Prediksi program studi dan prioritas pendampingan

- Login Admin → Dashboard atau Prediksi Kelulusan → **Prediksi seluruh mahasiswa**. Tombol mencakup seluruh database, termasuk mahasiswa tanpa PA, bukan sekadar hasil filter. Konfirmasi sebelum menjalankan. Data yang tidak memenuhi syarat dilewati. Admin juga dapat menjalankan prediksi individu dari tab Prediksi di halaman detail.
- Dashboard dan Dosen PA menampilkan dosen dengan jumlah mahasiswa berisiko terbanyak, dengan peringkat seri untuk jumlah sama, cakupan prediksi dan persentase risiko di antara mahasiswa yang sudah diprediksi. Klik Lihat mahasiswa untuk menyaring daftar berisiko per dosen. Tidak ada peringkat untuk dosen tanpa kasus berisiko. Ini indikator kebutuhan pendampingan, bukan evaluasi kualitas dosen.
- Ringkasan persentase tepat waktu dan berisiko menggunakan penyebut jumlah hasil prediksi valid, bukan seluruh mahasiswa. Cakupan menggunakan jumlah seluruh mahasiswa. Tabel per angkatan menunjukkan jumlah belum diprediksi. Bukan angka kelulusan aktual.
- Peringatan dini otomatis dibuat untuk PA terkait; mahasiswa tanpa PA dicatat terpisah. Prediksi ulang tidak menggandakan peringatan. Hak mengubah nilai, menulis catatan, dan mengubah status pendampingan tidak ditambahkan untuk admin.
- Pembaruan V2 → V3 tidak memerlukan reset database. Cadangkan folder instance, salin source V3, pertahankan model/original_model.json jika sudah ada, kemudian restart.

Pengujian V3: `python -m unittest discover -s tests -v` (setelah memasang requirements-test.txt) lulus tiga suite/metode pengujian, termasuk prediksi admin lintas PA, CSRF, pengurutan risiko, penyebut persentase, penghindaran duplikasi peringatan, dan migrasi V2. Pada CSV awal, model demo menghasilkan 305 prediksi valid (263 tepat waktu, 42 berisiko), 569 tidak diprediksi; 2025–2026 belum memenuhi syarat. Angka dapat berubah jika data/model berubah. Tampilan V3 belum diuji langsung secara end-to-end di browser.

## V4 — Animasi dan interaksi UI

Pembaruan tampilan di atas V3, tanpa perubahan backend, dataset, model, akun, hak akses, atau skema SQLite.

- Transisi masuk halaman, card yang tampil bertahap ketika terlihat, angka statistik yang bergerak ke nilai aktual.
- Gradasi banner dan ilustrasi bergerak lembut dalam durasi terbatas; hover pada menu, tombol, card, serta efek tekan.
- Grafik garis digambar bertahap, grafik batang tumbuh, progress bar terisi, diagram lingkaran muncul halus. Tooltip nilai mendukung mouse, fokus keyboard, dan sentuhan.
- Animasi perpindahan tab, dialog, dropdown profil, sidebar, dan penanda notifikasi.
- Indikator pemrosesan login, prediksi, dan formulir POST lain tanpa persentase progres palsu; mencegah pengiriman ganda pada halaman yang sama.
- Tombol **Animasi aktif/mati** pada navbar dan halaman login. Preferensi tersimpan di browser melalui localStorage bila tersedia; pengaturan perangkat `prefers-reduced-motion` diprioritaskan. Animasi tidak aktif saat mencetak.

File baru: `static/motion.css`, `static/motion.js`. `static/app.js` dan `templates/base.html` diperbarui. Tidak ada library atau CDN tambahan.

**Upgrade dari V3:** hentikan server, buat cadangan `instance`, ekstrak paket V4 lalu salin isi folder project ke folder lama. Pertahankan `instance/`, `.venv/`, dan model asli lokal jika ada. Jalankan kembali dengan `JALANKAN_WINDOWS.bat`; tekan Ctrl+F5 bila browser masih menampilkan CSS/JS lama. Tidak perlu mengulang training atau mereset database.

**Pengujian:** 3 tes regresi backend V3 lulus; `node --check` untuk kedua JS lulus. Pemeriksaan Chromium pada HTML hasil backend (aset lokal di-inline khusus pengujian) lulus untuk pilihan role, sakelar animasi, counter, tooltip keyboard, reduced motion, dan sidebar mobile. Navigasi localhost langsung dibatasi oleh lingkungan pengujian; pengujian penuh pada laptop tetap disarankan.
