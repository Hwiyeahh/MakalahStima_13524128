# MakalahStima_13524128
## Shikaku Solver: Perbandingan Backtracking Naif vs MRV

Repositori ini berisi implementasi dan eksperimen untuk makalah **Strategi Algoritma** dengan judul:

> **"Analisis Perbandingan Algoritma Backtracking Naif dan Backtracking Berbasis Heuristik Minimum Remaining Values pada Puzzle Shikaku"**

Kode dalam repositori ini mengimplementasikan dua pendekatan untuk menyelesaikan puzzle Shikaku:
1. **Backtracking Naif** (urutan clue statis)
2. **Backtracking + MRV** (memilih clue dengan jumlah kandidat paling sedikit terlebih dahulu)

Kedua solver menggunakan **pembangkit kandidat dan validasi kendala yang identik**, sehingga perbandingan kinerja yang diukur murni berasal dari strategi pemilihan variabel.

---

## Cara Menjalankan

### 1. Persiapan

Pastikan Python 3.11 atau lebih baru terinstal. Tidak ada dependensi eksternal yang diperlukan—semua kode hanya menggunakan pustaka standar Python.

```bash
# Clone repositori
git clone https://github.com/Hwiyeahh/MakalahStima_13524128
cd MakalahStima_13524128

```

### 2. Menjalankan Satu Puzzle

Gunakan `main.py` untuk menguji satu puzzle secara interaktif. Program akan meminta:

* Path file puzzle
* Solver yang ingin digunakan (`naive`, `mrv`, atau `both`)
* Mode tampilan langkah (`y` atau `n`)

```bash
python main.py

```

### 3. Menjalankan Benchmark (Seluruh Dataset)

Untuk menguji semua puzzle sekaligus dan mendapatkan ringkasan statistik, jalankan `benchmark.py`:

```bash
python experiments/benchmark.py

```

Hasilnya akan tersimpan secara otomatis di berkas `experiments/results.txt`.

