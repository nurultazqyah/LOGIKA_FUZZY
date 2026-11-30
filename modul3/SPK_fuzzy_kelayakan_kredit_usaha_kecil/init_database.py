
"""Membuat/mengisi database lokal SQLite untuk aplikasi."""
import sqlite3
from pathlib import Path
from fuzzy_model import DB_PATH

MF = [
("penghasilan","Rendah","TRAPEZOID",0,0,3,6,"juta rupiah/bulan"),
("penghasilan","Sedang","TRIANGLE",3,7.5,12,None,"juta rupiah/bulan"),
("penghasilan","Tinggi","TRAPEZOID",9,12,15,15,"juta rupiah/bulan"),
("pinjaman","Rendah","TRAPEZOID",0,0,5,15,"juta rupiah"),
("pinjaman","Sedang","TRIANGLE",10,25,40,None,"juta rupiah"),
("pinjaman","Tinggi","TRAPEZOID",30,40,50,50,"juta rupiah"),
("kelayakan","Tidak Layak","TRAPEZOID",0,0,20,45,"skor"),
("kelayakan","Dipertimbangkan","TRIANGLE",25,50,75,None,"skor"),
("kelayakan","Layak","TRAPEZOID",55,80,100,100,"skor"),
]
RULES = [
("R1","Rendah","Rendah","Dipertimbangkan"),
("R2","Rendah","Sedang","Tidak Layak"),
("R3","Rendah","Tinggi","Tidak Layak"),
("R4","Sedang","Rendah","Layak"),
("R5","Sedang","Sedang","Dipertimbangkan"),
("R6","Sedang","Tinggi","Tidak Layak"),
("R7","Tinggi","Rendah","Layak"),
("R8","Tinggi","Sedang","Layak"),
("R9","Tinggi","Tinggi","Dipertimbangkan"),
]
CASES = [
("Kasus 1",2,8,51.06,"Dipertimbangkan","Penghasilan rendah, pinjaman rendah"),
("Kasus 2",2,25,50.00,"Dipertimbangkan","Penghasilan rendah, pinjaman sedang"),
("Kasus 3",7.5,10,51.41,"Dipertimbangkan","Penghasilan sedang, pinjaman rendah"),
("Kasus 4",7.5,25,50.00,"Dipertimbangkan","Penghasilan sedang, pinjaman sedang"),
("Kasus 5",13,20,50.00,"Dipertimbangkan","Penghasilan tinggi, pinjaman sedang"),
]
def init():
    with sqlite3.connect(DB_PATH) as con:
        con.execute("""CREATE TABLE IF NOT EXISTS fungsi_keanggotaan (
        variabel TEXT,himpunan TEXT,bentuk TEXT,a REAL,b REAL,c REAL,d REAL,satuan TEXT,
        PRIMARY KEY(variabel,himpunan))""")
        con.execute("""CREATE TABLE IF NOT EXISTS basis_aturan (
        kode_aturan TEXT PRIMARY KEY,penghasilan TEXT,pinjaman TEXT,konsekuen TEXT)""")
        con.execute("""CREATE TABLE IF NOT EXISTS data_uji_modul2 (
        nama_kasus TEXT,penghasilan_juta REAL,pinjaman_juta REAL,skor_laporan REAL,
        kategori_laporan TEXT,keterangan TEXT)""")
        con.execute("""CREATE TABLE IF NOT EXISTS riwayat_evaluasi (
        id INTEGER PRIMARY KEY AUTOINCREMENT,nama_pemohon TEXT,penghasilan_juta REAL,
        pinjaman_juta REAL,skor_centroid REAL,kategori TEXT,
        dibuat_pada TEXT DEFAULT CURRENT_TIMESTAMP)""")
        con.executemany("INSERT OR REPLACE INTO fungsi_keanggotaan VALUES (?,?,?,?,?,?,?,?)",MF)
        con.executemany("INSERT OR REPLACE INTO basis_aturan VALUES (?,?,?,?)",RULES)
        con.execute("DELETE FROM data_uji_modul2")
        con.executemany("INSERT INTO data_uji_modul2 VALUES (?,?,?,?,?,?)",CASES)
if __name__=="__main__":
    init()
    print("Database fuzzy lokal berhasil disiapkan:",DB_PATH)
