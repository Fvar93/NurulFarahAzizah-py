import math
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Dashboard Rumah Layak Huni", page_icon="🏠", layout="wide")
WARNA = {"Layak huni": "#1F7A6D", "Belum layak huni": "#E0A100"}


def angka(x):
    return f"{x:,.0f}".replace(",", ".")


def persen(x):
    return f"{x:.2f}%".replace(".", ",")


# ---------- DATA ----------
@st.cache_data
def load_data():
    df = pd.read_csv(Path(__file__).parent.parent / "P12_1305625031_NurulFarahAzizah" / "Data Bersih" / "data_bersih_2.csv")
    df = df.drop(columns=["_id", "_full_text"])
    for kolom in ["Tahun 2022", "Tahun 2023"]:
        # "-" menjadi kosong, koma desimal menjadi titik
        df[kolom] = pd.to_numeric(
            df[kolom].astype(str).str.replace(",", "."), errors="coerce"
        )
    return df


df = load_data()

# ---------- FILTER ----------
st.sidebar.header("🔎 Filter Data")
tahun = st.sidebar.selectbox("📅 Tahun", ["2023", "2022"])
kondisi = st.sidebar.multiselect("🏘️ Kondisi rumah", list(WARNA), default=list(WARNA))
target = st.sidebar.slider("🎯 Target rumah layak huni (%)", 85, 100, 95)

st.title("🏠 Dashboard Rumah Layak Huni")
st.caption("Kondisi ketersediaan rumah layak huni berdasarkan data yang sudah dibersihkan")

nilai = df.set_index("Indikator")[f"Tahun {tahun}"]
if nilai.isna().any():
    st.warning(f"Data tahun {tahun} belum tersedia. Pilih tahun 2023 di sebelah kiri.")
    st.stop()
if not kondisi:
    st.warning("Pilih minimal satu kondisi rumah.")
    st.stop()

total = nilai["Rumah"]
layak = nilai["Rumah Layak Huni"]
belum = total - layak
cakupan = layak / total * 100
kurang = max(math.ceil(total * target / 100) - layak, 0)

data = pd.DataFrame({"Kondisi": list(WARNA), "Jumlah": [layak, belum]})
data = data[data["Kondisi"].isin(kondisi)]
data["Persentase"] = data["Jumlah"] / total * 100

# ---------- KPI ----------
k1, k2, k3, k4 = st.columns(4)
k1.metric("🏘️ Total rumah", angka(total))
k2.metric("🔍 Rumah ditampilkan", angka(data["Jumlah"].sum()))
k3.metric("📊 Porsi dari total", persen(data["Persentase"].sum()))
k4.metric(f"🎯 Kurang untuk target {target}%", angka(kurang))

# ---------- GRAFIK ----------
st.divider()
tab1, tab2, tab3, tab4 = st.tabs(["📊 Jumlah Rumah", "🍩 Porsi", "🎯 Target", "📄 Data"])
with tab1:
    st.subheader("1. Berapa rumah yang layak dan belum layak huni?")
    pivot = data.pivot_table(index="Kondisi", values="Jumlah", aggfunc="sum").reset_index()
    fig = px.bar(pivot, x="Kondisi", y="Jumlah", color="Kondisi",
                 color_discrete_map=WARNA, text_auto=",.0f")
    fig.update_layout(showlegend=False, separators=",.")
    st.plotly_chart(fig)
with tab2:
    st.subheader("2. Seberapa besar porsi tiap kondisi dari total rumah?")
    porsi = pd.DataFrame({"Kondisi": list(WARNA), "Jumlah": [layak, belum]})
    fig = px.pie(porsi, names="Kondisi", values="Jumlah", hole=0.5, color="Kondisi",
                 color_discrete_map=WARNA)
    # kondisi yang tidak dipilih dibuat abu-abu
    fig.update_traces(marker_colors=[WARNA[k] if k in kondisi else "#D9D9D9"
                                     for k in porsi["Kondisi"]], sort=False)
    fig.update_layout(separators=",.")
    st.plotly_chart(fig)

with tab3:
    st.subheader("3. Berapa rumah yang harus diperbaiki untuk mencapai target?")
    daftar = sorted({90, 95, 100, target})
    skenario = pd.DataFrame({
        "Target": [f"{t}%" for t in daftar],
        "Rumah perlu diperbaiki": [max(math.ceil(total * t / 100) - layak, 0) for t in daftar],
    })
    fig = px.bar(skenario, x="Target", y="Rumah perlu diperbaiki", text_auto=",.0f",
                 color_discrete_sequence=[WARNA["Belum layak huni"]])
    fig.update_xaxes(type="category")
    fig.update_layout(separators=",.")
    st.plotly_chart(fig)

# ---------- KESIMPULAN & DATA ----------
st.info(f"💡 Pada {tahun}, {persen(cakupan)} rumah sudah layak huni. "
        f"Untuk mencapai {target}%, perlu memperbaiki {angka(kurang)} rumah lagi.")

with tab4:
    st.subheader("Data bersih")
    st.dataframe(df, hide_index=True)
