import pandas as pd

# ✅ Correct path to your dataset
file_path = r"C:\Users\ASUS\Desktop\ML_DATASET\dataset.csv"

# Try reading the CSV
try:
    df = pd.read_csv(file_path)
except Exception as e:
    print("Default read failed:", e)
    # Try alternative reading method if first fails
    df = pd.read_csv(file_path, sep=';', encoding='latin1')

# ✅ Display basic dataset info
print("\n✅ Dataset Loaded Successfully!\n")
print("🔹 Shape of dataset (rows, columns):", df.shape)
print("\n🔹 First 5 rows of the dataset:")
print(df.head())

print("\n🔹 Columns present in dataset:")
print(df.columns.tolist())
