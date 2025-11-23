import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, classification_report, confusion_matrix
import joblib
import json
import os

DATA_PATH = r"C:\Users\ASUS\Desktop\ML_DATASET\sample_with_explanations.csv"
OUT_DIR = r"C:\Users\ASUS\Desktop\ML_DATASET\model_outputs"
os.makedirs(OUT_DIR, exist_ok=True)

def evaluate(y_true, y_pred, y_prob):
    metrics = {
        "accuracy": accuracy_score(y_true, y_pred),
        "precision": precision_score(y_true, y_pred),
        "recall": recall_score(y_true, y_pred),
        "f1": f1_score(y_true, y_pred),
        "roc_auc": roc_auc_score(y_true, y_prob)
    }
    print(json.dumps(metrics, indent=4))
    print("Confusion Matrix:\n", confusion_matrix(y_true, y_pred))
    print("Classification Report:\n", classification_report(y_true, y_pred))
    return metrics

def main():
    print("✅ Loading dataset...")
    df = pd.read_csv(DATA_PATH)
    print("Shape:", df.shape)

    # === select core + high-impact features ===
    feature_cols = [
        "ContainsIP", "HasAtSymbol", "NumDigits", "Entropy",
        "HasHTTPPrefix", "HasPort", "PathDepth", "IsHTTPS",
        "URLLength", "NoOfSubDomain", "NoOfOtherSpecialCharsInURL",
        "IsDomainIP", "TLDLegitimateProb", "HasObfuscation"
    ]

    X = df[feature_cols]
    y = df["label"]

    print("📊 Splitting into train and test...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    print("Train shape:", X_train.shape, "Test shape:", X_test.shape)

    # === scale ===
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    joblib.dump(scaler, os.path.join(OUT_DIR, "scaler.joblib"))
    print("💾 Saved scaler for feature normalization.\n")

    results = {}

    # === Logistic Regression with class_weight ===
    print("=== Logistic Regression ===")
    logreg = LogisticRegression(max_iter=300, class_weight="balanced")
    logreg.fit(X_train_scaled, y_train)
    y_pred_lr = logreg.predict(X_test_scaled)
    y_prob_lr = logreg.predict_proba(X_test_scaled)[:, 1]
    results["logistic"] = evaluate(y_test, y_pred_lr, y_prob_lr)
    joblib.dump(logreg, os.path.join(OUT_DIR, "logistic_model.joblib"))

    # === Random Forest with tuned weights ===
    print("\n=== Random Forest ===")
    rf = RandomForestClassifier(
        n_estimators=300,
        max_depth=12,
        random_state=42,
        class_weight={0:1, 1:2},   # heavier penalty for phishing miss
        n_jobs=-1
    )
    rf.fit(X_train, y_train)
    y_pred_rf = rf.predict(X_test)
    y_prob_rf = rf.predict_proba(X_test)[:, 1]
    results["random_forest"] = evaluate(y_test, y_pred_rf, y_prob_rf)
    joblib.dump(rf, os.path.join(OUT_DIR, "random_forest_model.joblib"))

    # save test set
    df_test = X_test.copy()
    df_test["label"] = y_test.values
    df_test.to_csv(os.path.join(OUT_DIR, "test_data.csv"), index=False)
    print(f"\n💾 Saved test data to: {os.path.join(OUT_DIR,'test_data.csv')}")
    print("\n✅ Model training completed successfully.")

if __name__ == "__main__":
    main()

