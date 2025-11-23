import joblib
import pandas as pd
import os
import sys
from urllib.parse import urlparse
from url_feature_extractor import extract_features_from_url
import re

# === CONFIG: search for model files inside the project ===
MODEL_DIR = os.path.join("ML_DATASET", "model_outputs")
MODEL_CANDIDATES = [
    "random_forest_model.joblib",
    "random_forest.joblib",
    "rf_randomforest_model.joblib",
    "random_forest_model.pkl",
    "model.joblib",
    "model.pkl",
    "logistic_model.joblib",
    "rf_model.joblib",
]
SCALER_CANDIDATES = [
    "scaler.joblib",
    "preprocessor.joblib",
    "preproc.joblib",
    "standardscaler.joblib"
]


# === Trusted and suspicious lists ===
TRUSTED_DOMAINS = [
    "google.com", "github.com", "wikipedia.org", "yahoo.com", "amazon.com",
    "microsoft.com", "bbc.com", "yit.edu.in", "gov.in"
]
BRANDS = ["paypal", "google", "amazon", "apple", "microsoft", "facebook", "instagram"]
PHISHING_KEYWORDS = [
    "login", "verify", "update", "secure", "account", "confirm", "bank",
    "signin", "password", "reset", "webscr", "ebay", "crypto", "blockchain"
]


def find_existing_file(folder, candidates):
    """Return the first existing path in folder that matches a candidate filename, or None."""
    if not os.path.isdir(folder):
        return None
    for name in candidates:
        p = os.path.join(folder, name)
        if os.path.exists(p):
            return p
    return None


# === Smart rule-based verification ===
def smart_whitelist(url, features):
    domain = urlparse(url if "://" in url else "http://" + url).netloc.lower()
    if domain.startswith("www."):
        domain = domain[4:]
    if ":" in domain:
        domain = domain.split(":")[0]
    print(f"[DEBUG] Extracted domain: {domain}")

    # 1️⃣ IP-based check
    if features.get("ContainsIP", 0) == 1 or features.get("IsDomainIP", 0) == 1:
        print("[DEBUG] Rule triggered: IP found in URL")
        return {"is_safe": False, "reason": "Contains raw IP address"}

    # 2️⃣ Trusted domain check
    for trusted in TRUSTED_DOMAINS:
        if domain == trusted or domain.endswith("." + trusted):
            print("[DEBUG] Rule triggered: Trusted domain suffix")
            return {"is_safe": True, "reason": "Trusted brand domain"}

    # 3️⃣ Brand + keyword combo
    brand_hits = [b for b in BRANDS if b in domain]
    keyword_hits = [k for k in PHISHING_KEYWORDS if k in domain]
    print(f"[DEBUG] Brand hits: {brand_hits}")
    print(f"[DEBUG] Keyword hits: {keyword_hits}")
    if brand_hits and keyword_hits:
        print("[DEBUG] Rule triggered: Brand + keyword combo -> Phishing ⚠️")
        return {"is_safe": False, "reason": "Brand name combined with phishing keyword"}

    # 4️⃣ Obfuscation without HTTPS
    if features.get("HasObfuscation", 0) == 1 and features.get("IsHTTPS", 1) == 0:
        print("[DEBUG] Rule triggered: Obfuscation without HTTPS -> Phishing ⚠️")
        return {"is_safe": False, "reason": "Obfuscation detected in non-HTTPS URL"}

    # 5️⃣ Keyword alone
    if keyword_hits:
        print("[DEBUG] Rule triggered: Keyword alone -> Phishing ⚠️")
        return {"is_safe": False, "reason": "Suspicious keyword in domain"}

    # 6️⃣ Educational or Government domains are safe
    if ".edu" in domain or ".gov" in domain:
        print("[DEBUG] Rule triggered: Educational/Government domain")
        return {"is_safe": True, "reason": "Educational/Government domain"}

    # 7️⃣ Randomized / obfuscated domain detection (NEW)
    domain_entropy = features.get("Entropy", 0)
    if domain_entropy > 4.3 and (re.search(r"\d", domain) or "-" in domain):
        print("[DEBUG] Rule triggered: Randomized/obfuscated domain -> Phishing ⚠️")
        return {"is_safe": False, "reason": "Randomized or obfuscated domain detected"}

    # 8️⃣ Default safe
    print("[DEBUG] Rule triggered: No phishing indicator found")
    return {"is_safe": True, "reason": "No strong phishing indicator detected"}


# === MAIN PREDICTION FUNCTION ===
def predict_url(url, model, scaler):
    # Extract features
    features = extract_features_from_url(url)
    feature_df = pd.DataFrame([features])

    # Scale for ML (scaler expected to be sklearn transformer)
    try:
        scaled_features = scaler.transform(feature_df)
    except Exception as e:
        print("⚠️ Error scaling features:", e)
        # fallback: try without scaling
        scaled_features = feature_df.values

    # Predict using ML
    try:
        phishing_prob = model.predict_proba(scaled_features)[0, 1]
        prediction = model.predict(scaled_features)[0]
        is_phishing = bool(prediction)
    except Exception as e:
        print("⚠️ Error during model prediction:", e)
        # fallback to safe default
        phishing_prob = 0.0
        is_phishing = False

    # Apply rule layer
    rule_result = smart_whitelist(url, features)

    # Combine hybrid output
    if not rule_result["is_safe"]:
        is_phishing = True
        phishing_prob = max(phishing_prob, 0.8)  # Boost when rule triggers

    # === Display results ===
    print(f"\n🔍 URL: {url}")
    print(f"Prediction: {'Phishing ⚠️' if is_phishing else 'Legitimate ✅'}")
    print(f"Phishing probability: {phishing_prob:.3f}")
    print(f"\n🧩 Rule-based analysis: {rule_result['reason']}\n")

    print("📊 Key Features:")
    for key, value in features.items():
        print(f" - {key:30}: {value}")

    print("\n------------------------------------------")


def main():
    # find model & scaler
    model_path = find_existing_file(MODEL_DIR, MODEL_CANDIDATES)
    scaler_path = find_existing_file(MODEL_DIR, SCALER_CANDIDATES)

    if model_path is None or scaler_path is None:
        print("⚠️ Could not find model or scaler in:", MODEL_DIR)
        print("Searched for model candidates:", MODEL_CANDIDATES)
        print("Searched for scaler candidates:", SCALER_CANDIDATES)
        print("\nPlease ensure the ML model and scaler are present in the folder:")
        print(os.path.abspath(MODEL_DIR))
        print("\nYou can list files with this command (in project root):")
        print("  dir " + os.path.join(MODEL_DIR).replace("/", "\\"))
        sys.exit(1)

    print("✅ Loading model and preprocessor...")
    try:
        model = joblib.load(model_path)
        scaler = joblib.load(scaler_path)
    except Exception as e:
        print("⚠️ Error loading model/scaler:", e)
        print("Model path tried:", model_path)
        print("Scaler path tried:", scaler_path)
        sys.exit(1)
    print("✅ Model and preprocessor loaded successfully!\n")

    # interactive loop
    while True:
        url = input("Enter URL to test (or 'exit' to quit): ").strip()
        if url.lower() == "exit":
            print("👋 Exiting interactive tester. Goodbye!")
            break   
        try:
            predict_url(url, model, scaler)
        except Exception as e:
            print("⚠️ Error:", e)


if __name__ == "__main__":
    main()
