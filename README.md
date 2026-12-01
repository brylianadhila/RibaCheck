# RibaCheck

Website edukasi dan identifikasi awal karakteristik transaksi pinjaman online berdasarkan proposal **“Analisis Praktik Riba dalam Pinjaman Online Berlandaskan QS. Al-Baqarah Ayat 278–279”**. Dibangun menggunakan Python Flask.

## Menjalankan di komputer

1. Instal Python 3.10 atau lebih baru.
2. Buka terminal di folder proyek.
3. Buat virtual environment (opsional tetapi disarankan):
   - Windows: `py -m venv .venv` lalu `.venv\Scripts\activate`
   - macOS/Linux: `python3 -m venv .venv` lalu `source .venv/bin/activate`
4. Instal dependensi: `pip install -r requirements.txt`
5. Jalankan: `python app.py`
6. Buka `http://127.0.0.1:5000`.

## Dasar isi dan aturan pemeriksaan

Isi halaman Landasan Syariah, Edukasi, Panduan, Tentang, formulir, dan hasil diselaraskan dengan proposal. Rujukan pokoknya meliputi QS. Al-Baqarah ayat 278–279, hadis riwayat Muslim No. 1598, konsep qardh, riba qardh dan riba nasi'ah, prinsip keadilan, serta fatwa DSN-MUI yang dibahas dalam proposal.

Aturan pemeriksaan awal:
- Bunga atau tambahan yang disyaratkan sebagai keuntungan pemberi pinjaman dalam akad qardh ditandai sebagai indikasi kuat riba.
- Biaya administrasi diperiksa berdasarkan kebutuhan administrasi yang nyata, kewajaran, transparansi, dan kesesuaiannya dengan akad.
- Biaya layanan diperiksa berdasarkan jasa yang benar-benar diberikan, imbalan jasa/ujrah, kewajaran, transparansi, dan kesesuaian akad.
- Denda diperiksa berdasarkan kondisi peminjam, penerima denda, dan tujuan penggunaannya. Ta'zir bagi nasabah mampu yang sengaja menunda harus dibedakan dari keadaan tidak mampu dan dana sanksi diperuntukkan sebagai dana sosial.
- Ta'widh harus berkaitan dengan kerugian nyata; bukan tambahan keuntungan yang dihitung berdasarkan lamanya keterlambatan.
- Selisih total pembayaran dengan pokok pinjaman adalah indikator untuk diuraikan, bukan bukti tunggal riba.

Regulasi hukum positif yang ditampilkan sebagai konteks meliputi UU Nomor 4 Tahun 2023, POJK Nomor 40 Tahun 2024, SEOJK Nomor 19/SEOJK.06/2023, UU Nomor 8 Tahun 1999, dan POJK Nomor 22 Tahun 2023. Kepatuhan terhadap regulasi OJK tidak otomatis membuktikan kesesuaian syariah.

## Publikasi internet dengan Render

1. Buat akun GitHub dan Render.
2. Unggah seluruh isi folder proyek ini ke repository GitHub baru.
3. Di Render pilih **New +** → **Blueprint** dan hubungkan repository tersebut.
4. Render akan membaca `render.yaml`; tinjau lalu pilih deploy.
5. Setelah proses selesai, Render memberikan alamat publik `https://...onrender.com`.

Alternatif: pilih **New + → Web Service**, hubungkan repository, gunakan:
- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn app:app`

Tambahkan environment variable:
- `SECRET_KEY`: string acak yang panjang dan rahasia.
- `COOKIE_SECURE`: `true`.

## Catatan sebelum publikasi

- Uji seluruh skenario formulir dan hasil pada staging.
- Verifikasi redaksi ayat, hadis, nomor fatwa, dan regulasi dari sumber resmi sebelum publikasi.
- Minta telaah ahli fikih muamalah/DSN-MUI terhadap aturan analisis sebelum dipakai publik.
- Hasil website adalah identifikasi awal, bukan fatwa atau penetapan halal/haram.
- Sistem tidak memverifikasi kontrak, bukti biaya, atau aliran dana secara otomatis.
- Jangan meminta atau menyimpan NIK, OTP, kata sandi, nomor rekening, maupun data pribadi sensitif.
- Hasil hanya berlaku pada informasi transaksi yang dimasukkan pengguna, bukan penilaian menyeluruh terhadap platform.
- Untuk penggunaan publik berskala luas, tambahkan kebijakan privasi, mekanisme pelaporan kesalahan, logging yang aman, pembatasan request, dan audit keamanan.

## Arsitektur

- `app.py`: routing Flask, validasi input, rendering halaman.
- `analyzer.py`: perhitungan dan pemeriksaan berbasis aturan.
- `templates/`: halaman HTML.
- `static/style.css`: desain responsif.
