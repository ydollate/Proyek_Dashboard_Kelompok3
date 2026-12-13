"""Dashboard Database 1: Classicmodels (penjualan model kendaraan koleksi)."""
from datetime import timedelta


import pandas as pd
import plotly.express as px
import streamlit as st
from sqlalchemy.exc import SQLAlchemyError


from db import daftar_tabel, isi_tabel, read_query, run, struktur_tabel, test_connection


# ---------- Query SQL (ditulis di file ini) ----------
SQL = {
"01_rentang_waktu_penjualan": """
SELECT
    MIN(YEAR(orderDate)) AS tahun_awal,
    MAX(YEAR(orderDate)) AS tahun_akhir,
    COUNT(DISTINCT YEAR(orderDate)) AS total_tahun
FROM orders o
JOIN customers c
    ON c.customerNumber = o.customerNumber
WHERE o.orderDate >= :start
    AND o.orderDate < :end_excl
    AND c.country IN :countries
    AND o.status IN :statuses
    AND EXISTS (
        SELECT 1 FROM orderdetails d
        JOIN products p ON p.productCode = d.productCode
        WHERE d.orderNumber = o.orderNumber AND p.productLine IN :lines
    )
""",

"02_rekap_penjualanan_bulanan": """
SELECT
    YEAR(o.orderDate) AS tahun,
    MONTH(o.orderDate) AS bulan,
    SUM(od.quantityOrdered) AS total_barang_terjual,
    SUM(od.quantityOrdered * od.priceEach) AS total_penjualan
FROM orders o
JOIN orderdetails od
ON o.orderNumber = od.orderNumber
JOIN customers c
    ON c.customerNumber = o.customerNumber
JOIN products p
    ON p.productCode = od.productCode
WHERE o.orderDate >= :start
    AND o.orderDate < :end_excl
    AND c.country IN :countries
    AND o.status IN :statuses
    AND p.productLine IN :lines
GROUP BY YEAR(o.orderDate), MONTH(o.orderDate)
ORDER BY tahun, bulan
""",

"03_Pelanggan_Paling_Royal": """
SELECT
    c.customerNumber AS id_pelanggan,
    c.customerName AS nama_pelanggan,
    c.country AS negara,
    COUNT(DISTINCT o.orderNumber) AS frekuensi_transaksi,
    SUM(od.quantityOrdered) AS total_barang_dibeli,
    SUM(od.quantityOrdered * od.priceEach) AS total_belanja
FROM customers c
JOIN orders o
ON c.customerNumber = o.customerNumber
JOIN orderdetails od
ON o.orderNumber = od.orderNumber
JOIN products p
    ON p.productCode = od.productCode
WHERE o.orderDate >= :start
    AND o.orderDate < :end_excl
    AND c.country IN :countries
    AND o.status IN :statuses
    AND p.productLine IN :lines
GROUP BY c.customerNumber, c.customerName, c.country
ORDER BY total_belanja DESC
""",

"04_Pelanggan_Paling_Setia": """
SELECT
    c.customerNumber AS id_pelanggan,
    c.customerName AS nama_pelanggan,
    c.country AS negara,
    COUNT(DISTINCT o.orderNumber) AS frekuensi_transaksi,
    SUM(od.quantityOrdered) AS total_barang_dibeli,
    SUM(od.quantityOrdered * od.priceEach) AS total_belanja
FROM customers c
JOIN orders o
ON c.customerNumber = o.customerNumber
JOIN orderdetails od
ON o.orderNumber = od.orderNumber
JOIN products p
    ON p.productCode = od.productCode
WHERE o.orderDate >= :start
    AND o.orderDate < :end_excl
    AND c.country IN :countries
    AND o.status IN :statuses
    AND p.productLine IN :lines
GROUP BY c.customerNumber, c.customerName, c.country
ORDER BY frekuensi_transaksi DESC, total_belanja DESC
""",

"05_Kinerja_Pegawai": """
SELECT
    e.employeeNumber AS id_karyawan,
    CONCAT(e.firstName,' ',e.lastName) AS nama_sales,
    COUNT(o.orderNumber) AS total_transaksi_dikirim,
    SUM(
        CASE
            WHEN o.shippedDate <= o.requiredDate
            THEN 1 ELSE 0
        END
    ) AS tepat_waktu,
    SUM(
        CASE
            WHEN o.shippedDate > o.requiredDate
            THEN 1 ELSE 0
        END
    ) AS terlambat
FROM employees e
JOIN customers c
    ON e.employeeNumber = c.salesRepEmployeeNumber
JOIN orders o
    ON c.customerNumber = o.customerNumber
WHERE o.shippedDate IS NOT NULL
    AND o.orderDate >= :start
    AND o.orderDate < :end_excl
    AND c.country IN :countries
    AND o.status IN :statuses
    AND EXISTS (
        SELECT 1 FROM orderdetails d
        JOIN products p ON p.productCode = d.productCode
        WHERE d.orderNumber = o.orderNumber AND p.productLine IN :lines
    )
GROUP BY e.employeeNumber,
         nama_sales
ORDER BY total_transaksi_dikirim DESC
""",

"06_Ketepatan_Pengiriman": """
SELECT
    CONCAT(e.firstName,' ',e.lastName) AS nama_sales,
    c.customerName AS nama_pelanggan,
    o.orderNumber AS no_order,
    o.requiredDate AS tanggal_diminta_tiba,
    o.shippedDate AS tanggal_dikirim,
    DATEDIFF(
        o.requiredDate,
        o.shippedDate
    ) AS selisih_hari
FROM employees e
JOIN customers c
    ON e.employeeNumber = c.salesRepEmployeeNumber
JOIN orders o
    ON c.customerNumber = o.customerNumber
WHERE o.shippedDate IS NOT NULL
    AND o.orderDate >= :start
    AND o.orderDate < :end_excl
    AND c.country IN :countries
    AND o.status IN :statuses
    AND EXISTS (
        SELECT 1 FROM orderdetails d
        JOIN products p ON p.productCode = d.productCode
        WHERE d.orderNumber = o.orderNumber AND p.productLine IN :lines
    )
ORDER BY selisih_hari ASC
""",

"07_Barang_Paling_Laku": """
SELECT
    p.productCode,
    p.productName,
    SUM(CASE WHEN YEAR(o.orderDate)=2003 THEN od.quantityOrdered ELSE 0 END) AS tahun_2003,
    SUM(CASE WHEN YEAR(o.orderDate)=2004 THEN od.quantityOrdered ELSE 0 END) AS tahun_2004,
    SUM(CASE WHEN YEAR(o.orderDate)=2005 THEN od.quantityOrdered ELSE 0 END) AS tahun_2005,
    SUM(od.quantityOrdered) AS total_terjual
FROM products p
JOIN orderdetails od
    ON p.productCode = od.productCode
JOIN orders o
    ON od.orderNumber = o.orderNumber
JOIN customers c
    ON c.customerNumber = o.customerNumber
WHERE o.orderDate >= :start
    AND o.orderDate < :end_excl
    AND c.country IN :countries
    AND o.status IN :statuses
    AND p.productLine IN :lines
GROUP BY p.productCode,
         p.productName
ORDER BY total_terjual DESC
LIMIT 10
""",

"08_Barang_Paling_Untung": """
SELECT
    p.productName,
    p.productLine,
    p.quantityInStock,
    p.buyPrice,
    p.MSRP,
    ROUND(AVG(od.priceEach),2) AS avg_harga_jual,
    SUM(od.quantityOrdered) AS total_terjual,
    SUM(od.quantityOrdered * od.priceEach) AS total_penjualan,
    SUM(
        od.quantityOrdered *
        (od.priceEach-p.buyPrice)
    ) AS total_untung
FROM products p
JOIN orderdetails od
    ON p.productCode = od.productCode
JOIN orders o
    ON o.orderNumber = od.orderNumber
JOIN customers c
    ON c.customerNumber = o.customerNumber
WHERE o.orderDate >= :start
    AND o.orderDate < :end_excl
    AND c.country IN :countries
    AND o.status IN :statuses
    AND p.productLine IN :lines
GROUP BY p.productCode,
         p.productName,
         p.productLine,
         p.quantityInStock,
         p.buyPrice,
         p.MSRP
ORDER BY total_untung DESC
""",

"09_Daerah_Penjualan_Tertinggi": """
SELECT
    c.country AS negara,
    c.city AS kota,
    COUNT(DISTINCT c.customerNumber) AS jumlah_pelanggan,
    COUNT(DISTINCT o.orderNumber) AS jumlah_pesanan,
    SUM(od.quantityOrdered) AS total_barang,
    SUM(od.quantityOrdered * od.priceEach) AS total_penjualan
FROM customers c
JOIN orders o
    ON c.customerNumber = o.customerNumber
JOIN orderdetails od
    ON o.orderNumber = od.orderNumber
JOIN products p
    ON p.productCode = od.productCode
WHERE o.orderDate >= :start
    AND o.orderDate < :end_excl
    AND c.country IN :countries
    AND o.status IN :statuses
    AND p.productLine IN :lines
GROUP BY c.country,
         c.city
ORDER BY total_penjualan DESC
LIMIT 10
""",
}


# ---------- Fungsi bantu tampilan ----------
WARNA_UTAMA = "#1f4e79"




def usd(x: float) -> str:
    return f"${x:,.0f}" if abs(x) >= 1000 else f"${x:,.2f}"




def angka(x: float) -> str:
    return f"{x:,.0f}"




def persen(a: float, b: float) -> float:
    return 100 * a / b if b else 0.0




def siapkan_halaman(database: str) -> None:
    """Uji koneksi; jika gagal tampilkan pesan yang jelas lalu hentikan halaman."""
    try:
        test_connection(database)
    except (SQLAlchemyError, KeyError, OSError) as exc:
        st.error(
            f"Tidak dapat terhubung ke database **{database}**. Periksa server MySQL, nama "
            "database, dan isi `.streamlit/secrets.toml`."
        )
        with st.expander("Detail teknis"):
            st.code(type(exc).__name__ + ": " + str(exc))
        st.stop()




def judul_dashboard(ikon: str, nama: str, deskripsi: str) -> None:
    kiri, kanan = st.columns([1, 12])
    kiri.markdown(f"<div style='font-size:2.6rem;line-height:1.1;padding-top:1.15rem'>{ikon}</div>", unsafe_allow_html=True)
    kanan.title(f"Dashboard: {nama}")
    kanan.caption(deskripsi)




def reset_filter(prefix: str) -> None:
    """Hapus state widget berawalan prefix sehingga filter kembali ke nilai awal."""
    for key in [k for k in st.session_state if k.startswith(prefix)]:
        del st.session_state[key]




def kpi(kolom, label: str, nilai: str, bantuan: str) -> None:
    with kolom:
        with st.container(border=True):
            st.metric(label, nilai, help=bantuan)




def rapikan(fig, tinggi: int = 360, legenda: bool = True):
    fig.update_layout(
        height=tinggi,
        margin=dict(l=10, r=10, t=10, b=90 if legenda else 10),
        legend=dict(orientation="h", yanchor="top", y=-0.28, x=0) if legenda else None,
        showlegend=legenda,
    )
    return fig




def kosong(pesan: str = "Tidak ada data untuk kombinasi filter ini.") -> None:
    st.info(pesan)




def panel_insight(butir: list[str]) -> None:
    with st.container(border=True):
        st.subheader("💡 Insight Utama")
        if not butir:
            st.write("Belum ada insight karena data kosong pada filter saat ini.")
        for b in butir:
            st.markdown(f"- {b}")




def pilih_rentang(kunci: str, awal, akhir):
    """Filter rentang tanggal. Kembalikan (mulai, akhir) atau hentikan halaman jika belum lengkap."""
    pilihan = st.date_input("Periode pesanan", value=(awal, akhir), min_value=awal, max_value=akhir, key=kunci)
    if not isinstance(pilihan, (tuple, list)) or len(pilihan) != 2:
        st.info("Pilih tanggal awal dan tanggal akhir.")
        st.stop()
    return pilihan






DB = "classicmodels"
siapkan_halaman(DB)
judul_dashboard("🚘", "Classicmodels",
                "Ringkasan analisis penjualan model kendaraan koleksi: produk, pelanggan, wilayah, dan pengiriman.")


# ---------- Opsi filter (query SQL) ----------
rentang = run(DB, "f01_rentang_tanggal")
if rentang.empty or pd.isna(rentang.loc[0, "tanggal_awal"]):
    st.warning("Tabel orders tidak berisi data.")
    st.stop()
tgl_min = pd.to_datetime(rentang.loc[0, "tanggal_awal"]).date()
tgl_max = pd.to_datetime(rentang.loc[0, "tanggal_akhir"]).date()
semua_line = run(DB, "f02_opsi_product_line")["product_line"].tolist()
semua_negara = run(DB, "f03_opsi_negara")["negara"].tolist()
semua_status = run(DB, "f04_opsi_status")["status"].tolist()


# ---------- Filter (di bagian atas halaman, sesuai wireframe) ----------
with st.container(border=True):
    f1, f2, f3, f4, f5 = st.columns([1.4, 1.4, 1.4, 1.4, 0.7], vertical_alignment="bottom")
    with f1:
        mulai, akhir = pilih_rentang("cm_tanggal", tgl_min, tgl_max)
    with f2:
        lines = st.multiselect("Product line", semua_line, default=semua_line, key="cm_lines")
    with f3:
        negara = st.multiselect("Negara pelanggan", semua_negara, default=semua_negara, key="cm_negara")
    with f4:
        status = st.multiselect("Status pesanan", semua_status, default=semua_status, key="cm_status")
    with f5:
        st.button("↺ Reset", on_click=reset_filter, args=("cm_",), width="stretch",
                  help="Kembalikan semua filter ke nilai awal")


if not (lines and negara and status):
    st.warning("Pilih sedikitnya satu product line, satu negara, dan satu status pesanan.")
    st.stop()


P = dict(start=str(mulai), end_excl=str(akhir + timedelta(days=1)),
         lines=lines, countries=negara, statuses=status)


# ---------- Ambil data (semua lewat query SQL berparameter) ----------
def ambil(nama: str, kolom_wajib: str) -> pd.DataFrame:
    """Jalankan query; beri pesan yang jelas bila kolom yang dibutuhkan tidak ada."""
    df = read_query(DB, SQL[nama].strip(), P)
    hilang = [kol for kol in kolom_wajib.split() if kol not in df.columns]
    if hilang:
        st.error(f"Query `{nama}` tidak menghasilkan kolom: {', '.join(hilang)}. "
                 "Periksa query itu di bagian SQL pada file ini.")
        st.stop()
    return df


kolom_pelanggan = "nama_pelanggan negara frekuensi_transaksi total_belanja"
royal = ambil("03_Pelanggan_Paling_Royal", kolom_pelanggan)
if royal.empty:
    kosong("Tidak ada pesanan untuk kombinasi filter ini. Ubah periode atau filter lain.")
    st.stop()


waktu = ambil("01_rentang_waktu_penjualan", "tahun_awal tahun_akhir total_tahun").iloc[0]
rekap = ambil("02_rekap_penjualanan_bulanan", "tahun bulan total_barang_terjual total_penjualan")
setia = ambil("04_Pelanggan_Paling_Setia", kolom_pelanggan)
pegawai = ambil("05_Kinerja_Pegawai", "nama_sales total_transaksi_dikirim tepat_waktu terlambat")
kirim = ambil("06_Ketepatan_Pengiriman", "nama_sales nama_pelanggan no_order selisih_hari")
laku = ambil("07_Barang_Paling_Laku", "productName tahun_2003 tahun_2004 tahun_2005 total_terjual")
semua_produk = ambil("08_Barang_Paling_Untung", "productName productLine total_terjual total_penjualan total_untung")
daerah = ambil("09_Daerah_Penjualan_Tertinggi", "negara kota total_penjualan")

untung = semua_produk.head(10)
per_line = (semua_produk.groupby("productLine", as_index=False)["total_penjualan"].sum()
            .sort_values("total_penjualan", ascending=False))

rekap["periode"] = (rekap["tahun"].astype(int).astype(str) + "-"
                    + rekap["bulan"].astype(int).astype(str).str.zfill(2))
daerah["daerah"] = daerah["kota"] + ", " + daerah["negara"]
terlambat = kirim[kirim["selisih_hari"] < 0]


# angka KPI dihitung dari query 03 (semua pelanggan) dan query 08 (semua produk)
total = float(royal["total_belanja"].sum())
pesanan = int(royal["frekuensi_transaksi"].sum())
laba = float(semua_produk["total_untung"].sum())
if abs(float(semua_produk["total_penjualan"].sum()) - total) > 1:
    st.error("Total query 08 tidak sama dengan query 03. Pastikan `LIMIT 10` sudah dihapus dari query 08.")
    st.stop()


# ---------- KPI ----------
c1, c2, c3, c4, c5 = st.columns(5)
kpi(c1, "Total Penjualan", usd(total), "SUM(quantityOrdered × priceEach) pada periode & filter terpilih.")
kpi(c2, "Jumlah Pesanan", angka(pesanan), "Jumlah frekuensi_transaksi dari query 03.")
kpi(c3, "Jumlah Pelanggan", angka(len(royal)), "Pelanggan unik yang memesan pada periode terpilih.")
kpi(c4, "Rata-rata Nilai Pesanan", usd(total / pesanan), "Total penjualan ÷ jumlah pesanan.")
kpi(c5, "Laba Kotor", usd(laba), f"Margin {persen(laba, total):.1f}% dari total penjualan.")
catatan = (f"Rentang waktu penjualan: {int(waktu['tahun_awal'])} sampai {int(waktu['tahun_akhir'])} "
           f"({int(waktu['total_tahun'])} tahun kalender).")
if akhir.month < 12:
    catatan += f" Data {akhir.year} pada filter ini hanya sampai bulan ke-{akhir.month}."
st.caption(catatan)


# ---------- Insight (dihitung dari data, ikut berubah mengikuti filter) ----------
insight = []
puncak = rekap.loc[rekap["total_penjualan"].idxmax()]
insight.append(f"Penjualan bulanan tertinggi terjadi pada **{puncak['periode']}** ({usd(puncak['total_penjualan'])}), "
               f"dibanding rata-rata bulanan {usd(rekap['total_penjualan'].mean())}.")
d1 = daerah.iloc[0]
insight.append(f"Daerah dengan penjualan tertinggi: **{d1['daerah']}** ({usd(d1['total_penjualan'])} atau "
               f"{persen(d1['total_penjualan'], total):.1f}% dari total).")
insight.append(f"Pelanggan paling royal: **{royal.iloc[0]['nama_pelanggan']}** ({usd(royal.iloc[0]['total_belanja'])}). "
               f"Paling setia: **{setia.iloc[0]['nama_pelanggan']}** "
               f"({angka(setia.iloc[0]['frekuensi_transaksi'])} transaksi).")
insight.append(f"Barang paling laku: **{laku.iloc[0]['productName']}** ({angka(laku.iloc[0]['total_terjual'])} unit). "
               f"Laba kotor terbesar: **{untung.iloc[0]['productName']}** ({usd(untung.iloc[0]['total_untung'])}).")
if not kirim.empty:
    insight.append(f"Dari {angka(len(kirim))} pesanan yang sudah dikirim, {angka(len(terlambat))} terlambat dikirim "
                   f"(ketepatan {persen(len(kirim) - len(terlambat), len(kirim)):.1f}%).")
t = per_line.iloc[0]
insight.append(f"Product line terbesar: **{t['productLine']}** "
               f"({persen(t['total_penjualan'], total):.1f}% dari total penjualan).")
panel_insight(insight)


# ---------- Tabel data hasil pengolahan SQL ----------
KOLOM_PELANGGAN = {
    "id_pelanggan": "No.", "nama_pelanggan": "Pelanggan", "negara": "Negara",
    "frekuensi_transaksi": "Frekuensi transaksi", "total_barang_dibeli": "Barang dibeli",
    "total_belanja": st.column_config.NumberColumn("Total belanja (USD)", format="$%.2f")}

st.subheader("📋 Tabel Data Hasil Pengolahan SQL")
st.caption("Kedua tabel ini adalah hasil query SQL pada database dan ikut berubah mengikuti filter.")
t1, t2 = st.columns(2)
with t1:
    st.markdown("**Rekap penjualan bulanan**")
    st.dataframe(rekap[["periode", "total_barang_terjual", "total_penjualan"]], hide_index=True, width="stretch",
                 column_config={"periode": "Bulan", "total_barang_terjual": "Barang terjual",
                                "total_penjualan": st.column_config.NumberColumn("Penjualan (USD)", format="$%.2f")})
with t2:
    st.markdown("**10 pelanggan paling royal**")
    st.dataframe(royal.head(10), hide_index=True, width="stretch", column_config=KOLOM_PELANGGAN)
with st.expander("Lihat query SQL yang digunakan untuk kedua tabel"):
    for nama_query in ("02_rekap_penjualanan_bulanan", "03_Pelanggan_Paling_Royal"):
        st.markdown(f"**{nama_query}**")
        st.code(SQL[nama_query].strip(), language="sql")


def batang(data, x: str, y: str, label_x: str, tinggi: int = 420):
    """Grafik batang horizontal, nilai terbesar di atas."""
    fig = px.bar(data, x=x, y=y, orientation="h", text_auto=".3s",
                 labels={x: label_x, y: ""}, color_discrete_sequence=[WARNA_UTAMA])
    fig.update_yaxes(categoryorder="total ascending")
    st.plotly_chart(rapikan(fig, tinggi, False), width="stretch")


tab_ring, tab_produk, tab_pel, tab_ops, tab_data, tab_tabel = st.tabs(
    ["📉 Ringkasan", "📦 Produk", "💂🏻‍♀️ Pelanggan & Wilayah", "🚚 Operasional", "🗂️ Tabel & Unduh", "🗃️ Tabel Database"])


# ---------- Tab Ringkasan ----------
with tab_ring:
    kiri, kanan = st.columns([1.7, 1])
    with kiri:
        st.subheader("Penjualan per bulan")
        fig = px.line(rekap, x="periode", y="total_penjualan", markers=True,
                      labels={"periode": "Bulan", "total_penjualan": "Penjualan (USD)"},
                      color_discrete_sequence=[WARNA_UTAMA])
        st.plotly_chart(rapikan(fig, 380, False), width="stretch")
    with kanan:
        st.subheader("Kontribusi product line")
        fig = px.pie(per_line, names="productLine", values="total_penjualan", hole=0.5,
                     color_discrete_sequence=px.colors.qualitative.Safe)
        fig.update_traces(textposition="inside", textinfo="percent")
        st.plotly_chart(rapikan(fig, 380), width="stretch")
    st.subheader("Barang terjual per bulan")
    fig = px.bar(rekap, x="periode", y="total_barang_terjual",
                 labels={"periode": "Bulan", "total_barang_terjual": "Unit"},
                 color_discrete_sequence=[WARNA_UTAMA])
    st.plotly_chart(rapikan(fig, 320, False), width="stretch")


# ---------- Tab Produk ----------
with tab_produk:
    st.subheader("10 barang paling laku per tahun (unit)")
    nama_tahun = {"tahun_2003": "2003", "tahun_2004": "2004", "tahun_2005": "2005"}
    if tgl_max.year == 2005 and tgl_max.month < 12:
        nama_tahun["tahun_2005"] = f"2005 (s.d. bulan ke-{tgl_max.month})"
    panjang = laku.melt(id_vars="productName", value_vars=list(nama_tahun), var_name="Tahun", value_name="Unit")
    panjang["Tahun"] = panjang["Tahun"].map(nama_tahun)
    fig = px.bar(panjang, x="Unit", y="productName", color="Tahun", orientation="h",
                 labels={"productName": ""}, color_discrete_sequence=[WARNA_UTAMA, "#e07b39", "#9bb7d4"])
    fig.update_yaxes(categoryorder="total ascending")
    st.plotly_chart(rapikan(fig, 460), width="stretch")
    st.subheader("10 barang dengan laba kotor terbesar")
    fig = px.bar(untung, x="total_untung", y="productName", color="productLine", orientation="h", text_auto=".3s",
                 labels={"total_untung": "Laba kotor (USD)", "productName": "", "productLine": "Product line"},
                 color_discrete_sequence=px.colors.qualitative.Safe)
    fig.update_yaxes(categoryorder="total ascending")
    st.plotly_chart(rapikan(fig, 460), width="stretch")
    st.dataframe(untung, hide_index=True, width="stretch", column_config={
        "productName": "Produk", "productLine": "Product line", "quantityInStock": "Stok",
        "buyPrice": "Harga beli", "avg_harga_jual": "Rata-rata harga jual",
        "total_terjual": "Unit terjual", "total_penjualan": "Penjualan (USD)", "total_untung": "Laba kotor (USD)"})


# ---------- Tab Pelanggan & Wilayah ----------
with tab_pel:
    a, b = st.columns(2)
    with a:
        st.subheader("Pelanggan paling royal")
        batang(royal.head(10), "total_belanja", "nama_pelanggan", "Total belanja (USD)")
    with b:
        st.subheader("Pelanggan paling setia")
        batang(setia.head(10), "frekuensi_transaksi", "nama_pelanggan", "Frekuensi transaksi")
    st.subheader("10 daerah dengan penjualan tertinggi")
    batang(daerah, "total_penjualan", "daerah", "Penjualan (USD)", 400)


# ---------- Tab Operasional ----------
with tab_ops:
    if kirim.empty:
        kosong("Tidak ada pesanan yang sudah dikirim pada filter ini.")
    else:
        a, b = st.columns(2)
        with a:
            st.subheader("Kinerja pegawai")
            panjang = pegawai.melt(id_vars="nama_sales", value_vars=["tepat_waktu", "terlambat"],
                                   var_name="Status", value_name="Pesanan")
            panjang["Status"] = panjang["Status"].map({"tepat_waktu": "Tepat waktu", "terlambat": "Terlambat"})
            fig = px.bar(panjang, x="Pesanan", y="nama_sales", color="Status", orientation="h",
                         labels={"nama_sales": "", "Pesanan": "Pesanan dikirim"},
                         color_discrete_map={"Tepat waktu": WARNA_UTAMA, "Terlambat": "#c0392b"})
            fig.update_yaxes(categoryorder="total ascending")
            st.plotly_chart(rapikan(fig, 500), width="stretch")
        with b:
            st.subheader("Ketepatan pengiriman")
            fig = px.histogram(kirim, x="selisih_hari", labels={"selisih_hari": "Selisih hari"},
                               color_discrete_sequence=[WARNA_UTAMA])
            fig.update_layout(yaxis_title="Jumlah pesanan", bargap=0.05)
            st.plotly_chart(rapikan(fig, 500, False), width="stretch")
            st.caption("Selisih = tanggal diminta tiba − tanggal dikirim. Positif berarti dikirim lebih awal, "
                       "negatif berarti terlambat dikirim.")
        st.markdown("**Pesanan yang terlambat dikirim**")
        if terlambat.empty:
            kosong("Tidak ada pesanan terlambat pada filter ini.")
        else:
            st.dataframe(terlambat, hide_index=True, width="stretch")


# ---------- Tab Tabel & Unduh ----------
with tab_data:
    kumpulan = {
        "Rekap penjualan bulanan": rekap, "Pelanggan paling royal": royal, "Pelanggan paling setia": setia,
        "Kinerja pegawai": pegawai, "Ketepatan pengiriman": kirim, "Barang paling laku": laku,
        "Barang paling untung": untung, "Daerah penjualan tertinggi": daerah,
        "Penjualan per product line": per_line,
    }
    pilih = st.selectbox("Pilih tabel hasil query", list(kumpulan))
    df = kumpulan[pilih]
    st.dataframe(df, hide_index=True, width="stretch")
    st.download_button("Unduh tabel (CSV)", df.to_csv(index=False).encode("utf-8-sig"),
                       file_name="classicmodels_" + pilih.lower().replace(" ", "_") + ".csv",
                       mime="text/csv")
    if st.button("Muat ulang data dari database"):
        read_query.clear()
        st.rerun()


# ---------- Tab Tabel Database ----------
with tab_tabel:
    st.subheader("Tabel pada database " + DB)
    st.caption("Isi dan struktur tabel asli, dibaca langsung dari MySQL (hanya baca, tidak mengubah data).")
    daftar = daftar_tabel(DB)
    pilih_t, pilih_n = st.columns([2, 1])
    nama_tabel = pilih_t.selectbox("Pilih tabel", daftar, key="tbl_cm_tabel")
    n_baris = pilih_n.slider("Jumlah baris ditampilkan", 5, 200, 20, key="tbl_cm_baris")
    total_baris, isi = isi_tabel(DB, nama_tabel, n_baris)
    struktur = struktur_tabel(DB, nama_tabel)
    m1, m2 = st.columns(2)
    m1.metric("Jumlah baris", angka(total_baris))
    m2.metric("Jumlah kolom", angka(len(struktur)))
    st.markdown("**Struktur kolom**")
    st.dataframe(struktur, hide_index=True, width="stretch")
    st.markdown(f"**Isi tabel** (menampilkan {len(isi)} dari {angka(total_baris)} baris)")
    st.dataframe(isi, hide_index=True, width="stretch")
    st.download_button("Unduh baris yang ditampilkan (CSV)", isi.to_csv(index=False).encode("utf-8-sig"),
                       file_name=f"{DB}_{nama_tabel}.csv", mime="text/csv")