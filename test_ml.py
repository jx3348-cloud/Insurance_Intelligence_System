
from pathlib import Path
import joblib
import numpy as np
import sklearn
import pandas as pd

MODEL_DIR = Path(__file__).resolve().parent / "models"

model_files = {
    "Linear Regression": "linear_regression_model.joblib",
    "Random Forest": "random_forest_model.joblib",
    "NMF Topic Model": "nmf_topic_model.joblib",
    "TF-IDF Vectorizer": "tfidf_vectorizer.joblib"
}

print("===== ENVIRONMENT INFORMATION =====")
print("NumPy:", np.__version__)
print("Scikit-learn:", sklearn.__version__)
print("Pandas:", pd.__version__)
print("Joblib:", joblib.__version__)

loaded_models = {}

print("\n===== MODEL LOADING TEST =====")

for name, filename in model_files.items():
    try:
        path = MODEL_DIR / filename
        model = joblib.load(path)
        loaded_models[name] = model

        print(f"\n{name}: Loaded successfully")
        print("Model type:", type(model).__name__)

        if hasattr(model, "n_features_in_"):
            print("Number of features:", model.n_features_in_)

        if hasattr(model, "feature_names_in_"):
            print("Feature names:", model.feature_names_in_)

        if hasattr(model, "n_components"):
            print("Number of components:", model.n_components)

        if hasattr(model, "vocabulary_"):
            print("Vocabulary size:", len(model.vocabulary_))

    except Exception as e:
        print(f"\n{name}: FAILED")
        print(type(e).__name__, str(e))

print("\n===== TEST SUMMARY =====")
print(f"Successfully loaded: {len(loaded_models)}/4")
