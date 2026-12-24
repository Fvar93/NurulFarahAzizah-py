# Revisi_P13
# Perbaikan dari P13/Analisis_Data.py: satuan Unit dan Persen tidak lagi dijumlahkan.

import pandas as pd
from pathlib import Path

folder = Path(__file__).parent

# 1. BACA DATA BERSIH (hanya dibaca, tidak diubah)
df = pd.read_csv(
    folder.parent / "P12_1305625031_NurulFarahAzizah" / "Data Bersih" / "data_bersih_2.csv"
)

# 2. UBAH KE ANGKA ("-" menjadi kosong, koma menjadi titik)
df["Tahun 2023"] = pd.to_numeric(
    df["Tahun 2023"].astype(str).str.replace(",", ".", regex=False), errors="coerce"
)
nilai = df.set_index("Indikator")["Tahun 2023"]

# 3. KPI YANG BENAR
total = nilai["Rumah"]
layak = nilai["Rumah Layak Huni"]  # bagian dari total rumah
belum = total - layak
cakupan = layak / total * 100

kpi = pd.DataFrame([{
    "total_rumah": int(total),
    "rumah_layak_huni": int(layak),
    "rumah_belum_layak_huni": int(belum),
    "cakupan_persen": round(cakupan, 2),
}])

# 4. PORSI PER KONDISI
porsi = pd.DataFrame({
    "kondisi": ["Layak huni", "Belum layak huni"],
    "unit": [int(layak), int(belum)],
    "persen": [round(cakupan, 2), round(100 - cakupan, 2)],
})

# 5. SIMPAN HASIL
output = folder / "Output Revisi"
output.mkdir(exist_ok=True)
kpi.to_csv(output / "kpi_utama_revisi.csv", index=False)
porsi.to_csv(output / "porsi_kondisi.csv", index=False)

print(kpi.to_string(index=False))
print()
print(porsi.to_string(index=False))
