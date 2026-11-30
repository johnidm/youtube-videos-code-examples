import os
 
import oracledb
 
 
def main() -> None:
    user = os.environ["ORACLE_USER"]
    password = os.environ["ORACLE_PASSWORD"]
    dsn = os.environ["ORACLE_DSN"]

    with oracledb.connect(
        user=user,
        password=password,
        dsn=dsn,
    ) as connection:
        print("python-oracledb:", oracledb.__version__)
        print("Thin mode:", connection.thin)
        print("Database version:", connection.version)
 
        with connection.cursor() as cursor:
            cursor.execute("SELECT banner_full FROM v$version")
            (banner,) = cursor.fetchone()
            print(banner)
 
            cursor.execute(
                """
                SELECT sys_context('USERENV', 'CON_NAME'),
                       sys_context('USERENV', 'SESSION_USER')
                FROM dual
                """
            )
            print("Container / user:", cursor.fetchone())
 
 
if __name__ == "__main__":
    main()
