# 05-sign --- Optimasi Ukuran Visual PNG Tanda Tangan

Dokumen ini melanjutkan rangkaian instruksi SIMPEL MERGER SIGN setelah
`03-sign.md` dan melengkapi aturan penentuan area pada `04-sign.md`.
Baca `01-sign.md`, `02-sign.md`, `03-sign.md`, `04-sign.md`, dan dokumen
ini sebelum implementasi. Jika ada konflik, pertahankan aturan
sebelumnya yang tidak bertentangan; dokumen ini secara khusus mengatur
pemrosesan area tinta PNG dan optimasi ukuran visual tanda tangan.

## 1. Target perubahan

-   Perbarui `simpel_merger_sign.py`.
-   Fokus pada pemrosesan gambar PNG tanda tangan dan penyesuaian ukuran
    visualnya.
-   Pertahankan fungsi deteksi penanda, deteksi nama dokter, pencocokan
    PNG, serta perhitungan area kosong yang sudah dibuat.
-   Jangan menghapus file atau folder apa pun.
-   Jangan mengubah file PNG sumber.

## 2. Deteksi bounding box tinta PNG melalui alpha channel

Untuk setiap PNG tanda tangan yang terpilih:

1.  Baca gambar dengan mempertahankan kanal alpha/transparansi.
2.  Periksa alpha channel untuk menemukan piksel yang benar-benar
    terlihat.
3.  Tentukan bounding box terkecil yang mencakup area tinta/tanda tangan
    yang terlihat, dengan mengabaikan piksel transparan.
4.  Jangan menggunakan seluruh dimensi kanvas PNG sebagai ukuran visual
    tanda tangan apabila sebagian besar kanvas berisi ruang transparan.
5.  Gunakan ambang alpha yang wajar dan konsisten untuk mengabaikan
    noise transparansi yang sangat tipis. Ambang harus dapat dijelaskan
    dan tidak boleh menghilangkan goresan tanda tangan yang valid.
6.  Jika PNG tidak memiliki alpha channel, gunakan pendekatan deteksi
    latar yang aman hanya jika latarnya memang dapat dibedakan dengan
    meyakinkan. Jangan menghapus bagian tanda tangan berdasarkan asumsi
    warna latar.
7.  Jika area terlihat tidak ditemukan atau gambar kosong/rusak, catat
    sebagai kegagalan dan jangan menyisipkan gambar.
8.  Catat dimensi asli PNG, bounding box area terlihat, dan dimensi
    hasil pemrosesan.

## 3. Abaikan margin transparan tanpa mengubah sumber

1.  Buat representasi gambar hasil crop berdasarkan bounding box area
    terlihat.
2.  Crop hanya pada salinan/objek gambar di memori atau file sementara.
3.  Jangan menimpa, mengganti nama, atau menghapus PNG asli di folder
    `sign`.
4.  Pertahankan alpha channel pada gambar hasil crop.
5.  Tambahkan padding transparan kecil jika diperlukan untuk mencegah
    goresan tanda tangan terlalu menempel pada tepi gambar.
6.  Padding harus diperhitungkan dalam penempatan agar tidak menyebabkan
    gambar melampaui area kandidat.
7.  Pastikan hasil crop tidak memotong goresan tipis atau bagian tanda
    tangan yang masih terlihat.

## 4. Perbesar berdasarkan ukuran visual, bukan kanvas asli

1.  Gunakan dimensi bounding box tinta setelah crop sebagai dasar
    menghitung ukuran visual tanda tangan.
2.  Sesuaikan tanda tangan secara proporsional ke area kosong yang telah
    ditentukan berdasarkan `04-sign.md`.
3.  Hitung skala dengan mempertimbangkan lebar dan tinggi area kandidat
    serta rasio aspek hasil crop.
4.  Maksimalkan ukuran visual tanda tangan selama masih memenuhi margin
    aman dan tidak bertumpang tindih dengan elemen dokumen.
5.  Jangan menggunakan faktor pembesaran tetap yang sama untuk semua
    dokter atau semua PDF.
6.  Jangan meregangkan gambar pada sumbu horizontal dan vertikal secara
    terpisah.
7.  Jika area kandidat lebih lebar daripada tanda tangan, manfaatkan
    lebar tersebut secara proporsional selama tinggi tetap aman.
8.  Jika area kandidat terlalu pendek, jangan memaksakan pembesaran.
    Ikuti aturan kegagalan aman pada dokumen sebelumnya.
9.  Catat faktor skala, ukuran visual akhir, dan dimensi gambar yang
    akan ditempatkan pada PDF.

## 5. Optimalkan pemanfaatan ruang kosong

1.  Gunakan area kandidat di antara blok tanggal/teks di atas dan
    bounding box nama dokter di bawah, sesuai hasil deteksi pada
    `04-sign.md`.
2.  Tempatkan tanda tangan di dalam area tersebut dengan
    mempertimbangkan batas kiri/kanan dan margin aman.
3.  Gunakan alignment yang konsisten dengan tata letak blok tanda tangan
    pada dokumen, misalnya rata tengah terhadap area nama/penanda jika
    sesuai dengan koordinat aktual.
4.  Jangan menempatkan tanda tangan hanya berdasarkan koordinat tetap
    atau ukuran halaman yang diasumsikan.
5.  Hindari ukuran terlalu kecil akibat margin transparan pada PNG.
6.  Hindari pembesaran berlebihan yang membuat tanda tangan menyentuh
    atau menutupi tanggal dan nama dokter.
7.  Jika tersedia ruang horizontal dan vertikal yang berbeda pada tiap
    PDF, hitung ukuran secara dinamis untuk setiap area tanda tangan.
8.  Jangan mengubah posisi tanggal, nama dokter, atau penanda.

## 6. Pertahankan rasio aspek dan transparansi

-   Pertahankan rasio aspek gambar hasil crop.
-   Pertahankan alpha channel/transparansi PNG.
-   Jangan mengubah latar transparan menjadi latar putih.
-   Jangan mengubah warna, bentuk, atau karakter goresan tanda tangan
    tanpa kebutuhan.
-   Pastikan library PDF yang digunakan benar-benar mempertahankan
    transparansi saat memasukkan gambar.
-   Jika proses membutuhkan format perantara, gunakan format yang
    mendukung alpha channel.
-   Jangan mengubah file PNG sumber.

## 7. Validasi batas dan overlap

Sebelum menyisipkan gambar ke PDF, verifikasi:

1.  Bounding box visual tanda tangan berada sepenuhnya di dalam area
    kandidat.
2.  Gambar tidak menutupi blok tanggal/teks di atas.
3.  Gambar tidak menutupi bounding box nama dokter.
4.  Gambar tidak menutupi penanda `Tanda Tangan & Nama Jelas Dokter`.
5.  Gambar tidak keluar dari batas halaman.
6.  Margin aman tetap tersedia di sekitar tanggal dan nama dokter.
7.  Rasio aspek tidak berubah.
8.  Ukuran visual akhir cukup terbaca setelah PDF dirender pada skala
    tampilan normal.

Jika salah satu pemeriksaan gagal, jangan memaksakan penyisipan. Catat
alasan spesifik dan lanjutkan ke area/PDF berikutnya jika aman.

## 8. Logging diagnosis ukuran

Untuk setiap PNG dan area tanda tangan, catat sekurang-kurangnya:

-   nama PDF dan nomor halaman;
-   nama dokter hasil deteksi;
-   nama file PNG yang dipilih;
-   dimensi asli PNG;
-   jumlah/keberadaan kanal alpha;
-   bounding box area tinta yang terlihat;
-   dimensi setelah crop;
-   padding yang ditambahkan jika ada;
-   dimensi area kandidat;
-   faktor skala yang digunakan;
-   ukuran visual akhir tanda tangan;
-   koordinat penempatan akhir;
-   hasil validasi rasio aspek dan overlap;
-   status berhasil/gagal beserta alasannya.

Log harus dapat menjelaskan mengapa tanda tangan sebelumnya tampak
terlalu kecil dan bagaimana ukuran visual baru dihitung.

## 9. Pengujian dan kriteria penerimaan

Lakukan pengujian menggunakan salinan PDF dan gambar uji. Minimal
verifikasi:

1.  PNG dengan margin transparan besar menghasilkan bounding box tinta
    yang benar.
2.  PNG dengan tanda tangan dekat tepi tidak terpotong setelah crop.
3.  PNG dengan transparansi tetap transparan setelah diproses dan
    disisipkan.
4.  PNG tanpa area tinta yang terlihat ditolak dengan log yang jelas.
5.  Tanda tangan diperbesar berdasarkan area tinta, bukan dimensi kanvas
    asli.
6.  Rasio aspek tetap terjaga.
7.  Ukuran tanda tangan menyesuaikan area kosong yang berbeda pada
    setiap PDF.
8.  Tanggal, nama dokter, dan penanda tetap terbaca serta tidak
    tertutup.
9.  Gambar tidak melewati batas halaman atau area kandidat.
10. File PNG dan PDF sumber tetap utuh.
11. Eksekusi ulang tidak menambahkan tanda tangan yang sama berulang
    kali.
12. Hasil PDF dirender dan diperiksa secara visual jika tooling
    tersedia.

Jangan menyatakan ukuran sudah benar hanya berdasarkan log dimensi.
Periksa hasil render halaman PDF untuk memastikan tanda tangan tampak
proporsional dan terbaca.

## 10. Contoh nama hanya ilustrasi

Nama `dr. Ragil Adi Sampurna, Sp. N` hanya contoh. Semua nama dokter dan
PNG harus diperoleh secara dinamis dari PDF dan folder `sign`. Jangan
hardcode nama dokter, nama PNG, koordinat, nomor halaman, faktor skala,
atau ukuran tanda tangan tertentu.

## 11. Batasan perubahan dan laporan implementasi

-   Pertahankan alur dan aturan dari `01-sign.md` sampai `04-sign.md`
    yang tidak bertentangan.
-   Fokuskan perubahan pada deteksi area tinta PNG, crop margin
    transparan, perhitungan ukuran visual, dan penempatan proporsional.
-   Jangan menghapus file/folder atau mengubah PNG sumber.
-   Setelah implementasi, laporkan fungsi yang diperbarui, metode
    deteksi alpha/bounding box, ukuran sebelum dan sesudah crop, faktor
    skala, validasi overlap, hasil render/pengujian yang benar-benar
    dijalankan, dan kondisi yang masih memerlukan pemeriksaan manual.
