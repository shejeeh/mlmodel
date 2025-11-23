import joblib

# paths
model_path = r"C:\Users\ASUS\Desktop\ML_DATASET\model_outputs\random_forest_model.joblib"
preproc_path = r"C:\Users\ASUS\Desktop\ML_DATASET\model_outputs\preprocessor.joblib"

# load model and preprocessor
rf = joblib.load(model_path)
preproc = joblib.load(preproc_path)

print("✅ Model and preprocessor loaded successfully!\n")

print("Model type:", type(rf))
print("Preprocessor features:")

if hasattr(preproc, 'feature_names_in_'):
    print(list(preproc.feature_names_in_))
else:
    print("⚠️ No 'feature_names_in_' attribute found — check pipeline definition.")
