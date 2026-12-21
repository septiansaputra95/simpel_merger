# RWJ-02 --- Instruksi Pengembangan SIMPEL MERGER RWJ

Dokumen ini merupakan lanjutan dari `rwj-01-merged.md`. Instruksi ini
menambahkan aturan merger untuk dokumen **Surat Kontrol**. Pertahankan
seluruh aturan dari `rwj-01-merged.md` yang tidak bertentangan dengan
dokumen ini.

## 1. Target aplikasi

-   Nama aplikasi: **SIMPEL MERGER RWJ**
-   File Python yang harus diedit: `simpel_merger_rwj.py`
-   Fokus perubahan: mendeteksi PDF sumber dengan nama file yang diawali
    angka `2`, lalu menggabungkan seluruh halaman PDF tersebut ke PDF
    utama pasien.

## 2. Deteksi PDF Surat Kontrol

Di setiap folder pasien yang diproses:

1.  Cari file PDF yang nama filenya diawali karakter `2`.
2.  Pencarian tidak boleh bergantung pada nama pasien, nomor rekam
    medis, atau nama file tertentu.
3.  Pencarian ekstensi `.pdf` tidak sensitif terhadap huruf besar/kecil
    (`.pdf` maupun `.PDF`).
4.  Pastikan file yang ditemukan benar-benar PDF yang dapat dibaca.
    Tangani file rusak atau tidak valid dengan logging yang jelas.
5.  Jika ditemukan lebih dari satu PDF yang namanya diawali `2`, proses
    seluruh file yang memenuhi kriteria dengan urutan deterministik
    (urut nama file secara ascending/tanpa membedakan huruf
    besar-kecil).
6.  Jangan memasukkan PDF utama hasil merger atau file hasil proses
    sebelumnya sebagai sumber Surat Kontrol. Cegah duplikasi halaman
    saat aplikasi dijalankan ulang.

## 3. Posisi merger pada PDF utama

Gabungkan seluruh halaman dari PDF sumber yang diawali angka `2` ke
dalam PDF utama pasien dengan ketentuan:

-   Letakkan halaman Surat Kontrol tepat **sebelum halaman yang memuat
    teks `RINGKASAN RAWAT JALAN`**.
-   Pertahankan urutan halaman asli di dalam masing-masing PDF sumber.
-   Jika terdapat beberapa PDF sumber, gabungkan sesuai urutan nama file
    yang telah ditentukan pada bagian deteksi.
-   Jangan mengasumsikan bahwa halaman target selalu halaman pertama,
    kedua, atau nomor halaman tertentu. Posisi harus ditentukan dari
    isi/teks halaman.
-   Pencocokan teks target sebaiknya menormalisasi spasi dan perbedaan
    huruf besar/kecil agar variasi format teks tidak langsung
    menyebabkan kegagalan.
-   Jangan mengubah urutan dokumen lain yang sudah diatur oleh
    `rwj-01-merged.md`.

**Contoh nama file PDF utama:** `0174R0141126V000949.pdf`.

Nama tersebut hanya contoh. Dalam implementasi sebenarnya, nama PDF
utama harus mengikuti mekanisme penamaan dinamis yang sudah ditentukan
oleh `rwj-01-merged.md` dan/atau kode yang sudah ada. Jangan pernah
meng-hardcode nama contoh tersebut.

## 4. Jika file atau penanda tidak ditemukan

-   Jika tidak ada PDF yang diawali angka `2`, jangan langsung
    menggagalkan seluruh proses pasien. Catat bahwa Surat Kontrol tidak
    ditemukan, lalu lanjutkan proses dokumen lain sesuai aturan
    sebelumnya.
-   Jika PDF sumber ditemukan tetapi rusak/tidak dapat dibaca, catat
    nama file dan penyebabnya. Lanjutkan pemrosesan dokumen lain jika
    aman.
-   Jika teks `RINGKASAN RAWAT JALAN` tidak ditemukan pada PDF utama,
    jangan menebak posisi penyisipan dan jangan menambahkan Surat
    Kontrol di posisi sembarang.
-   Jika penanda target tidak ditemukan, catat error dengan konteks
    folder pasien dan pertahankan PDF utama sebelumnya. Jangan mengganti
    output final dengan hasil yang belum tervalidasi.

## 5. Keamanan file dan pencegahan duplikasi

-   Jangan menghapus file atau folder apa pun.
-   Jangan mengubah atau menimpa PDF sumber Surat Kontrol.
-   Jangan mengubah PDF sumber lain yang digunakan oleh proses merger.
-   Jangan memasukkan kembali halaman Surat Kontrol ke output jika
    halaman tersebut sudah pernah digabungkan pada proses sebelumnya.
-   Gunakan file sementara untuk membangun hasil merger.
-   Validasi hasil sementara sebelum mengganti atau menyalin ke PDF
    output final.
-   Jika proses gagal atau validasi tidak lolos, pertahankan output
    final sebelumnya.
-   Gunakan path lengkap dari folder pasien yang sedang diproses. Jangan
    mengandalkan perubahan current working directory yang dapat
    menyebabkan file dari folder pasien lain terbaca.

## 6. Integrasi dengan kode yang sudah ada

Sebelum mengubah kode:

1.  Baca seluruh isi `rwj-01-merged.md`.
2.  Baca dan pahami `simpel_merger_rwj.py`.
3.  Petakan alur yang sudah ada: pemindaian folder pasien, penentuan PDF
    utama, ekstraksi teks halaman, penggabungan PDF, penyimpanan output,
    logging, dan penanganan error.
4.  Ikuti struktur serta library PDF yang sudah digunakan proyek. Jangan
    menambahkan library baru jika kemampuan library yang ada sudah
    mencukupi.
5.  Utamakan memperbarui fungsi yang sudah ada daripada membuat fungsi
    duplikat.
6.  Pisahkan fungsi deteksi sumber Surat Kontrol dan fungsi penyisipan
    halaman jika hal tersebut membuat kode lebih mudah diuji dan
    dirawat.
7.  Pastikan proses pasien tetap terisolasi: kegagalan pada satu folder
    pasien tidak boleh menghentikan pemrosesan folder pasien berikutnya,
    kecuali memang ada kegagalan fatal pada aplikasi.

## 7. Logging

Tambahkan atau gunakan logging yang sudah tersedia untuk mencatat:

-   Folder pasien yang sedang diproses.
-   Daftar file PDF yang terdeteksi dengan awalan `2`.
-   Status validasi setiap PDF sumber.
-   Halaman/posisi tempat penanda `RINGKASAN RAWAT JALAN` ditemukan,
    jika tersedia.
-   Keberhasilan penyisipan Surat Kontrol.
-   Kondisi ketika sumber tidak ditemukan, sumber rusak, atau penanda
    target tidak ditemukan.
-   Kegagalan penyimpanan atau validasi output.

Jangan membuat konfigurasi logger kedua jika aplikasi sudah memiliki
konfigurasi logging.

## 8. Pengujian dan kriteria penerimaan

Lakukan pengujian atau pemeriksaan yang memungkinkan. Minimal pastikan:

-   PDF dengan nama seperti `2.pdf`, `2 Surat Kontrol.pdf`, atau
    `2-kontrol.PDF` dapat terdeteksi karena diawali angka `2`.
-   File yang tidak diawali angka `2` tidak ikut diproses sebagai Surat
    Kontrol.
-   Semua halaman dari PDF sumber disisipkan tepat sebelum halaman
    `RINGKASAN RAWAT JALAN`.
-   Urutan halaman internal sumber dan urutan dokumen lain tetap
    terjaga.
-   Tidak ada halaman ganda ketika aplikasi dijalankan ulang.
-   Folder pasien tanpa PDF awalan `2` tetap diproses untuk dokumen
    lainnya.
-   Nama PDF utama ditentukan secara dinamis, bukan menggunakan nama
    contoh.
-   PDF sumber tidak dihapus, diubah, atau ditimpa.
-   Kegagalan menemukan penanda tidak menyebabkan output final yang
    valid tertimpa.

## 9. Batasan perubahan

-   Edit `simpel_merger_rwj.py` saja sejauh memungkinkan untuk memenuhi
    instruksi ini.
-   Jangan menghapus file atau folder apa pun.
-   Jangan mengubah aturan lama dari `rwj-01-merged.md` yang tidak
    berkaitan dengan penambahan Surat Kontrol.
-   Jangan meng-hardcode nama pasien, nomor rekam medis, nama folder,
    atau nama PDF contoh.
-   Jangan mengklaim perubahan berhasil sebelum melakukan pemeriksaan
    kode atau pengujian yang relevan.

## 10. Laporan setelah implementasi

Setelah selesai, sampaikan:

1.  Ringkasan perubahan yang dilakukan.
2.  Nama fungsi yang diperbarui atau ditambahkan.
3.  Cara deteksi PDF dengan awalan `2` dilakukan.
4.  Cara menentukan posisi `RINGKASAN RAWAT JALAN`.
5.  Cara mencegah duplikasi dan melindungi output sebelumnya.
6.  Hasil pengujian yang benar-benar dijalankan beserta hasilnya.
7.  Catatan jika ada kondisi yang belum dapat diuji.
