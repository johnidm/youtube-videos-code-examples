# app.py
import asyncio, hashlib, json, uuid

import fakeredis
from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel, Field
from redis.exceptions import RedisError

from idempotency import require_idempotency_key

app = FastAPI()
redis = fakeredis.FakeAsyncRedis(decode_responses=True)  # demo only, see below

PENDING_TTL = 30  # how long a claim may stay "pending"
DONE_TTL = 24 * 3600  # how long the finished ticket (and its key) is kept

# Finish only if the record is still exactly OUR pending claim. One write.
FINISH = """
if redis.call('GET', KEYS[1]) == ARGV[1] then
  redis.call('SET', KEYS[1], ARGV[2], 'EX', ARGV[3])
  return 1
end
return 0
"""
finish = redis.register_script(FINISH)


class TicketIn(BaseModel):
    title: str = Field(min_length=1, max_length=200)


@app.post("/tickets", status_code=201)
async def create_ticket(
    ticket: TicketIn,
    idempotency_key: str = Depends(require_idempotency_key),
    x_user_id: str = Header(default="anonymous"),  # demo: trust the header
):
    payload = ticket.model_dump()
    fp = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()
    # A JSON list keeps the parts apart, even if they contain ":".
    redis_key = "idem:" + json.dumps([x_user_id, "POST", "/tickets", idempotency_key])
    claim = json.dumps({"status": "pending", "fp": fp, "owner": str(uuid.uuid4())})

    try:
        # 1. Claim the key, or read whoever got there first, in ONE command.
        existing = await redis.set(redis_key, claim, nx=True, get=True, ex=PENDING_TTL)
    except RedisError:
        raise HTTPException(503, "Outcome unknown; retry with the same Idempotency-Key")

    if existing is not None:
        record = json.loads(existing)
        if record["fp"] != fp:
            raise HTTPException(
                422, "Idempotency-Key was already used with a different payload"
            )
        if record["status"] == "pending":
            raise HTTPException(
                409, "A request with this Idempotency-Key is in progress"
            )
        return {**record["ticket"], "replayed": True}

    # 2. We own the claim. Simulated slow work so you can see a 409 (demo only).
    await asyncio.sleep(1)
    new_ticket = {"id": str(uuid.uuid4()), **payload}
    done = json.dumps({"status": "completed", "fp": fp, "ticket": new_ticket})

    # 3. The ticket exists only once this conditional write succeeds.
    try:
        finished = await finish(keys=[redis_key], args=[claim, done, DONE_TTL])
    except RedisError:
        finished = 0
    if not finished:
        raise HTTPException(503, "Outcome unknown; retry with the same Idempotency-Key")
    return {**new_ticket, "replayed": False}
