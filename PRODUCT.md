# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

Streamlit (Python), dideploy ke Streamlit Community Cloud dari repo GitHub PutihBersinar/TerlambatGaYa. Model scikit-learn dimuat dari `t3_model.joblib` beserta `t3_fitur.py` dan `t3_metadata.json`.

## Users

- Juri dan pengunjung Capstone Project Exhibition DATASCAPE Academy 2026 yang mencoba demo secara langsung, kebanyakan dalam waktu singkat dan tanpa latar belakang machine learning.
- Dosen atau mentor penilai yang mengecek apakah model dan aplikasinya berjalan sesuai guidebook (aplikasi menerima input data dan menampilkan label kategori).

## Product Purpose

TerlambatGaYa menebak apakah sebuah paket e-commerce akan sampai terlambat **saat pembelian**, dari 6 data yang sudah diketahui pada saat itu: moda pengiriman, berat barang, tingkat kepentingan produk, harga produk, diskon, dan jumlah pembelian sebelumnya. Berhasil berarti pengguna bisa mengisi data, melihat label Terlambat atau Tepat waktu, peluangnya, alasan di balik tebakan, dan seberapa jauh tebakan itu bisa dipercaya.

## Positioning

Aplikasi ini jujur soal batas modelnya: menampilkan peluang dan threshold, faktor yang mendorong tebakan, serta precision dan recall apa adanya (precision sekitar 0,99, recall sekitar 0,47). Ini proyek tugas, bukan produk komersial.

## Operating Context

- Dipakai saat exhibition (demo singkat) dan saat penilaian tugas.
- Sumber data: E-Commerce Shipping Data (Kaggle, prachi13/customer-analytics), 10.999 transaksi. Notebook pengembangan: `notebook/T3 Prediksi Keterlambatan Pengiriman.ipynb`.

## Capabilities and Constraints

- Model: Random Forest dengan `class_weight={0: 2, 1: 1}`, threshold 0,55. Pipeline menerima 6 kolom mentah lalu melakukan capping, membuat 3 fitur baru, encoding, dan scaling.
- Kolom yang sengaja tidak dipakai: `Customer_care_calls` dan `Customer_rating` (baru diketahui setelah order), `Warehouse_block` (tidak diketahui pembeli), `Gender` (tidak relevan). Keputusan pengguna, 20 Desember 2026.
- Satuan di aplikasi: harga dalam rupiah (dataset dalam dolar AS, dikonversi dengan kurs tetap Rp18.400 per USD), berat dalam kg (dataset dalam gram), diskon dianggap persen.
- Label: 1 = Terlambat, 0 = Tepat waktu.
- Pola terkuat dari EDA: diskon di atas 10 selalu terlambat (2.647 dari 2.647 transaksi); berat 2.000–3.999 g terlambat 99,9%; moda pengiriman hampir tidak berpengaruh.
- Akurasi uji sekitar 68%, baseline "selalu tebak terlambat" 59,67%.
- Pilihan input mengikuti data latih: Mode_of_Shipment Flight, Road, Ship; Product_importance low, medium, high; rentang numerik di `t3_metadata.json`.
- Prediksi massal (upload CSV) belum termasuk.

## Brand Commitments

- Nama produk: TerlambatGaYa.
- Bahasa: kalimat dalam Bahasa Indonesia, nama kolom dan istilah metrik (precision, recall, threshold) tetap bahasa Inggris.

## Evidence on Hand

- Metrik uji di `t3_metadata.json` dan notebook (tabel ringkasan bagian 10).
- Tidak ada testimoni, pengguna nyata, atau angka performa lain. Jangan menambahkan klaim di luar metrik notebook.

## Product Principles

1. Setiap tebakan disertai peluang dan alasan, bukan label saja.
2. Batas model ditampilkan terang-terangan, terutama recall yang rendah.
3. Pengunjung exhibition harus bisa mencoba dan memahami hasil dalam hitungan detik.
4. Semua angka di aplikasi berasal dari model dan metadata, bukan ditulis manual.

## Accessibility & Inclusion

Mengikuti WCAG AA (standar dari aturan anti-slop yang dipakai proyek ini): kontras teks minimal 4,5:1, semua kontrol punya label yang terlihat, label hasil tidak dibedakan dengan warna saja.
