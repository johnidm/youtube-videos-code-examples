import os
from datetime import date
 
import oracledb
 
DDL = """
CREATE TABLE IF NOT EXISTS books (
    id          NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    title       VARCHAR2(200) NOT NULL,
    author      VARCHAR2(100) NOT NULL,
    published   DATE,
    price       NUMBER(8, 2)
)
"""
 
BOOKS = [
    ("Fluent Python", "Luciano Ramalho", date(2022, 4, 26), 59.99),
    ("Designing Data-Intensive Applications", "Martin Kleppmann", date(2017, 3, 16), 49.90),
    ("Architecture Patterns with Python", "Harry Percival", date(2020, 3, 31), 44.50),
]
 
 
def main() -> None:
    user = os.environ["ORACLE_USER"]
    password = os.environ["ORACLE_PASSWORD"]
    dsn = os.environ["ORACLE_DSN"]

    with oracledb.connect(
        user=user,
        password=password,
        dsn=dsn,
    ) as connection, connection.cursor() as cursor:
        cursor.execute("DROP TABLE IF EXISTS books PURGE")
        cursor.execute(DDL)
 
        # Create: one row, getting the generated id back with RETURNING INTO
        new_id = cursor.var(oracledb.DB_TYPE_NUMBER)
        cursor.execute(
            """
            INSERT INTO books (title, author, published, price)
            VALUES (:title, :author, :published, :price)
            RETURNING id INTO :new_id
            """,
            title="Robust Python",
            author="Patrick Viafore",
            published=date(2021, 8, 3),
            price=39.99,
            new_id=new_id,
        )
        print("Inserted id:", new_id.getvalue()[0])
 
        # Create: many rows in one round trip
        cursor.executemany(
            "INSERT INTO books (title, author, published, price) VALUES (:1, :2, :3, :4)",
            BOOKS,
        )
        print("Bulk inserted:", cursor.rowcount)
        connection.commit()
 
        # Read
        cursor.execute(
            "SELECT id, title, price FROM books WHERE price > :min_price ORDER BY price DESC",
            min_price=40,
        )
        for book_id, title, price in cursor:
            print(f"  {book_id} | {title} | {price}")
 
        # Update
        cursor.execute(
            "UPDATE books SET price = price * 0.9 WHERE author = :author",
            author="Luciano Ramalho",
        )
        print("Updated:", cursor.rowcount)
 
        # Delete
        cursor.execute("DELETE FROM books WHERE published < :cutoff", cutoff=date(2018, 1, 1))
        print("Deleted:", cursor.rowcount)
        connection.commit()
 
        # Rows as dictionaries with a row factory
        cursor.execute("SELECT title, price FROM books ORDER BY id")
        columns = [col.name.lower() for col in cursor.description]
        cursor.rowfactory = lambda *row: dict(zip(columns, row))
        for row in cursor.fetchall():
            print(row)
 
 
if __name__ == "__main__":
    main()