"""Analisis Kinerja Penjualan dan Strategi Bisnis Perdagangan menggunakan database Classicmodels & Northwind.

Jalankan dengan:  streamlit run app.py
Semua data berasal dari database MySQL lokal (lihat database/petunjuk_import_database.md).
"""
import streamlit as st
st.set_page_config(page_title="Dashboard Kelompok 3",page_icon="🪸",layout="wide")
halaman = st.navigation([
    st.Page(
        "pages/01_hello_streamlit.py",
        title="Beranda",
        icon="🏘️",
        default=True
    ),
    st.Page(
        "pages/02_classicmodels.py",
        title="Database 1: Classicmodels",
        icon="🚘"
    ),
    st.Page(
        "pages/03_northwind.py",
        title="Database 2: Northwind",
        icon="🍝"
    ),
    st.Page(
        "pages/04_tentang.py",
        title="Tentang",
        icon="📢"
    )
])

halaman.run()
