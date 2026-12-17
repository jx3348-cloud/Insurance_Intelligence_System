
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent

file_path = BASE_DIR / "data" / "cdc_extracted_text.csv"

for encoding in ["utf-8-sig", "cp1252", "gb18030", "latin1"]:
    try:
        df = pd.read_csv(
            file_path,
            encoding=encoding
        )
        print("Detected encoding:", encoding)
        break
    except UnicodeDecodeError:
        continue
else:
    raise ValueError("Unable to decode CSV file")

print("===== NLP DATASET INFORMATION =====")

print("\nTotal rows:", len(df))
print("Total columns:", len(df.columns))

print("\n===== COLUMN NAMES =====")
print(df.columns.tolist())

print("\n===== DATA TYPES =====")
print(df.dtypes)

print("\n===== MISSING VALUES =====")
print(df.isnull().sum())

print("\n===== FIRST 3 RECORDS =====")

for index, row in df.head(3).iterrows():
    print(f"\nRecord {index + 1}:")
    for col in df.columns:
        print(f"{col}: {str(row[col])[:300]}")

print("\nDataset inspection completed!")
