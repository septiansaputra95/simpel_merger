# SIMPEL MERGER — UPDATE 06

## Aplikasi
**SIMPEL MERGER**

## Tujuan

Melanjutkan pengembangan aplikasi SIMPEL MERGER berdasarkan seluruh instruksi dan aturan sebelumnya, khususnya `05-merged.md`.

Update ini berfokus pada:
1. Membuat file utama aplikasi `simpel_merger.py`.
2. Mengubah aplikasi Python menjadi executable Windows (`simpel_merger.exe`).
3. Menggunakan aset `logo.jpeg` sebagai logo dan ikon aplikasi SIMPEL MERGER.

**PENTING:**
- Jangan membuat ulang seluruh aplikasi jika tidak diperlukan.
- Periksa struktur project dan kode yang sudah ada terlebih dahulu.
- Pertahankan seluruh fungsi merger PDF yang sudah berjalan.
- Jangan menghapus file atau folder apa pun.
- Jangan mengubah atau menimpa file sumber PDF maupun gambar.
- Jangan mengubah aturan merger yang sudah ditetapkan pada instruksi sebelumnya.
- Implementasikan perubahan seminimal mungkin.

---

## 1. File Utama Aplikasi Python

Pastikan aplikasi memiliki file utama:

`simpel_merger.py`

Ketentuan:

1. File `simpel_merger.py` menjadi entry point utama aplikasi.
2. Seluruh proses merger PDF harus dijalankan melalui file tersebut.
3. Pertahankan seluruh logika dan fungsi merger yang sudah dikembangkan sebelumnya.
4. Jangan membuat ulang fungsi yang sebenarnya sudah tersedia.
5. Pastikan seluruh dependency dan library yang digunakan teridentifikasi.
6. Pastikan aplikasi dapat dijalankan menggunakan Python tanpa harus melalui executable.

Perintah menjalankan aplikasi:

```bash
python simpel_merger.py
```

---

## 2. Membuat Executable Windows

Aplikasi harus dapat dikonversi menjadi file executable Windows dengan nama:

`simpel_merger.exe`

Gunakan **PyInstaller** sebagai tool untuk melakukan packaging aplikasi Python.

Ketentuan:

1. Gunakan file `simpel_merger.py` sebagai entry point.
2. Gunakan mode `--onefile` agar hasil packaging berupa satu file executable utama.
3. Pastikan seluruh dependency yang diperlukan ikut disertakan.
4. Pastikan aplikasi dapat berjalan pada Windows tanpa mengharuskan pengguna menginstal Python secara terpisah.
5. Pertahankan kemampuan membaca folder pasien secara dinamis.
6. Pastikan aplikasi dapat membaca dan memproses file PDF serta gambar JPG, JPEG, dan PNG.
7. Jangan menggunakan konfigurasi `--windowed` atau `--noconsole` jika aplikasi masih membutuhkan terminal untuk menampilkan logging dan informasi proses.
8. Pastikan proses merger tetap berjalan sesuai aturan sebelumnya.

Contoh perintah build:

```bash
pyinstaller --onefile --name SIMPEL_MERGER simpel_merger.py
```

Hasil executable diharapkan berada di:

```text
dist/
└── SIMPEL_MERGER.exe
```

**Catatan:** Build executable Windows harus dilakukan pada lingkungan Windows untuk memastikan kompatibilitas platform. Jangan mengasumsikan executable hasil build Linux dapat dijalankan langsung di Windows.

---

## 3. Menggunakan Asset logo.jpeg

Gunakan file aset:

`logo.jpeg`

File tersebut merupakan logo resmi aplikasi SIMPEL MERGER.

Ketentuan:

1. Periksa keberadaan `logo.jpeg` pada direktori project.
2. Gunakan gambar tersebut sebagai identitas visual aplikasi.
3. Jadikan logo sebagai ikon executable Windows.
4. Jangan mengganti desain logo dengan ikon lain.
5. Jangan menghapus atau menimpa file `logo.jpeg`.
6. Pertahankan file sumber dalam format JPEG.

### Konversi JPEG ke ICO

Windows executable membutuhkan format `.ico` untuk embedded application icon.

Oleh karena itu:

1. Gunakan Pillow (`PIL`) untuk mengonversi `logo.jpeg` menjadi `logo.ico`.
2. Buat ikon dengan beberapa ukuran yang sesuai untuk Windows, misalnya:
   - 16 × 16
   - 32 × 32
   - 48 × 48
   - 64 × 64
   - 128 × 128
   - 256 × 256
3. Pertahankan proporsi logo.
4. Gunakan kualitas gambar sebaik mungkin.
5. Jangan menghapus `logo.jpeg` setelah konversi.

Contoh kode konversi:

```python
from PIL import Image

image = Image.open("logo.jpeg").convert("RGBA")

image.save(
    "logo.ico",
    format="ICO",
    sizes=[
        (16, 16),
        (32, 32),
        (48, 48),
        (64, 64),
        (128, 128),
        (256, 256)
    ]
)
```

Gunakan `logo.ico` pada saat proses build:

```bash
pyinstaller --onefile --icon=logo.ico --name SIMPEL_MERGER simpel_merger.py
```

Pastikan ikon benar-benar tertanam pada file executable hasil build.

---

## 4. Kompatibilitas Path dan Asset

Pastikan aplikasi dapat menemukan file dan direktori yang diperlukan baik ketika dijalankan sebagai Python maupun sebagai executable.

Ketentuan:

1. Hindari penggunaan absolute path yang hanya berlaku pada komputer developer.
2. Jangan mengasumsikan aplikasi selalu dijalankan dari direktori tertentu.
3. Gunakan mekanisme path yang kompatibel dengan Python dan PyInstaller.
4. Gunakan `pathlib` untuk pengelolaan direktori dan file.
5. Jika terdapat aset tambahan yang dibutuhkan saat runtime, pastikan aset tersebut ikut dikemas atau ditemukan melalui mekanisme path yang tepat.
6. Bedakan lokasi executable dengan direktori kerja tempat folder pasien berada.
7. Jangan mengubah lokasi sumber PDF hanya karena aplikasi dijalankan dari executable.

Contoh mekanisme pendeteksian mode aplikasi:

```python
import sys
from pathlib import Path

if getattr(sys, "frozen", False):
    APP_DIR = Path(sys.executable).resolve().parent
else:
    APP_DIR = Path(__file__).resolve().parent
```

Gunakan `APP_DIR` secara konsisten sesuai kebutuhan aplikasi.

---

## 5. Struktur Direktori Project

Pertahankan struktur project yang sudah ada.

Contoh struktur yang diharapkan:

```text
SIMPEL_MERGER/
│
├── simpel_merger.py
├── logo.jpeg
├── logo.ico
│
├── requirements.txt
├── 05-merged.md
├── 06-update.md
│
├── docs/
│
├── dist/
│   └── SIMPEL_MERGER.exe
│
├── build/
│
└── folder-folder-pasien/
```

Struktur di atas merupakan ilustrasi. Jangan memindahkan atau menghapus folder project yang sudah ada tanpa alasan teknis.

Folder `build` dan `dist` merupakan hasil packaging. Jangan memasukkan folder pasien atau PDF sumber ke dalam executable.

---

## 6. Dependency dan Requirements

Buat atau perbarui `requirements.txt` berdasarkan library yang benar-benar digunakan oleh aplikasi.

Identifikasi seluruh dependency, termasuk:

- PyMuPDF atau library PDF yang sudah digunakan.
- Pillow untuk pengolahan gambar.
- PyInstaller untuk packaging.
- Library tambahan lain yang memang diperlukan.

Ketentuan:

1. Jangan menambahkan dependency yang tidak diperlukan.
2. Pastikan versi library kompatibel dengan aplikasi.
3. Pastikan seluruh dependency dapat diinstal pada Windows.
4. Uji proses import seluruh dependency.
5. Pastikan tidak ada library yang hilang ketika executable dijalankan.

---

## 7. Pengujian Executable

Setelah proses build selesai, lakukan pengujian berikut:

1. Jalankan `SIMPEL_MERGER.exe` pada Windows.
2. Pastikan executable dapat dijalankan tanpa instalasi Python.
3. Pastikan ikon aplikasi menggunakan logo SIMPEL MERGER.
4. Pastikan aplikasi dapat menemukan folder pasien.
5. Pastikan proses merger tetap mengikuti seluruh urutan dokumen yang telah ditentukan.
6. Pastikan proses konversi gambar tetap berjalan.
7. Pastikan logging dan stopwatch tetap berfungsi.
8. Pastikan aplikasi tetap dapat memproses banyak folder pasien.
9. Pastikan satu folder yang mengalami error tidak menghentikan pemrosesan folder lainnya.
10. Pastikan output PDF dapat dibuka dan divalidasi.

Jangan melakukan pengujian menggunakan satu-satunya salinan dokumen produksi.

---

## 8. Keamanan File

Pertahankan seluruh aturan keamanan dari instruksi sebelumnya.

- Jangan menghapus file sumber.
- Jangan menghapus folder pasien.
- Jangan menghapus `logo.jpeg`.
- Jangan menimpa PDF sumber.
- Jangan mengubah isi dokumen asli.
- Jangan menghapus folder `docs`, `venv`, atau `__pycache__`.
- Jangan menghapus file hasil build sebelumnya tanpa persetujuan.
- Jangan mengubah aturan merger yang sudah berjalan.

---

## 9. Instruksi Implementasi untuk Codex

Sebelum melakukan perubahan:

1. Baca seluruh instruksi pada `05-merged.md` dan dokumen sebelumnya yang masih berlaku.
2. Periksa seluruh isi `simpel_merger.py`.
3. Periksa struktur direktori project.
4. Periksa keberadaan `logo.jpeg`.
5. Identifikasi seluruh dependency yang digunakan.
6. Petakan fungsi aplikasi yang sudah berjalan.
7. Identifikasi perubahan yang diperlukan untuk kompatibilitas Windows dan PyInstaller.

Setelah implementasi:

1. Pastikan `simpel_merger.py` dapat dijalankan secara normal.
2. Pastikan `logo.ico` berhasil dibuat dari `logo.jpeg`.
3. Pastikan konfigurasi PyInstaller sudah benar.
4. Pastikan executable dapat dihasilkan pada Windows.
5. Pastikan logo tertanam pada executable.
6. Jalankan pemeriksaan sintaks Python.
7. Lakukan pengujian packaging dan merger jika lingkungan memungkinkan.
8. Tampilkan ringkasan file yang dibuat dan diubah.
9. Jelaskan cara menjalankan aplikasi Python.
10. Jelaskan cara membuat executable Windows.
11. Jelaskan lokasi hasil executable.

**JANGAN menghapus file apa pun. Jika ada file yang dianggap tidak diperlukan, cukup rekomendasikan kepada saya. Penghapusan akan saya lakukan secara manual.**

Jika ada instruksi lama yang bertentangan, identifikasi konfliknya dan prioritaskan instruksi terbaru tanpa menghilangkan aturan lama yang masih relevan.
