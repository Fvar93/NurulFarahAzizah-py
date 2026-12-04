#02_Standarisasi_Teks

# import library yang dibutuhkan
import pandas as pd
from pathlib import Path

# membaca data
df = pd.read_csv(Path("Data Bersih") / "data_bersih_1.csv")

# standarisasi teks pada kolom Indikator (dan Satuan)
df["Indikator"] = df["Indikator"].astype(str).str.strip().str.title()
df["Satuan"] = df["Satuan"].astype(str).str.strip().str.title()

# simpan hasil
df.to_csv(Path("Data Bersih") / "data_bersih_2.csv", index=False)