# SPK Fuzzy Kredit Usaha Kecil

## Judul
SISTEM PENDUKUNG KEPUTUSAN KELAYAKAN PINJAMAN KREDIT USAHA KECIL BERBASIS LOGIKA FUZZY

## Dasar modul
- Modul 1: fungsi keanggotaan segitiga/trapesium, fuzzifikasi, persamaan linear, database menyimpan interval/parameter/nama fungsi, Python membaca database dan mengeksekusi fungsi.
- Modul 1: operator himpunan fuzzy dan pipeline fuzzifikasi/aturan/agregasi.
- Modul 2: dua input (penghasilan usaha dan jumlah pinjaman), satu output skor kelayakan, 9 aturan IF-THEN, Mamdani MIN-MAX, centroid, serta ambang keputusan <40, <70, dan >=70.

## Isi paket
- `app.py`: dashboard Streamlit.
- `fuzzy_model.py`: mesin fuzzy yang membaca parameter membership dan rule base dari SQLite.
- `init_database.py`: membuat/mengisi database SQLite lokal.
- `fuzzy_kredit.db`: database yang siap digunakan.
- `database.sql`: skema + seed data untuk MySQL.
- `dataset_uji_modul2.csv`: 5 kasus uji laporan beserta hasil program yang direproduksi.
- `dataset_simulasi_1271.csv`: grid simulasi 1.271 baris.
- `basis_aturan.csv`: sembilan aturan.
- `requirements.txt`: dependensi.
- `README.md`: petunjuk.

## Menjalankan aplikasi
1. Install Python 3.10+.
2. Ekstrak ZIP dan buka terminal pada folder proyek.
3. Jalankan `pip install -r requirements.txt`.
4. Jalankan `streamlit run app.py`.
5. Buka alamat yang tampil (biasanya http://localhost:8501).

Database SQLite disertakan dan akan diinisialisasi otomatis saat aplikasi dijalankan. Jadi tidak perlu memasang MySQL untuk mencoba aplikasi.

## Menggunakan MySQL (opsional)
Jalankan `database.sql` pada MySQL Workbench / CLI untuk membuat `db_fuzzy_kredit`. Skema MySQL menyimpan parameter membership, basis aturan, dataset pengujian, dan riwayat evaluasi. Aplikasi demo yang disertakan membaca SQLite agar dapat langsung berjalan tanpa konfigurasi server; jika ingin menjadikan MySQL sebagai backend aktif, fungsi `ambil_pengetahuan()` pada `fuzzy_model.py` dapat dialihkan ke koneksi MySQL dengan query tabel yang sama.

## Model dan parameter
Domain:
- Penghasilan usaha: 0–15 juta rupiah/bulan.
- Jumlah pinjaman: 0–50 juta rupiah.
- Output kelayakan: 0–100.

Fungsi membership:
- Penghasilan Rendah: trap(0,0,3,6); Sedang: tri(3,7.5,12); Tinggi: trap(9,12,15,15).
- Pinjaman Rendah: trap(0,0,5,15); Sedang: tri(10,25,40); Tinggi: trap(30,40,50,50).
- Output Tidak Layak: trap(0,0,20,45); Dipertimbangkan: tri(25,50,75); Layak: trap(55,80,100,100).

Aturan:
R1 Rendah-Rendah -> Dipertimbangkan
R2 Rendah-Sedang -> Tidak Layak
R3 Rendah-Tinggi -> Tidak Layak
R4 Sedang-Rendah -> Layak
R5 Sedang-Sedang -> Dipertimbangkan
R6 Sedang-Tinggi -> Tidak Layak
R7 Tinggi-Rendah -> Layak
R8 Tinggi-Sedang -> Layak
R9 Tinggi-Tinggi -> Dipertimbangkan

Perhitungan:
- Fuzzifikasi dari input crisp ke derajat keanggotaan.
- AND / firing strength = MIN.
- Implikasi Mamdani = MIN (clipping).
- Agregasi = MAX.
- Centroid numerik menggunakan integral trapesium (sesuai kode Modul 2).
- Kategori: skor < 40 Tidak Layak; skor < 70 Dipertimbangkan; selain itu Layak.

## Catatan validasi hasil tabel Modul 2
Kode aplikasi mempertahankan persis parameter membership, 9 aturan, dan rumus centroid yang ditulis di bagian implementasi Modul 2. Saat kode itu dijalankan ulang, sebagian skor tidak sama dengan tabel hasil pengujian di dokumen. Contoh:
- (penghasilan 2, pinjaman 25) menghasilkan sekitar 17.05 dari R2 (Tidak Layak), sedangkan tabel laporan mencantumkan 50.00 (Dipertimbangkan).
- (penghasilan 7.5, pinjaman 10) menghasilkan sekitar 80.46 (Layak), sedangkan tabel laporan mencantumkan 51.41 (Dipertimbangkan).

Karena itu, dataset menyimpan dua hal secara terpisah: skor dari eksekusi program dan skor yang tercantum di laporan. Ini menghindari pengubahan aturan secara diam-diam hanya untuk memaksa kecocokan. Mohon periksa kembali apakah tabel hasil atau aturan di dokumen perlu direvisi oleh pengajar/penyusun.

## Batasan
Aplikasi merupakan prototipe akademik. Bukan sistem persetujuan kredit nyata atau nasihat keuangan.
