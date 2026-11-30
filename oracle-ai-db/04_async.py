import asyncio
import os
import time

import oracledb


async def slow_query(pool: oracledb.AsyncConnectionPool, seconds: float) -> str:
    async with pool.acquire() as connection:
        with connection.cursor() as cursor:
            await cursor.callproc("dbms_session.sleep", [seconds])
            await cursor.execute("SELECT sys_context('USERENV', 'SID') FROM dual")
            (sid,) = await cursor.fetchone()
            return f"slept {seconds}s on session {sid}"


async def main() -> None:
    user = os.environ["ORACLE_USER"]
    password = os.environ["ORACLE_PASSWORD"]
    dns = os.environ["ORACLE_DSN"]
    # Single async connection
    async with oracledb.connect_async(
        user=user,
        password=password,
        dsn=dns,
    ) as connection:
        rows = await connection.fetchall("SELECT title, price FROM books ORDER BY id")
        print("Books:", rows)

    # Async pool: three 1-second queries run concurrently
    pool = oracledb.create_pool_async(
        user=user,
        password=password,
        dsn=dns,
        min=1,
        max=3,
    )
    start = time.perf_counter()
    results = await asyncio.gather(*(slow_query(pool, 1) for _ in range(3)))
    for line in results:
        print(line)
    print(f"Total: {time.perf_counter() - start:.1f}s")
    await pool.close()


if __name__ == "__main__":
    asyncio.run(main())
