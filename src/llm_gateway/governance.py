"""Atomic per-team budget reservation and rate limiting."""
import math, os, sqlite3, threading, time, uuid
from datetime import datetime,timezone
from pathlib import Path
class LimitError(Exception): pass

class Ledger:
    def __init__(self,path):
        self.path=Path(path);self.path.parent.mkdir(parents=True,exist_ok=True)
        with self.connect() as c:
            c.execute("""CREATE TABLE IF NOT EXISTS attempts(id TEXT PRIMARY KEY, team TEXT NOT NULL, day TEXT NOT NULL, provider TEXT NOT NULL, reserved_tokens INTEGER NOT NULL, reserved_cost INTEGER NOT NULL, actual_tokens INTEGER, actual_cost INTEGER, state TEXT NOT NULL)""")
            c.execute("CREATE INDEX IF NOT EXISTS attempts_team_day ON attempts(team,day)")
    def connect(self):
        c=sqlite3.connect(self.path,timeout=10);c.row_factory=sqlite3.Row;return c
    @staticmethod
    def day():return datetime.now(timezone.utc).date().isoformat()
    def reserve(self,team,provider,tokens,cost,token_budget,cost_budget):
        with self.connect() as c:
            c.execute("BEGIN IMMEDIATE")
            day=self.day()
            total=c.execute("SELECT COALESCE(SUM(COALESCE(actual_tokens,reserved_tokens)),0), COALESCE(SUM(COALESCE(actual_cost,reserved_cost)),0) FROM attempts WHERE team=? AND day=?",(team,day)).fetchone()
            if total[0]+tokens>token_budget or total[1]+cost>cost_budget:raise LimitError("daily_budget_exhausted")
            rid=uuid.uuid4().hex
            c.execute("INSERT INTO attempts VALUES(?,?,?,?,?,?,NULL,NULL,'reserved')",(rid,team,day,provider,tokens,cost))
            return rid
    def settle(self,rid,tokens,cost,state):
        with self.connect() as c:
            # Unknown usage remains reserved; crashes before settlement are also conservative.
            if c.execute("UPDATE attempts SET actual_tokens=?,actual_cost=?,state=? WHERE id=? AND state='reserved'",(tokens,cost,state,rid)).rowcount!=1:
                raise RuntimeError("Attempt already settled")
    def report(self,team):
        day=self.day()
        with self.connect() as c:
            r=c.execute("SELECT COUNT(*),COALESCE(SUM(COALESCE(actual_tokens,reserved_tokens)),0),COALESCE(SUM(COALESCE(actual_cost,reserved_cost)),0),COALESCE(SUM(CASE WHEN actual_tokens IS NULL THEN 1 ELSE 0 END),0) FROM attempts WHERE team=? AND day=?",(team,day)).fetchone()
            return dict(attempts=r[0],accounted_tokens=r[1],estimated_cost_microusd=r[2],unknown_attempts=r[3],day=day)


RATE_LIMIT_CAPACITY_ENV="GATEWAY_RATE_LIMIT_CAPACITY"
RATE_LIMIT_REFILL_ENV="GATEWAY_RATE_LIMIT_REFILL_PER_SECOND"
MAX_RATE_LIMIT_CAPACITY=10000
MAX_RATE_LIMIT_REFILL=10000
# RedisBucket expires an idle bucket after ceil(capacity/refill)+1 seconds;
# keep that TTL inside the signed 32-bit range Redis accepts for EXPIRE, so
# capacity/refill itself must stay at or below MAX_RATE_LIMIT_TTL_SECONDS-1.
MAX_RATE_LIMIT_TTL_SECONDS=2**31-1

def rate_limit_settings(environ=None):
    """Operator rate-limit settings: (capacity, refill per second).

    Defaults preserve the historical bucket (capacity 10, refill 1/second).
    Values are bounded and validated explicitly; an invalid setting fails
    start-up naming the variable, without echoing its value.
    """
    environ=os.environ if environ is None else environ
    raw_capacity=environ.get(RATE_LIMIT_CAPACITY_ENV)
    if raw_capacity is None:
        capacity=10
    else:
        try:
            capacity=int(raw_capacity.strip(),10)
        except (AttributeError,ValueError):
            raise ValueError(f"{RATE_LIMIT_CAPACITY_ENV} must be an integer between 1 and {MAX_RATE_LIMIT_CAPACITY}") from None
        if not 1<=capacity<=MAX_RATE_LIMIT_CAPACITY:
            raise ValueError(f"{RATE_LIMIT_CAPACITY_ENV} must be an integer between 1 and {MAX_RATE_LIMIT_CAPACITY}")
    raw_refill=environ.get(RATE_LIMIT_REFILL_ENV)
    if raw_refill is None:
        refill=1.0
    else:
        try:
            refill=float(raw_refill.strip())
        except (AttributeError,ValueError):
            raise ValueError(f"{RATE_LIMIT_REFILL_ENV} must be a number above 0 and at most {MAX_RATE_LIMIT_REFILL}") from None
        if not math.isfinite(refill) or not 0<refill<=MAX_RATE_LIMIT_REFILL:
            raise ValueError(f"{RATE_LIMIT_REFILL_ENV} must be a number above 0 and at most {MAX_RATE_LIMIT_REFILL}")
    if capacity/refill>MAX_RATE_LIMIT_TTL_SECONDS-1:
        raise ValueError(f"{RATE_LIMIT_REFILL_ENV} is too small for {RATE_LIMIT_CAPACITY_ENV}: an idle bucket would need a Redis expiry above {MAX_RATE_LIMIT_TTL_SECONDS} seconds")
    return capacity,refill

class MemoryBucket:
    def __init__(self,capacity=10,refill=1,clock=time.monotonic):
        if not math.isfinite(capacity) or not math.isfinite(refill) or capacity<1 or refill<=0:raise ValueError("Invalid rate limit")
        self.capacity,self.refill,self.clock=capacity,refill,clock;self.buckets={};self.lock=threading.Lock()
    def allow(self,key):
        with self.lock:
            now=self.clock();balance,last=self.buckets.get(key,(self.capacity,now))
            balance=min(self.capacity,balance+max(0,now-last)*self.refill)
            allowed=balance>=1
            self.buckets[key]=(balance-int(allowed),now)
            return allowed

LUA="""
local tm=redis.call('TIME')
local now=tonumber(tm[1])+tonumber(tm[2])/1000000
local vals=redis.call('HMGET',KEYS[1],'tokens','last')
local cap=tonumber(ARGV[1]); local refill=tonumber(ARGV[2])
local last=tonumber(vals[2]) or now
local tokens=math.min(cap,(tonumber(vals[1]) or cap)+math.max(0,now-last)*refill)
local allowed=0
if tokens>=1 then tokens=tokens-1; allowed=1 end
redis.call('HSET',KEYS[1],'tokens',tokens,'last',now)
redis.call('EXPIRE',KEYS[1],math.ceil(cap/refill)+1)
return allowed
"""
class RedisBucket:
    def __init__(self,url,capacity=10,refill=1,namespace="llm-gateway"):
        import redis
        if not math.isfinite(capacity) or not math.isfinite(refill) or capacity<1 or refill<=0 or capacity/refill>MAX_RATE_LIMIT_TTL_SECONDS-1:raise ValueError("Invalid rate limit")
        self.client=redis.Redis.from_url(url,socket_timeout=2,socket_connect_timeout=2)
        self.script=self.client.register_script(LUA);self.capacity,self.refill,self.namespace=capacity,refill,namespace
    def allow(self,key):
        # Fail closed when shared quota storage is unavailable.
        try:return bool(self.script(keys=[f"{self.namespace}:{key}"],args=[self.capacity,self.refill]))
        except Exception:raise LimitError("rate_store_unavailable") from None
