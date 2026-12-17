
from sqlalchemy import inspect, text
from db import engine

inspector = inspect(engine)

with engine.connect() as conn:
    for table in inspector.get_table_names():

        print("\n" + "=" * 60)
        print(f"TABLE: {table}")
        print("=" * 60)

        # Column information
        print("\nColumns:")
        for column in inspector.get_columns(table):
            print(
                f"  {column['name']} | "
                f"{column['type']} | "
                f"Nullable: {column['nullable']}"
            )

        # Primary keys
        pk = inspector.get_pk_constraint(table)
        print("\nPrimary Key:", pk["constrained_columns"])

        # Foreign keys
        print("\nForeign Keys:")
        for fk in inspector.get_foreign_keys(table):
            print(
                f"  {fk['constrained_columns']} -> "
                f"{fk['referred_table']}"
                f"({fk['referred_columns']})"
            )

        # Indexes
        print("\nIndexes:")
        for index in inspector.get_indexes(table):
            print(f"  {index['name']}: {index['column_names']}")

        # Row count
        count = conn.execute(
            text(f'SELECT COUNT(*) FROM "{table}"')
        ).scalar()

        print(f"\nTotal Rows: {count}")

print("\nDatabase inspection completed!")
