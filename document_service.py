
from pathlib import Path
from datetime import datetime

import pandas as pd
import numpy as np

from sqlalchemy import select, func, text
from db import SessionLocal

from models import HealthDocument, NLPResearchTopic
from document_processor import scan_documents, calculate_hash
from nlp_service import load_nlp_models
from nlp_trainer import clean_text


BASE_DIR = Path(__file__).resolve().parent

RAW_DIR = BASE_DIR / "data_lake" / "raw"

PROCESSED_FILE = (
    BASE_DIR / "data_lake" / "processed"
    / "processed_documents.csv"
)


# Synchronize document metadata with PostgreSQL
def sync_health_documents():

    if not PROCESSED_FILE.exists():
        raise FileNotFoundError("Processed documents not found")

    df = pd.read_csv(
        PROCESSED_FILE,
        encoding="utf-8-sig"
    )

    vectorizer, nmf = load_nlp_models()

    inserted = 0
    updated = 0

    with SessionLocal.begin() as session:

        # Prevent concurrent document registration
        session.execute(text(
            "LOCK TABLE healthdocument "
            "IN SHARE ROW EXCLUSIVE MODE"
        ))

        id_column = HealthDocument.__table__.c.documentid

        auto_id = (
            id_column.identity is not None
            or id_column.server_default is not None
        )

        next_id = session.scalar(
            select(
                func.coalesce(
                    func.max(HealthDocument.documentid), 0
                )
            )
        ) + 1

        topics = {
            topic.topic_id: topic.topic_name
            for topic in session.scalars(
                select(NLPResearchTopic)
            ).all()
        }

        for file in scan_documents():

            relative_path = file.relative_to(
                RAW_DIR
            ).as_posix()

            blob_path = f"data_lake/raw/{relative_path}"

            file_hash = calculate_hash(file)

            chunks = df[
                (df["document_path"] == relative_path)
                & (df["file_hash"] == file_hash)
            ]["text"].dropna().astype(str).tolist()

            if not chunks:
                raise ValueError(
                    f"Missing processed text: {file.name}"
                )

            cleaned = [
                clean_text(chunk)
                for chunk in chunks
            ]

            X = vectorizer.transform(cleaned)

            topic_name = "Unclassified"

            if X.nnz > 0:

                scores = nmf.transform(X).sum(axis=0)

                if scores.sum() > 0:

                    topic_id = int(np.argmax(scores)) + 1

                    topic_name = topics.get(
                        topic_id,
                        f"Topic {topic_id}"
                    )

            values = {
                "documenttitle": file.stem[:255],
                "datasource": "Local Data Lake",
                "documenttype": file.suffix[1:].upper(),
                "lastupdated": datetime.fromtimestamp(
                    file.stat().st_mtime
                ).date(),
                "blobpath": blob_path,
                "topic": topic_name[:100],
                "description": (
                    f"Processed text chunks: {len(chunks)}; "
                    f"SHA-256: {file_hash}"
                )
            }

            existing = session.scalar(
                select(HealthDocument).where(
                    HealthDocument.blobpath == blob_path
                )
            )

            if existing is None:

                if not auto_id:
                    values["documentid"] = next_id
                    next_id += 1

                session.add(
                    HealthDocument(**values)
                )

                inserted += 1

            else:

                for key, value in values.items():
                    setattr(existing, key, value)

                updated += 1

    return {
        "inserted": inserted,
        "updated": updated
    }


# Retrieve registered research documents
def get_health_documents():

    with SessionLocal() as session:

        stmt = select(
            HealthDocument
        ).order_by(
            HealthDocument.documentid
        )

        return session.scalars(stmt).all()


if __name__ == "__main__":

    print("===== HEALTH DOCUMENT SYNCHRONIZATION =====")

    result = sync_health_documents()

    print("Documents inserted:", result["inserted"])
    print("Documents updated:", result["updated"])

    print("\n===== REGISTERED DOCUMENTS =====")

    for doc in get_health_documents():

        print(
            doc.documentid,
            doc.documenttitle,
            doc.documenttype,
            doc.topic
        )

    print("\nDocument synchronization completed!")
