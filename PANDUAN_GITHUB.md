# Panduan GitHub — Sistem Monitoring Mahasiswa Teknik Informatika UHO V4

## 1. Persiapan

- Buat akun di https://github.com/ dan instal Git for Windows dari https://git-scm.com/download/win.
- Ekstrak paket GitHub-ready ke folder baru (jangan menimpa folder V4 yang sudah memiliki database). Buka folder `monitoring-ti-uho` di VS Code. Pastikan `app.py`, `.gitignore`, dan `README.md` terlihat di root.
- Dua CSV tidak disertakan dalam paket repository. Simpan salinan asli dari V4 secara lokal. Jika ingin menguji aplikasi, salin kedua CSV ke `data/` sebelum menjalankan server atau tes. Jangan memulai server dengan folder data kosong.

## 2. Buat repository private

Buka https://github.com/new. Pilih owner akunmu, nama `sistem-monitoring-mahasiswa-ti-uho`, deskripsi `Prototipe monitoring akademik, prediksi kelulusan dan peringatan dini Teknik Informatika UHO - Kelompok 4 Data Science`, visibility **Private**. Jangan centang inisialisasi README, .gitignore atau license (sudah ada README dan .gitignore lokal; lisensi belum ditentukan). Klik Create repository. Salin URL HTTPS yang diberikan GitHub.

## 3. Unggah dari terminal VS Code (PowerShell)

```powershell
git --version
git config --global user.name "Nama Kamu"
git config --global user.email "EMAIL_GITHUB_KAMU"
git init
git add .
git status
git diff --cached --name-only
```

Periksa daftar file sebelum commit. `instance/`, `.venv/`, `data/*.csv`, `.env`, `AKUN_*.txt`, database, model asli dan private key tidak boleh ada di daftar staged. Jika ada file sensitif, hentikan dan keluarkan dari staging (`git restore --staged -- <path>` pada repo yang sudah memiliki commit, atau `git rm --cached -- <path>` pada commit pertama); perbaiki `.gitignore`. Jangan memasukkan kredensial ke Git. `.gitignore` tidak menghapus file yang sudah terlanjur dilacak.

```powershell
git commit -m "Initial commit: Sistem Monitoring Mahasiswa TI UHO V4"
git branch -M main
git remote add origin https://github.com/USERNAME/sistem-monitoring-mahasiswa-ti-uho.git
git push -u origin main
```

Ganti `USERNAME` dengan username GitHub milikmu (atau salin URL HTTPS sebenarnya). Jika diminta, login/otorisasi melalui browser Git Credential Manager. Jangan gunakan password akun GitHub sebagai password Git HTTPS; jangan tempel token ke URL atau chat. Jika `origin` sudah ada, cek `git remote -v` sebelum mengubah apa pun. Jika repository remote sudah berisi commit, jangan force push; gunakan repo kosong baru atau clone dan gabungkan perubahan dengan aman.

Refresh repository GitHub, pastikan README tampil dan source code tersedia. Ini **bukan** link website yang berjalan.

## 4. Undang anggota kelompok

Repository → Settings → Collaborators (atau Manage access) → Add people. Undang username GitHub masing-masing; mereka perlu menerima undangan. Jangan bagikan password admin/akun demo atau password GitHub. Repository private tetap memerlukan kepercayaan kepada kolaborator yang diberi akses.

## 5. Clone dan jalankan

```powershell
git clone https://github.com/USERNAME/sistem-monitoring-mahasiswa-ti-uho.git
cd sistem-monitoring-mahasiswa-ti-uho
```

Salin kedua CSV ke `data/` melalui File Explorer (gunakan data simulasi yang disetujui). Lalu jalankan `JALANKAN_WINDOWS.bat` atau:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Buka http://127.0.0.1:8000. Akun demo lokal dibuat otomatis, password berbeda pada setiap instalasi: `instance/AKUN_ADMIN.txt` (ADMIN-DEMO), `instance/AKUN_DEMO.txt` (DOSEN-DEMO dan NIM mahasiswa). Database setiap clone berdiri sendiri; GitHub tidak menyinkronkan database atau hasil prediksi. Lihat README utama untuk penggunaan dan keterbatasan model demo.

## 6. Update source code

Simpan perubahan, cek `git status`, kemudian `git add` file yang memang ingin dibagikan, periksa `git diff --cached`, `git commit -m "Deskripsi perubahan"`, dan `git push`. Ambil update sebelum mengedit dengan `git pull --ff-only`. Jika ada konflik atau branch berbeda, jangan paksa overwrite; selesaikan konflik dulu. Backup folder `instance/` sebelum update.

## 7. Langkah menuju website online

GitHub Pages hanya menyajikan file statis; FastAPI, SQLite, login dan prediksi memerlukan server Python. Untuk demonstrasi sementara, jalankan website di laptop lalu gunakan Cloudflare Tunnel dengan pembatasan akses yang sesuai. Untuk layanan permanen, gunakan hosting Python dan penyimpanan persisten, lakukan audit keamanan dan persetujuan penggunaan data terlebih dahulu. Prototipe tidak terhubung ke sistem resmi UHO.

Referensi resmi:
- https://docs.github.com/en/migrations/importing-source-code/using-the-command-line-to-import-source-code/adding-locally-hosted-code-to-github
- https://docs.github.com/en/pages/getting-started-with-github-pages/creating-a-github-pages-site
