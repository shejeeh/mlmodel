🧾 README.md — Hybrid Phishing URL Detection System
📘 Overview

This project is a Hybrid Phishing URL Detection System that combines Machine Learning (ML) with Rule-Based Logic to detect phishing websites.
It extracts over 14 handcrafted features from URLs, trains models on a dataset of more than 235,000 samples, and enables real-time URL testing with human-readable explanations.

The project is modular, interpretable, and practical for cybersecurity use — replicating a Security Operations Center (SOC) style workflow.

⚙️ Project Highlights

235,000+ URL samples

14+ handcrafted URL-based features

Two trained models: Logistic Regression and Random Forest

97% accuracy achieved

Hybrid logic using whitelist and blacklist rules

Real-time interactive prediction tool

Explainable results with risk reasoning

🧠 Project Workflow

Step 1 — Dataset Preparation
Loads and cleans a CSV dataset of phishing and legitimate URLs.

Step 2 — Feature Extraction
Generates numerical and textual features like entropy, special characters, HTTPS presence, and more.

Step 3 — Model Training
Trains two classifiers (Logistic Regression and Random Forest), saves them, and exports test data.

Step 4 — Model Evaluation
Evaluates trained models using metrics like accuracy, F1-score, and confusion matrices.

Step 5 — Hybrid Testing (Optional)
Applies rule-based and whitelist logic to refine or explain predictions.

Step 6 — Real-Time Prediction
Allows users to test any URL interactively from the command line.


🧩 Folder Structure

url-phish-detector/
│
├── url_feature_extractor.py         # Extracts features from URLs
├── train_model.py                   # Trains ML models and saves results
├── compare_predictions.py           # Tests ML-only performance
├── compare_predictions_hybrid.py    # Tests ML + rule-based hybrid
├── predict_url.py                   # Real-time interactive prediction
│
├── model_outputs/
│   ├── random_forest_model.joblib
│   ├── logistic_model.joblib
│   ├── metrics.json
│   ├── test_data.csv
│   ├── false_positives.csv
│   ├── false_negatives.csv
│   ├── hybrid_test_results.csv
│
└── sample_with_explanations.csv     # Extracted features and explanations



1. Environment Setup

cd C:\Users\ASUS\url-phish-detector
venv\Scripts\activate
pip install pandas scikit-learn joblib


2. Feature Extraction

python url_feature_extractor.py

Purpose: Cleans dataset and generates new feature columns.
Output:
C:\Users\ASUS\Desktop\ML_DATASET\sample_with_explanations.csv


3. Model Training

python train_model.py

Purpose: Trains Logistic Regression and Random Forest models.
Outputs:

Saved models (.joblib)

Test data (test_data.csv)

Metrics (metrics.json)



4. Model Evaluation (ML Only)

python compare_predictions.py

Purpose: Evaluates Random Forest on unseen data.
Outputs:

Console metrics

false_positives.csv

false_negatives.csv



5. Hybrid Evaluation (Optional)

python compare_predictions_hybrid.py


Purpose: Combines ML results with whitelist and blacklist rules.
Output:
hybrid_test_results.csv



6. Real-Time URL Prediction
python predict_url.py


Purpose: Interactive URL tester that prints prediction, probability, and explanation.
Example:

Enter URL: https://www.google.com
Prediction: Legitimate
Phishing probability: 0.06
Explanation: Trusted .com TLD, HTTPS secure.

Enter URL: http://paypal-login-secure.com
Prediction: Phishing
Phishing probability: 0.89
Explanation: Contains phishing keyword and no HTTPS.

To exit:
exit

🧮 Model Performance Summary

| Model               | Accuracy  | Precision | Recall    | F1-score  |
| ------------------- | --------- | --------- | --------- | --------- |
| Logistic Regression | 95.3%     | 94.1%     | 98.0%     | 96.0%     |
| Random Forest       | **97.0%** | **96.0%** | **98.8%** | **97.4%** |


🧩 Features Used for Training

Contains IP address

Has "@" symbol

Number of digits

Number of letters

Number of special characters

Entropy (randomness)

HTTP/HTTPS prefix

Port number presence

Path depth

Number of subdomains

Sensitive word count

URL length

Obfuscation indicator

TLD legitimacy probability


🔐 Hybrid Rule Logic (Real-Time Layer)

Whitelist: .edu, .gov, .org, .in, .ac.in, .edu.in

Blacklist: "secure-update", "verify-account", "reset-password"

Suspicious patterns: High entropy, many subdomains, IP-based domain.

Used mainly in real-time detection, not dataset-level correction.


🧠 Architecture (Text Flow)



Dataset  →  Feature Extraction  →  Model Training  →  Model Evaluation
             ↓                                     ↓
       Risk Score + Explanations           Rule-based Hybrid Layer
             ↓                                     ↓
               → Real-Time URL Prediction Tool




📈 Interpretation Example

URL: http://paypal-login-secure.com
Result: Phishing
Reason:

Uses “login-secure” keyword

Lacks HTTPS

High entropy

Unusual domain structure


🎯 Key Findings

Random Forest achieved 97% accuracy — best performing model.

Rule-based logic helps explain decisions and handle exceptions.

Model is explainable and SOC-usable (security operation center friendly).

Fully modular — can integrate easily with backend or Flask API.

🧩 Tools Used

Python 3.11

Pandas

Scikit-learn

Joblib

Regex and Math libraries

🧑‍💻 Hardware Used

Laptop: ASUS TUF A15

Processor: Ryzen 7 7435HS

GPU: RTX 2050 (70W, 4GB VRAM)

RAM: 16GB DDR5

🧾 Accessibility Notes

All file names and code paths are plain text for screen reader compatibility.

Terminal commands are single-line and easy to read.

Output messages are short, descriptive, and consistent.

🏁 Conclusion

The Hybrid Phishing Detection System combines ML-based intelligence with rule-based logic to form a balanced, interpretable, and real-time detection framework.
It achieves high accuracy (97%), transparency, and practicality — ideal for cybersecurity applications and academic demonstration.








