import os
from concurrent.futures import ThreadPoolExecutor
 
import oracledb
 
pool = oracledb.create_pool(
    user=os.environ["ORACLE_USER"],
    password=os.environ["ORACLE_PASSWORD"],
    dsn=os.environ["ORACLE_DSN"],
    min=1,
    max=4,
    increment=1,
)
 
 
def whoami(task_id: int) -> str:
    with pool.acquire() as connection, connection.cursor() as cursor:
        cursor.callproc("dbms_session.sleep", [0.2])  # pretend to do some work
        cursor.execute("SELECT sys_context('USERENV', 'SID') FROM dual")
        (sid,) = cursor.fetchone()
        return f"task {task_id} ran on session {sid}"
 
 
def main() -> None:
    with ThreadPoolExecutor(max_workers=4) as executor:
        for line in executor.map(whoami, range(8)):
            print(line)
 
    print(f"pool opened={pool.opened} busy={pool.busy} max={pool.max}")
    pool.close()
 
 
if __name__ == "__main__":
    main()
