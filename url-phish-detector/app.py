# app.py
"""
Flask API wrapper for the Hybrid Phishing URL Detection model.

Provides:
- GET /predict?url=...  -> quick single-URL prediction (returns JSON)
- POST /predict         -> accepts JSON {"url": "..."} or {"urls": ["...", ...]}
                        -> returns JSON with predictions for each URL

Replace MODEL_PATH and PREPROC_PATH if your files are in different locations.
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import joblib
import pandas as pd
import os
import traceback

from url_feature_extractor import extract_features_from_url

app = Flask(__name__)
CORS(app)

# === Configuration: update paths if needed ===
MODEL_PATH = r"C:\Users\ASUS\Desktop\ML_DATASET\model_outputs\random_forest_model.joblib"
# PREPROC_PATH left in case you want to use it for other models; not required for RF here.
PREPROC_PATH = r"C:\Users\ASUS\Desktop\ML_DATASET\model_outputs\preprocessor.joblib"

FEATURE_COLUMNS = [
    'ContainsIP','HasAtSymbol','NumDigits','Entropy','HasHTTPPrefix',
    'HasPort','PathDepth','IsHTTPS','URLLength','NoOfSubDomain',
    'NoOfOtherSpecialCharsInURL','IsDomainIP','TLDLegitimateProb','HasObfuscation'
]

# === Load model ===
print("Loading model from:", MODEL_PATH)
model = joblib.load(MODEL_PATH)
print("Model loaded.")

# === Rule-based helper (same conservative runtime rules used earlier) ===
SAFE_TLDS = ('.com', '.org', '.net', '.gov', '.edu', '.ac.in', '.edu.in', '.in')
BLACKLIST_KEYWORDS = ['secure-update', 'verify-account', 'banking-login', 'reset-password', 'signin-security', 'confirm-identity']

def rule_based_runtime(url, features, ml_pred, ml_prob):
    """
    Conservative rule-based runtime correction:
    - Whitelist common safe TLDs with quick checks -> force legit
    - Blacklist obvious phishing keywords -> force phishing
    - Otherwise trust ML prediction
    Returns: dict with keys 'decision' (0 or 1 or ml), 'reason' (text)
    """
    u = str(url).lower()

    # Whitelist common safe TLDs
    if any(u.endswith(tld) for tld in SAFE_TLDS):
        if not features['ContainsIP'] and features['Entropy'] < 4.6 and features['HasAtSymbol'] == 0:
            return {"final": 0, "reason": "Whitelisted TLD and clean structure"}

    # Blacklist keywords
    if any(k in u for k in BLACKLIST_KEYWORDS):
        return {"final": 1, "reason": "Blacklisted keyword detected"}

    # Otherwise trust ML (return ml_pred)
    return {"final": int(ml_pred), "reason": "Trusted ML prediction"}

# === Utility to predict one URL ===
def predict_single(url):
    try:
        features = extract_features_from_url(url)
        # ensure we present feature order correctly
        df = pd.DataFrame([features], columns=FEATURE_COLUMNS)
        # RandomForest (trained on raw features) — pass df.values to match training
        ml_pred = int(model.predict(df.values)[0])
        ml_prob = float(model.predict_proba(df.values)[0][1]) if hasattr(model, "predict_proba") else None

        rule = rule_based_runtime(url, features, ml_pred, ml_prob)

        # Build explanation (simple, readable)
        explanation_lines = []
        if features['ContainsIP']:
            explanation_lines.append("Contains IP address in domain")
        if features['HasAtSymbol']:
            explanation_lines.append("'@' symbol in URL")
        if features['NumDigits'] > 6:
            explanation_lines.append("Many digits in URL")
        if features['Entropy'] > 4.0:
            explanation_lines.append("High entropy (random-looking)")
        if features['HasObfuscation']:
            explanation_lines.append("Obfuscation detected (encoded patterns)")
        if not explanation_lines:
            explanation_lines.append("No strong rule-based indicators found")

        result = {
            "url": url,
            "ml_prediction": int(ml_pred),
            "ml_prob_phishing": ml_prob,
            "final_prediction": int(rule["final"]),
            "final_reason": rule["reason"],
            "explanation": "; ".join(explanation_lines),
            "features": features
        }
        return {"ok": True, "result": result}
    except Exception as e:
        return {"ok": False, "error": str(e), "trace": traceback.format_exc()}

# === Routes ===

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "model_loaded": True})

@app.route("/predict", methods=["GET", "POST"])
def predict():
    """
    GET /predict?url=...
    POST /predict  with JSON: {"url": "https://...", "apply_rule": true}
                   or {"urls": ["https://...", "..."], "apply_rule": true}
    Returns JSON with predictions.
    """
    try:
        apply_rule = True
        results = []

        if request.method == "GET":
            url = request.args.get("url", "").strip()
            if not url:
                return jsonify({"ok": False, "error": "Missing 'url' query parameter"}), 400
            r = predict_single(url)
            if not r["ok"]:
                return jsonify(r), 500
            if not apply_rule:
                # expose ml only
                r["result"]["final_prediction"] = r["result"]["ml_prediction"]
                r["result"]["final_reason"] = "ML-only"
            return jsonify(r["result"])

        # POST
        body = request.get_json(force=True)
        if body is None:
            return jsonify({"ok": False, "error": "Invalid or missing JSON body"}), 400

        # optional toggle to skip rule layer
        if "apply_rule" in body:
            apply_rule = bool(body["apply_rule"])

        if "url" in body and isinstance(body["url"], str):
            r = predict_single(body["url"])
            if not r["ok"]:
                return jsonify(r), 500
            if not apply_rule:
                r["result"]["final_prediction"] = r["result"]["ml_prediction"]
                r["result"]["final_reason"] = "ML-only"
            return jsonify(r["result"])

        if "urls" in body and isinstance(body["urls"], list):
            urls = body["urls"]
            out = []
            for u in urls:
                r = predict_single(u)
                if not r["ok"]:
                    out.append({"url": u, "error": r.get("error")})
                else:
                    res = r["result"]
                    if not apply_rule:
                        res["final_prediction"] = res["ml_prediction"]
                        res["final_reason"] = "ML-only"
                    out.append(res)
            return jsonify({"count": len(out), "results": out})

        return jsonify({"ok": False, "error": "JSON must contain 'url' or 'urls'"}), 400

    except Exception as e:
        return jsonify({"ok": False, "error": str(e), "trace": traceback.format_exc()}), 500

# === Run the app ===
if __name__ == "__main__":
    # Use port 5000 by default. Change host if you want external access.
    app.run(host="127.0.0.1", port=5000, debug=False)
