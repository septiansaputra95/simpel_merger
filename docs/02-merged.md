# SIMPEL MERGER — UPDATE 02
## Update Billing Extraction & Image PDF Integration

### 1. KONTINUITAS PENGEMBANGAN

Pengembangan ini merupakan kelanjutan dari spesifikasi `01-merged.md`.

**File yang harus diperbarui:**

- `simpel_merger.py`

Ketentuan:
- Jangan membuat ulang aplikasi dari awal.
- Pertahankan fungsi dan struktur kode yang sudah berjalan.
- Perbarui logika pemrosesan sesuai instruksi berikut.
- Jangan menghapus fungsi yang masih digunakan.
- Jangan mengubah alur pemrosesan folder pasien yang sudah berjalan.

### 2. UPDATE BILLING EXTRACTION

Pada setiap folder pasien, buka PDF hasil pemrosesan sebelumnya.

Nama file PDF bersifat dinamis dan harus mengikuti nama folder pasien.

Contoh:
- Folder `0174R0141126V000949` menghasilkan `0174R0141126V000949.pdf`.
- Folder lainnya harus menggunakan nama folder masing-masing.

Lakukan pencarian halaman menggunakan kata kunci:

`DETAIL TAGIHAN INPATIENT`

Ketentuan:

1. Cari halaman yang mengandung kata kunci `DETAIL TAGIHAN INPATIENT`.
2. Ambil halaman tersebut.
3. Ambil seluruh halaman setelahnya secara berurutan.
4. Berhenti ketika menemukan halaman yang mengandung kata kunci `Dicetak Oleh`.
5. Halaman yang mengandung `Dicetak Oleh` wajib ikut diambil.
6. Pindahkan seluruh halaman tersebut ke posisi paling akhir PDF.
7. Pertahankan urutan asli halaman billing.
8. Hapus posisi aslinya dari urutan halaman agar tidak terjadi duplikasi.
9. Jangan mengubah isi maupun kualitas halaman.

**Contoh:**

```text
DETAIL TAGIHAN INPATIENT
Halaman berikutnya
Halaman berikutnya
Halaman berikutnya
Dicetak Oleh
```

Seluruh halaman di atas harus menjadi kelompok halaman terakhir PDF.

**PENTING:**

Instruksi ini menggantikan batas akhir billing sebelumnya yang menggunakan kata kunci `Total Transaksi`.

### 3. MERGER SELURUH PDF HASIL KONVERSI GAMBAR

Pada tahap sebelumnya, file JPG, JPEG, dan PNG telah dikonversi menjadi PDF dengan nama yang sama seperti file aslinya.

Sekarang seluruh PDF hasil konversi tersebut harus digabungkan ke dalam PDF utama.

Ketentuan:

1. Identifikasi seluruh file gambar JPG, JPEG, dan PNG di dalam folder pasien.
2. Identifikasi PDF hasil konversi dari masing-masing gambar.
3. Masukkan seluruh halaman dari setiap PDF hasil konversi ke dalam PDF utama.
4. Cari halaman yang mengandung kata kunci:

`DETAIL TAGIHAN INPATIENT`

5. Sisipkan seluruh halaman PDF hasil konversi tepat sebelum halaman tersebut.
6. Jika terdapat beberapa PDF hasil konversi, gabungkan semuanya.
7. Pertahankan urutan halaman asli masing-masing PDF.
8. Gunakan urutan nama file secara ascending agar hasil konsisten.
9. Jangan menghapus file gambar asli maupun PDF hasil konversi.
10. Jangan menggandakan halaman jika proses dijalankan kembali.

**Contoh:**

File dalam folder pasien:

```text
345.pdf
2.pdf
radiologi.jpg
radiologi.pdf
laboratorium.png
laboratorium.pdf
ekg.jpg
ekg.pdf
```

Susunan akhir:

```text
1. Surat Eligibilitas Peserta
2. Surat Permintaan Rawat Inap
3. Triage
4. Halaman dari 2.pdf
5. Ringkasan Pasien Pulang
6. Dokumen Penunjang yang sudah ada
7. Halaman radiologi.pdf
8. Halaman laboratorium.pdf
9. Halaman ekg.pdf
10. DETAIL TAGIHAN INPATIENT
11. Halaman billing berikutnya
12. Halaman billing berikutnya
13. Dicetak Oleh
```

Catatan: Urutan contoh di atas menggambarkan posisi dokumen hasil konversi sebelum kelompok billing.

### 4. ATURAN PENGOLAHAN FILE

1. Jangan menggabungkan seluruh PDF dalam folder secara otomatis.
2. Hanya masukkan PDF utama, `2.pdf`, dan PDF yang berasal dari konversi gambar sesuai ketentuan.
3. Jangan memasukkan PDF hasil merger sebelumnya sebagai dokumen tambahan.
4. Jangan memasukkan PDF sumber yang sama lebih dari satu kali.
5. Jangan menghapus file sumber.
6. Gunakan daftar file hasil konversi yang teridentifikasi dari file gambar, bukan mengambil seluruh file PDF dalam folder.
7. Jika PDF hasil konversi tidak ditemukan atau gagal dibaca, catat error.
8. Jika halaman `DETAIL TAGIHAN INPATIENT` tidak ditemukan, jangan memindahkan atau menyisipkan dokumen secara sembarangan.
9. Jika halaman `Dicetak Oleh` tidak ditemukan, tandai proses billing sebagai tidak lengkap.

### 5. IDENTITAS FOLDER DAN NAMA FILE

Jangan pernah melakukan hardcode nama folder pasien.

Nama PDF hasil merger harus selalu menggunakan nama folder yang sedang diproses.

Contoh:

```python
output_filename = f"{folder_name}.pdf"
```

### 6. VALIDASI HASIL

Sebelum menyimpan hasil final:

- Pastikan seluruh halaman PDF hasil konversi sudah dimasukkan.
- Pastikan seluruh halaman hasil konversi berada sebelum Billing.
- Pastikan halaman `DETAIL TAGIHAN INPATIENT` menjadi awal kelompok billing.
- Pastikan halaman `Dicetak Oleh` menjadi akhir kelompok billing.
- Pastikan tidak ada halaman duplikat.
- Pastikan seluruh halaman lainnya tetap dipertahankan.
- Pastikan file sumber tidak berubah.

### 7. TARGET AKHIR

Perbarui `simpel_merger.py` berdasarkan seluruh instruksi pada `01-merged.md` ditambah perubahan pada dokumen ini.

Jangan membuat aplikasi baru.

Jangan menghapus fungsi yang sudah berjalan.

Lakukan perubahan seminimal mungkin, pertahankan kompatibilitas dengan alur sebelumnya, dan pastikan seluruh folder pasien tetap diproses secara dinamis.