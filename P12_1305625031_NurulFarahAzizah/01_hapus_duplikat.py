#01_hapus_duplikat

# import library yang dibutuhkan
import pandas as pd
from pathlib import Path

# membaca data mentah
df = pd.read_csv(Path("Data Mentah.csv"))

# cek duplikat data
jumlah_duplikat_data = df.duplicated().sum()
print(f"jumlah data duplikat = {jumlah_duplikat_data}")
print()

# menghapus duplikat data
df = df.drop_duplicates()

# validasi duplikat data
jumlah_duplikat_data = df.duplicated().sum()
print(f"jumlah data duplikat setelah dilakukan drop_duplicates = {jumlah_duplikat_data}")
print()

# simpan hasil
df.to_csv(Path("Data Bersih") / "data_bersih_1.csv", index=False)