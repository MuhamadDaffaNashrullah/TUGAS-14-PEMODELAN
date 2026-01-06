# 🛰️ Galactic Logistics - Simulasi Antrean Gudang

Aplikasi web Streamlit untuk simulasi, analisis, dan optimisasi sistem antrean truk di gudang logistik dengan tema luar angkasa.

## Fitur Utama

- **Simulasi Berbasis SimPy**: Model simulasi event diskrit yang akurat untuk proses kedatangan, antrean, dan pelayanan (pemuatan) truk.
- **Analisis A/B**: Bandingkan kinerja sistem dengan jumlah dermaga yang berbeda (Skenario A vs. Skenario B) secara langsung.
- **Analisis What-If 3D**: Visualisasikan dampak perubahan parameter (jumlah dermaga vs. laju kedatangan) terhadap waktu tunggu dalam plot 3D interaktif dan heatmap.
- **Dasbor Interaktif**: UI yang dirancang dengan tema luar angkasa, menampilkan metrik kinerja utama (KPI), status sistem, dan visualisasi data yang kaya.
- **Laporan Otomatis**: Hasilkan narasi kesimpulan dalam Bahasa Indonesia secara otomatis berdasarkan hasil simulasi.
- **Ekspor Hasil**: Simpan semua data mentah (event log), metrik, visualisasi (PNG), dan laporan ke dalam folder lokal dengan satu klik.

## Struktur Aplikasi

Aplikasi ini dibagi menjadi beberapa tab untuk navigasi yang mudah:

1.  **Mission Control**: Ringkasan KPI utama dari skenario A dan B, serta status sistem (Stable, Overloaded, dll.).
2.  **Event Log**: Tabel data mentah dari setiap kejadian (kedatangan, mulai muat, selesai) yang dapat diunduh sebagai CSV.
3.  **Exploratory Analysis**: Statistik deskriptif dari metrik-metrik kunci seperti waktu tunggu.
4.  **Visual Analytics**: Berbagai plot untuk menganalisis kinerja, termasuk tren waktu tunggu, histogram, dan panjang antrean dari waktu ke waktu.
5.  **3D Galaxy What-If**: Visualisasi 3D dan heatmap untuk analisis sensitivitas parameter.
6.  **Auto Journal**: Laporan naratif yang dihasilkan secara otomatis.

## Cara Menjalankan Aplikasi

### 1. Prasyarat

- Python 3.8+
- `pip` (package installer for Python)

### 2. Instalasi

Clone repositori ini dan instal dependensi yang diperlukan:

```bash
# Clone the repository (jika berlaku)
# git clone <url-repositori>
# cd <nama-folder>

# Install dependencies
pip install -r requirements.txt
```

### 3. Menjalankan Aplikasi

Gunakan Streamlit untuk menjalankan aplikasi utama:

```bash
streamlit run app.py
```

Aplikasi akan terbuka secara otomatis di browser web Anda.

## Parameter Input

Semua parameter dapat diatur melalui panel sidebar:

- **Waktu Simulasi**: Total durasi simulasi dalam satuan menit.
- **Interval Kedatangan Truk**: Rentang waktu (min/max) antar kedatangan truk baru.
- **Durasi Pemuatan**: Rentang waktu (min/max) yang dibutuhkan untuk memuat satu truk.
- **Jumlah Dermaga (A/B)**: Jumlah dermaga yang tersedia untuk Skenario A dan B.
- **Random Seed**: Untuk memastikan hasil simulasi dapat direproduksi.

## Struktur Folder Output

Setiap kali Anda menekan tombol "Save Results", sebuah folder baru akan dibuat di dalam direktori `outputs/` dengan format nama `<timestamp>`.

Contoh struktur output:

```
outputs/
└── 20231027_153000/
    ├── df_A.csv
    ├── df_B.csv
    ├── q_A.csv
    ├── q_B.csv
    ├── whatif_grid.csv
    ├── narrative.txt
    ├── summary.json
    └── (semua plot dalam format .png)
```
