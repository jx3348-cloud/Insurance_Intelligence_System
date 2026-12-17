
from sqlalchemy import MetaData, Table
from sqlalchemy.orm import registry
from db import engine

metadata = MetaData()
mapper_registry = registry(metadata=metadata)

# Map existing PostgreSQL tables to ORM classes
def map_table(class_name, table_name):
    table = Table(
        table_name,
        metadata,
        autoload_with=engine
    )
    model_class = type(class_name, (), {})
    mapper_registry.map_imperatively(model_class, table)
    return model_class


# Insurance business models
Party = map_table("Party", "party")
Customer = map_table("Customer", "customer")
Contract = map_table("Contract", "contract_h")

ContractingPartyInRole = map_table(
    "ContractingPartyInRole", "contractingpartyinrole"
)

ContractingPartyRole = map_table(
    "ContractingPartyRole", "contractingpartyrole"
)

IndividualParty = map_table(
    "IndividualParty", "individualparty"
)

Trust = map_table("Trust", "trust")

ContractBenefit = map_table(
    "ContractBenefit", "contractbenefit"
)

BenefitCoverage = map_table(
    "BenefitCoverage", "benefitcoverage"
)

# Health data models
CDCHealth = map_table("CDCHealth", "cdc_ny_health")

CustomerHealthLocation = map_table(
    "CustomerHealthLocation", "customerhealthlocation"
)

HealthDocument = map_table(
    "HealthDocument", "healthdocument"
)

HealthDocumentMeasure = map_table(
    "HealthDocumentMeasure", "healthdocumentmeasure"
)

# Machine learning and NLP models
MLModelPerformance = map_table(
    "MLModelPerformance", "ml_model_performance"
)

NLPResearchTopic = map_table(
    "NLPResearchTopic", "nlp_research_topics"
)
RegionalRiskPrediction = map_table(
    "RegionalRiskPrediction",
    "regional_risk_predictions"
)
if __name__ == "__main__":
    print("ORM mapping completed successfully!")
    print("Total mapped models:", len(list(mapper_registry.mappers)))

    for mapper in mapper_registry.mappers:
        print(
            mapper.class_.__name__,
            "->",
            mapper.local_table.name
        )
