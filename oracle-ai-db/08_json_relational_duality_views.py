import os
from pprint import pprint

import oracledb

SETUP = [
    "DROP VIEW IF EXISTS author_dv",
    "DROP TABLE IF EXISTS dv_books PURGE",
    "DROP TABLE IF EXISTS dv_authors PURGE",
    """
    CREATE TABLE dv_authors (
        author_id NUMBER PRIMARY KEY,
        name      VARCHAR2(100) NOT NULL,
        country   VARCHAR2(50)
    )
    """,
    """
    CREATE TABLE dv_books (
        book_id   NUMBER PRIMARY KEY,
        title     VARCHAR2(200) NOT NULL,
        pub_year  NUMBER(4),
        author_id NUMBER NOT NULL REFERENCES dv_authors (author_id)
    )
    """,
    """
    CREATE JSON RELATIONAL DUALITY VIEW author_dv AS
    SELECT JSON {
        '_id'     : a.author_id,
        'name'    : a.name,
        'country' : a.country,
        'books'   : [
            SELECT JSON {
                'bookId' : b.book_id,
                'title'  : b.title,
                'year'   : b.pub_year
            }
            FROM dv_books b WITH INSERT UPDATE DELETE
            WHERE b.author_id = a.author_id
        ]
    }
    FROM dv_authors a WITH INSERT UPDATE DELETE
    """,
]


def show_tables(cursor: oracledb.Cursor, label: str) -> None:
    print(f"\n-- {label}")
    cursor.execute("SELECT author_id, name, country FROM dv_authors ORDER BY author_id")
    print("dv_authors:", cursor.fetchall())
    cursor.execute(
        "SELECT book_id, title, pub_year, author_id FROM dv_books ORDER BY book_id"
    )
    print("dv_books:  ", cursor.fetchall())


def main() -> None:
    with (
        oracledb.connect(
            user=os.environ["ORACLE_USER"],
            password=os.environ["ORACLE_PASSWORD"],
            dsn=os.environ["ORACLE_DSN"],
        ) as connection,
        connection.cursor() as cursor,
    ):
        for statement in SETUP:
            cursor.execute(statement)

        # 1. Insert ONE JSON document through the view...
        author = {
            "_id": 1,
            "name": "Machado de Assis",
            "country": "Brazil",
            "books": [
                {"bookId": 10, "title": "Dom Casmurro", "year": 1899},
                {
                    "bookId": 11,
                    "title": "Memorias Postumas de Bras Cubas",
                    "year": 1881,
                },
            ],
        }
        cursor.setinputsizes(oracledb.DB_TYPE_JSON)
        cursor.execute("INSERT INTO author_dv (data) VALUES (:1)", [author])
        connection.commit()

        # ...and the database writes rows into TWO tables
        show_tables(cursor, "after inserting one JSON document")

        # 2. Read it back as a document (with an etag added by the database)
        cursor.execute('SELECT data FROM author_dv d WHERE d.data."_id" = 1')
        (doc,) = cursor.fetchone()
        print("\nDocument from the view:")
        pprint({key: value for key, value in doc.items() if key != "_metadata"})
        print("etag:", doc["_metadata"]["etag"].hex())

        # 3. Change the document in Python and replace it
        doc["books"][0]["title"] = "Dom Casmurro (2nd edition)"
        doc["books"].append({"bookId": 12, "title": "Quincas Borba", "year": 1891})
        cursor.setinputsizes(oracledb.DB_TYPE_JSON)
        cursor.execute(
            'UPDATE author_dv d SET d.data = :1 WHERE d.data."_id" = 1',
            [doc],
        )
        connection.commit()
        show_tables(cursor, "after updating the document")

        # 4. Reusing the old etag fails: optimistic locking for free
        doc["country"] = "Portugal"
        try:
            cursor.setinputsizes(oracledb.DB_TYPE_JSON)
            cursor.execute(
                'UPDATE author_dv d SET d.data = :1 WHERE d.data."_id" = 1',
                [doc],
            )
        except oracledb.DatabaseError as error:
            print("\nStale update rejected:", str(error).splitlines()[0])

        # 5. And plain SQL on the tables shows up in the JSON view
        cursor.execute("UPDATE dv_authors SET country = 'BR' WHERE author_id = 1")
        connection.commit()
        cursor.execute("SELECT d.data.country.string() FROM author_dv d")
        print("Country seen through the view:", cursor.fetchone()[0])


if __name__ == "__main__":
    main()
