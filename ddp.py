"""Subsistem 2: Pemeriksaan dan Pencatatan Kesehatan."""

from __future__ import annotations

from datetime import date

import pandas as pd
import streamlit as st

from data import get_peserta_list, is_kader, next_id

STATUS_GIZI_LIST = [
    "Gizi Baik",
    "Risiko Gizi Kurang",
    "Gizi Kurang", 
    "Risiko Gizi Lebih",
    "Normal", 
    "Risiko KEK (LILA < 23.5 cm)",
]


def estimasi_status_gizi(kategori: str, berat_badan: float, tinggi_badan: float, lila: float) -> str:
    """Menentukan indikator awal status gizi berdasarkan kategori dan hasil pengukuran."""
    if kategori == "Ibu Hamil":
        if 0 < lila < 23.5:
            return "Risiko KEK (LILA < 23.5 cm)"
        return "Normal"

    if tinggi_badan <= 0 or berat_badan <= 0:
        return "Normal"

    imt = berat_badan / ((tinggi_badan / 100.0) ** 2)
    if kategori == "Balita":
        if imt < 13.0:
            return "Gizi Kurang"
        if imt < 14.0:
            return "Risiko Gizi Kurang"
        if imt <= 18.5:
            return "Gizi Baik"
        return "Risiko Gizi Lebih"

    # Kategori Lansia
    if imt < 18.5:
        return "Gizi Kurang"
    if imt <= 25.0:
        return "Normal"
    return "Risiko Gizi Lebih"


def _render_riwayat_grafik(df_all: pd.DataFrame) -> None:
    """Menampilkan grafik pertumbuhan dan tabel riwayat pemeriksaan per peserta."""
    if df_all.empty:
        st.info("Belum ada catatan pemeriksaan.")
        return

    all_peserta = get_peserta_list(only_active=False)
    if not all_peserta:
        st.info("Belum ada data peserta.")
        return

    pilihan_grafik = st.selectbox(
        "Lihat Grafik & Riwayat Peserta",
        all_peserta,
        format_func=lambda r: f"{r['kode_peserta']} — {r['nama']} ({r['kategori']})",
        key="grafik_peserta_select",
    )
    df_user = df_all[df_all["kode_peserta"] == pilihan_grafik["kode_peserta"]].sort_values("tanggal")

    if df_user.empty:
        st.info("Peserta ini belum memiliki riwayat pemeriksaan.")
        return

    latest = df_user.iloc[-1]
    prev = df_user.iloc[-2] if len(df_user) > 1 else None
    delta_bb = f"{latest['berat_badan'] - prev['berat_badan']:+.1f} kg" if prev is not None else None
    delta_tb = f"{latest['tinggi_badan'] - prev['tinggi_badan']:+.1f} cm" if prev is not None else None

    m1, m2, m3 = st.columns(3)
    m1.metric("Berat Terakhir", f"{latest['berat_badan']:.1f} kg", delta=delta_bb)
    m2.metric("Tinggi Terakhir", f"{latest['tinggi_badan']:.1f} cm", delta=delta_tb)
    m3.metric("Status Terakhir", latest["status_gizi"])

    g1, g2 = st.columns(2)
    chart_df = df_user.set_index("tanggal")
    g1.subheader("Grafik Berat Badan (kg)")
    g1.line_chart(chart_df[["berat_badan"]])
    g2.subheader("Grafik Tinggi Badan (cm)")
    g2.line_chart(chart_df[["tinggi_badan"]])

    st.subheader("Tabel Riwayat Pemeriksaan")
    st.dataframe(
        df_user[
            [
                "tanggal",
                "berat_badan",
                "tinggi_badan",
                "lingkar_kepala",
                "lila",
                "suhu_tubuh",
                "status_gizi",
                "petugas",
                "catatan",
            ]
        ],
        hide_index=True,
        use_container_width=True,
    )


def render() -> None:
    """Menampilkan UI Subsistem 2: Pemeriksaan dan Pencatatan Kesehatan."""
    st.header("2️⃣ Pemeriksaan dan Pencatatan Kesehatan")
    st.caption("Subsistem 2 — Pencatatan penimbangan, pengukuran tinggi/LILA, indikator status gizi, dan grafik pertumbuhan.")

    peserta_aktif = get_peserta_list(only_active=True)
    if not peserta_aktif:
        st.warning("Belum ada peserta aktif. Silakan tambahkan peserta di Subsistem 1.")
        return

    df_all = pd.DataFrame(st.session_state.pemeriksaan)
    if not df_all.empty:
        df_all = df_all.sort_values(["tanggal", "id"], ascending=[False, False])

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Catatan Pemeriksaan", len(df_all))
    perlu_pantau = (
        int(df_all["status_gizi"].isin(["Risiko Gizi Kurang", "Gizi Kurang", "Risiko KEK (LILA < 23.5 cm)"]).sum())
        if not df_all.empty
        else 0
    )
    c2.metric("Perlu Pemantauan Gizi", perlu_pantau)
    c3.metric("Peserta Aktif Terdata", len(peserta_aktif))

    if not is_kader():
        st.info("🔒 Mode lihat untuk **Warga/Peserta**: pencatatan atau penghapusan data pemeriksaan hanya dapat dilakukan oleh Kader/Admin.")
        _render_riwayat_grafik(df_all)
        return

    tab_input, tab_riwayat, tab_kelola = st.tabs(
        ["📝 Input Pemeriksaan", "📈 Riwayat & Grafik Pertumbuhan", "🗑️ Kelola Data Pemeriksaan"]
    )

    with tab_input:
        peserta_dipilih = st.selectbox(
            "Pilih Peserta *",
            peserta_aktif,
            format_func=lambda r: f"{r['kode_peserta']} — {r['nama']} ({r['kategori']})",
            key="periksa_peserta_select",
        )

        with st.form("form_input_pemeriksaan", clear_on_submit=True):
            col_a, col_b, col_c = st.columns(3)
            tanggal_periksa = col_a.date_input("Tanggal Periksa *", value=date.today(), max_value=date.today())
            berat_badan = col_b.number_input("Berat Badan (kg) *", min_value=0.5, max_value=200.0, value=10.0, step=0.1)
            tinggi_badan = col_c.number_input("Tinggi / Panjang Badan (cm) *", min_value=20.0, max_value=220.0, value=80.0, step=0.5)

            col_d, col_e, col_f = st.columns(3)
            lingkar_kepala = col_d.number_input("Lingkar Kepala (cm)", min_value=0.0, max_value=80.0, value=0.0, step=0.1)
            lila = col_e.number_input("LILA (cm)", min_value=0.0, max_value=60.0, value=0.0, step=0.1)
            suhu_tubuh = col_f.number_input("Suhu Tubuh (°C)", min_value=34.0, max_value=42.0, value=36.5, step=0.1)

            rekomendasi = estimasi_status_gizi(peserta_dipilih["kategori"], berat_badan, tinggi_badan, lila)
            st.info(f"Indikator status otomatis awal: **{rekomendasi}** (dapat disesuaikan petugas di bawah)")

            col_g, col_h = st.columns(2)
            status_gizi = col_g.selectbox(
                "Status Gizi / Kesehatan *",
                STATUS_GIZI_LIST,
                index=STATUS_GIZI_LIST.index(rekomendasi) if rekomendasi in STATUS_GIZI_LIST else 0,
            )
            petugas = col_h.text_input("Nama Kader / Bidan *", value=st.session_state.current_user["nama"])
            catatan = st.text_area("Keluhan / Catatan Pemeriksaan", placeholder="Contoh: Nafsu makan baik, tumbuh sesuai KMS")

            if st.form_submit_button("Simpan Hasil Pemeriksaan", type="primary"):
                if not petugas.strip():
                    st.error("Nama kader/bidan wajib diisi.")
                else:
                    st.session_state.pemeriksaan.insert(
                        0,
                        {
                            "id": next_id("pemeriksaan"),
                            "kode_peserta": peserta_dipilih["kode_peserta"],
                            "nama_peserta": peserta_dipilih["nama"],
                            "kategori": peserta_dipilih["kategori"],
                            "tanggal": tanggal_periksa.isoformat(),
                            "berat_badan": float(berat_badan),
                            "tinggi_badan": float(tinggi_badan),
                            "lingkar_kepala": float(lingkar_kepala),
                            "lila": float(lila),
                            "suhu_tubuh": float(suhu_tubuh),
                            "status_gizi": status_gizi,
                            "petugas": petugas.strip(),
                            "catatan": catatan.strip(),
                        },
                    )
                    st.success(f"Pemeriksaan untuk **{peserta_dipilih['nama']}** berhasil disimpan.")
                    st.rerun()

    with tab_riwayat:
        _render_riwayat_grafik(df_all)

    with tab_kelola:
        if df_all.empty:
            st.info("Tidak ada data pemeriksaan untuk dikelola.")
            return

        st.dataframe(
            df_all[
                ["id", "tanggal", "kode_peserta", "nama_peserta", "berat_badan", "tinggi_badan", "status_gizi", "petugas"]
            ],
            hide_index=True,
            use_container_width=True,
        )
        opsi_hapus = df_all.to_dict(orient="records")
        pilih_hapus = st.selectbox(
            "Pilih catatan pemeriksaan yang ingin dihapus",
            opsi_hapus,
            format_func=lambda r: f"#{r['id']} | {r['tanggal']} — {r['nama_peserta']} (BB: {r['berat_badan']} kg)",
        )
        if st.button("Hapus Catatan Pemeriksaan", type="secondary"):
            st.session_state.pemeriksaan = [
                pm for pm in st.session_state.pemeriksaan if pm["id"] != pilih_hapus["id"]
            ]
            st.success("Catatan pemeriksaan berhasil dihapus.")
            st.rerun()