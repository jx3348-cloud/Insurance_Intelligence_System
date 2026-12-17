
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from sqlalchemy import select
from db import SessionLocal
from models import CDCHealth

MODEL_DIR = Path(__file__).resolve().parent / "models"

# Load existing Part 3 models
linear_model = joblib.load(
    MODEL_DIR / "linear_regression_model.joblib"
)

random_forest = joblib.load(
    MODEL_DIR / "random_forest_model.joblib"
)

nmf_model = joblib.load(
    MODEL_DIR / "nmf_topic_model.joblib"
)

tfidf_vectorizer = joblib.load(
    MODEL_DIR / "tfidf_vectorizer.joblib"
)

FEATURES = [
    "obesity_pct",
    "csmoking_pct",
    "lpa_pct"
]


# 1. Retrieve CDC health data using ORM
def get_health_data():
    with SessionLocal() as session:
        stmt = select(
            CDCHealth.year,
            CDCHealth.locationid,
            CDCHealth.locationname,
            CDCHealth.obesity_pct,
            CDCHealth.csmoking_pct,
            CDCHealth.lpa_pct,
            CDCHealth.diabetes_pct
        )

        rows = session.execute(stmt).mappings().all()

        df = pd.DataFrame(
            [dict(row) for row in rows]
        )

    for col in FEATURES + ["diabetes_pct"]:
        df[col] = pd.to_numeric(
            df[col], errors="coerce"
        )

    return df


# 2. Predict regional diabetes prevalence
def predict_diabetes(obesity, smoking, inactivity):
    values = [obesity, smoking, inactivity]

    if not all(
        np.isfinite(v) and 0 <= v <= 100
        for v in values
    ):
        raise ValueError("Invalid percentage input")

    X = pd.DataFrame(
        [values], columns=FEATURES
    )

    return {
        "Linear Regression": float(
            linear_model.predict(X)[0]
        ),
        "Random Forest": float(
            random_forest.predict(X)[0]
        )
    }


# 3. Generate predictions for all valid CDC records
def predict_all_regions():
    df = get_health_data()

    df = df.dropna(
        subset=FEATURES
    ).copy()

    df = df[
        df[FEATURES].ge(0).all(axis=1)
        & df[FEATURES].le(100).all(axis=1)
    ].copy()

    X = df[FEATURES]

    df["linear_prediction"] = (
        linear_model.predict(X)
    )

    df["rf_prediction"] = (
        random_forest.predict(X)
    )

    return df


# 4. Analyze unstructured text
def analyze_text(text):
    if not text.strip():
        raise ValueError("Empty document")

    X = tfidf_vectorizer.transform([text])

    if X.nnz == 0:
        raise ValueError("No recognized vocabulary")

    scores = nmf_model.transform(X)[0]

    if scores.sum() <= 0:
        raise ValueError("No identifiable topic")

    dominant_topic = int(np.argmax(scores))

    terms = tfidf_vectorizer.get_feature_names_out()

    top_indices = np.argsort(
        nmf_model.components_[dominant_topic]
    )[-10:][::-1]

    return {
        "topic_id": dominant_topic + 1,
        "keywords": [
            str(terms[i]) for i in top_indices
        ],
        "topic_weights": scores.tolist()
    }


# Test ML service
if __name__ == "__main__":

    print("===== DATABASE INTEGRATION =====")

    health_df = get_health_data()
    print("CDC records:", len(health_df))

    print("\n===== SINGLE PREDICTION =====")

    print(predict_diabetes(30, 15, 25))

    print("\n===== REGIONAL PREDICTIONS =====")

    predictions = predict_all_regions()

    columns = [
        "year",
        "locationname",
        "diabetes_pct",
        "linear_prediction",
        "rf_prediction"
    ]

    print(predictions[columns].head(10))
    print("Total predictions:", len(predictions))

    print("\n===== NLP ANALYSIS =====")

    sample_text = (
        "Diabetes prevention requires physical "
        "activity, healthy nutrition, obesity "
        "management and regular health screening."
    )

    print(analyze_text(sample_text))

    print("\nML service test completed!")
