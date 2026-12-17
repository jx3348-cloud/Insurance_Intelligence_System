
import pandas as pd

from sqlalchemy import select, func
from sqlalchemy.dialects.postgresql import insert

from db import SessionLocal
from models import RegionalRiskPrediction
from ml_service import predict_all_regions


# Regional risk classification
def classify_risk(prediction):
    if prediction >= 12:
        return "High"
    elif prediction >= 8:
        return "Medium"
    else:
        return "Low"


# Generate and save regional predictions
def update_regional_predictions():

    df = predict_all_regions()

    records = []

    for row in df.itertuples(index=False):

        records.append({
            "year": int(row.year),
            "locationid": str(row.locationid),
            "actual_diabetes_pct": (
                float(row.diabetes_pct)
                if pd.notna(row.diabetes_pct)
                else None
            ),
            "linear_prediction": round(
                float(row.linear_prediction), 4
            ),
            "rf_prediction": round(
                float(row.rf_prediction), 4
            ),
            "risk_level": classify_risk(
                round(float(row.rf_prediction), 4)
            )
        })

    if not records:
        return 0

    table = RegionalRiskPrediction.__table__

    with SessionLocal.begin() as session:

        # Batch insert
        stmt = insert(table).values(records)

        # Update existing records instead of duplicates
        stmt = stmt.on_conflict_do_update(
            index_elements=["year", "locationid"],
            set_={
                "actual_diabetes_pct":
                    stmt.excluded.actual_diabetes_pct,
                "linear_prediction":
                    stmt.excluded.linear_prediction,
                "rf_prediction":
                    stmt.excluded.rf_prediction,
                "risk_level":
                    stmt.excluded.risk_level,
                "prediction_date": func.now()
            }
        )

        session.execute(stmt)

    return len(records)


# Retrieve regional risk summary
def get_risk_summary():

    with SessionLocal() as session:

        stmt = select(
            RegionalRiskPrediction.risk_level,
            func.count().label("total")
        ).group_by(
            RegionalRiskPrediction.risk_level
        )

        return dict(session.execute(stmt).all())


# Retrieve regions with the highest predictions
def get_high_risk_regions(limit=10):

    with SessionLocal() as session:

        stmt = select(
            RegionalRiskPrediction
        ).where(
            RegionalRiskPrediction.risk_level == "High"
        ).order_by(
            RegionalRiskPrediction.rf_prediction.desc()
        ).limit(limit)

        return session.scalars(stmt).all()


# Test database write-back
if __name__ == "__main__":

    print("===== AUTOMATED REGIONAL PREDICTION =====")

    count = update_regional_predictions()

    print(f"Records inserted or updated: {count}")

    print("\n===== REGIONAL RISK SUMMARY =====")

    summary = get_risk_summary()

    for level in ["Low", "Medium", "High"]:
        print(f"{level}: {summary.get(level, 0)}")

    print("\n===== TOP 10 HIGH RISK REGIONS =====")

    for row in get_high_risk_regions():
        print(
            row.year,
            row.locationid,
            row.rf_prediction,
            row.risk_level
        )

    print("\nDatabase write-back completed successfully!")
