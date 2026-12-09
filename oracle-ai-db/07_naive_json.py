import os
from pprint import pprint

import oracledb

ORDERS = [
    {
        "customer": "Ana",
        "status": "paid",
        "items": [{"sku": "BOOK-1", "qty": 2, "price": 39.9}],
    },
    {
        "customer": "Bruno",
        "status": "pending",
        "items": [{"sku": "MUG-7", "qty": 1, "price": 15.0}],
    },
    {
        "customer": "Carla",
        "status": "paid",
        "items": [
            {"sku": "BOOK-1", "qty": 1, "price": 39.9},
            {"sku": "PEN-3", "qty": 5, "price": 2.5},
        ],
        "coupon": "BLACKFRIDAY",
    },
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
        cursor.execute("DROP TABLE IF EXISTS orders PURGE")
        cursor.execute(
            """
            CREATE TABLE orders (
                id   NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                doc  JSON NOT NULL
            )
            """
        )

        # Python dicts go straight into the JSON column
        cursor.setinputsizes(oracledb.DB_TYPE_JSON)
        cursor.executemany(
            "INSERT INTO orders (doc) VALUES (:1)", [[o] for o in ORDERS]
        )
        connection.commit()

        # ...and come back as dicts
        cursor.execute("SELECT doc FROM orders WHERE id = 3")
        (doc,) = cursor.fetchone()
        print(type(doc))
        pprint(doc)

        # Dot notation and JSON_VALUE inside regular SQL
        cursor.execute(
            """
            SELECT o.doc.customer.string(),
                   JSON_VALUE(o.doc, '$.items.size()' RETURNING NUMBER) AS lines
            FROM orders o
            WHERE o.doc.status.string() = :status
            ORDER BY o.id
            """,
            status="paid",
        )
        print("\nPaid orders:", cursor.fetchall())

        # Explode the items array into rows with JSON_TABLE
        cursor.execute(
            """
            SELECT jt.sku, SUM(jt.qty * jt.price) AS revenue
            FROM orders o,
                 JSON_TABLE(o.doc, '$.items[*]'
                    COLUMNS (sku VARCHAR2(20) PATH '$.sku',
                             qty NUMBER PATH '$.qty',
                             price NUMBER PATH '$.price')) jt
            GROUP BY jt.sku
            ORDER BY revenue DESC
            """
        )
        print("Revenue by SKU:", cursor.fetchall())

        # Change part of a document in place
        cursor.execute(
            """
            UPDATE orders o
            SET o.doc = JSON_TRANSFORM(o.doc, SET '$.status' = 'shipped', REMOVE '$.coupon')
            WHERE o.doc.customer.string() = 'Carla'
            """
        )
        connection.commit()

        # Documents updated in place are stored as OSON version 2, which the
        # driver cannot decode yet (python-oracledb issue #622). Re-encoding
        # the document on the way out avoids DPY-3021.
        cursor.execute("SELECT JSON(JSON_SERIALIZE(doc)) FROM orders WHERE id = 3")
        print("\nAfter JSON_TRANSFORM:", cursor.fetchone()[0])


if __name__ == "__main__":
    main()
