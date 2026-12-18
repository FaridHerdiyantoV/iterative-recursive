# Faktorial: Iteratif vs Rekursif

Implementasi Tugas Besar mata kuliah **Analisis Kompleksitas Algoritma** untuk membandingkan efisiensi (running time) algoritma  **faktorial iteratif** dan **faktorial rekursif**    

## Latar Belakang

Studi kasus yang dipilih adalah menghitung banyaknya kemungkinan urutan presentasi kelompok pada suatu kelas. Jika terdapat *n* kelompok, jumlah urutan presentasi yang mungkin adalah *n!* (permutasi *n* elemen). Jumlah kelompok bersumber dari dataset [Students Performance in Exams](https://www.kaggle.com/datasets/spscientist/students-performance-in-exams) di Kaggle, dengan kolom `race/ethnicity` sebagai dasar pengelompokan. Kolom tersebut berisi lima kelompok (A sampai E), sehingga n = 5 dan 5! = 120 kemungkinan urutan presentasi.

Karena n = 5 terlalu kecil untuk memperlihatkan perbedaan efisiensi kedua algoritma, eksperimen *running time* memakai ukuran input terpisah yang jauh lebih besar (hingga 10.000). Dataset menentukan kasus nyata, sedangkan eksperimen skala besar dipakai untuk menganalisis perilaku asimtotik algoritma.

## Fitur Aplikasi

Aplikasi memenuhi lima kebutuhan minimal tugas besar. Antarmuka utama berupa halaman web interaktif dengan empat bagian berurutan. Pengguna dapat memilih algoritma (iteratif, rekursif, atau keduanya) dan menentukan ukuran input maksimum, jumlah titik ukuran input, serta jumlah pengulangan pengukuran. Hasil ditampilkan dalam tabel perbandingan *running time* (termasuk kolom rasio rekursif/iteratif saat kedua algoritma dipilih) yang dapat diunduh sebagai CSV, dan divisualisasikan dalam grafik *running time*.

## Struktur Proyek

```
.
├── app.py                          # Antarmuka Streamlit dan alur aplikasi
├── algoritma.py                    # Algoritma faktorial dan mesin pengukuran
├── requirements.txt                # Daftar dependensi
├── README.md
├── .gitignore
└── data/
    └── StudentsPerformance.csv     # Dataset bawaan
```

## Alur Program

Alur aplikasi di `app.py` terdiri dari empat tahap.

**1. Menentukan jumlah kelompok.** Sumber data dipilih dengan prioritas: file CSV yang diunggah pengguna, lalu dataset bawaan di `data/StudentsPerformance.csv`, lalu input manual jika keduanya tidak tersedia. Jika dataset tersedia, pengguna memilih kolom yang dipakai sebagai kelompok (default `race/ethnicity`) dan jumlah kelompok *n* dihitung dari banyaknya nilai unik pada kolom tersebut. Pembacaan CSV di-*cache* dengan `st.cache_data`, dan terdapat pengaman untuk file CSV yang terbaca sebagai satu kolom akibat baris yang terbungkus tanda kutip. Untuk n ≤ 20, nilai n! ditampilkan penuh.

**2. Mengatur eksperimen.** Pengguna memilih algoritma, ukuran input maksimum (`n_max`), jumlah titik ukuran input, dan jumlah pengulangan per pengukuran. Saat tombol "Jalankan" ditekan, daftar ukuran input dibentuk dengan langkah `n_max // jumlah_titik`, selalu menyertakan n = 1 dan n = `n_max`, lalu diurutkan tanpa duplikat.

**3. Menjalankan pengukuran.** Fungsi `run_experiment` di `algoritma.py` dijalankan dan hasilnya disimpan di `st.session_state` agar tidak hilang saat halaman dirender ulang. Error seperti `RecursionError` ditangkap dan ditampilkan sebagai pesan yang jelas.

**4. Menampilkan hasil.** Hasil disajikan sebagai tabel (dengan tombol unduh CSV) dan grafik garis *running time* terhadap ukuran input untuk setiap algoritma yang dipilih.

## Algoritma dan Pengukuran

Versi iteratif mengalikan bilangan 2 sampai *n* dalam satu perulangan `for`. Versi rekursif mendefinisikan n! = n × (n−1)! dengan kasus dasar n ≤ 1. Kedua algoritma melakukan jumlah perkalian yang sama, yaitu O(n) perkalian, sehingga keduanya berada pada kelas kompleksitas waktu yang sama pada tingkat operasi. Perbedaannya ada pada konstanta (overhead pemanggilan fungsi pada versi rekursif) dan pada memori: versi rekursif memakai O(n) ruang *call stack*, sedangkan versi iteratif hanya memakai ruang tambahan O(1) di luar hasil. Karena hasil n! tumbuh sangat cepat dan Python memakai bilangan bulat berpresisi bebas, waktu aktual untuk n besar dapat terlihat lebih dari linear akibat biaya perkalian bilangan besar. Hal ini wajar dan perlu diperhitungkan saat membaca grafik.

Pengukuran dilakukan oleh `measure_time` dengan `time.perf_counter`. Untuk setiap ukuran input, fungsi dipanggil berulang kali (jumlah panggilan dikurangi untuk n besar agar waktu eksperimen tetap wajar), waktu rata-rata per panggilan dihitung, lalu proses ini diulang beberapa kali dan diambil **median**-nya untuk mengurangi pengaruh gangguan sesaat. Hasil dikonversi ke milidetik. Jika kedua algoritma dipilih, hasil keduanya diverifikasi sama sebelum diukur.

Untuk mendukung rekursi dalam, `run_experiment` menaikkan batas rekursi sesuai ukuran input terbesar dan menjalankan eksperimen di *thread* terpisah dengan ukuran *stack* besar (dicoba bertahap dari 256 MB hingga 16 MB). Error dari *thread* diteruskan ke program utama agar dapat ditangani dengan benar.

## Instalasi dan Menjalankan

Pastikan Python 3.10 atau lebih baru sudah terpasang. Dari folder proyek, buat environment virtual, pasang dependensi, lalu jalankan aplikasi:

```
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # macOS / Linux
pip install -r requirements.txt
streamlit run app.py
```

Aplikasi akan terbuka di `http://localhost:8501`. Aplikasi memakai parameter `width="stretch"` pada `st.dataframe`, sehingga membutuhkan Streamlit versi terbaru. Jika muncul error pada parameter tersebut, perbarui Streamlit dengan `pip install --upgrade streamlit`.

## Dataset

Dataset bawaan adalah *Students Performance in Exams* dari Kaggle (`data/StudentsPerformance.csv`, 1000 baris dan 8 kolom). Dataset diperoleh dari https://www.kaggle.com/datasets/spscientist/students-performance-in-exams dan hanya dipakai untuk menentukan jumlah kelompok. Pengguna dapat mengganti dataset melalui fitur unggah file di aplikasi.

## Catatan Penggunaan

Ukuran input maksimum dibatasi sampai 10.000. Untuk n yang sangat besar, versi rekursif membutuhkan *stack* besar dan dapat gagal pada mesin dengan memori terbatas; dalam kasus ini aplikasi menampilkan pesan agar nilai n maksimum diturunkan. Hasil *running time* bergantung pada spesifikasi mesin dan versi Python, sehingga sebaiknya dicatat saat menyusun laporan.