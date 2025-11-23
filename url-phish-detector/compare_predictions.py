# compare_predictions.py
import pandas as pd
import joblib
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix, classification_report
import os

# === Paths ===
MODEL_PATH = r"C:\Users\ASUS\Desktop\ML_DATASET\model_outputs\random_forest_model.joblib"
TEST_DATA_PATH = r"C:\Users\ASUS\Desktop\ML_DATASET\model_outputs\test_data.csv"

# === Feature columns ===
FEATURE_COLUMNS = [
    'ContainsIP', 'HasAtSymbol', 'NumDigits', 'Entropy', 'HasHTTPPrefix',
    'HasPort', 'PathDepth', 'IsHTTPS', 'URLLength', 'NoOfSubDomain',
    'NoOfOtherSpecialCharsInURL', 'IsDomainIP', 'TLDLegitimateProb', 'HasObfuscation'
]

# === Load model & data ===
print("✅ Loading model and test data...")
model = joblib.load(MODEL_PATH)
df_test = pd.read_csv(TEST_DATA_PATH)

# Ensure URL column exists
if 'URL' not in df_test.columns:
    print("⚠️ Warning: No URL column found in test data (only feature values present).")
else:
    print("✅ URLs found in test data!")

# === Prepare features and labels ===
X_test = df_test[FEATURE_COLUMNS]
y_test = df_test['label']

print(f"🧠 Test samples: {len(X_test)}")

# === Predict ===
print("\n🔍 Running predictions...")
y_pred = model.predict(X_test)
y_prob = model.predict_proba(X_test)[:, 1]

# === Evaluate ===
acc = accuracy_score(y_test, y_pred)
prec = precision_score(y_test, y_pred)
rec = recall_score(y_test, y_pred)
f1 = f1_score(y_test, y_pred)

print("\n📊 Test Data Evaluation Results:")
print(f"Accuracy : {acc:.4f}")
print(f"Precision: {prec:.4f}")
print(f"Recall   : {rec:.4f}")
print(f"F1-Score : {f1:.4f}")
print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))
print("\nClassification Report:")
print(classification_report(y_test, y_pred))

# === Misclassified URLs ===
if 'URL' in df_test.columns:
    df_test['predicted'] = y_pred
    df_test['probability'] = y_prob

    false_positives = df_test[(df_test['label'] == 0) & (df_test['predicted'] == 1)]
    false_negatives = df_test[(df_test['label'] == 1) & (df_test['predicted'] == 0)]

    print("\n⚠️ False Positives (Legit predicted as Phishing):", len(false_positives))
    print("⚠️ False Negatives (Phishing predicted as Legit):", len(false_negatives))

    # Save for inspection
    fp_path = os.path.join(os.path.dirname(TEST_DATA_PATH), "false_positives.csv")
    fn_path = os.path.join(os.path.dirname(TEST_DATA_PATH), "false_negatives.csv")
    false_positives.to_csv(fp_path, index=False)
    false_negatives.to_csv(fn_path, index=False)
    print(f"\n💾 Saved detailed results:")
    print(f" - False Positives → {fp_path}")
    print(f" - False Negatives → {fn_path}")
else:
    print("\n⚠️ Cannot list misclassified URLs (no URL column found).")

print("\n✅ Model testing completed successfully!")
