# Analisis Frekuensi Kata: Serial vs Paralel (Multiprocessing)

Proyek ini adalah implementasi komputasi kinerja tinggi sederhana menggunakan Python untuk menghitung frekuensi kata (word counting) dari dataset teks yang besar. Program ini membandingkan dua pendekatan algoritma: **Serial (Sequential)** dan **Paralel (Multiprocessing)**, serta memberikan analisis perbandingan kinerja waktu eksekusi (*speedup*).

## Deskripsi Singkat

Tujuan dari kode ini adalah untuk:
1.  Membaca dan membersihkan dataset teks besar (`data.txt`).
2.  Menghitung 20 kata yang paling sering muncul beserta jumlah kemunculannya.
3.  Mengimplementasikan perhitungan dengan metode **Serial** (1 proses).
4.  Mengimplementasikan perhitungan dengan metode **Paralel** (Multi-proses menggunakan `multiprocessing`).
5.  Membandingkan waktu eksekusi dan menghitung *speedup*.

## Teknologi dan Library

Program ini dibangun menggunakan Python standar tanpa dependensi eksternal yang berat. Library utama yang digunakan meliputi:

* **`multiprocessing`**: Inti dari pemrosesan paralel.
    * `Process`: Untuk membuat *worker* independen pada core CPU yang berbeda.
    * `Manager`: Untuk menyediakan struktur data yang dapat dibagi (*shared memory*) antar proses, dalam hal ini `dict` untuk menampung hasil hitungan worker.
    * `cpu_count`: Untuk mendeteksi jumlah core CPU logikal yang tersedia di mesin.
* **`collections.Counter`**: Struktur data *hash map* yang dioptimalkan untuk menghitung frekuensi elemen dalam list secara cepat ($O(n)$).
* **`re` (Regular Expression)**: Digunakan untuk *data cleaning*, memastikan hanya karakter alfabet (a-z) yang dihitung dan membuang angka atau tanda baca.
* **`time`**: Untuk mengukur durasi eksekusi algoritma (profiling).

## Logika dan Algoritma

### 1. Preprocessing Data
Sebelum dihitung, data mentah harus dinormalisasi agar perhitungan akurat.
* **Case Folding**: Mengubah seluruh teks menjadi huruf kecil (`.lower()`).
* **Filtering**: Menggunakan Regex `[^a-z\s]` untuk menghapus karakter non-huruf.
* **Tokenization**: Memecah string panjang menjadi list kata menggunakan `.split()`.

### 2. Pendekatan Paralel (Data Decomposition)
Pendekatan paralel menggunakan model **Data Parallelism**, di mana dataset yang besar dibagi-bagi (*partitioning*) ke beberapa proses worker.

#### a. Formula Pembagian Data (Data Slicing)
Agar beban kerja terbagi rata, list kata dibagi berdasarkan indeks. Misalkan $N$ adalah total kata dan $P$ adalah jumlah prosesor.

1.  **Menghitung Ukuran Chunk ($S$):**
    $$S = \lfloor \frac{N}{P} \rfloor$$
    Dalam kode: `chunk_size = total_words // number_of_processes`

2.  **Menentukan Indeks Awal ($Start_i$) dan Akhir ($End_i$) untuk Proses ke-$i$:**
    Untuk setiap proses $i$ (dimulai dari 0 hingga $P-1$):
    * $$Start_i = i \times S$$
    * $$End_i = (i + 1) \times S$$

    **Pengecualian (Handling Remainder):**
    Karena pembagian integer sering menyisakan sisa (remainder), proses terakhir ($i = P-1$) harus mengambil semua sisa data hingga akhir list.
    * Jika $i = P-1$, maka $$End_i = N$$ (Total Kata).

#### b. Agregasi Hasil (Map-Reduce Sederhana)
* **Map (Worker):** Setiap worker menghitung frekuensi kata pada potongan list (`sub-list`) mereka sendiri menggunakan `Counter`.
* **Shared Memory:** Hasil perhitungan lokal disimpan ke dalam `manager.dict()` dengan *key* berupa ID proses.
* **Reduce (Main Process):** Setelah semua proses selesai (`join`), proses utama menggabungkan (`.update()`) semua dictionary dari worker menjadi satu hasil global.

### 3. Perhitungan Speedup
Untuk mengukur efektivitas paralelisme, digunakan metrik Speedup ($S$):

$$S = \frac{T_{serial}}{T_{parallel}}$$

Dimana:
* $T_{serial}$: Waktu eksekusi program serial.
* $T_{parallel}$: Waktu eksekusi program paralel.
* Jika $S > 1$, maka paralel lebih cepat.
* Jika $S < 1$, maka paralel lebih lambat (biasanya karena *overhead* pembuatan proses pada data kecil).

## Cara Menjalankan

1.  Pastikan Python 3 sudah terinstal.
2.  Siapkan file `data.txt` (sesuaikan path di fungsi `main`).
3.  Jalankan perintah berikut di terminal:

```bash
python main.py