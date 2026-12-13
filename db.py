"""Koneksi SQLAlchemy (read-only) dan helper query untuk dua database: classicmodels & northwind.

Host, user, dan password dibaca dari .streamlit/secrets.toml (bagian [mysql]); nama database
dipilih di kode saat memanggil fungsi. Kredensial tidak pernah ditulis langsung di source code.
"""
import re
from decimal import Decimal
from pathlib import Path

import pandas as pd
import streamlit as st
from sqlalchemy import bindparam, create_engine, text
from sqlalchemy.engine import URL

QUERY_DIR = Path(__file__).parent / "queries"


@st.cache_resource
def get_engine(database: str):
    """Satu Engine per database (di-cache). Contoh: get_engine("classicmodels")."""
    # Format utama: [mysql]. Format lama (satu bagian per database) tetap diterima.
    config = st.secrets[database] if database in st.secrets else st.secrets["mysql"]
    url = URL.create(
        drivername="mysql+pymysql",
        username=config["user"],
        password=config["password"],
        host=config.get("host", "localhost"),
        port=int(config.get("port", 3306)),
        database=database,
    )
    return create_engine(url, pool_pre_ping=True, pool_recycle=1800)


def load_sql(folder: str, name: str) -> str:
    """Baca file queries/<folder>/<name>.sql."""
    return (QUERY_DIR / folder / f"{name}.sql").read_text(encoding="utf-8").strip().rstrip(";")


def _decimal_to_float(df: pd.DataFrame) -> pd.DataFrame:
    """MySQL DECIMAL dibaca sebagai Decimal; ubah ke float agar bisa dihitung dan diplot."""
    for col in df.columns:
        if df[col].dtype == object:
            terisi = df[col].dropna()
            if not terisi.empty and isinstance(terisi.iloc[0], Decimal):
                df[col] = df[col].astype(float)
    return df


@st.cache_data(ttl=600, show_spinner="Memuat data dari database...")
def read_query(database: str, query: str, params: dict | None = None) -> pd.DataFrame:
    """Jalankan SELECT berparameter. Parameter bertipe list/tuple dipakai untuk klausa IN."""
    params = params or {}
    dipakai = set(re.findall(r"(?<![:\w]):([A-Za-z_]\w*)", query))
    params = {k: v for k, v in params.items() if k in dipakai}
    stmt = text(query)
    expanding = [bindparam(k, expanding=True) for k, v in params.items() if isinstance(v, (list, tuple))]
    if expanding:
        stmt = stmt.bindparams(*expanding)
    with get_engine(database).connect() as conn:
        df = pd.read_sql_query(stmt, conn, params=params)
    return _decimal_to_float(df)


def run(database: str, name: str, folder: str | None = None, **params) -> pd.DataFrame:
    """Muat queries/<folder>/<name>.sql lalu jalankan. folder bawaan = nama database."""
    return read_query(database, load_sql(folder or database, name), params)


def test_connection(database: str) -> bool:
    with get_engine(database).connect() as conn:
        return conn.execute(text("SELECT 1")).scalar_one() == 1


def daftar_tabel(database: str) -> list[str]:
    """Nama semua tabel pada database (dibaca dari information_schema)."""
    return run(database, "daftar_tabel", folder="common")["tabel"].tolist()


def struktur_tabel(database: str, tabel: str) -> pd.DataFrame:
    """Nama kolom, tipe data, dan jenis kunci dari satu tabel."""
    return run(database, "struktur_tabel", folder="common", tabel=tabel)


def isi_tabel(database: str, tabel: str, n: int = 20) -> tuple[int, pd.DataFrame]:
    """Jumlah baris total dan n baris pertama dari satu tabel.

    Nama tabel tidak boleh dikirim sebagai parameter SQL, jadi nama itu divalidasi terhadap
    daftar tabel milik database sebelum disisipkan ke query.
    """
    if tabel not in daftar_tabel(database):
        raise ValueError(f"Tabel tidak dikenal: {tabel}")
    jumlah = int(read_query(database, f"SELECT COUNT(*) AS jumlah FROM `{tabel}`").iloc[0, 0])
    df = read_query(database, f"SELECT * FROM `{tabel}` LIMIT :n", {"n": int(n)}).copy()
    for col in df.columns:  # kolom biner (mis. gambar) diganti keterangan agar bisa ditampilkan
        if df[col].dtype == object:
            df[col] = df[col].map(
                lambda v: f"<biner {len(v)} byte>" if isinstance(v, (bytes, bytearray)) else v)
    return jumlah, df
