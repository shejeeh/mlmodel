import pandas as pd

# path to your CSV
p = r"C:\Users\ASUS\Desktop\ML_DATASET\sample_with_explanations.csv"

df = pd.read_csv(p)

print("✅ File loaded successfully!")
print("Shape:", df.shape)
print("\nColumns:\n", df.columns.tolist())

print("\nLabel counts:")
print(df['label'].value_counts())

# check for missing values in main features
required = [
 'ContainsIP','HasAtSymbol','NumDigits','Entropy','HasHTTPPrefix','HasPort',
 'PathDepth','IsHTTPS','URLLength','NoOfSubDomain',
 'NoOfOtherSpecialCharsInURL','IsDomainIP','TLDLegitimateProb','HasObfuscation'
]
print("\nMissing values in each feature:")
print(df[required].isna().sum())
