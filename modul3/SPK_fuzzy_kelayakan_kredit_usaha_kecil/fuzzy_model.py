
"""Mesin inferensi Mamdani; parameter MF dan rule dibaca dari SQLite database."""
import sqlite3
import numpy as np
from pathlib import Path

DB_PATH = Path(__file__).with_name("fuzzy_kredit.db")

def koneksi():
    return sqlite3.connect(DB_PATH)

def ambil_pengetahuan():
    with koneksi() as con:
        mf_rows = con.execute(
            "SELECT variabel,himpunan,bentuk,a,b,c,d FROM fungsi_keanggotaan"
        ).fetchall()
        rule_rows = con.execute(
            "SELECT kode_aturan,penghasilan,pinjaman,konsekuen FROM basis_aturan ORDER BY kode_aturan"
        ).fetchall()
    if not mf_rows or not rule_rows:
        raise RuntimeError("Database fuzzy kosong. Jalankan init_database.py terlebih dahulu.")
    mf = {}
    for var,label,shape,a,b,c,d in mf_rows:
        mf.setdefault(var,{})[label] = {
            "bentuk":shape, "a":a, "b":b, "c":c, "d":d
        }
    return mf, rule_rows

def trimf(x,a,b,c):
    """Fungsi segitiga seperti rumus Modul 1 dan implementasi Modul 2."""
    x=np.asarray(x,dtype=float)
    y=np.zeros_like(x)
    if b>a:
        idx=(x>=a)&(x<=b)
        y[idx]=(x[idx]-a)/(b-a)
    if c>b:
        idx=(x>=b)&(x<=c)
        y[idx]=np.maximum(y[idx],(c-x[idx])/(c-b))
    y[x==b]=1.0
    return np.clip(y,0.0,1.0)

def trapmf(x,a,b,c,d):
    """Fungsi trapesium dengan bahu kiri/kanan (a=b atau c=d)."""
    x=np.asarray(x,dtype=float)
    y=np.zeros_like(x)
    if a==b:
        y[x<=b]=1.0
    else:
        idx=(x>=a)&(x<=b)
        y[idx]=(x[idx]-a)/(b-a)
    y[(x>=b)&(x<=c)]=1.0
    if c==d:
        y[x>=c]=1.0
    else:
        idx=(x>=c)&(x<=d)
        y[idx]=np.maximum(y[idx],(d-x[idx])/(d-c))
    return np.clip(y,0.0,1.0)

def hitung_mf(x, spec):
    p=spec
    if p["bentuk"]=="TRIANGLE":
        return float(trimf(np.array([x]),p["a"],p["b"],p["c"])[0])
    return float(trapmf(np.array([x]),p["a"],p["b"],p["c"],p["d"])[0])

def kategori(skor):
    if skor < 40: return "Tidak Layak"
    if skor < 70: return "Dipertimbangkan"
    return "Layak"

def evaluasi_fuzzy(penghasilan,pinjaman,n_points=1001):
    p,q=float(penghasilan),float(pinjaman)
    if not 0<=p<=15: raise ValueError("Penghasilan harus 0–15 juta rupiah.")
    if not 0<=q<=50: raise ValueError("Pinjaman harus 0–50 juta rupiah.")
    mf,rules=ambil_pengetahuan()
    mu_p={k:hitung_mf(p,v) for k,v in mf["penghasilan"].items()}
    mu_q={k:hitung_mf(q,v) for k,v in mf["pinjaman"].items()}
    z=np.linspace(0,100,n_points)
    agregasi=np.zeros_like(z)
    rincian=[]
    for rid,lp,lq,out in rules:
        alpha=min(mu_p[lp],mu_q[lq])           # AND / firing strength = MIN
        kurva=hitung_kurva_output(z,mf["kelayakan"][out])
        implikasi=np.minimum(alpha,kurva)      # Implikasi Mamdani = MIN
        agregasi=np.maximum(agregasi,implikasi)# Agregasi = MAX
        rincian.append({"Aturan":rid,"Penghasilan":lp,"Pinjaman":lq,
                        "Konsekuen":out,"Firing Strength":float(alpha),
                        "Status":"Aktif" if alpha>0 else "Tidak aktif"})
    # Sesuai kode Modul 2: integrasi numerik trapezoid (np.trapz).
    luas=float(np.trapezoid(agregasi,z))
    skor=float(np.trapezoid(agregasi*z,z)/luas) if luas>0 else 0.0
    return {"penghasilan":p,"pinjaman":q,"mu_penghasilan":mu_p,
            "mu_pinjaman":mu_q,"z":z,"agregasi":agregasi,
            "luas":luas,"skor":skor,"kategori":kategori(skor),
            "aturan":rincian}

def hitung_kurva_output(z,spec):
    if spec["bentuk"]=="TRIANGLE":
        return trimf(z,spec["a"],spec["b"],spec["c"])
    return trapmf(z,spec["a"],spec["b"],spec["c"],spec["d"])
