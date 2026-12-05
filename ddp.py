import streamlit as st
import pandas as pd
from datetime import datetime

# Judul aplikasi
st.set_page_config(
    page_title="Jumlah Pengeluaran Bulanan",
    page_icon="💰",
    layout="wide"
)

st.title("💰 Dashboard Pengeluaran Bulanan")
st.write("Aplikasi untuk memantau dan menganalisis pengeluaran setiap bulan.")

# Data pengeluaran minimal 20 baris
data = {
    "Tanggal": [
        "2026-01-01", "2026-01-03", "2026-01-05",
        "2026-01-07", "2026-01-09", "2026-01-12",
        "2026-01-15", "2026-01-18", "2026-01-20",
        "2026-01-23", "2026-02-01", "2026-02-03",
        "2026-02-05", "2026-02-08", "2026-02-10",
        "2026-02-13", "2026-02-15", "2026-02-18",
        "2026-02-21", "2026-02-25"
    ],
    "Kategori": [
        "Makanan", "Transportasi", "Belanja",
        "Pendidikan", "Makanan", "Hiburan",
        "Transportasi", "Makanan", "Belanja",
        "Pendidikan", "Makanan", "Transportasi",
        "Belanja", "Pendidikan", "Makanan",
        "Hiburan", "Transportasi", "Makanan",
        "Belanja", "Pendidikan"
    ],
    "Keterangan": [
        "Sarapan", "Ojek online", "Beli kebutuhan",
        "Beli buku", "Makan siang", "Nonton film",
        "Ongkos", "Makan malam", "Baju",
        "Alat tulis", "Sarapan", "Bensin",
        "Belanja bulanan", "Buku kuliah", "Makan siang",
        "Main game", "Ongkos", "Makan malam",
        "Perlengkapan", "Fotokopi"
    ],
    "Jumlah": [
        15000, 20000, 50000, 35000, 25000,
        40000, 15000, 30000, 75000, 20000,
        18000, 25000, 100000, 45000, 30000,
        50000, 20000, 28000, 60000, 15000
    ]
}

df = pd.DataFrame(data)
df["Tanggal"] = pd.to_datetime(df["Tanggal"])
df["Bulan"] = df["Tanggal"].dt.strftime("%B")

# Sidebar filter
st.sidebar.header("🔎 Filter Data")

bulan = st.sidebar.selectbox(
    "Pilih Bulan",
    ["Semua"] + list(df["Bulan"].unique())
)

kategori = st.sidebar.multiselect(
    "Pilih Kategori",
    df["Kategori"].unique(),
    default=list(df["Kategori"].unique())
)

# Proses filter
filtered_df = df.copy()

if bulan != "Semua":
    filtered_df = filtered_df[
        filtered_df["Bulan"] == bulan
    ]

filtered_df = filtered_df[
    filtered_df["Kategori"].isin(kategori)
]

# Dua metric
total = filtered_df["Jumlah"].sum()
transaksi = len(filtered_df)

col1, col2 = st.columns(2)

with col1:
    st.metric(
        "Total Pengeluaran",
        f"Rp {total:,.0f}"
    )

with col2:
    st.metric(
        "Jumlah Transaksi",
        f"{transaksi} transaksi"
    )

st.divider()

# Grafik pengeluaran berdasarkan kategori
st.subheader("📊 Grafik Pengeluaran Berdasarkan Kategori")

grafik = filtered_df.groupby(
    "Kategori"
)["Jumlah"].sum()

st.bar_chart(grafik)

# Tabel data
st.subheader("📋 Rincian Data Pengeluaran")

tampil = filtered_df[
    ["Tanggal", "Kategori", "Keterangan", "Jumlah"]
].copy()

tampil["Tanggal"] = tampil["Tanggal"].dt.strftime("%d-%m-%Y")
tampil["Jumlah"] = tampil["Jumlah"].apply(
    lambda x: f"Rp {x:,.0f}"
)

st.dataframe(tampil, use_container_width=True)

# Kesimpulan
st.subheader("📝 Kesimpulan")

if not filtered_df.empty:
    kategori_terbesar = (
        filtered_df.groupby("Kategori")["Jumlah"]
        .sum().idxmax()
    )

    st.write(
        f"Pengeluaran terbesar berasal dari kategori "
        f"**{kategori_terbesar}**."
    )
else:
    st.warning("Tidak ada data sesuai filter yang dipilih.")

st.caption("Dashboard Pengeluaran Bulanan - Dibuat menggunakan Python dan Streamlit")
