
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert

from db import SessionLocal
from models import NLPResearchTopic
from nlp_trainer import clean_text

BASE_DIR = Path(__file__).resolve().parent

MODEL_DIR = BASE_DIR / "models"
ANALYTICS_DIR = BASE_DIR / "data_lake" / "analytics"


# 1. Load retrained NLP models
def load_nlp_models():

    vectorizer = joblib.load(
        MODEL_DIR / "tfidf_vectorizer_retrained.joblib"
    )

    nmf = joblib.load(
        MODEL_DIR / "nmf_topic_model_retrained.joblib"
    )

    return vectorizer, nmf


# 2. Update NLP topics in PostgreSQL
def update_nlp_topics():

    file_path = (
        ANALYTICS_DIR / "nlp_topics_updated.csv"
    )

    df = pd.read_csv(
        file_path,
        encoding="utf-8-sig"
    )

    records = []

    for row in df.itertuples(index=False):

        records.append({
            "topic_id": int(row.topic_id),
            "topic_name": str(row.topic_name),
            "keywords": str(row.keywords)
        })

    if not records:
        raise ValueError("No NLP topics available")

    table = NLPResearchTopic.__table__

    with SessionLocal.begin() as session:

        stmt = insert(table).values(records)

        stmt = stmt.on_conflict_do_update(
            index_elements=["topic_id"],
            set_={
                "topic_name":
                    stmt.excluded.topic_name,
                "keywords":
                    stmt.excluded.keywords
            }
        )

        session.execute(stmt)

    return len(records)


# 3. Retrieve NLP topics from PostgreSQL
def get_nlp_topics():

    with SessionLocal() as session:

        stmt = select(
            NLPResearchTopic
        ).order_by(
            NLPResearchTopic.topic_id
        )

        return session.scalars(stmt).all()


# 4. Analyze new unstructured text
def analyze_document(text):

    vectorizer, nmf = load_nlp_models()

    text = clean_text(text)

    if not text:
        raise ValueError("Empty document")

    X = vectorizer.transform([text])

    if X.nnz == 0:
        raise ValueError("No recognized vocabulary")

    scores = nmf.transform(X)[0]

    if scores.sum() <= 0:
        raise ValueError("No identifiable topic")

    topic_id = int(np.argmax(scores)) + 1

    topic_weights = scores / scores.sum()

    with SessionLocal() as session:

        topic = session.get(
            NLPResearchTopic,
            topic_id
        )

        if topic is None:
            raise ValueError("Topic not found")

        return {
            "topic_id": topic_id,
            "topic_name": topic.topic_name,
            "keywords": topic.keywords,
            "topic_weight": round(
                float(topic_weights[topic_id - 1]),
                4
            )
        }


# 5. Test NLP database integration
if __name__ == "__main__":

    print("===== NLP DATABASE UPDATE =====")

    count = update_nlp_topics()

    print("Topics inserted or updated:", count)

    print("\n===== DATABASE NLP TOPICS =====")

    for topic in get_nlp_topics():

        print(
            topic.topic_id,
            topic.topic_name
        )

        print("Keywords:", topic.keywords)

    print("\n===== DOCUMENT ANALYSIS TEST =====")

    sample_text = (
        "Diabetes complications include chronic "
        "kidney disease, cardiovascular disease "
        "and increased hospital visits."
    )

    result = analyze_document(sample_text)

    for key, value in result.items():
        print(f"{key}: {value}")

    print("\nNLP database integration completed!")
