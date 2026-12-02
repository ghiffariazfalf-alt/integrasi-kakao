import os
import streamlit as st
import pandas as pd
import psycopg2

st.set_page_config(
    page_title="Data Integrasi Kakao Sumatera Utara",
    page_icon="🌱",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background: white;
    position: relative;
}

.stApp::before {
    content: "";
    position: fixed;
    inset: 0;
    background-image: url("https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQAlHKgin1DozdStHcf3iNfOAzMuRtgyTn-WTe6weGIYGs1otWdn9eVwrc&s=10");
    background-size: cover;
    background-position: center;
    background-repeat: no-repeat;
    opacity: 0.10;
    z-index: 0;
    pointer-events: none;
}

.stApp > header,
.stApp > div {
    position: relative;
    z-index: 1;
}
</style>
""", unsafe_allow_html=True)

st.title("🍫 Integrasi Data Kakao")
st.subheader("Provinsi Sumatera Utara Tahun 2018–2022")

st.markdown("""
Website ini menyajikan hasil integrasi data agribisnis
berdasarkan kabupaten/kota di Provinsi Sumatera Utara.
Data yang ditampilkan mencakup produksi, produktivitas,
dan luas tanaman selama periode 2018–2022.

Integrasi dilakukan dengan menggabungkan beberapa sumber
data ke dalam satu basis data sehingga informasi dapat
ditampilkan secara terstruktur, dicari berdasarkan tahun
dan wilayah, serta diunduh dalam format CSV.
""")

@st.cache_data(ttl=60)
def load_data():
    conn = psycopg2.connect(st.secrets["DATABASE_URL"])
    try:
        df = pd.read_sql_query("""
            SELECT
                kabupaten_kota AS "Kabupaten/Kota",
                tahun AS "Tahun",
                produksi AS "Produksi",
                produktivitas AS "Produktivitas",
                luas_tanaman AS "Luas_Tanaman"
            FROM integrasi_agribisnis
            ORDER BY kabupaten_kota, tahun
        """, conn)
    finally:
        conn.close()
    return df

try:
    df = load_data()

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Data", len(df))
    col2.metric("Kabupaten/Kota", df["Kabupaten/Kota"].nunique())
    col3.metric("Rentang Tahun", "2018–2022")

    st.divider()
    st.subheader("Filter Data")

    c1, c2 = st.columns(2)

    daftar_tahun = sorted(df["Tahun"].unique())
    daftar_wilayah = sorted(df["Kabupaten/Kota"].unique())

    with c1:
        tahun_pilihan = st.multiselect(
            "Pilih Tahun",
            daftar_tahun,
            default=daftar_tahun
        )

    with c2:
        wilayah_pilihan = st.multiselect(
            "Pilih Kabupaten/Kota",
            daftar_wilayah
        )

    data_tampil = df.copy()

    if tahun_pilihan:
        data_tampil = data_tampil[
            data_tampil["Tahun"].isin(tahun_pilihan)
        ]

    if wilayah_pilihan:
        data_tampil = data_tampil[
            data_tampil["Kabupaten/Kota"].isin(wilayah_pilihan)
        ]

    st.divider()
    st.subheader("Tabel Integrasi Data")

    st.dataframe(
        data_tampil,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "📥 Download Data CSV",
        data=data_tampil.to_csv(index=False).encode("utf-8"),
        file_name="data_integrasi_agribisnis.csv",
        mime="text/csv"
    )

except Exception as e:
    st.error(f"Gagal mengambil data dari Neon: {e}")
