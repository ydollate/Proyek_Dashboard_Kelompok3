"""Beranda: judul, identitas kelompok, tujuan proyek, dan deskripsi kedua database."""
import pandas as pd
import streamlit as st
from sqlalchemy.exc import SQLAlchemyError
from db import run

JUDUL = "Analisis Kinerja Penjualan dan Strategi Bisnis Perdagangan Menggunakan Database Classicmodels dan Northwind"
KELOMPOK = "🎀Kelompok 3🎀"
ANGGOTA = [("Luthfia Nur Rachma", "25031030037"),
    ("Salsabila Nur'aini", "25031030041"),
    ("Kenza Salsabila Paramesti", "25031030044"), ("Zhakina Aurellia Putri", "25031030047")]
PROGRAM_STUDI = "Statistika-S1"
MATA_KULIAH = "Basis Data Statistika"

st.set_page_config(page_title="Dashboard Kelompok 3",layout="wide")
st.title("🪸 Database Analytics Dashboard")
st.write("Analisis dan Visualisasi Data dari Dua Database Relasional")

with st.container(border=True):
    st.subheader("💃🏻 Identitas Pengembang")
    kiri, kanan = st.columns([1.2, 1])
    with kiri:
        st.markdown(f"**{KELOMPOK}**")
        tabel_anggota = pd.DataFrame(ANGGOTA, columns=["Nama", "NIM"])
        tabel_anggota.index = range(1, len(tabel_anggota) + 1)
        tabel_anggota.index.name = "No."
        st.table(tabel_anggota)
    with kanan:st.markdown(
            f"**🪷 Judul proyek**  \n{JUDUL}\n\n"
            f"**🪷 Mata kuliah**  \n{MATA_KULIAH}\n\n"
            f"**🪷 Program studi**  \n{PROGRAM_STUDI}\n\n")
st.write("")

def jumlah_tabel(database: str):
    try:
        return int(run(database, "jumlah_tabel", folder="common").iloc[0, 0])
    except (SQLAlchemyError, KeyError, OSError):
        return None


KARTU = [
    dict(
        db="classicmodels", ikon="🚘", nama="Classicmodels", halaman="pages/02_classicmodels.py",
        tombol="Buka Dashboard 1 →",
        deskripsi="Perusahaan distributor model kendaraan klasik (mobil, motor, pesawat, kapal, kereta, truk). "
                  "Berisi produk, pelanggan, pesanan, pembayaran, karyawan, dan kantor cabang.",
        tujuan="Digunakan untuk memperlihatkan produk dan negara mana yang paling menguntungkan, bagaimana tren penjualan, "
               "siapa pelanggan utama, dan seberapa cepat pesanan dikirim.",
    ),
    dict(
        db="northwind", ikon="🍝", nama="Northwind", halaman="pages/03_northwind.py",
        tombol="Buka Dashboard 2 →",
        deskripsi="Perusahaan perdagangan makanan dan minuman. Berisi pemasok, kategori dan produk, pelanggan, "
                  "karyawan, perusahaan pengiriman, pesanan, dan detail pesanan.",
        tujuan="Digunakan untuk memperlihatkan jenis kategori dan pemasok mana yang paling berkontribusi, negara pelanggan utama, "
               "apakah diskon mendorong pembelian, dan bagaimana kinerja pengiriman.",
    ),
]

kolom = st.columns(2)
for no, (k, kartu) in enumerate(zip(kolom, KARTU), start=1):
    with k, st.container(border=True):
        st.subheader(f"{kartu['ikon']} Database {no}: {kartu['nama']}")
        n = jumlah_tabel(kartu["db"])
        st.caption(f"Jumlah tabel: {n}" if n is not None else "Jumlah tabel: (database belum terhubung)")
        st.write(kartu["deskripsi"])
        st.markdown(f"**Tujuan analisis.** {kartu['tujuan']}")
        st.page_link(kartu["halaman"], label=kartu["tombol"], width="stretch")

st.write("")
with st.container(border=True):
    st.subheader("📝 Tujuan Proyek")
    st.markdown(
        """
        Proyek ini memiliki tujuan untuk membuat dashboard analisis interaktif dari **dua database relasional**.
        Dimana setiap dashboard menampilkan indikator kinerja (KPI), grafik interaktif, tabel hasil query SQL,
        dan viasualisasi data yang dapat mempermudah untuk dianalisis tanpa harus membaca query sebanyak-banyaknya.
        Seluruh angka bersumber dari database melalui query SQL (JOIN, agregasi, CTE, dan window function),
        bukan data simulasi.
        """
    )


