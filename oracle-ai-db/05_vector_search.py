import array
import os

import numpy as np
import oracledb
from sentence_transformers import SentenceTransformer

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"  # 384 dimensions

DOCS = [
    "Use a connection pool so web requests reuse database sessions.",
    "Bind variables protect your queries against SQL injection.",
    "executemany sends thousands of rows in a single round trip.",
    "A vector index speeds up similarity search over embeddings.",
    "JSON duality views expose relational tables as JSON documents.",
    "Property graphs let you query relationships with MATCH patterns.",
    "Feijoada is a Brazilian stew of black beans and pork.",
    "Pao de queijo is a cheese bread from Minas Gerais.",
    "Lisbon trams climb the steep hills of the Alfama district.",
    "Patagonia has glaciers, mountains and very strong wind.",
]

QUESTIONS = [
    "How do I stop SQL injection attacks?",
    "What should I eat in Brazil?",
    "How can I find similar embeddings quickly?",
]


def numpy_to_vector(cursor, value, arraysize):
    """Let python-oracledb bind numpy arrays as VECTOR values."""
    if isinstance(value, np.ndarray):
        return cursor.var(
            oracledb.DB_TYPE_VECTOR,
            arraysize=arraysize,
            inconverter=lambda v: array.array("f", v),
        )


def main() -> None:
    model = SentenceTransformer(MODEL_NAME)

    with (
        oracledb.connect(
            user=os.environ["ORACLE_USER"],
            password=os.environ["ORACLE_PASSWORD"],
            dsn=os.environ["ORACLE_DSN"],
        ) as connection,
        connection.cursor() as cursor,
    ):
        connection.inputtypehandler = numpy_to_vector

        cursor.execute("DROP TABLE IF EXISTS docs PURGE")
        cursor.execute(
            """
            CREATE TABLE docs (
                id        NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                content   VARCHAR2(400) NOT NULL,
                embedding VECTOR(384, FLOAT32)
            )
            """
        )

        embeddings = model.encode(DOCS, normalize_embeddings=True)
        print("Embeddings:", embeddings.shape, embeddings.dtype)
        cursor.executemany(
            "INSERT INTO docs (content, embedding) VALUES (:1, :2)",
            list(zip(DOCS, embeddings)),
        )
        connection.commit()

        cursor.execute(
            """
            CREATE VECTOR INDEX docs_hnsw_idx ON docs (embedding)
            ORGANIZATION INMEMORY NEIGHBOR GRAPH
            DISTANCE COSINE
            WITH TARGET ACCURACY 95
            """
        )

        for question in QUESTIONS:
            query_vector = model.encode(question, normalize_embeddings=True)
            cursor.execute(
                """
                SELECT content,
                       VECTOR_DISTANCE(embedding, :query_vector, COSINE) AS distance
                FROM docs
                ORDER BY distance
                FETCH APPROX FIRST 2 ROWS ONLY
                """,
                query_vector=query_vector,
            )
            print(f"\nQ: {question}")
            for content, distance in cursor:
                print(f"  {distance:.3f}  {content}")

        # Ask the optimizer whether the vector index is used
        cursor.execute(
            """
            EXPLAIN PLAN FOR
            SELECT id FROM docs
            ORDER BY VECTOR_DISTANCE(embedding, :query_vector, COSINE)
            FETCH APPROX FIRST 2 ROWS ONLY
            """,
            query_vector=model.encode("anything", normalize_embeddings=True),
        )
        cursor.execute(
            "SELECT plan_table_output FROM TABLE(dbms_xplan.display(format => 'BASIC'))"
        )
        print()
        for (line,) in cursor:
            if "VECTOR" in line or "Operation" in line:
                print(line)


if __name__ == "__main__":
    main()
