import json
import os

import oracledb

PRODUCT_SCHEMA = {
    "type": "object",
    "properties": {
        "sku": {"type": "string", "pattern": "^[A-Z]{3,5}-[0-9]+$"},
        "name": {"type": "string", "minLength": 3},
        "price": {"type": "number", "exclusiveMinimum": 0},
        "tags": {"type": "array", "items": {"type": "string"}, "maxItems": 5},
    },
    "required": ["sku", "name", "price"],
    "additionalProperties": False,
}

CANDIDATES = [
    {"sku": "BOOK-1", "name": "Fluent Python", "price": 59.99, "tags": ["python"]},
    {"sku": "book-2", "name": "Lowercase SKU", "price": 10},
    {"sku": "MUG-7", "name": "Mug", "price": -5},
    {"sku": "PEN-3", "name": "Pen"},
    {"sku": "CAP-9", "name": "Cap", "price": 20, "color": "blue"},
]


def main() -> None:
    with (
        oracledb.connect(
            user=os.environ["ORACLE_USER"],
            password=os.environ["ORACLE_PASSWORD"],
            dsn=os.environ["ORACLE_DSN"],
        ) as connection,
        connection.cursor() as cursor,
    ):
        cursor.execute("DROP TABLE IF EXISTS products PURGE")
        # The schema is DDL, so it is embedded as a literal, not a bind variable
        cursor.execute(
            f"""
            CREATE TABLE products (
                id  NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                doc JSON VALIDATE '{json.dumps(PRODUCT_SCHEMA)}'
            )
            """
        )

        for product in CANDIDATES:
            try:
                cursor.setinputsizes(oracledb.DB_TYPE_JSON)
                cursor.execute("INSERT INTO products (doc) VALUES (:1)", [product])
                print(f"OK       {product['sku']}")
            except oracledb.DatabaseError as error:
                print(f"REJECTED {product['sku']}: {str(error).splitlines()[0]}")
                for reason in explain(cursor, product):
                    print(f"         - {reason}")
        connection.commit()


def explain(cursor: oracledb.Cursor, product: dict) -> list[str]:
    """Ask the database WHY a document does not match the schema."""
    cursor.execute(
        """
        SELECT DBMS_JSON_SCHEMA.validate_report(JSON(:doc), JSON(:schema))
        FROM dual
        """,
        doc=json.dumps(product),
        schema=json.dumps(PRODUCT_SCHEMA),
    )
    (report,) = cursor.fetchone()
    # The first entry is a generic "validation failed" summary
    return [f"{e['instancePath']}: {e['error']}" for e in report["errors"][1:]]


if __name__ == "__main__":
    main()
