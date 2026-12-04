#Analisis_Data

# analisis.py
import pandas as pd
from pathlib import Path

# 1. BACA DATA BERSIH & SIAPKAN FOLDER OUTPUT CSV
df = pd.read_csv(
    Path("..") / "P12_1305625031_NurulFarahAzizah" / "Data Bersih" / "data_bersih_2.csv"
)
folder_output = Path("Output Analisis")
folder_output.mkdir(exist_ok=True)

print("Ukuran data:", df.shape)
print("Tipe data:\n", df.dtypes)

# Identifikasi kolom tahun (misal: 'Tahun 2022', 'Tahun 2023')
kolom_tahun = [col for col in df.columns if col.lower().startswith("tahun")]

for col in kolom_tahun:
    df[col] = pd.to_numeric(
        df[col].astype(str).str.replace(",", ".", regex=False).str.strip(),
        errors="coerce",
    )

# 2. KOLOM TURUNAN PERIODE (dari kolom tahunan ke format analisis)
df_long = df.melt(
    id_vars=[c for c in df.columns if c not in kolom_tahun],
    value_vars=kolom_tahun,
    var_name="label_tahun",
    value_name="nilai",
)

df_long["tahun"] = (
    df_long["label_tahun"]
    .astype(str)
    .str.extract(r"(\d{4})")
    .astype(float)
    .astype("Int64")
)
# Tanggal acuan awal tahun agar bertipe datetime seperti pola kolom waktu di materi
df_long["periode_tanggal"] = pd.to_datetime(
    df_long["tahun"].astype(str) + "-01-01", errors="coerce"
)

df_valid = df_long.dropna(subset=["nilai"]).copy()

# 3. KPI UTAMA (sum, nunique, rata-rata)
total_nilai = df_valid["nilai"].sum()
jumlah_baris_unik = df["_id"].nunique() if "_id" in df.columns else len(df)
jumlah_indikator = df["Indikator"].nunique() if "Indikator" in df.columns else 0
rata_rata_per_data = total_nilai / jumlah_baris_unik if jumlah_baris_unik > 0 else 0

kpi_tabel = pd.DataFrame([{
    "total_nilai": total_nilai,
    "jumlah_id_unik": jumlah_baris_unik,
    "jumlah_indikator_unik": jumlah_indikator,
    "rata_rata_per_id": rata_rata_per_data,
}])
kpi_tabel.to_csv(folder_output / "kpi_utama.csv", index=False)

# 4. RINGKASAN PER KELOMPOK (groupby + agg, urut dari terbesar)
ringkas_indikator = (
    df_valid.groupby("Indikator", as_index=False)
    .agg(
        total=("nilai", "sum"),
        banyak=("_id", "count") if "_id" in df_valid.columns else ("nilai", "count"),
        rata2=("nilai", "mean"),
    )
    .sort_values("total", ascending=False)
)
ringkas_indikator.to_csv(folder_output / "ringkas_per_indikator.csv", index=False)

# 5. TREN, PERTUMBUHAN (pct_change), PERINGKAT & PORSI
per_tahun = (
    df_valid.groupby("tahun", as_index=False)["nilai"]
    .sum()
    .sort_values("tahun")
)
per_tahun["pertumbuhan"] = per_tahun["nilai"].pct_change()
per_tahun.to_csv(folder_output / "tren_pertumbuhan_tahun.csv", index=False)

top5_indikator = (
    df_valid.groupby("Indikator")["nilai"]
    .sum()
    .nlargest(5)
    .reset_index()
)
top5_indikator.to_csv(folder_output / "top5_indikator.csv", index=False)

porsi_indikator = (
    df_valid["Indikator"]
    .value_counts(normalize=True)
    .reset_index()
)
porsi_indikator.columns = ["Indikator", "porsi"]
porsi_indikator.to_csv(folder_output / "porsi_indikator.csv", index=False)

# 6. TABEL SILANG (pivot_table dua kategori: Indikator vs tahun)
tabel_pivot = df_valid.pivot_table(
    index="Indikator",
    columns="tahun",
    values="nilai",
    aggfunc="sum",
    fill_value=0,
).reset_index()
tabel_pivot.to_csv(folder_output / "pivot_indikator_tahun.csv", index=False)

print("Selesai! Semua tabel CSV tersimpan di folder:", folder_output)