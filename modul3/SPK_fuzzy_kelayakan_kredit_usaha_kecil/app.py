
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
import sqlite3
from pathlib import Path
from fuzzy_model import evaluasi_fuzzy, ambil_pengetahuan, DB_PATH
from init_database import init

st.set_page_config(page_title="SPK Fuzzy Kredit Usaha",page_icon="🏦",layout="wide")
init()

st.markdown("""
<style>
.stApp {background:linear-gradient(180deg,#f4f7fb 0%,#eef3f9 100%);}
.block-container {padding-top:1.4rem;max-width:1450px;}
.hero {background:linear-gradient(115deg,#0f172a,#123b66 58%,#0f766e);
padding:28px 32px;border-radius:20px;color:#fff;margin-bottom:18px;}
.hero h1 {font-size:28px;line-height:1.25;margin:0 0 8px 0;}
.hero p {margin:0;color:#dbeafe;}
div[data-testid="stMetric"] {background:#fff;padding:15px 18px;border-radius:15px;
box-shadow:0 4px 18px rgba(15,23,42,.06);border:1px solid #e5eaf1;}
div[data-testid="stTabs"] button {font-weight:600;}
.info {padding:13px 16px;background:#e0f2fe;border-left:4px solid #0284c7;border-radius:9px;color:#0c4a6e;}
</style>
""",unsafe_allow_html=True)
st.markdown("""<div class="hero">
<h1>🏦 SISTEM PENDUKUNG KEPUTUSAN KELAYAKAN PINJAMAN KREDIT USAHA KECIL</h1>
<p>Berbasis Logika Fuzzy • Inferensi Mamdani • Database-Driven Membership Function</p>
</div>""",unsafe_allow_html=True)

with st.sidebar:
    st.header("🧾 Simulasi Pengajuan")
    nama=st.text_input("Nama pemohon (opsional)",placeholder="Nama pemohon")
    p=st.number_input("Penghasilan usaha / bulan (juta Rp)",0.0,15.0,7.5,0.5)
    q=st.number_input("Jumlah pinjaman (juta Rp)",0.0,50.0,10.0,1.0)
    st.caption("Contoh: Rp7.500.000 dimasukkan sebagai 7,5.")
    st.divider()
    st.caption("Domain input mengikuti Modul 2: penghasilan 0–15 dan pinjaman 0–50 juta rupiah.")
    st.markdown("**Sumber pengetahuan**")
    st.code("fuzzy_kredit.db\\nfungsi_keanggotaan\\nbasis_aturan",language="text")

h=evaluasi_fuzzy(p,q)
a,b,c=st.columns(3)
a.metric("Skor Kelayakan",f"{h['skor']:.2f} / 100")
b.metric("Rekomendasi",h["kategori"])
c.metric("Aturan Aktif",f"{sum(x['Firing Strength']>0 for x in h['aturan'])} / 9")
st.markdown('<div class="info">Sistem memberikan rekomendasi awal akademik. Hasil bukan persetujuan kredit resmi dan tidak menggantikan pemeriksaan dokumen, riwayat pembayaran, serta kebijakan lembaga keuangan.</div>',unsafe_allow_html=True)

tabs=st.tabs(["📊 Dashboard","🧮 Detail Perhitungan","📈 Fungsi Keanggotaan","📚 Rule Base & Database","🗃️ Dataset & Pengujian"])
with tabs[0]:
    left,right=st.columns([1,1.25])
    with left:
        st.subheader("Ringkasan Input")
        st.write(f"**Penghasilan:** Rp{p:,.2f} juta/bulan".replace(",","X").replace(".",",").replace("X","."))
        st.write(f"**Pinjaman:** Rp{q:,.2f} juta".replace(",","X").replace(".",",").replace("X","."))
        st.subheader("Derajat Keanggotaan")
        rows=[]
        for var,vals in [("Penghasilan",h["mu_penghasilan"]),("Pinjaman",h["mu_pinjaman"])]:
            for label,val in vals.items(): rows.append({"Variabel":var,"Himpunan":label,"μ(x)":val})
        st.dataframe(pd.DataFrame(rows).style.format({"μ(x)":"{:.3f}"}),hide_index=True,use_container_width=True)
    with right:
        st.subheader("Hasil Agregasi Mamdani & Centroid")
        fig=go.Figure()
        fig.add_trace(go.Scatter(x=h["z"],y=h["agregasi"],mode="lines",name="Agregasi MAX",
            line=dict(width=3),fill="tozeroy"))
        fig.add_vline(x=h["skor"],line_dash="dash",line_color="#dc2626",
                      annotation_text=f"Centroid {h['skor']:.2f}")
        fig.update_layout(template="plotly_white",height=380,margin=dict(l=15,r=15,t=25,b=15),
            xaxis_title="Skor kelayakan (0–100)",yaxis_title="Derajat keanggotaan μ(z)",yaxis_range=[0,1.05])
        st.plotly_chart(fig,use_container_width=True)
    if st.button("💾 Simpan hasil simulasi ke riwayat",type="primary"):
        with sqlite3.connect(DB_PATH) as con:
            con.execute("INSERT INTO riwayat_evaluasi (nama_pemohon,penghasilan_juta,pinjaman_juta,skor_centroid,kategori) VALUES (?,?,?,?,?)",
                        (nama or None,p,q,h["skor"],h["kategori"]))
        st.success("Hasil simulasi tersimpan pada tabel riwayat_evaluasi.")

with tabs[1]:
    st.subheader("Tahap 1 — Fuzzifikasi")
    cc1,cc2=st.columns(2)
    with cc1:
        st.write("**Penghasilan usaha**")
        st.dataframe(pd.DataFrame({"Himpunan":list(h["mu_penghasilan"]),"Derajat μ(x)":list(h["mu_penghasilan"].values())}).style.format({"Derajat μ(x)":"{:.4f}"}),hide_index=True,use_container_width=True)
    with cc2:
        st.write("**Jumlah pinjaman**")
        st.dataframe(pd.DataFrame({"Himpunan":list(h["mu_pinjaman"]),"Derajat μ(x)":list(h["mu_pinjaman"].values())}).style.format({"Derajat μ(x)":"{:.4f}"}),hide_index=True,use_container_width=True)
    st.subheader("Tahap 2 & 3 — Evaluasi Aturan, Implikasi MIN, Agregasi MAX")
    rdf=pd.DataFrame(h["aturan"])
    st.dataframe(rdf.style.format({"Firing Strength":"{:.4f}"}),hide_index=True,use_container_width=True)
    st.subheader("Tahap 4 — Defuzzifikasi Centroid")
    st.latex(r"z^* = \\frac{\\int z\\,\\mu(z)\\,dz}{\\int \\mu(z)\\,dz}")
    st.write(f"Luas agregasi = **{h['luas']:.4f}**")
    st.write(f"Nilai centroid = **{h['skor']:.4f}**")
    st.write(f"Kategori = **{h['kategori']}**")

with tabs[2]:
    mf,_=ambil_pengetahuan()
    st.subheader("Kurva Fungsi Keanggotaan Input & Output")
    x1=np.linspace(0,15,301); x2=np.linspace(0,50,501); z=np.linspace(0,100,501)
    from fuzzy_model import hitung_mf,hitung_kurva_output
    l,r=st.columns(2)
    with l:
        fig=go.Figure()
        for label,spec in mf["penghasilan"].items():
            fig.add_trace(go.Scatter(x=x1,y=[hitung_mf(float(x),spec) for x in x1],name=label))
        fig.add_vline(x=p,line_dash="dash",line_color="black",annotation_text=f"Input {p:g}")
        fig.update_layout(title="Penghasilan Usaha",xaxis_title="Juta Rp/bulan",yaxis_title="μ(x)",yaxis_range=[0,1.05],template="plotly_white",height=350)
        st.plotly_chart(fig,use_container_width=True)
    with r:
        fig=go.Figure()
        for label,spec in mf["pinjaman"].items():
            fig.add_trace(go.Scatter(x=x2,y=[hitung_mf(float(x),spec) for x in x2],name=label))
        fig.add_vline(x=q,line_dash="dash",line_color="black",annotation_text=f"Input {q:g}")
        fig.update_layout(title="Jumlah Pinjaman",xaxis_title="Juta Rp",yaxis_title="μ(x)",yaxis_range=[0,1.05],template="plotly_white",height=350)
        st.plotly_chart(fig,use_container_width=True)
    fig=go.Figure()
    for label,spec in mf["kelayakan"].items():
        fig.add_trace(go.Scatter(x=z,y=hitung_kurva_output(z,spec),name=label))
    fig.update_layout(title="Output Kelayakan Pinjaman",xaxis_title="Skor (0–100)",yaxis_title="μ(z)",yaxis_range=[0,1.05],template="plotly_white",height=360)
    st.plotly_chart(fig,use_container_width=True)

with tabs[3]:
    st.subheader("Matriks 9 Aturan IF–THEN")
    rules=pd.read_sql_query("SELECT * FROM basis_aturan ORDER BY kode_aturan",sqlite3.connect(DB_PATH))
    matrix=rules.pivot(index="penghasilan",columns="pinjaman",values="konsekuen").reindex(
        index=["Rendah","Sedang","Tinggi"],columns=["Rendah","Sedang","Tinggi"])
    st.dataframe(matrix,use_container_width=True)
    st.caption("AND = MIN • Implikasi Mamdani = MIN (clipping) • Agregasi = MAX • Defuzzifikasi = Centroid.")
    st.subheader("Parameter fungsi keanggotaan dari database")
    params=pd.read_sql_query("SELECT * FROM fungsi_keanggotaan ORDER BY variabel,himpunan",sqlite3.connect(DB_PATH))
    st.dataframe(params,hide_index=True,use_container_width=True)
    st.subheader("Riwayat evaluasi")
    hist=pd.read_sql_query("SELECT * FROM riwayat_evaluasi ORDER BY id DESC LIMIT 100",sqlite3.connect(DB_PATH))
    st.dataframe(hist,hide_index=True,use_container_width=True)

with tabs[4]:
    st.subheader("Lima Kasus Pengujian pada Modul 2")
    test=pd.read_csv("dataset_uji_modul2.csv")
    st.dataframe(test,hide_index=True,use_container_width=True)
    st.download_button("⬇️ Unduh dataset uji CSV",test.to_csv(index=False).encode("utf-8-sig"),"dataset_uji_modul2.csv","text/csv")
    st.warning("Catatan validasi: skor tabel laporan Modul 2 tidak seluruhnya sama dengan hasil eksekusi ulang kode, parameter fungsi keanggotaan, dan rule base yang tertulis. Kolom hasil program dan skor laporan dipisahkan agar perbedaan transparan.")
    st.subheader("Peta Decision Surface")
    grid=pd.read_csv("dataset_simulasi_1271.csv")
    fig=px.scatter(grid,x="penghasilan_juta",y="pinjaman_juta",color="skor_centroid",
                   color_continuous_scale="Viridis",hover_data=["kategori"],
                   title="Skor centroid pada 1.271 kombinasi input")
    fig.update_layout(xaxis_title="Penghasilan (juta Rp/bulan)",yaxis_title="Pinjaman (juta Rp)")
    st.plotly_chart(fig,use_container_width=True)
    st.download_button("⬇️ Unduh dataset simulasi",grid.to_csv(index=False).encode("utf-8-sig"),"dataset_simulasi_1271.csv","text/csv")

st.divider()
st.caption("Python + Streamlit + NumPy + Pandas + Plotly + SQLite. Fungsi membership dan basis aturan dibaca dari database, bukan ditulis ulang di halaman aplikasi.")
