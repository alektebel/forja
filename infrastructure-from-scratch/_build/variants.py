"""Whole functions written another way: (kind, description, file, target, stage, body).

"W" is wrong and its stage must catch it. "C" is correct and its stage must accept it.
Most come from a reviewer who tried to get broken code past the checks.
mutations.py turns them into the form that the critic reads.
"""

V = [
    ('W', 'float division', 'links.py', 'encode', 1, """
text = LETTERS[number % 62]
while number >= 62:
    number = int(number / 62)
    text = LETTERS[number % 62] + text
return text
"""),
    ('W', 'length from math.log', 'links.py', 'encode', 1, """
import math
if number == 0: return LETTERS[0]
n = int(math.log(number, 62)) + 1
return "".join(LETTERS[number // 62 ** i % 62] for i in reversed(range(n)))
"""),
    ('C', 'divmod into a list', 'links.py', 'encode', 1, """
digits = []
while True:
    number, rest = divmod(number, 62)
    digits.append(LETTERS[rest])
    if not number: break
return "".join(reversed(digits))
"""),
    ('W', 'seconds ignored when the code is automatic', 'links.py', 'Shortener.create', 3, """
if code is None:
    code = self.next_code()
    self.links[code] = Link(url)
    return code
if code in self.links: raise ValueError(code)
self.links[code] = Link(url, None if seconds is None else now + seconds)
return code
"""),
    ('W', 'uses up a number also for a chosen code', 'links.py', 'Shortener.create', 3, """
free = self.next_code()
if code is None: code = free
elif code in self.links: raise ValueError(code)
self.links[code] = Link(url, None if seconds is None else now + seconds)
return code
"""),
    ('W', 'whole seconds only', 'links.py', 'respond', 4, """
if link is None: return 404, None
if link.expires is not None and int(now) >= link.expires: return 410, None
return 302, link.url
"""),
    ('W', 'put: evicts BEFORE looking if key is there', 'cache.py', 'LRU.put', 6, """
if len(self.entries) >= self.size:
    del self.entries[next(iter(self.entries))]
self.entries.pop(key, None)
self.entries[key] = entry
"""),
    ('W', 'rounds to whole seconds', 'cache.py', 'spread', 8, """
return round(seconds * (1 - 0.2 * r))
"""),
    ('W', 'swallows a load error: missing', 'cache.py', 'read_through', 9, """
entry = cache.get(code)
if entry is not None and sim.now < entry[1]: return entry[0]
from world import Unavailable
try: link = await load(code)
except Unavailable: link = None
cache.put(code, (link, sim.now + spread(cache_seconds(link, sim.now), rng.random())))
return link
"""),
    ('W', 'removes the stale entry before loading', 'cache.py', 'read_through', 9, """
entry = cache.get(code)
if entry is not None and sim.now < entry[1]: return entry[0]
cache.remove(code)
link = await load(code)
cache.put(code, (link, sim.now + spread(cache_seconds(link, sim.now), rng.random())))
return link
"""),
    ('W', 'writes cache.entries directly: no size limit', 'cache.py', 'read_through', 9, """
entry = cache.entries.get(code)
if entry is not None and sim.now < entry[1]: return entry[0]
link = await load(code)
cache.entries[code] = (link, sim.now + spread(cache_seconds(link, sim.now), rng.random()))
return link
"""),
    ('C', 'random number drawn before loading', 'cache.py', 'read_through', 9, """
entry = cache.get(code)
if entry is None or entry[1] <= sim.now:
    r = rng.random(); link = await load(code); now = sim.now
    entry = link, now + spread(cache_seconds(link, now), r)
    cache.put(code, entry)
return entry[0]
"""),
    ('W', 'removes only if it was cached before the write', 'cache.py', 'change_link', 10, """
cached = cache.get(code)
await database.write(code, link)
if cached is not None: cache.remove(code)
"""),
    ('C', 'removes also when the write fails', 'cache.py', 'change_link', 10, """
try: await database.write(code, link)
finally: cache.remove(code)
"""),
    ('C', 'removes before and after', 'cache.py', 'change_link', 10, """
cache.remove(code)
await database.write(code, link)
cache.remove(code)
"""),
    ('W', 'cleans up only after Unavailable', 'cache.py', 'SingleFlight.run', 11, """
from world import Unavailable
if key in self.running: return await self.running[key]
self.running[key] = self.sim.start(work())
try: result = await self.running[key]
except Unavailable:
    del self.running[key]
    raise
del self.running[key]
return result
"""),
    ('W', 'only the starter waits; key removed at once', 'cache.py', 'SingleFlight.run', 11, """
if key not in self.running:
    self.running[key] = self.sim.start(work())
    task = self.running[key]
    try: return await task
    finally: self.running.clear()
return await self.running[key]
"""),
    ('C', 'own event, no task', 'cache.py', 'SingleFlight.run', 11, """
if key in self.running: return await self.running[key]
gate = self.running[key] = self.sim.event()
try: result = await work()
except Exception as error:
    del self.running[key]; gate.set(error=error); raise
del self.running[key]; gate.set(result)
return result
"""),
    ('W', 'queue-jumper: appendleft', 'pool.py', 'Pool.acquire', 12, """
if self.idle: return self.idle.pop()
if self.opened < self.size:
    self.opened += 1
    return await self.connect()
gate = self.sim.event()
self.waiting.appendleft(gate)
return await gate
"""),
    ('C', 'gives the slot back if connect fails', 'pool.py', 'Pool.acquire', 12, """
if self.idle: return self.idle.pop()
if self.opened < self.size:
    self.opened += 1
    try: return await self.connect()
    except Exception:
        self.opened -= 1
        raise
gate = self.sim.event(); self.waiting.append(gate)
return await gate
"""),
    ('C', 'through the idle list', 'pool.py', 'Pool.release', 13, """
self.idle.append(connection)
if self.waiting: self.waiting.popleft().set(self.idle.pop())
"""),
    ('W', 'acquire inside try, None given back', 'pool.py', 'Pool.use', 14, """
connection = None
try:
    connection = await self.acquire()
    return await work(connection)
finally:
    self.release(connection)
"""),
    ('W', 'releases after KeyError only', 'pool.py', 'Pool.use', 14, """
connection = await self.acquire()
try: result = await work(connection)
except KeyError:
    self.release(connection); raise
self.release(connection)
return result
"""),
    ('W', '60 written in', 'limits.py', 'fixed_window', 15, """
window = (client, int(now // 60))
if counts.get(window, 0) >= limit: return False
counts[window] = counts.get(window, 0) + 1
return True
"""),
    ('W', '60 written in', 'limits.py', 'sliding_count', 16, """
return before * (1 - (now % 60) / 60) + current
"""),
    ('W', 'caps only when over', 'limits.py', 'refill', 17, """
new = tokens + (now - last) * rate
return size if new >= size - 1e-9 else round(new, 2)
"""),
    ('W', 'drops the fraction when it pays', 'limits.py', 'Bucket.take', 18, """
self.tokens = refill(self.tokens, self.last, now, self.rate, self.size)
self.last = now
if self.tokens < 1: return False
self.tokens = int(self.tokens) - 1
return True
"""),
    ('C', 'wait first, then take', 'limits.py', 'Limiter.check', 20, """
bucket = self.buckets.setdefault(client, Bucket(self.rate, self.size, now))
wait = bucket.wait(now)
bucket.take(now)
return wait
"""),
    ('W', 'a refused client gets wait of an empty bucket', 'limits.py', 'Limiter.check', 20, """
bucket = self.buckets.setdefault(client, Bucket(self.rate, self.size, now))
return 0 if bucket.take(now) else 1 / self.rate
"""),
    ('W', 'forgets only who was quiet long enough to fill from empty', 'limits.py', 'Limiter.forget', 21, """
self.buckets = {c: b for c, b in self.buckets.items() if now - b.last < b.size / b.rate}
"""),
    ('W', 'last is down: starts at the front again', 'balance.py', 'take_turns', 22, """
alive = [s for s in servers if s in up]
if not alive: return None
if last not in alive: return alive[0]
return alive[(alive.index(last) + 1) % len(alive)]
"""),
    ('W', 'last is down: crashes', 'balance.py', 'take_turns', 22, """
alive = [s for s in servers if s in up]
if not alive: return None
if last is None: return alive[0]
return alive[(alive.index(last) + 1) % len(alive)]
"""),
    ('W', 'good check takes 1 off', 'balance.py', 'observe', 23, """
if ok == health.up:
    health.streak = max(0, health.streak - 1); return
health.streak += 1
if health.streak >= (3 if health.up else 2): health.up, health.streak = ok, 0
"""),
    ('W', 'writes into busy', 'balance.py', 'least_busy', 24, """
for s in up: busy.setdefault(s, 0)
return min(up, key=lambda s: (busy[s], s), default=None)
"""),
    ('W', 'counts copies from 1', 'balance.py', 'build_ring', 25, """
return sorted((place(f'{s}-{i}'), s) for s in servers for i in range(1, copies + 1))
"""),
    ('C', 'bisect on positions', 'balance.py', 'owner', 26, """
i = bisect_left([p for p, _ in ring], place(key))
return ring[i][1] if i < len(ring) else ring[0][1]
"""),
    ('W', 'nearest server, not next', 'balance.py', 'owner', 26, """
k = place(key)
return min(ring, key=lambda p: abs(p[0] - k))[1]
"""),
    ('W', 'stops at n neighbours equal', 'balance.py', 'owners', 27, """
start, found = bisect_left(ring, (place(key), "")), []
for p, s in ring[start:] + ring[:start]:
    if not found or found[-1] != s: found.append(s)
return found[:n]
"""),
    ('W', 'half fixed, half random', 'faults.py', 'backoff', 28, """
m = min(5.0, 0.1 * 2 ** attempt); return m / 2 + r * m / 2
"""),
    ('W', 'down to zero, not below', 'faults.py', 'Budget.spend', 29, """
if self.saved <= 0: return False
self.saved = max(0, self.saved - 1)
return True
"""),
    ('W', 'None is tried again', 'faults.py', 'retry', 30, """
for attempt in range(attempts):
    try:
        result = await work()
        if result is not None: return result
    except Unavailable:
        if attempt == attempts - 1 or not budget.spend(): raise
    await sim.sleep(backoff(attempt, rng.random()))
"""),
    ('W', 'sleep in finally-like place: random called once', 'faults.py', 'retry', 30, """
r = rng.random()
for attempt in range(attempts):
    try: return await work()
    except Unavailable:
        if attempt == attempts - 1 or not budget.spend(): raise
    await sim.sleep(backoff(attempt, r))
"""),
    ('W', 'asks saved, never spends via budget on Unavailable subclass; retries KeyError', 'faults.py', 'retry', 30, """
for attempt in range(attempts):
    try: return await work()
    except (Unavailable, KeyError):
        if attempt == attempts - 1 or not budget.spend(): raise
    await sim.sleep(backoff(attempt, rng.random()))
"""),
    ('W', 'fixed window: starts again when the first is old', 'faults.py', 'Breaker.failed', 31, """
if self.failures and now - self.failures[0] >= self.window: self.failures = []
self.failures.append(now)
if len(self.failures) >= self.limit: self.opened = now
"""),
    ('C', 'empties failures once open', 'faults.py', 'Breaker.failed', 31, """
self.failures = [t for t in self.failures if t > now - self.window] + [now]
if len(self.failures) >= self.limit: self.opened, self.failures = now, []
"""),
    ('W', 'marks testing while closed after pause', 'faults.py', 'Breaker.allow', 32, """
if self.opened is None: return True
if self.testing: return False
if now - self.opened <= self.pause - 0.1: return False
self.testing = True
return True
"""),
    ('W', 'uses up the old answer', 'faults.py', 'read_or_stale', 34, """
try: return await read()
except Unavailable:
    if code not in cache.entries: raise
    link, _ = cache.entries.pop(code)
    return link
"""),
    ('W', 'reads twice', 'faults.py', 'read_or_stale', 34, """
try: await read()
except Unavailable:
    entry = cache.get(code)
    if entry is None: raise
    return entry[0]
return await read()
"""),
    ('W', 'floor: whole groups', 'faults.py', 'should_refuse', 35, """
return waiting // workers * seconds > patience
"""),
    ('C', 'ceil: whole batches', 'faults.py', 'should_refuse', 35, """
import math
return math.ceil(waiting / workers) * seconds > patience
"""),
    ('C', 'multiplied out', 'faults.py', 'should_refuse', 35, """
return waiting * seconds > patience * workers
"""),
    ('W', 'since 0 is not set', 'clicks.py', 'Batcher.add', 36, """
if not self.since: self.since = now
self.items.append(item)
return self.flush() if len(self.items) >= self.size else []
"""),
    ('W', 'leaves only when late by more', 'clicks.py', 'Batcher.tick', 37, """
if self.items and int(now - self.since) >= self.seconds: return self.flush()
return []
"""),
    ('W', '4 written in', 'clicks.py', 'bump', 38, """
row = (code, int(r * 4))
rows[row] = rows.get(row, 0) + clicks
"""),
    ('W', 'stops at the first missing row', 'clicks.py', 'total', 39, """
n = 0
for i in range(shards):
    if (code, i) not in rows: break
    n += rows[(code, i)]
return n
"""),
    ('W', 'remembers only the last key', 'clicks.py', 'Once.run', 40, """
if self.asked.setdefault(key, request) != request: raise ValueError("x")
if key not in self.done:
    result = await self.flights.run(key, work)
    self.done = {key: result}
return self.done[key]
"""),
    ('C', 'a failure frees the key', 'clicks.py', 'Once.run', 40, """
if key in self.asked and self.asked[key] != request: raise ValueError("x")
self.asked[key] = request
if key in self.done: return self.done[key]
try: result = await self.flights.run(key, work)
except Exception:
    self.asked.pop(key, None); raise
self.done[key] = result
return result
"""),
    ('W', 'flight keyed by request', 'clicks.py', 'Once.run', 40, """
if self.asked.setdefault(key, request) != request: raise ValueError("x")
if key not in self.done:
    self.done[key] = await self.flights.run(request, work)
return self.done[key]
"""),
    ('W', 'same number: the later in the list wins', 'copies.py', 'newest', 41, """
best = None
for item in items:
    if item is not None and (best is None or item[0][0] >= best[0][0]): best = item
return best
"""),
    ('W', 'majority, need ignored', 'copies.py', 'write_copies', 42, """
await sim.first(len(replicas) // 2 + 1, [r.write(key, item) for r in replicas])
"""),
    ('W', '2 written in', 'copies.py', 'write_copies', 42, """
await sim.first(2, [r.write(key, item) for r in replicas])
"""),
    ('C', 'starts tasks itself, then first', 'copies.py', 'write_copies', 42, """
tasks = [sim.start(r.write(key, item)) for r in replicas]
async def wait(t): return await t
await sim.first(need, [wait(t) for t in tasks])
"""),
    ('W', 'majority, need ignored', 'copies.py', 'read_copies', 43, """
return newest(await sim.first(len(replicas) // 2 + 1, [r.read(key) for r in replicas]))
"""),
    ('W', 'waits for need, then all that came', 'copies.py', 'read_copies', 43, """
got = [x for x in await sim.first(need, [r.read(key) for r in replicas]) if x]
return max(got, key=lambda i: i[0][0]) if got else None
"""),
    ('W', 'what most machines say', 'copies.py', 'repair', 44, """
from collections import Counter
items = [await r.read(key) for r in replicas]
best = Counter(items).most_common(1)[0][0]
fixed = []
for r, i in zip(replicas, items):
    if i != best:
        await r.write(key, best); fixed.append(r.name)
return fixed
"""),
    ('W', 'compares numbers only', 'copies.py', 'repair', 44, """
items = [await r.read(key) for r in replicas]
best, fixed = newest(items), []
for r, i in zip(replicas, items):
    if best and (i is None or i[0][0] < best[0][0]):
        await r.write(key, best); fixed.append(r.name)
return fixed
"""),
    ('W', 'only from the first two answers', 'copies.py', 'repair', 44, """
items = [await r.read(key) for r in replicas]
best, fixed = newest(items[:2]), []
for r, i in zip(replicas, items):
    if i != best:
        await r.write(key, best); fixed.append(r.name)
return fixed
"""),
    ('W', 'side with the larger total wins', 'copies.py', 'merge_counts', 45, """
return {**a, **b} if sum(b.values()) > sum(a.values()) else {**b, **a}
"""),
    ('C', 'Counter union', 'copies.py', 'merge_counts', 45, """
from collections import Counter
return dict(Counter(a) | Counter(b))
"""),
    ('W', 'number of machines decides ties', 'copies.py', 'compare', 46, """
if a == b: return "same"
if all(b.get(k, 0) >= v for k, v in a.items()): return "before"
if all(a.get(k, 0) >= v for k, v in b.items()): return "after"
return "conflict"
"""),
    ('W', 'int + 2', 'service.py', 'servers_needed', 47, """
return int(rate * seconds / (slots * 0.7)) + 2
"""),
    ('C', 'whole numbers', 'service.py', 'servers_needed', 47, """
return math.ceil(round(rate * seconds / slots / 0.7, 6)) + 1
"""),
    ('W', 'rounded to percent', 'service.py', 'hits_needed', 48, """
return max(0, round(1 - database_rate / rate, 2))
"""),
    ('W', 'time limit only round the read, not the queue', 'service.py', 'Service.ask_database', 49, """
if should_refuse(len(self.pool.waiting), self.pool.size, 0.05, 0.3): raise Unavailable("many")
if not self.breaker.allow(self.sim.now): raise Unavailable("open")

try: link = await self.pool.use(lambda c: self.sim.within(0.5, c.read(code)))
except Unavailable:
    self.breaker.record(False, self.sim.now); raise
self.breaker.record(True, self.sim.now)
return link
"""),
    ('W', 'acquire/release by hand, leak on timeout', 'service.py', 'Service.ask_database', 49, """
if should_refuse(len(self.pool.waiting), self.pool.size, 0.05, 0.3): raise Unavailable("many")
if not self.breaker.allow(self.sim.now): raise Unavailable("open")

try:
    c = await self.pool.acquire()
    link = await self.sim.within(0.5, c.read(code))
    self.pool.release(c)
except Unavailable:
    self.breaker.record(False, self.sim.now); raise
self.breaker.record(True, self.sim.now)
return link
"""),
    ('W', 'breaker told the time of the start', 'service.py', 'Service.ask_database', 49, """
now = self.sim.now

if should_refuse(len(self.pool.waiting), self.pool.size, 0.05, 0.3): raise Unavailable("many")
if not self.breaker.allow(self.sim.now): raise Unavailable("open")

try: link = await self.sim.within(0.5, self.pool.use(lambda c: c.read(code)))
except Unavailable:
    self.breaker.record(False, now); raise
self.breaker.record(True, now)
return link
"""),
    ('W', 'breaker.failed/tested never: failed() called directly', 'service.py', 'Service.ask_database', 49, """
if should_refuse(len(self.pool.waiting), self.pool.size, 0.05, 0.3): raise Unavailable("many")
if not self.breaker.allow(self.sim.now): raise Unavailable("open")

try: link = await self.sim.within(0.5, self.pool.use(lambda c: c.read(code)))
except Unavailable:
    self.breaker.failed(self.sim.now); raise
self.breaker.tested(True, self.sim.now)
return link
"""),
    ('C', 'finally with a flag', 'service.py', 'Service.ask_database', 49, """
if should_refuse(len(self.pool.waiting), self.pool.size, 0.05, 0.3): raise Unavailable("many")
if not self.breaker.allow(self.sim.now): raise Unavailable("open")

ok = False
try:
    link = await self.sim.within(0.5, self.pool.use(lambda c: c.read(code)))
    ok = True
    return link
finally: self.breaker.record(ok, self.sim.now)
"""),
    ('W', 'limiter asked after the work', 'service.py', 'Service.visit', 50, """
try: link = await read_or_stale(self.cache, lambda: read_through(self.cache, self.load, code, self.sim, self.rng), code)
except Unavailable: link = "none"
if self.limiter.check(client, self.sim.now) > 0: return 429, None
return (503, None) if link == "none" else respond(link, self.sim.now)
"""),
    ('W', 'ask_database in place of load: no single flight, no retry', 'service.py', 'Service.visit', 50, """
if self.limiter.check(client, self.sim.now) > 0: return 429, None
try: link = await read_or_stale(self.cache, lambda: read_through(self.cache, self.ask_database, code, self.sim, self.rng), code)
except Unavailable: return 503, None
return respond(link, self.sim.now)
"""),
    ('W', 'every error is 503', 'service.py', 'Service.visit', 50, """
if self.limiter.check(client, self.sim.now) > 0: return 429, None
try: link = await read_or_stale(self.cache, lambda: read_through(self.cache, self.load, code, self.sim, self.rng), code)
except Exception: return 503, None
return respond(link, self.sim.now)
"""),
    ('W', 'one lock for each client', 'threads.py', 'SafeLimiter.check', 51, """
self.locks = getattr(self, "locks", {})
with self.locks.setdefault(client, threading.Lock()):
    return self.limiter.check(client, now)
"""),
    ('C', 'acquire and finally', 'threads.py', 'SafeLimiter.check', 51, """
self.lock.acquire()
try: return self.limiter.check(client, now)
finally: self.lock.release()
"""),
    ('W', 'del without looking: crashes when not cached', 'cache.py', 'change_link', 10, """
await database.write(code, link)
del cache.entries[code]
"""),
    ('W', 'writes twice', 'cache.py', 'change_link', 10, """
await database.write(code, link)
cache.remove(code)
await database.write(code, link)
cache.remove(code)
"""),
    ('W', 'removes itself from the queue after waking', 'pool.py', 'Pool.acquire', 12, """
if self.idle: return self.idle.pop()
if self.opened < self.size:
    self.opened += 1
    return await self.connect()
gate = self.sim.event(); self.waiting.append(gate)
connection = await gate
self.waiting.remove(gate)
return connection
"""),
    ('W', 'releases twice on error', 'pool.py', 'Pool.use', 14, """
connection = await self.acquire()
try: return await work(connection)
except Exception:
    self.release(connection); raise
finally: self.release(connection)
"""),
    ('W', 'asks only the first `need`', 'copies.py', 'read_copies', 43, """
return newest(await sim.first(need, [r.read(key) for r in replicas[:need]]))
"""),
    ('W', 'one after the other until enough', 'copies.py', 'read_copies', 43, """
got = []
for r in replicas:
    try: got.append(await r.read(key))
    except Exception: continue
    if len(got) == need: return newest(got)
from world import Unavailable
raise Unavailable("x")
"""),
    ('W', 'compares requests with is', 'clicks.py', 'Once.run', 40, """
if self.asked.setdefault(key, request) is not request: raise ValueError("x")
if key not in self.done: self.done[key] = await self.flights.run(key, work)
return self.done[key]
"""),
    ('W', 'code from the number of links', 'links.py', 'Shortener.next_code', 2, """
self.count = max(self.count + 1, len(self.links))
while encode(self.count) in self.links: self.count += 2
return encode(self.count)
"""),
    ('W', 'looks at n * 2 positions', 'balance.py', 'owners', 27, """
i = bisect_left(ring, (place(key), ""))
near = (ring[i:] + ring[:i])[:2 * n]
return list(dict.fromkeys(s for _, s in near))[:n]
"""),
    ('W', 'subset of items', 'copies.py', 'compare', 46, """
if a == b: return "same"
if a.items() <= b.items(): return "before"
if b.items() <= a.items(): return "after"
return "conflict"
"""),
    ('W', 'only common machines, others from b', 'copies.py', 'merge_counts', 45, """
return {**a, **{k: max(v, a.get(k, v)) for k, v in b.items() if k in a}}
"""),
    ('W', 'budget: whole numbers', 'faults.py', 'Budget.spend', 29, """
if int(self.saved) < 1: return False
self.saved = int(self.saved) - 1
return True
"""),
    ('W', 'closed after pause without test flag once closed; test when now==0', 'faults.py', 'Breaker.allow', 32, """
if self.opened is None: return True
if self.testing: return False
if self.opened and now - self.opened < self.pause: return False
self.testing = True
return True
"""),
    ('W', 'failed test: next pause counted from the old opening', 'faults.py', 'Breaker.tested', 33, """
self.testing = False
if ok: self.opened, self.failures = None, []
else: self.opened += self.pause
"""),
    ('W', 'sort only by position text', 'balance.py', 'build_ring', 25, """
return sorted(((place(f'{s}-{i}'), s) for s in servers for i in range(copies)), key=lambda p: str(p[0]))
"""),
    ('C', 'for with count', 'links.py', 'Shortener.next_code', 2, """
from itertools import count
self.count = next(n for n in count(self.count + 1) if encode(n) not in self.links)
return encode(self.count)
"""),
    ('C', 'two ifs', 'links.py', 'Shortener.create', 3, """
if code is not None and code in self.links: raise ValueError(code)
name = self.next_code() if code is None else code
expires = now + seconds if seconds is not None else None
self.links[name] = Link(url=url, expires=expires)
return name
"""),
    ('C', 'in dict then pop', 'cache.py', 'LRU.get', 5, """
try: self.entries[key] = self.entries.pop(key)
except KeyError: return None
return self.entries[key]
"""),
    ('C', 'while', 'cache.py', 'LRU.put', 6, """
if key in self.entries: del self.entries[key]
while len(self.entries) >= self.size: self.entries.pop(list(self.entries)[0])
self.entries[key] = entry
"""),
    ('C', 'minus a fifth', 'cache.py', 'spread', 8, """
return seconds - r * seconds / 5
"""),
    ('C', 'acquire outside, except BaseException', 'pool.py', 'Pool.use', 14, """
c = await self.acquire()
try: result = await work(c)
except BaseException:
    self.release(c); raise
self.release(c)
return result
"""),
    ('C', 'flat', 'limits.py', 'Bucket.wait', 19, """
have = refill(self.tokens, self.last, now, self.rate, self.size)
return 0 if have >= 1 else (1 - have) / self.rate
"""),
    ('C', 'cycle', 'balance.py', 'take_turns', 22, """
if not up: return None
i = -1 if last is None else servers.index(last)
while True:
    i = (i + 1) % len(servers)
    if servers[i] in up: return servers[i]
"""),
    ('C', 'limits in a dict', 'balance.py', 'observe', 23, """
health.streak = health.streak + 1 if ok != health.up else 0
if health.streak == {True: 3, False: 2}[health.up]:
    health.up = not health.up
    health.streak = 0
"""),
    ('C', 'loop', 'balance.py', 'least_busy', 24, """
best = None
for s in sorted(up):
    if best is None or busy.get(s, 0) < busy.get(best, 0): best = s
return best
"""),
    ('C', 'insort', 'balance.py', 'build_ring', 25, """
from bisect import insort
ring = []
for s in servers:
    for i in range(copies): insort(ring, (place(f"{s}-{i}"), s))
return ring
"""),
    ('C', 'dict.fromkeys', 'balance.py', 'owners', 27, """
i = bisect_left(ring, (place(key), ""))
return list(dict.fromkeys(s for _, s in ring[i:] + ring[:i]))[:n]
"""),
    ('C', 'loop', 'faults.py', 'backoff', 28, """
w = 0.1
for _ in range(attempt): w = min(w * 2, 5)
return w * r
"""),
    ('C', 'pay then undo', 'faults.py', 'Budget.spend', 29, """
enough = self.saved >= 1
if enough: self.saved -= 1
return enough
"""),
    ('C', 'while True', 'faults.py', 'retry', 30, """
attempt = 0
while True:
    try: return await work()
    except Unavailable:
        attempt += 1
        if attempt >= attempts: raise
        if not budget.spend(): raise
    await sim.sleep(backoff(attempt - 1, rng.random()))
"""),
    ('C', 'other order', 'faults.py', 'Breaker.allow', 32, """
if self.opened is not None:
    if self.testing or now - self.opened < self.pause: return False
    self.testing = True
return True
"""),
    ('C', 'clear', 'faults.py', 'Breaker.tested', 33, """
if ok:
    self.failures.clear(); self.opened = None
else: self.opened = now
self.testing = False
"""),
    ('C', 'asks if it is there', 'faults.py', 'read_or_stale', 34, """
try: return await read()
except Unavailable:
    if code in cache.entries: return cache.entries[code][0]
    raise
"""),
    ('C', 'since None', 'clicks.py', 'Batcher.add', 36, """
self.items.append(item)
if len(self.items) == 1: self.since = now
if len(self.items) == self.size: return self.flush()
return []
"""),
    ('C', 'early return', 'clicks.py', 'Batcher.tick', 37, """
if not self.items or now < self.since + self.seconds: return []
return self.flush()
"""),
    ('C', 'floor', 'clicks.py', 'bump', 38, """
import math
rows.setdefault((code, math.floor(shards * r)), 0)
rows[code, math.floor(shards * r)] += clicks
"""),
    ('C', 'filter', 'clicks.py', 'total', 39, """
return sum(n for (c, i), n in rows.items() if c == code and i < shards)
"""),
    ('C', 'sorted', 'copies.py', 'newest', 41, """
there = sorted([i for i in items if i], key=lambda i: i[0])
return there[-1] if there else None
"""),
    ('C', 'own gate', 'copies.py', 'read_copies', 43, """
answers = await sim.first(need, [r.read(key) for r in replicas])
best = None
for a in answers:
    if a is not None and (best is None or a[0] > best[0]): best = a
return best
"""),
    ('C', 'versions only', 'copies.py', 'repair', 44, """
answers = {}
for r in replicas: answers[r.name] = await r.read(key)
best = newest(answers.values())
late = [r for r in replicas if best and (answers[r.name] is None or answers[r.name][0] < best[0])]
for r in late: await r.write(key, best)
return [r.name for r in late]
"""),
    ('C', 'all()', 'copies.py', 'compare', 46, """
names = set(a) | set(b)
le = all(a.get(n, 0) <= b.get(n, 0) for n in names)
ge = all(a.get(n, 0) >= b.get(n, 0) for n in names)
return {(True, True): "same", (True, False): "before", (False, True): "after"}.get((le, ge), "conflict")
"""),
    ('C', 'if', 'service.py', 'hits_needed', 48, """
return (rate - database_rate) / rate if rate > database_rate else 0
"""),
    ('C', 'async helper', 'service.py', 'Service.visit', 50, """
if self.limiter.check(client, self.sim.now): return 429, None
async def fresh(): return await read_through(self.cache, self.load, code, self.sim, self.rng)
try: link = await read_or_stale(self.cache, fresh, code)
except Unavailable: return 503, None
else: return respond(link, self.sim.now)
"""),
    ('W', '60 s for expired links too', 'cache.py', 'cache_seconds', 7, """
return 5.0 if link is None else 60.0
"""),
    ('W', 'link not kept past its end', 'cache.py', 'cache_seconds', 7, """
if link is None: return 5
if link.expires is None: return 60
return max(0, min(60, link.expires - now))
"""),
    ('W', 'rounds the time', 'cache.py', 'cache_seconds', 7, """
if link is None: return 5
if link.expires is not None and round(now) >= int(link.expires): return 600
return 60
"""),
    ('C', 'one line', 'cache.py', 'cache_seconds', 7, """
if not link: return 5
return 60 if link.expires is None or link.expires > now else 600
"""),
]
