import os

import oracledb

SETUP = [
    "DROP PROPERTY GRAPH IF EXISTS social_graph",
    "DROP TABLE IF EXISTS follows PURGE",
    "DROP TABLE IF EXISTS people PURGE",
    """
    CREATE TABLE people (
        person_id NUMBER PRIMARY KEY,
        name      VARCHAR2(50) NOT NULL,
        city      VARCHAR2(50)
    )
    """,
    """
    CREATE TABLE follows (
        follower_id NUMBER NOT NULL REFERENCES people (person_id),
        followed_id NUMBER NOT NULL REFERENCES people (person_id),
        since       NUMBER(4),
        PRIMARY KEY (follower_id, followed_id)
    )
    """,
]

PEOPLE = [
    (1, "Ana", "Curitiba"),
    (2, "Bruno", "Sao Paulo"),
    (3, "Carla", "Curitiba"),
    (4, "Diego", "Porto Alegre"),
    (5, "Eva", "Lisbon"),
]

FOLLOWS = [
    (1, 2, 2021),
    (1, 3, 2022),
    (2, 4, 2023),
    (3, 4, 2020),
    (4, 5, 2024),
    (3, 5, 2025),
]

GRAPH_DDL = """
CREATE PROPERTY GRAPH social_graph
    VERTEX TABLES (
        people KEY (person_id)
            LABEL person
            PROPERTIES (person_id, name, city)
    )
    EDGE TABLES (
        follows KEY (follower_id, followed_id)
            SOURCE KEY (follower_id) REFERENCES people (person_id)
            DESTINATION KEY (followed_id) REFERENCES people (person_id)
            LABEL follows
            PROPERTIES (since)
    )
"""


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
        cursor.executemany("INSERT INTO people VALUES (:1, :2, :3)", PEOPLE)
        cursor.executemany("INSERT INTO follows VALUES (:1, :2, :3)", FOLLOWS)
        connection.commit()
        cursor.execute(GRAPH_DDL)

        # Who does Ana follow?
        cursor.execute(
            """
            SELECT followed, since
            FROM GRAPH_TABLE (social_graph
                MATCH (a IS person) -[f IS follows]-> (b IS person)
                WHERE a.name = :name
                COLUMNS (b.name AS followed, f.since AS since)
            )
            ORDER BY since
            """,
            name="Ana",
        )
        print("Ana follows:", cursor.fetchall())

        # Friends of friends: people Ana could follow next
        cursor.execute(
            """
            SELECT suggestion, COUNT(*) AS mutual
            FROM GRAPH_TABLE (social_graph
                MATCH (a IS person) -[IS follows]-> (m IS person) -[IS follows]-> (s IS person)
                WHERE a.name = :name AND s.person_id <> a.person_id
                COLUMNS (s.name AS suggestion)
            )
            GROUP BY suggestion
            ORDER BY mutual DESC, suggestion
            """,
            name="Ana",
        )
        print("Suggestions for Ana:", cursor.fetchall())

        # Variable-length paths: everyone reachable from Ana in 1 to 3 hops
        cursor.execute(
            """
            SELECT DISTINCT reached, city
            FROM GRAPH_TABLE (social_graph
                MATCH (a IS person) -[IS follows]->{1,3} (b IS person)
                WHERE a.name = :name
                COLUMNS (b.name AS reached, b.city AS city)
            )
            ORDER BY reached
            """,
            name="Ana",
        )
        print("Reachable from Ana in up to 3 hops:", cursor.fetchall())


if __name__ == "__main__":
    main()
