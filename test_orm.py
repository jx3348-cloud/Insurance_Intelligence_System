
from sqlalchemy import select, func
from db import SessionLocal
from models import (
    Customer,
    Contract,
    CDCHealth,
    HealthDocument,
    MLModelPerformance,
    NLPResearchTopic
)

with SessionLocal() as session:

    print("===== ORM DATABASE TEST =====")

    # Count records
    models = [
        Customer,
        Contract,
        CDCHealth,
        HealthDocument,
        MLModelPerformance,
        NLPResearchTopic
    ]

    for model in models:
        count = session.scalar(
            select(func.count()).select_from(model)
        )
        print(f"{model.__name__}: {count} records")

    # Query CDC health data
    print("\n===== CDC HEALTH DATA =====")

    records = session.scalars(
        select(CDCHealth).limit(5)
    ).all()

    for record in records:
        print(
            record.year,
            record.locationname,
            record.diabetes_pct
        )

    # Query model performance
    print("\n===== ML MODEL PERFORMANCE =====")

    results = session.scalars(
        select(MLModelPerformance)
    ).all()

    for result in results:
        print(
            result.model_name,
            "R2:", result.r2,
            "MAE:", result.mae,
            "RMSE:", result.rmse
        )

    # Query NLP topics
    print("\n===== NLP RESEARCH TOPICS =====")

    topics = session.scalars(
        select(NLPResearchTopic)
    ).all()

    for topic in topics:
        print(topic.topic_id, topic.topic_name)

    print("\nAll ORM tests completed successfully!")
