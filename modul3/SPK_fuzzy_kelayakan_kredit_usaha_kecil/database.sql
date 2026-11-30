CREATE DATABASE IF NOT EXISTS db_fuzzy_kredit
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE db_fuzzy_kredit;

-- Master fungsi keanggotaan: Python membaca parameter dari tabel ini.
CREATE TABLE IF NOT EXISTS fungsi_keanggotaan (
  id INT AUTO_INCREMENT PRIMARY KEY,
  variabel VARCHAR(30) NOT NULL,
  himpunan VARCHAR(40) NOT NULL,
  bentuk ENUM('TRIANGLE','TRAPEZOID') NOT NULL,
  a DOUBLE NOT NULL, b DOUBLE NOT NULL, c DOUBLE NOT NULL,
  d DOUBLE NULL, satuan VARCHAR(40) NOT NULL,
  UNIQUE KEY uq_mf (variabel,himpunan)
);
INSERT INTO fungsi_keanggotaan
(variabel,himpunan,bentuk,a,b,c,d,satuan) VALUES
('penghasilan','Rendah','TRAPEZOID',0,0,3,6,'juta rupiah/bulan'),
('penghasilan','Sedang','TRIANGLE',3,7.5,12,NULL,'juta rupiah/bulan'),
('penghasilan','Tinggi','TRAPEZOID',9,12,15,15,'juta rupiah/bulan'),
('pinjaman','Rendah','TRAPEZOID',0,0,5,15,'juta rupiah'),
('pinjaman','Sedang','TRIANGLE',10,25,40,NULL,'juta rupiah'),
('pinjaman','Tinggi','TRAPEZOID',30,40,50,50,'juta rupiah'),
('kelayakan','Tidak Layak','TRAPEZOID',0,0,20,45,'skor'),
('kelayakan','Dipertimbangkan','TRIANGLE',25,50,75,NULL,'skor'),
('kelayakan','Layak','TRAPEZOID',55,80,100,100,'skor')
ON DUPLICATE KEY UPDATE bentuk=VALUES(bentuk),a=VALUES(a),b=VALUES(b),
c=VALUES(c),d=VALUES(d),satuan=VALUES(satuan);

CREATE TABLE IF NOT EXISTS basis_aturan (
  id INT AUTO_INCREMENT PRIMARY KEY,
  kode_aturan VARCHAR(5) NOT NULL UNIQUE,
  penghasilan VARCHAR(20) NOT NULL,
  pinjaman VARCHAR(20) NOT NULL,
  konsekuen VARCHAR(30) NOT NULL
);
INSERT INTO basis_aturan (kode_aturan,penghasilan,pinjaman,konsekuen) VALUES
('R1','Rendah','Rendah','Dipertimbangkan'),
('R2','Rendah','Sedang','Tidak Layak'),
('R3','Rendah','Tinggi','Tidak Layak'),
('R4','Sedang','Rendah','Layak'),
('R5','Sedang','Sedang','Dipertimbangkan'),
('R6','Sedang','Tinggi','Tidak Layak'),
('R7','Tinggi','Rendah','Layak'),
('R8','Tinggi','Sedang','Layak'),
('R9','Tinggi','Tinggi','Dipertimbangkan')
ON DUPLICATE KEY UPDATE penghasilan=VALUES(penghasilan),
pinjaman=VALUES(pinjaman),konsekuen=VALUES(konsekuen);

CREATE TABLE IF NOT EXISTS data_uji_modul2 (
  id INT AUTO_INCREMENT PRIMARY KEY,
  nama_kasus VARCHAR(30) NOT NULL,
  penghasilan_juta DOUBLE NOT NULL,
  pinjaman_juta DOUBLE NOT NULL,
  skor_laporan DOUBLE NOT NULL,
  kategori_laporan VARCHAR(30) NOT NULL,
  keterangan VARCHAR(150)
);
INSERT INTO data_uji_modul2
(nama_kasus,penghasilan_juta,pinjaman_juta,skor_laporan,kategori_laporan,keterangan) VALUES
('Kasus 1',2.0,8.0,51.06,'Dipertimbangkan','Penghasilan rendah, pinjaman rendah'),
('Kasus 2',2.0,25.0,50.0,'Dipertimbangkan','Penghasilan rendah, pinjaman sedang'),
('Kasus 3',7.5,10.0,51.41,'Dipertimbangkan','Penghasilan sedang, pinjaman rendah'),
('Kasus 4',7.5,25.0,50.0,'Dipertimbangkan','Penghasilan sedang, pinjaman sedang'),
('Kasus 5',13.0,20.0,50.0,'Dipertimbangkan','Penghasilan tinggi, pinjaman sedang');

CREATE TABLE IF NOT EXISTS riwayat_evaluasi (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  nama_pemohon VARCHAR(100) NULL,
  penghasilan_juta DOUBLE NOT NULL,
  pinjaman_juta DOUBLE NOT NULL,
  skor_centroid DOUBLE NOT NULL,
  kategori VARCHAR(30) NOT NULL,
  dibuat_pada TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
