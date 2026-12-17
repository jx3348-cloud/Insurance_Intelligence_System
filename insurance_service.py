from datetime import date
from sqlalchemy import select
from db import SessionLocal
from models import Customer, ContractBenefit, BenefitCoverage


def add_customer(first_name, last_name, language="English"):
    first_name = first_name.strip()
    last_name = last_name.strip()
    language = language.strip()
    if not first_name or not last_name or not language:
        raise ValueError("Customer name and language are required")
    with SessionLocal.begin() as session:
        customer = Customer(
            custfirstname=first_name,
            custlastname=last_name,
            preferredlanguage=language,
            startdate=date.today()
        )
        session.add(customer)
        session.flush()
        customer_id = customer.customerid
    return customer_id


def update_customer(customer_id, language):
    with SessionLocal.begin() as session:
        customer = session.get(Customer, customer_id)
        if customer is None:
            raise ValueError("Customer not found")
        customer.preferredlanguage = language
    return True


def get_available_benefits():
    with SessionLocal() as session:
        stmt = select(ContractBenefit.benefitid, ContractBenefit.ridername).order_by(ContractBenefit.benefitid)
        return session.execute(stmt).all()


def assign_benefit(customer_id, benefit_id, start_date):
    with SessionLocal.begin() as session:
        if session.get(Customer, customer_id) is None:
            raise ValueError("Customer not found")
        if session.get(ContractBenefit, benefit_id) is None:
            raise ValueError("Benefit not found")
        if session.get(BenefitCoverage, (benefit_id, customer_id, start_date)) is not None:
            raise ValueError("Coverage already exists")
        session.add(BenefitCoverage(benefitid=benefit_id, customerid=customer_id, coveragestartdate=start_date))
    return True


def end_coverage(customer_id, benefit_id, start_date, end_date):
    if end_date < start_date:
        raise ValueError("Invalid coverage end date")
    with SessionLocal.begin() as session:
        coverage = session.get(BenefitCoverage, (benefit_id, customer_id, start_date))
        if coverage is None:
            raise ValueError("Coverage not found")
        coverage.coverageenddate = end_date
    return True


if __name__ == "__main__":
    print("===== INSURANCE BUSINESS SERVICE =====")
    for benefit in get_available_benefits():
        print(benefit.benefitid, benefit.ridername)
    print("Insurance service initialized successfully!")
