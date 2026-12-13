""""Dashboard Database 2: Northwind (penjualan produk makanan dan minuman)."""
from datetime import timedelta


import pandas as pd
import plotly.express as px
import streamlit as st
from sqlalchemy.exc import SQLAlchemyError


from db import daftar_tabel, isi_tabel, read_query, struktur_tabel, test_connection


# ---------- Query SQL (ditulis di file ini, tidak membaca folder queries) ----------
SQL = {
"f01_rentang_tanggal": """
SELECT MIN(orderDate) AS tanggal_awal, MAX(orderDate) AS tanggal_akhir FROM salesorder
""",

"f02_opsi_kategori": """
SELECT categoryName FROM category ORDER BY categoryName
""",

"f03_opsi_negara": """
SELECT DISTINCT country FROM customer ORDER BY country
""",

"f04_opsi_shipper": """
SELECT companyName FROM shipper ORDER BY companyName
""",

"n00_kpi_ringkasan": """
SELECT
    COUNT(DISTINCT so.orderId) AS jumlah_pesanan,
    COUNT(DISTINCT so.custId) AS jumlah_pelanggan,
    SUM(od.unitPrice * od.quantity * (1 - od.discount)) AS total_penjualan,
    SUM(od.quantity) AS unit_terjual
FROM salesorder so
JOIN orderdetail od
    ON so.orderId = od.orderId
JOIN customer c
    ON c.custId = so.custId
JOIN product p
    ON p.productId = od.productId
JOIN category cat
    ON cat.categoryId = p.categoryId
WHERE so.orderDate >= :start
    AND so.orderDate < :end_excl
    AND c.country IN :countries
    AND so.shipperid IN (SELECT shipperId FROM shipper WHERE companyName IN :shippers)
    AND cat.categoryName IN :categories
""",

"n01_rentang_waktu_penjualan": """
SELECT
    MIN(YEAR(so.orderDate)) AS tahun_awal,
    MAX(YEAR(so.orderDate)) AS tahun_akhir,
    COUNT(DISTINCT YEAR(so.orderDate)) AS total_tahun
FROM salesorder so
JOIN customer c
    ON c.custId = so.custId
WHERE so.orderDate >= :start
    AND so.orderDate < :end_excl
    AND c.country IN :countries
    AND so.shipperid IN (SELECT shipperId FROM shipper WHERE companyName IN :shippers)
    AND EXISTS (
        SELECT 1 FROM orderdetail d
        JOIN product pr ON pr.productId = d.productId
        JOIN category k ON k.categoryId = pr.categoryId
        WHERE d.orderId = so.orderId AND k.categoryName IN :categories
    )
""",

"n02_rekap_penjualan_bulanan": """
SELECT
    YEAR(so.orderDate) AS tahun,
    MONTH(so.orderDate) AS bulan,
    COUNT(DISTINCT so.orderId) AS jumlah_pesanan,
    SUM(od.quantity) AS jumlah_barang_terjual,
    SUM(od.unitPrice * od.quantity * (1 - od.discount)) AS total_penjualan
FROM salesorder so
JOIN orderdetail od
    ON so.orderId = od.orderId
JOIN customer c
    ON c.custId = so.custId
JOIN product p
    ON p.productId = od.productId
JOIN category cat
    ON cat.categoryId = p.categoryId
WHERE so.orderDate >= :start
    AND so.orderDate < :end_excl
    AND c.country IN :countries
    AND so.shipperid IN (SELECT shipperId FROM shipper WHERE companyName IN :shippers)
    AND cat.categoryName IN :categories
GROUP BY
    YEAR(so.orderDate),
    MONTH(so.orderDate)
ORDER BY
    tahun ASC,
    bulan ASC
""",

"n03_Pelanggan_Paling_Royal": """
SELECT
    c.custId,
    c.companyName,
    SUM(od.quantity * od.unitPrice * (1 - od.discount)) AS total_pembelian
FROM customer c
JOIN salesorder so
    ON c.custId = so.custId
JOIN orderdetail od
    ON so.orderId = od.orderId
JOIN product p
    ON p.productId = od.productId
JOIN category cat
    ON cat.categoryId = p.categoryId
WHERE so.orderDate >= :start
    AND so.orderDate < :end_excl
    AND c.country IN :countries
    AND so.shipperid IN (SELECT shipperId FROM shipper WHERE companyName IN :shippers)
    AND cat.categoryName IN :categories
GROUP BY c.custId, c.companyName
ORDER BY total_pembelian DESC
""",

"n04_Pelanggan_Paling_Setia": """
SELECT
    c.custId,
    c.companyName,
    COUNT(DISTINCT so.orderId) AS jumlah_transaksi
FROM customer c
JOIN salesorder so
    ON c.custId = so.custId
WHERE so.orderDate >= :start
    AND so.orderDate < :end_excl
    AND c.country IN :countries
    AND so.shipperid IN (SELECT shipperId FROM shipper WHERE companyName IN :shippers)
    AND EXISTS (
        SELECT 1 FROM orderdetail d
        JOIN product pr ON pr.productId = d.productId
        JOIN category k ON k.categoryId = pr.categoryId
        WHERE d.orderId = so.orderId AND k.categoryName IN :categories
    )
GROUP BY c.custId, c.companyName
ORDER BY jumlah_transaksi DESC, c.custId
""",

"n05_Kinerja_Pegawai": """
SELECT
    e.employeeId,
    CONCAT(e.firstname, ' ', e.lastname) AS nama_karyawan,
    COUNT(DISTINCT so.orderId) AS jumlah_pesanan,
    SUM(CASE
        WHEN so.shippedDate <= so.requiredDate THEN 1
        ELSE 0
    END) AS pengiriman_tepat_waktu,
    SUM(CASE
        WHEN so.shippedDate > so.requiredDate THEN 1
        ELSE 0
    END) AS pengiriman_terlambat,
    AVG(DATEDIFF(so.shippedDate, so.requiredDate)) AS rata_rata_selisih_hari
FROM salesorder so
JOIN employee e
    ON so.employeeId = e.employeeId
JOIN customer c
    ON c.custId = so.custId
WHERE so.orderDate >= :start
    AND so.orderDate < :end_excl
    AND c.country IN :countries
    AND so.shipperid IN (SELECT shipperId FROM shipper WHERE companyName IN :shippers)
    AND so.shippedDate IS NOT NULL
    AND EXISTS (
        SELECT 1 FROM orderdetail d
        JOIN product pr ON pr.productId = d.productId
        JOIN category k ON k.categoryId = pr.categoryId
        WHERE d.orderId = so.orderId AND k.categoryName IN :categories
    )
GROUP BY
    e.employeeId,
    e.firstname,
    e.lastname
ORDER BY jumlah_pesanan DESC
""",

"n06_Ketepatan_Pengiriman": """
SELECT
    CONCAT(e.firstname, ' ', e.lastname) AS nama_karyawan,
    c.companyName AS nama_pelanggan,
    so.orderId AS no_order,
    DATE(so.requiredDate) AS tanggal_diminta,
    DATE(so.shippedDate) AS tanggal_dikirim,
    DATEDIFF(so.shippedDate, so.requiredDate) AS selisih_hari
FROM salesorder so
JOIN employee e
    ON so.employeeId = e.employeeId
JOIN customer c
    ON c.custId = so.custId
WHERE so.orderDate >= :start
    AND so.orderDate < :end_excl
    AND c.country IN :countries
    AND so.shipperid IN (SELECT shipperId FROM shipper WHERE companyName IN :shippers)
    AND so.shippedDate IS NOT NULL
    AND EXISTS (
        SELECT 1 FROM orderdetail d
        JOIN product pr ON pr.productId = d.productId
        JOIN category k ON k.categoryId = pr.categoryId
        WHERE d.orderId = so.orderId AND k.categoryName IN :categories
    )
ORDER BY selisih_hari DESC
""",

"n07_Barang_Paling_Laku": """
SELECT
    p.productId,
    p.productName,
    c.categoryName,
    p.unitPrice AS harga_jual,
    SUM(od.quantity) AS jumlah_terjual,
    SUM(od.unitPrice * od.quantity * (1 - od.discount)) AS total_penjualan,
    AVG(od.discount) * 100 AS rata_rata_diskon_persen,
    SUM(CASE WHEN YEAR(so.orderDate) = 2006 THEN od.quantity ELSE 0 END) AS tahun_2006,
    SUM(CASE WHEN YEAR(so.orderDate) = 2007 THEN od.quantity ELSE 0 END) AS tahun_2007,
    SUM(CASE WHEN YEAR(so.orderDate) = 2008 THEN od.quantity ELSE 0 END) AS tahun_2008
FROM product p
JOIN category c
    ON p.categoryId = c.categoryId
JOIN orderdetail od
    ON p.productId = od.productId
JOIN salesorder so
    ON so.orderId = od.orderId
JOIN customer cu
    ON cu.custId = so.custId
WHERE so.orderDate >= :start
    AND so.orderDate < :end_excl
    AND cu.country IN :countries
    AND so.shipperid IN (SELECT shipperId FROM shipper WHERE companyName IN :shippers)
    AND c.categoryName IN :categories
GROUP BY
    p.productId,
    p.productName,
    c.categoryName,
    p.unitPrice
ORDER BY jumlah_terjual DESC
""",

"n08_Barang_Paling_Untung": """
SELECT
    p.productId,
    p.productName,
    c.categoryName,
    p.unitPrice AS harga_jual,
    SUM(od.quantity) AS jumlah_terjual,
    SUM(od.unitPrice * od.quantity * (1 - od.discount)) AS total_penjualan
FROM product p
JOIN category c
    ON p.categoryId = c.categoryId
JOIN orderdetail od
    ON p.productId = od.productId
JOIN salesorder so
    ON so.orderId = od.orderId
JOIN customer cu
    ON cu.custId = so.custId
WHERE so.orderDate >= :start
    AND so.orderDate < :end_excl
    AND cu.country IN :countries
    AND so.shipperid IN (SELECT shipperId FROM shipper WHERE companyName IN :shippers)
    AND c.categoryName IN :categories
GROUP BY
    p.productId,
    p.productName,
    c.categoryName,
    p.unitPrice
ORDER BY total_penjualan DESC
""",

"n09_Daerah_Penjualan_Tertinggi": """
SELECT
    c.country,
    c.city,
    COUNT(DISTINCT so.orderId) AS jumlah_transaksi,
    SUM(od.quantity * od.unitPrice * (1 - od.discount)) AS total_penjualan
FROM customer c
JOIN salesorder so
    ON c.custId = so.custId
JOIN orderdetail od
    ON so.orderId = od.orderId
JOIN product p
    ON p.productId = od.productId
JOIN category cat
    ON cat.categoryId = p.categoryId
WHERE so.orderDate >= :start
    AND so.orderDate < :end_excl
    AND c.country IN :countries
    AND so.shipperid IN (SELECT shipperId FROM shipper WHERE companyName IN :shippers)
    AND cat.categoryName IN :categories
GROUP BY c.country, c.city
ORDER BY total_penjualan DESC
""",
}


def jalankan(nama: str, **params) -> pd.DataFrame:
    return read_query(DB, SQL[nama].strip(), params)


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


def perbaiki_teks(x):
    """Rapikan teks yang salah encoding saat impor, misalnya 'MÃ©xico' menjadi 'México'."""
    if isinstance(x, str) and "Ã" in x:
        try:
            return x.encode("cp1252").decode("utf-8")
        except UnicodeError:
            return x
    return x


DB = "northwind"
siapkan_halaman(DB)
judul_dashboard("🍮", "Northwind",
                "Ringkasan analisis penjualan: perkembangan, produk, pelanggan, daerah, dan pengiriman.")


# ---------- Opsi filter (query SQL) ----------
rentang = jalankan("f01_rentang_tanggal")
if rentang.empty or pd.isna(rentang.iloc[0, 0]):
    st.warning("Tabel salesorder tidak berisi data.")
    st.stop()
tgl_min = pd.to_datetime(rentang.iloc[0, 0]).date()
tgl_max = pd.to_datetime(rentang.iloc[0, 1]).date()
semua_kategori = jalankan("f02_opsi_kategori").iloc[:, -1].tolist()
semua_negara = jalankan("f03_opsi_negara").iloc[:, -1].tolist()
semua_shipper = jalankan("f04_opsi_shipper").iloc[:, -1].tolist()


# ---------- Filter ----------
with st.container(border=True):
    f1, f2, f3, f4, f5 = st.columns([1.4, 1.4, 1.4, 1.4, 0.7], vertical_alignment="bottom")
    with f1:
        mulai, akhir = pilih_rentang("nw_tanggal", tgl_min, tgl_max)
    with f2:
        kategori = st.multiselect("Kategori produk", semua_kategori, default=semua_kategori, key="nw_kategori")
    with f3:
        negara = st.multiselect("Negara pelanggan", semua_negara, default=semua_negara, key="nw_negara")
    with f4:
        shipper = st.multiselect("Jasa pengiriman", semua_shipper, default=semua_shipper, key="nw_shipper")
    with f5:
        st.button("↺ Reset", on_click=reset_filter, args=("nw_",), width="stretch",
                  help="Kembalikan semua filter ke nilai awal")


if not (kategori and negara and shipper):
    st.warning("Pilih sedikitnya satu kategori, satu negara, dan satu jasa pengiriman.")
    st.stop()


P = dict(start=str(mulai), end_excl=str(akhir + timedelta(days=1)),
         categories=kategori, countries=negara, shippers=shipper)


# ---------- Ambil data (semua lewat query SQL berparameter) ----------
def ambil(nama: str, kolom_wajib: str) -> pd.DataFrame:
    """Jalankan query; beri pesan yang jelas bila kolom yang dibutuhkan tidak ada."""
    df = jalankan(nama, **P).copy()
    hilang = [kol for kol in kolom_wajib.split() if kol not in df.columns]
    if hilang:
        st.error(f"Query `{nama}` tidak menghasilkan kolom: {', '.join(hilang)}. "
                 "Periksa query itu di bagian SQL pada file ini.")
        st.stop()
    for kol in ("productName", "companyName", "nama_pelanggan", "city", "country"):
        if kol in df.columns:
            df[kol] = df[kol].map(perbaiki_teks)
    return df


k = ambil("n00_kpi_ringkasan", "jumlah_pesanan jumlah_pelanggan total_penjualan unit_terjual").iloc[0]
if int(k["jumlah_pesanan"]) == 0:
    kosong("Tidak ada pesanan untuk kombinasi filter ini. Ubah periode atau filter lain.")
    st.stop()


waktu = ambil("n01_rentang_waktu_penjualan", "tahun_awal tahun_akhir total_tahun").iloc[0]
rekap = ambil("n02_rekap_penjualan_bulanan", "tahun bulan jumlah_pesanan jumlah_barang_terjual total_penjualan")
royal = ambil("n03_Pelanggan_Paling_Royal", "companyName total_pembelian")
setia = ambil("n04_Pelanggan_Paling_Setia", "companyName jumlah_transaksi")
pegawai = ambil("n05_Kinerja_Pegawai", "nama_karyawan jumlah_pesanan pengiriman_tepat_waktu pengiriman_terlambat")
kirim = ambil("n06_Ketepatan_Pengiriman", "nama_karyawan nama_pelanggan no_order selisih_hari")
barang = ambil("n07_Barang_Paling_Laku", "productName jumlah_terjual tahun_2006 tahun_2007 tahun_2008")
semua_produk = ambil("n08_Barang_Paling_Untung", "productName categoryName jumlah_terjual total_penjualan")
daerah = ambil("n09_Daerah_Penjualan_Tertinggi", "country city jumlah_transaksi total_penjualan")


rekap["periode"] = (rekap["tahun"].astype(int).astype(str) + "-"
                    + rekap["bulan"].astype(int).astype(str).str.zfill(2))
for df, kolom in ((rekap, ["jumlah_pesanan", "jumlah_barang_terjual"]),
                  (barang, ["jumlah_terjual", "tahun_2006", "tahun_2007", "tahun_2008"]),
                  (pegawai, ["pengiriman_tepat_waktu", "pengiriman_terlambat"])):
    df[kolom] = df[kolom].astype(int)
daerah["daerah"] = daerah["city"] + ", " + daerah["country"]
terlambat = kirim[kirim["selisih_hari"] > 0]
top_penjualan = semua_produk.sort_values("total_penjualan", ascending=False).head(10)
per_kategori = (semua_produk.groupby("categoryName", as_index=False)["total_penjualan"].sum()
                .sort_values("total_penjualan", ascending=False))

# bulan terakhir belum penuh bila tanggal akhir bukan hari terakhir bulan; jangan digambar di grafik bulanan
belum_penuh = (akhir + timedelta(days=1)).month == akhir.month
penuh = rekap[rekap["periode"] != f"{akhir:%Y-%m}"] if belum_penuh else rekap
if penuh.empty:
    penuh, belum_penuh = rekap, False


total = float(k["total_penjualan"])
pesanan = int(k["jumlah_pesanan"])


# ---------- KPI ----------
# angka KPI diperkecil sedikit supaya tidak terpotong di layar laptop
st.markdown("<style>[data-testid='stMetricValue']{font-size:1.6rem}</style>", unsafe_allow_html=True)
c1, c2, c3, c4, c5 = st.columns([1.5, 1, 1, 1.3, 1.1])
kpi(c1, "Total Penjualan", usd(total), "SUM(unitPrice × quantity × (1 − discount)) pada periode & filter terpilih.")
kpi(c2, "Jumlah Pesanan", angka(pesanan), "COUNT(DISTINCT orderId).")
kpi(c3, "Jumlah Pelanggan", angka(k["jumlah_pelanggan"]), "Pelanggan unik yang memesan pada periode terpilih.")
kpi(c4, "Rata-rata Nilai Pesanan", usd(total / pesanan), "Total penjualan ÷ jumlah pesanan.")
kpi(c5, "Unit Terjual", angka(k["unit_terjual"]), "SUM(quantity). Laba tidak bisa dihitung.")
catatan = (f"Rentang waktu penjualan: {int(waktu['tahun_awal'])} sampai {int(waktu['tahun_akhir'])} "
           f"({int(waktu['total_tahun'])} tahun kalender).")
if belum_penuh:
    catatan += (f" Bulan {akhir:%Y-%m} baru sampai tanggal {akhir.day}, jadi tidak digambar di grafik bulanan "
                "(angkanya tetap ada di tabel).")
st.caption(catatan)


# ---------- Insight (dihitung dari data, ikut berubah mengikuti filter) ----------
insight = []
puncak = penuh.loc[penuh["total_penjualan"].idxmax()]
insight.append(f"Penjualan bulanan tertinggi terjadi pada **{puncak['periode']}** ({usd(puncak['total_penjualan'])}), "
               f"dibanding rata-rata bulanan {usd(penuh['total_penjualan'].mean())}.")
d1 = daerah.iloc[0]
ramai = daerah.sort_values("jumlah_transaksi", ascending=False).iloc[0]
insight.append(f"Daerah dengan penjualan tertinggi: **{d1['daerah']}** ({usd(d1['total_penjualan'])}); transaksi "
               f"terbanyak: **{ramai['daerah']}** ({angka(ramai['jumlah_transaksi'])}).")
insight.append(f"Pelanggan paling royal: **{royal.iloc[0]['companyName']}** ({usd(royal.iloc[0]['total_pembelian'])}). "
               f"Paling setia: **{setia.iloc[0]['companyName']}** "
               f"({angka(setia.iloc[0]['jumlah_transaksi'])} transaksi).")
insight.append(f"Barang paling laku: **{barang.iloc[0]['productName']}** ({angka(barang.iloc[0]['jumlah_terjual'])} unit). "
               f"Penjualan tertinggi: **{top_penjualan.iloc[0]['productName']}** "
               f"({usd(top_penjualan.iloc[0]['total_penjualan'])}).")
if not kirim.empty:
    insight.append(f"Dari {angka(len(kirim))} pesanan yang sudah dikirim, {angka(len(terlambat))} terlambat dikirim "
                   f"(ketepatan {persen(len(kirim) - len(terlambat), len(kirim)):.1f}%).")
k1 = per_kategori.iloc[0]
insight.append(f"Kategori terbesar: **{k1['categoryName']}** "
               f"({persen(k1['total_penjualan'], total):.1f}% dari total penjualan).")
panel_insight(insight)


# ---------- Tabel data hasil pengolahan SQL ----------
def uang(label: str):
    return st.column_config.NumberColumn(label, format="$%.2f")


KOLOM = {
    "periode": "Bulan", "jumlah_pesanan": "Jumlah pesanan", "jumlah_barang_terjual": "Barang terjual",
    "total_penjualan": uang("Penjualan (USD)"), "custId": "No.", "companyName": "Pelanggan",
    "total_pembelian": uang("Total belanja (USD)"), "jumlah_transaksi": "Frekuensi transaksi",
    "productId": "No.", "productName": "Produk", "categoryName": "Kategori", "harga_jual": uang("Harga daftar"),
    "jumlah_terjual": "Unit terjual", "country": "Negara", "city": "Kota",
    "rata_rata_diskon_persen": st.column_config.NumberColumn("Rata-rata diskon (%)", format="%.2f"),
    "tahun_2006": "2006", "tahun_2007": "2007", "tahun_2008": "2008"}

st.subheader("📋 Tabel Data Hasil Pengolahan SQL")
st.caption("Kedua tabel ini adalah hasil query SQL pada database dan ikut berubah mengikuti filter.")
t1, t2 = st.columns(2)
with t1:
    st.markdown("**Rekap penjualan bulanan**")
    st.dataframe(rekap[["periode", "jumlah_barang_terjual", "total_penjualan"]], hide_index=True, width="stretch",
                 column_config=KOLOM)
with t2:
    st.markdown("**10 pelanggan paling royal**")
    st.dataframe(royal.head(10), hide_index=True, width="stretch", column_config=KOLOM)
with st.expander("Lihat query SQL yang digunakan untuk kedua tabel"):
    for nama_query in ("n02_rekap_penjualan_bulanan", "n03_Pelanggan_Paling_Royal"):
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
        fig = px.line(penuh, x="periode", y="total_penjualan", markers=True,
                      labels={"periode": "Bulan", "total_penjualan": "Penjualan (USD)"},
                      color_discrete_sequence=[WARNA_UTAMA])
        st.plotly_chart(rapikan(fig, 380, False), width="stretch")
    with kanan:
        st.subheader("Kontribusi kategori produk")
        fig = px.pie(per_kategori, names="categoryName", values="total_penjualan", hole=0.5,
                     color_discrete_sequence=px.colors.qualitative.Safe)
        fig.update_traces(textposition="inside", textinfo="percent")
        st.plotly_chart(rapikan(fig, 380), width="stretch")
    st.subheader("Barang terjual per bulan")
    fig = px.bar(penuh, x="periode", y="jumlah_barang_terjual",
                 labels={"periode": "Bulan", "jumlah_barang_terjual": "Unit"},
                 color_discrete_sequence=[WARNA_UTAMA])
    st.plotly_chart(rapikan(fig, 320, False), width="stretch")


# ---------- Tab Produk ----------
with tab_produk:
    st.subheader("10 barang paling laku per tahun (unit)")
    bulan = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
    nama_tahun = {"tahun_2006": "2006", "tahun_2007": "2007", "tahun_2008": "2008"}
    if tgl_min.year == 2006 and tgl_min.month > 1:
        nama_tahun["tahun_2006"] = f"2006 (mulai {bulan[tgl_min.month - 1]})"
    if tgl_max.year == 2008 and tgl_max.month < 12:
        nama_tahun["tahun_2008"] = f"2008 (s.d. {tgl_max.day} {bulan[tgl_max.month - 1]})"
    panjang = barang.head(10).melt(id_vars="productName", value_vars=list(nama_tahun),
                                   var_name="Tahun", value_name="Unit")
    panjang["Tahun"] = panjang["Tahun"].map(nama_tahun)
    fig = px.bar(panjang, x="Unit", y="productName", color="Tahun", orientation="h",
                 labels={"productName": ""}, color_discrete_sequence=[WARNA_UTAMA, "#e07b39", "#9bb7d4"])
    fig.update_yaxes(categoryorder="total ascending")
    st.plotly_chart(rapikan(fig, 460), width="stretch")
    st.subheader("10 barang dengan penjualan tertinggi")
    fig = px.bar(top_penjualan, x="total_penjualan", y="productName", color="categoryName", orientation="h",
                 text_auto=".3s", color_discrete_sequence=px.colors.qualitative.Safe,
                 labels={"total_penjualan": "Penjualan (USD)", "productName": "", "categoryName": "Kategori"})
    fig.update_yaxes(categoryorder="total ascending")
    st.plotly_chart(rapikan(fig, 460), width="stretch")
    st.dataframe(top_penjualan, hide_index=True, width="stretch", column_config=KOLOM)


# ---------- Tab Pelanggan & Wilayah ----------
with tab_pel:
    a, b = st.columns(2)
    with a:
        st.subheader("Pelanggan paling royal")
        batang(royal.head(10), "total_pembelian", "companyName", "Total belanja (USD)")
    with b:
        st.subheader("Pelanggan paling setia")
        batang(setia.head(10), "jumlah_transaksi", "companyName", "Frekuensi transaksi")
    st.subheader("10 daerah dengan penjualan tertinggi")
    batang(daerah.head(10), "total_penjualan", "daerah", "Penjualan (USD)", 400)


# ---------- Tab Operasional ----------
with tab_ops:
    if kirim.empty:
        kosong("Tidak ada pesanan yang sudah dikirim pada filter ini.")
    else:
        a, b = st.columns(2)
        with a:
            st.subheader("Kinerja karyawan")
            panjang = pegawai.melt(id_vars="nama_karyawan",
                                   value_vars=["pengiriman_tepat_waktu", "pengiriman_terlambat"],
                                   var_name="Status", value_name="Pesanan")
            panjang["Status"] = panjang["Status"].map({"pengiriman_tepat_waktu": "Tepat waktu",
                                                       "pengiriman_terlambat": "Terlambat"})
            fig = px.bar(panjang, x="Pesanan", y="nama_karyawan", color="Status", orientation="h",
                         labels={"nama_karyawan": "", "Pesanan": "Pesanan dikirim"},
                         color_discrete_map={"Tepat waktu": WARNA_UTAMA, "Terlambat": "#c0392b"})
            fig.update_yaxes(categoryorder="total ascending")
            st.plotly_chart(rapikan(fig, 500), width="stretch")
        with b:
            st.subheader("Ketepatan pengiriman")
            fig = px.histogram(kirim, x="selisih_hari", labels={"selisih_hari": "Selisih hari"},
                               color_discrete_sequence=[WARNA_UTAMA])
            fig.update_layout(yaxis_title="Jumlah pesanan", bargap=0.05)
            st.plotly_chart(rapikan(fig, 500, False), width="stretch")
            st.caption("Selisih = tanggal dikirim − tanggal diminta. Negatif berarti dikirim lebih awal, "
                       "positif berarti terlambat dikirim.")
        st.markdown("**Pesanan yang terlambat dikirim**")
        if terlambat.empty:
            kosong("Tidak ada pesanan terlambat pada filter ini.")
        else:
            st.dataframe(terlambat, hide_index=True, width="stretch")


# ---------- Tab Tabel & Unduh ----------
with tab_data:
    kumpulan = {
        "Rekap penjualan bulanan": rekap, "Pelanggan paling royal": royal, "Pelanggan paling setia": setia,
        "Kinerja karyawan": pegawai, "Ketepatan pengiriman": kirim, "Barang paling laku": barang,
        "Barang penjualan tertinggi": top_penjualan, "Daerah penjualan tertinggi": daerah,
        "Penjualan per kategori": per_kategori,
    }
    pilih = st.selectbox("Pilih tabel hasil query", list(kumpulan), key="nw_pilih")
    df = kumpulan[pilih]
    st.dataframe(df, hide_index=True, width="stretch")
    st.download_button("Unduh tabel (CSV)", df.to_csv(index=False).encode("utf-8-sig"),
                       file_name="northwind_" + pilih.lower().replace(" ", "_") + ".csv",
                       mime="text/csv")
    if st.button("Muat ulang data dari database", key="nw_muat"):
        read_query.clear()
        st.rerun()


# ---------- Tab Tabel Database ----------
with tab_tabel:
    st.subheader("Tabel pada database " + DB)
    st.caption("Isi dan struktur tabel asli, dibaca langsung dari MySQL (hanya baca, tidak mengubah data).")
    daftar = daftar_tabel(DB)
    pilih_t, pilih_n = st.columns([2, 1])
    nama_tabel = pilih_t.selectbox("Pilih tabel", daftar, key="tbl_nw_tabel")
    n_baris = pilih_n.slider("Jumlah baris ditampilkan", 5, 200, 20, key="tbl_nw_baris")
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