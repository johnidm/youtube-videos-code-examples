import asyncio, random
import httpx
 
TENANTS = ["acme", "globex"]
 
 
async def main():
    async with httpx.AsyncClient(base_url="http://localhost:8000") as client:
        async def call(tenant):
            body = (await client.get("/tasks", headers={"X-Tenant-ID": tenant})).json()
            return tenant, body["tenant"], len(body["tasks"])
 
        results = await asyncio.gather(*(call(random.choice(TENANTS)) for _ in range(300)))
 
    mismatches = [r for r in results if r[0] != r[1]]
    counts = {t: {n for asked, _, n in results if asked == t} for t in TENANTS}
    print(f"requests: {len(results)}, tenant mismatches: {len(mismatches)}")
    print("task counts seen per tenant:", counts)
 
 
asyncio.run(main())