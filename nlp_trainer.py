
from pathlib import Path
import re
import joblib
import pandas as pd
import numpy as np

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import NMF

# ==============================
# 1. Project configuration
# ==============================

BASE_DIR = Path(__file__).resolve().parent

MODEL_DIR = BASE_DIR / "models"
DATA_DIR = BASE_DIR / "data"
PROCESSED_DIR = BASE_DIR / "data_lake" / "processed"
ANALYTICS_DIR = BASE_DIR / "data_lake" / "analytics"

MODEL_DIR.mkdir(parents=True, exist_ok=True)
ANALYTICS_DIR.mkdir(parents=True, exist_ok=True)

N_TOPICS = 5
N_KEYWORDS = 10


# ==============================
# 2. CSV encoding compatibility
# ==============================

def read_csv_safe(path):

    for encoding in [
        "utf-8-sig",
        "cp1252",
        "gb18030",
        "latin1"
    ]:
        try:
            df = pd.read_csv(
                path,
                encoding=encoding
            )

            print("CSV encoding:", encoding)

            return df

        except UnicodeDecodeError:
            continue

    raise ValueError("Unable to read CSV file")


# ==============================
# 3. Text cleaning
# ==============================

def clean_text(text):

    text = str(text).lower()

    # Remove URLs
    text = re.sub(
        r"https?://\S+|www\.\S+",
        " ",
        text
    )

    # Remove numbers and punctuation
    text = re.sub(r"[^a-z\s]", " ", text)

    # Remove unnecessary whitespace
    text = re.sub(r"\s+", " ", text)

    return text.strip()


# ==============================
# 4. Load training data
# ==============================

def load_training_data():

    historical_path = (
        DATA_DIR / "cdc_extracted_text.csv"
    )

    new_path = (
        PROCESSED_DIR / "processed_documents.csv"
    )

    historical_text = []
    new_text = []

    # Load historical data
    if historical_path.exists():

        historical = read_csv_safe(historical_path)

        print(
            "Historical columns:",
            historical.columns.tolist()
        )

        historical_text = (
            historical["text"]
            .dropna()
            .astype(str)
            .tolist()
        )

    # Load processed documents
    if new_path.exists():

        new_documents = pd.read_csv(
            new_path,
            encoding="utf-8-sig"
        )

        new_text = (
            new_documents["text"]
            .dropna()
            .astype(str)
            .tolist()
        )

    # Use Data Lake as the primary source
    # Historical CSV is used as a fallback
    if new_text:
        all_text = new_text
        print("Training source: Local Data Lake")
    else:
        all_text = historical_text
        print("Training source: Historical CSV")

    # Clean training records
    all_text = [
        clean_text(text)
        for text in all_text
    ]

    # Remove duplicate and excessively short text
    all_text = list(dict.fromkeys(
        text for text in all_text
        if len(text.split()) >= 10
    ))

    print("Historical records:", len(historical_text))
    print("Processed text chunks:", len(new_text))
    print("Final training records:", len(all_text))

    return all_text


# ==============================
# 5. Model retraining
# ==============================

def retrain_nlp_models():

    texts = load_training_data()

    if len(texts) < N_TOPICS:
        raise ValueError("Insufficient training data")

    # TF-IDF vectorization
    print("\nTraining TF-IDF vectorizer...")

    vectorizer = TfidfVectorizer(
        stop_words="english",
        max_features=3000,
        min_df=2,
        max_df=0.90,
        ngram_range=(1, 2),
        token_pattern=r"(?u)\b[a-zA-Z]{3,}\b"
    )

    X = vectorizer.fit_transform(texts)

    if min(X.shape) < N_TOPICS:
        raise ValueError("Insufficient text features")

    print("TF-IDF matrix:", X.shape)

    # NMF topic modeling
    print("\nTraining NMF topic model...")

    nmf = NMF(
        n_components=N_TOPICS,
        init="nndsvda",
        random_state=42,
        max_iter=500
    )

    nmf.fit_transform(X)

    terms = vectorizer.get_feature_names_out()

    topics = []

    # Extract topics and keywords
    print("\n===== GENERATED TOPICS =====")

    for index, component in enumerate(
        nmf.components_
    ):

        top_indices = np.argsort(
            component
        )[-N_KEYWORDS:][::-1]

        keywords = [
            str(terms[i])
            for i in top_indices
        ]

        topic_name = " / ".join(keywords[:3])

        topics.append({
            "topic_id": index + 1,
            "topic_name": topic_name,
            "keywords": ", ".join(keywords)
        })

        print(f"\nTopic {index + 1}:")
        print(", ".join(keywords))

    # ==============================
    # 6. Save retrained models
    # ==============================

    joblib.dump(
        vectorizer,
        MODEL_DIR / "tfidf_vectorizer_retrained.joblib"
    )

    joblib.dump(
        nmf,
        MODEL_DIR / "nmf_topic_model_retrained.joblib"
    )

    # Export topic analysis
    topics_df = pd.DataFrame(topics)

    topics_df.to_csv(
        ANALYTICS_DIR / "nlp_topics_updated.csv",
        index=False,
        encoding="utf-8-sig"
    )

    # ==============================
    # 7. Training summary
    # ==============================

    print("\n===== TRAINING SUMMARY =====")

    print("Training records:", len(texts))
    print("Vocabulary size:", len(terms))
    print("Number of topics:", N_TOPICS)

    print(
        "Reconstruction error:",
        round(float(nmf.reconstruction_err_), 6)
    )

    print("Iterations:", nmf.n_iter_)

    print("\nNLP retraining completed successfully!")

    return topics_df


# ==============================
# 8. Main program
# ==============================

if __name__ == "__main__":

    print("===== NLP MODEL RETRAINING =====")

    retrain_nlp_models()
