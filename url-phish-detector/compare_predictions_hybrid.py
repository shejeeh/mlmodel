# compare_predictions_hybrid.py
import pandas as pd
import joblib
from sklearn.metrics import accuracy_score, f1_score, confusion_matrix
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

# --- Safe & phishing patterns ---
SAFE_TLDS = ('.com', '.org', '.net', '.gov', '.edu', '.ac.in', '.edu.in', '.in')
BLACKLIST_KEYWORDS = ['secure-update', 'verify-account', 'banking-login', 'reset-password', 'signin-security', 'confirm-identity']

def rule_based_correction(url, features, ml_pred):
    """Rule-based hybrid correction (trust ML except for clear cases)."""
    url_lower = str(url).lower()

    # --- Whitelist (always legitimate) ---
    if any(url_lower.endswith(tld) for tld in SAFE_TLDS):
        if not features['ContainsIP'] and features['Entropy'] < 4.6 and features['HasAtSymbol'] == 0:
            return 0  # Force legitimate

    # --- Blacklist (always phishing) ---
    if any(word in url_lower for word in BLACKLIST_KEYWORDS):
        return 1  # Force phishing

    # --- Otherwise trust ML ---
    return ml_pred


# === Load model + test data ===
print("✅ Loading model and test data...")
model = joblib.load(MODEL_PATH)
df_test = pd.read_csv(TEST_DATA_PATH)

if 'URL' not in df_test.columns:
    raise ValueError("❌ The test data must include a URL column!")

X_test = df_test[FEATURE_COLUMNS]
y_test = df_test['label']
urls = df_test['URL']

print(f"🧠 Test samples: {len(X_test)}")

# === Model predictions ===
print("\n🔍 Running model predictions...")
y_pred_ml = model.predict(X_test)
y_prob_ml = model.predict_proba(X_test)[:, 1]

df_test['ml_pred'] = y_pred_ml
df_test['ml_prob'] = y_prob_ml

# === Apply rule-based correction ===
print("\n🧩 Applying hybrid whitelist/blacklist correction...")
final_preds = []
for i, row in df_test.iterrows():
    final_pred = rule_based_correction(row['URL'], row, row['ml_pred'])
    final_preds.append(final_pred)

df_test['final_pred'] = final_preds

# === Evaluate ML vs Hybrid ===
print("\n📊 Evaluating Model (ML-only vs Hybrid)...")

acc_ml = accuracy_score(y_test, y_pred_ml)
f1_ml = f1_score(y_test, y_pred_ml)

acc_hybrid = accuracy_score(y_test, df_test['final_pred'])
f1_hybrid = f1_score(y_test, df_test['final_pred'])

print(f"\n🚀 ML-only Accuracy : {acc_ml:.4f} | F1: {f1_ml:.4f}")
print(f"🤖 Hybrid Accuracy  : {acc_hybrid:.4f} | F1: {f1_hybrid:.4f}")

print("\nConfusion Matrix (ML-only):")
print(confusion_matrix(y_test, y_pred_ml))

print("\nConfusion Matrix (Hybrid):")
print(confusion_matrix(y_test, df_test['final_pred']))

# === Misclassification stats ===
fixed_fp = ((y_pred_ml == 1) & (df_test['final_pred'] == 0) & (y_test == 0)).sum()
remaining_fp = ((df_test['final_pred'] == 1) & (y_test == 0)).sum()
remaining_fn = ((df_test['final_pred'] == 0) & (y_test == 1)).sum()

print(f"\n✅ False positives corrected by rules: {fixed_fp}")
print(f"⚠️ Remaining false positives: {remaining_fp}")
print(f"⚠️ Remaining false negatives: {remaining_fn}")

# === Save results ===
output_path = os.path.join(os.path.dirname(TEST_DATA_PATH), "hybrid_test_results.csv")
df_test.to_csv(output_path, index=False)
print(f"\n💾 Saved hybrid detailed results → {output_path}")

print("\n🎯 Hybrid evaluation completed successfully!")

