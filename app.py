
import streamlit as st
import pandas as pd
import psycopg2

# ==========================================
# 1. KONFIGURASI HALAMAN
# ==========================================

st.set_page_config(
    page_title="Data Integrasi Kakao Sumatera Utara",
    page_icon="🍫",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ==========================================
# 2. CUSTOM CSS
# ==========================================

st.markdown("""
<style>

/* Background utama */
.stApp {
    background: #f4f7f2;
    position: relative;
}

/* Background gambar kakao */
.stApp::before {
    content: "";
    position: fixed;
    inset: 0;
    background-image: url(
        "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQAlHKgin1DozdStHcf3iNfOAzMuRtgyTn-WTe6weGIYGs1otWdn9eVwrc&s=10"
    );
    background-size: cover;
    background-position: center;
    background-repeat: no-repeat;
    opacity: 0.15;
    z-index: 0;
    pointer-events: none;
}

.stApp > header,
.stApp > div {
    position: relative;
    z-index: 1;
}

/* Area konten */
.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1250px;
}

/* Hero header */
.hero {
    background: linear-gradient(
        120deg,
        #164b32,
        #28734b
    );
    padding: 35px 38px;
    border-radius: 18px;
    color: white;
    margin-bottom: 25px;
    box-shadow: 0 8px 25px rgba(22, 75, 50, 0.15);
}

.hero h1 {
    color: white;
    font-size: 34px;
    font-weight: 750;
    margin-bottom: 8px;
}

.hero p {
    color: #e0eee3;
    font-size: 15px;
    line-height: 1.7;
    margin-bottom: 0;
}

/* Label kecil pada hero */
.hero-tag {
    display: inline-block;
    background: rgba(255,255,255,0.15);
    padding: 6px 13px;
    border-radius: 20px;
    font-size: 12px;
    margin-bottom: 15px;
}

/* Judul bagian */
.section-title {
    color: #164b32;
    font-size: 22px;
    font-weight: 700;
    margin-top: 25px;
    margin-bottom: 15px;
}

/* Kartu statistik */
div[data-testid="stMetric"] {
    background: rgba(255,255,255,0.94);
    border: 1px solid #e0e9df;
    border-radius: 14px;
    padding: 20px;
    box-shadow: 0 4px 14px rgba(0,0,0,0.04);
}

div[data-testid="stMetricLabel"] {
    color: #637568;
    font-weight: 600;
}

div[data-testid="stMetricValue"] {
    color: #164b32;
    font-weight: 750;
}

/* Panel filter */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(255,255,255,0.94);
    border-radius: 14px;
    border-color: #e0e9df;
}

/* Input */
.stMultiSelect label {
    color: #254b35;
    font-weight: 600;
}

/* Tombol */
.stDownloadButton button {
    background: #1e7048;
    color: white;
    border: none;
    border-radius: 9px;
    padding: 10px 22px;
    font-weight: 600;
    transition: 0.2s;
}

.stDownloadButton button:hover {
    background: #155436;
    color: white;
    border: none;
}

/* Tabel */
div[data-testid="stDataFrame"] {
    border: 1px solid #dfe8df;
    border-radius: 12px;
    overflow: hidden;
}

/* Divider */
hr {
    border-color: #dce6dc;
}

/* Footer */
.footer {
    text-align: center;
    color: #718174;
    font-size: 12px;
    padding: 25px 0 5px 0;
}

/* Tampilan mobile */
@media (max-width: 768px) {
    .block-container {
        padding: 1rem;
    }

    .hero {
        padding: 25px 20px;
    }

    .hero h1 {
        font-size: 25px;
    }
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. HEADER WEBSITE
# ==========================================

st.markdown("""
<div class="hero">
    <div class="hero-tag">🍃 AGRIBUSINESS DATA DASHBOARD</div>
    <h1>🍫 Integrasi Data Kakao</h1>
    <p>
        Provinsi Sumatera Utara Tahun 2018–2022
        <br><br>
        Dashboard ini menyajikan hasil integrasi data
        produksi, produktivitas, dan luas tanaman kakao
        berdasarkan 33 kabupaten/kota di Provinsi
        Sumatera Utara. Data dari beberapa sumber
        disatukan dalam satu basis data agar lebih
        mudah diakses, ditelusuri, dan dianalisis.
    </p>
</div>
""", unsafe_allow_html=True)


# ==========================================
# 4. MENGAMBIL DATA DARI NEON
# ==========================================

@st.cache_data(ttl=60)
def load_data():

    conn = psycopg2.connect(
        st.secrets["DATABASE_URL"]
    )

    try:
        df = pd.read_sql_query("""
            SELECT
                kabupaten_kota AS "Kabupaten/Kota",
                tahun AS "Tahun",
                produksi AS "Produksi",
                produktivitas AS "Produktivitas",
                luas_tanaman AS "Luas Tanaman"
            FROM integrasi_agribisnis
            ORDER BY kabupaten_kota, tahun
        """, conn)

    finally:
        conn.close()

    return df


# ==========================================
# 5. DASHBOARD UTAMA
# ==========================================

try:

    df = load_data()

    if df.empty:
        st.warning("Belum terdapat data di dalam database Neon.")

    else:

        # Statistik
        st.markdown(
            '<div class="section-title">📊 Ringkasan Data</div>',
            unsafe_allow_html=True
        )

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                label="Total Data",
                value=f"{len(df):,}",
                help="Jumlah seluruh baris data"
            )

        with col2:
            st.metric(
                label="Kabupaten/Kota",
                value=df["Kabupaten/Kota"].nunique()
            )

        with col3:
            tahun_min = int(df["Tahun"].min())
            tahun_max = int(df["Tahun"].max())

            st.metric(
                label="Periode Data",
                value=f"{tahun_min}–{tahun_max}"
            )

        # ==================================
        # 6. FILTER DATA
        # ==================================

        st.markdown(
            '<div class="section-title">🔎 Filter Data</div>',
            unsafe_allow_html=True
        )

        with st.container(border=True):

            col_filter1, col_filter2 = st.columns(2)

            daftar_tahun = sorted(
                df["Tahun"].dropna().unique()
            )

            daftar_wilayah = sorted(
                df["Kabupaten/Kota"].dropna().unique()
            )

            with col_filter1:

                tahun_pilihan = st.multiselect(
                    "Pilih Tahun",
                    options=daftar_tahun,
                    default=daftar_tahun,
                    placeholder="Pilih tahun data"
                )

            with col_filter2:

                wilayah_pilihan = st.multiselect(
                    "Pilih Kabupaten/Kota",
                    options=daftar_wilayah,
                    placeholder="Pilih wilayah"
                )

        # ==================================
        # 7. PROSES FILTER
        # ==================================

        data_tampil = df.copy()

        if tahun_pilihan:
            data_tampil = data_tampil[
                data_tampil["Tahun"].isin(tahun_pilihan)
            ]

        if wilayah_pilihan:
            data_tampil = data_tampil[
                data_tampil["Kabupaten/Kota"].isin(
                    wilayah_pilihan
                )
            ]

        # ==================================
        # 8. TABEL DATA
        # ==================================

        st.markdown(
            '<div class="section-title">📋 Tabel Integrasi Data</div>',
            unsafe_allow_html=True
        )

        st.caption(
            f"Menampilkan {len(data_tampil)} dari {len(df)} baris data."
        )

        if not data_tampil.empty:

            st.dataframe(
                data_tampil,
                use_container_width=True,
                hide_index=True
            )

            # ==================================
            # 9. DOWNLOAD CSV
            # ==================================

            st.download_button(
                label="📥 Download Data CSV",
                data=data_tampil.to_csv(
                    index=False
                ).encode("utf-8"),
                file_name="data_integrasi_kakao_sumatera_utara.csv",
                mime="text/csv"
            )

        else:

            st.info(
                "Tidak ada data yang sesuai dengan filter yang dipilih."
            )

        # ==================================
        # 10. FOOTER
        # ==================================

        st.markdown("""
        <div class="footer">
            Integrasi Data Kakao Sumatera Utara
            <br>
            Periode 2018–2022 | Database Neon PostgreSQL
        </div>
        """, unsafe_allow_html=True)


except Exception as e:

    st.error(
        f"Gagal mengambil data dari Neon: {e}"
    )
