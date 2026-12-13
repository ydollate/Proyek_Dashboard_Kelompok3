import streamlit as st
st.set_page_config(page_title="Tentang Proyek",layout="wide")
st.title("📢 Tentang")
st.write("Proyek Basis Data Statistika")

st.header("Tujuan Proyek")
st.write("""Dashboard ini dibuat untuk menganalisis data dari dua database:
1. ClassicModels
2. Northwind
Melalui dashboard ini pengguna dapat melihat
ringkasan data, visualisasi, serta insight dari
masing-masing database.
""")

a, b = st.columns(2)

with a:
    st.subheader("🚘 ClassicModels")
    st.write("""
    Database ClassicModels berisi informasi:
    - Customers
    - Orders
    - Products
    - Payments
    - Employees
    """)

with b:
    st.subheader("🍝 Northwind")
    st.write("""
    Database Northwind berisi informasi:
    - Customers
    - Orders
    - Products
    - Categories
    - Suppliers
    """)

st.info("Gunakan menu sidebar untuk berpindah ke dashboard ClassicModels atau Northwind.")
st.success("Dibuat menggunakan Python, Streamlit, MySQL, dan SQLAlchemy.")