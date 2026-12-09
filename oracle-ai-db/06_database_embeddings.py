import os

import oracledb

MODEL = "ALL_MINILM_L12_V2"

FAQ = [
    "You can return a product within 30 days of delivery.",
    "Shipping to Brazil takes between 5 and 10 business days.",
    "We accept credit cards, PIX and PayPal.",
    "Your password can be reset from the login page.",
    "Gift cards never expire and can be used on any product.",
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
        # Load the ONNX file once; the model then lives inside the database
        cursor.execute(
            "SELECT COUNT(*) FROM user_mining_models WHERE model_name = :m", m=MODEL
        )
        if cursor.fetchone()[0] == 0:
            cursor.callproc(
                "dbms_vector.load_onnx_model",
                keyword_parameters={
                    "directory": "MODEL_DIR",
                    "file_name": "all_MiniLM_L12_v2.onnx",
                    "model_name": MODEL,
                },
            )
        cursor.execute(
            "SELECT model_name, algorithm, mining_function FROM user_mining_models"
        )
        print("Models:", cursor.fetchall())

        cursor.execute("DROP TABLE IF EXISTS faq PURGE")
        cursor.execute(
            """
            CREATE TABLE faq (
                id        NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                answer    VARCHAR2(400),
                embedding VECTOR(384, FLOAT32)
            )
            """
        )

        # The database computes the embedding: Python only sends text
        cursor.executemany(
            f"""
            INSERT INTO faq (answer, embedding)
            VALUES (:answer, VECTOR_EMBEDDING({MODEL} USING :answer AS data))
            """,
            [{"answer": answer} for answer in FAQ],
        )
        connection.commit()

        for question in [
            "When will my order arrive in Brazil?",
            "Can I pay with PIX?",
            "I forgot my password",
        ]:
            cursor.execute(
                f"""
                SELECT answer
                FROM faq
                ORDER BY VECTOR_DISTANCE(
                    embedding,
                    VECTOR_EMBEDDING({MODEL} USING :question AS data),
                    COSINE)
                FETCH FIRST 1 ROW ONLY
                """,
                question=question,
            )
            print(f"{question} -> {cursor.fetchone()[0]}")


if __name__ == "__main__":
    main()
