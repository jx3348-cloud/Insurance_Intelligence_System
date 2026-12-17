
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text, inspect
from sqlalchemy.engine import URL
from sqlalchemy.orm import sessionmaker

load_dotenv()

# PostgreSQL connection configuration
DATABASE_URL = URL.create(
    drivername="postgresql+psycopg2",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT", "5432")),
    database=os.getenv("DB_NAME")
)

# Create SQLAlchemy engine
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=10
)

# ORM session factory
SessionLocal = sessionmaker(bind=engine)

# Test database connection
if __name__ == "__main__":
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT version();"))
            print("Database connected successfully!")
            print(result.scalar())

        inspector = inspect(engine)
        tables = inspector.get_table_names()

        print(f"\nTotal tables: {len(tables)}")
        print("Available tables:")

        for table in tables:
            print(f" - {table}")

    except Exception as e:
        print("Connection failed:")
        print(e)
