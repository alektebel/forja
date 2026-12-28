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
    # second review
    ('W', 'zero gives empty text', 'links.py', 'encode', 1, """
text = ""
while number:
    number, rest = divmod(number, 62)
    text = LETTERS[rest] + text
return text
"""),
    ('W', 'last digit forgotten', 'links.py', 'encode', 1, """
text = ""
while number >= 62:
    text = LETTERS[number % 62] + text
    number //= 62
return text or LETTERS[number]
"""),
    ('W', 'count not kept', 'links.py', 'Shortener.next_code', 2, """
n = self.count + 1
while encode(n) in self.links:
    n += 1
return encode(n)
"""),
    ('W', 'starts at the current count', 'links.py', 'Shortener.next_code', 2, """
while encode(self.count) in self.links:
    self.count += 1
code = encode(self.count)
self.count += 1
return code
"""),
    ('W', 'count kept only for the first step', 'links.py', 'Shortener.next_code', 2, """
self.count += 1
n = self.count
while encode(n) in self.links:
    n += 1
return encode(n)
"""),
    ('W', 'stores then checks', 'links.py', 'Shortener.create', 3, """
if code is None:
    code = self.next_code()
taken = code in self.links
self.links[code] = Link(url, None if seconds is None else now + seconds)
if taken:
    raise ValueError(code)
return code
"""),
    ('W', 'same url may reuse code', 'links.py', 'Shortener.create', 3, """
if code is None:
    code = self.next_code()
elif code in self.links and self.links[code].url != url:
    raise ValueError(code)
self.links[code] = Link(url, None if seconds is None else now + seconds)
return code
"""),
    ('W', 'taken code silently replaced by free one', 'links.py', 'Shortener.create', 3, """
if code is None or code in self.links:
    code = self.next_code()
self.links[code] = Link(url, None if seconds is None else now + seconds)
return code
"""),
    ('W', 'url also for gone', 'links.py', 'respond', 4, """
if link is None: return 404, None
if link.expires is not None and now >= link.expires: return 410, link.url
return 302, link.url
"""),
    ('W', 'missing key gets stored as None', 'cache.py', 'LRU.get', 5, """
entry = self.entries.pop(key, None)
self.entries[key] = entry
return entry
"""),
    ('W', 'moves to front', 'cache.py', 'LRU.get', 5, """
if key not in self.entries: return None
entry = self.entries.pop(key)
self.entries = {key: entry, **self.entries}
return entry
"""),
    ('W', 'evicts smallest name', 'cache.py', 'LRU.put', 6, """
self.entries.pop(key, None)
self.entries[key] = entry
if len(self.entries) > self.size:
    del self.entries[min(self.entries)]
"""),
    ('W', 'refuses when full', 'cache.py', 'LRU.put', 6, """
if key in self.entries or len(self.entries) < self.size:
    self.entries.pop(key, None)
    self.entries[key] = entry
"""),
    ('W', 'expires at now is future', 'cache.py', 'cache_seconds', 7, """
if link is None: return 5.0
if link.expires is None or link.expires - now >= 0: return 60.0
return 600.0
"""),
    ('W', 'no expiry counts as expired', 'cache.py', 'cache_seconds', 7, """
if link is None: return 5.0
if link.expires is None: return 600.0
return 600.0 if now >= link.expires else 60.0
"""),
    ('W', 'own random', 'cache.py', 'spread', 8, """
import random
return seconds * random.uniform(0.8, 1)
"""),
    ('W', 'a fifth is all that is left', 'cache.py', 'spread', 8, """
return seconds * (1 - r) + seconds / 5 * r
"""),
    ('W', 'lifetime judged at start, clock at end', 'cache.py', 'read_through', 9, """
start = sim.now
entry = cache.get(code)
if entry is not None and start < entry[1]: return entry[0]
link = await load(code)
cache.put(code, (link, sim.now + spread(cache_seconds(link, start), rng.random())))
return link
"""),
    ('W', 'stores the duration', 'cache.py', 'read_through', 9, """
entry = cache.get(code)
if entry is not None and sim.now < entry[1]: return entry[0]
link = await load(code)
cache.put(code, (link, spread(cache_seconds(link, sim.now), rng.random())))
return link
"""),
    ('W', 'only keeps links that exist', 'cache.py', 'read_through', 9, """
entry = cache.get(code)
if entry is not None and sim.now < entry[1]: return entry[0]
link = await load(code)
if link is not None:
    cache.put(code, (link, sim.now + spread(cache_seconds(link, sim.now), rng.random())))
return link
"""),
    ('W', 'does not store expired links', 'cache.py', 'read_through', 9, """
entry = cache.get(code)
if entry is not None and sim.now < entry[1]: return entry[0]
link = await load(code)
if link is None or link.expires is None or link.expires > sim.now:
    cache.put(code, (link, sim.now + spread(cache_seconds(link, sim.now), rng.random())))
return link
"""),
    ('W', 'returns stale when load fails', 'cache.py', 'read_through', 9, """
entry = cache.get(code)
if entry is not None and sim.now < entry[1]: return entry[0]
try: link = await load(code)
except Exception:
    if entry: return entry[0]
    raise
cache.put(code, (link, sim.now + spread(cache_seconds(link, sim.now), rng.random())))
return link
"""),
    ('W', "falls back to cache age of the link's own expiry", 'cache.py', 'read_through', 9, """
entry = cache.get(code)
if entry is not None and sim.now < entry[1]: return entry[0]
link = await load(code)
until = sim.now + spread(cache_seconds(link, sim.now), rng.random())
if link and link.expires is not None: until = min(until, link.expires)
cache.put(code, (link, until))
return link
"""),
    ('W', 'reads clock once at top via variable for freshness and storing', 'cache.py', 'read_through', 9, """
now = sim.now
entry = cache.get(code)
if entry and now < entry[1]: return entry[0]
link = await load(code)
cache.put(code, (link, now + spread(cache_seconds(link, sim.now), rng.random())))
return link
"""),
    ('W', 'spreads the whole time', 'cache.py', 'read_through', 9, """
entry = cache.get(code)
if entry is not None and sim.now < entry[1]: return entry[0]
link = await load(code)
cache.put(code, (link, spread(sim.now + cache_seconds(link, sim.now), rng.random())))
return link
"""),
    ('W', 'puts new link in cache instead', 'cache.py', 'change_link', 10, """
await database.write(code, link)
cache.put(code, (link, 60.0))
"""),
    ('W', 'error swallowed', 'cache.py', 'change_link', 10, """
try: await database.write(code, link)
except Exception: return
cache.remove(code)
"""),
    ('W', 'writes in dict directly', 'cache.py', 'change_link', 10, """
database.links[code] = link
cache.remove(code)
"""),
    ('W', 'background write', 'cache.py', 'change_link', 10, """
database.sim.start(database.write(code, link))
cache.remove(code)
"""),
    ('W', 'removes while write is running', 'cache.py', 'change_link', 10, """
task = database.sim.start(database.write(code, link))
cache.remove(code)
await task
"""),
    ('W', 'everyone removes (pop)', 'cache.py', 'SingleFlight.run', 11, """
if key not in self.running:
    self.running[key] = self.sim.start(work())
try:
    return await self.running[key]
finally:
    self.running.pop(key, None)
"""),
    ('W', 'everyone removes (del)', 'cache.py', 'SingleFlight.run', 11, """
if key not in self.running:
    self.running[key] = self.sim.start(work())
try:
    return await self.running[key]
finally:
    del self.running[key]
"""),
    ('W', 'waits then works', 'cache.py', 'SingleFlight.run', 11, """
if key in self.running:
    await self.running[key]
self.running[key] = self.sim.start(work())
try: return await self.running[key]
finally: self.running.pop(key, None)
"""),
    ('W', 'stores coroutine not task', 'cache.py', 'SingleFlight.run', 11, """
if key in self.running: return await self.running[key]
self.running[key] = work()
try: return await self.running[key]
finally: del self.running[key]
"""),
    ('W', 'followers get None on error', 'cache.py', 'SingleFlight.run', 11, """
if key in self.running:
    try: return await self.running[key]
    except Exception: return None
self.running[key] = self.sim.start(work())
try: return await self.running[key]
finally: del self.running[key]
"""),
    ('W', 'registers after waiting', 'cache.py', 'SingleFlight.run', 11, """
if key in self.running: return await self.running[key]
task = self.sim.start(work())
try: result = await task
finally: self.running.pop(key, None)
self.running[key] = task
self.running.pop(key)
return result
"""),
    ('W', 'opened counts lent ones', 'pool.py', 'Pool.acquire', 12, """
if self.idle:
    self.opened += 1
    return self.idle.pop()
if self.opened < self.size:
    self.opened += 1
    return await self.connect()
gate = self.sim.event()
self.waiting.append(gate)
return await gate
"""),
    ('W', 'limit on idle', 'pool.py', 'Pool.acquire', 12, """
if self.idle: return self.idle.pop()
if len(self.idle) < self.size and len(self.waiting) == 0 and self.opened <= self.size:
    self.opened += 1
    return await self.connect()
gate = self.sim.event(); self.waiting.append(gate)
return await gate
"""),
    ('W', 'opened never counted', 'pool.py', 'Pool.acquire', 12, """
if self.idle: return self.idle.pop()
if self.opened < self.size:
    return await self.connect()
gate = self.sim.event(); self.waiting.append(gate)
return await gate
"""),
    ('W', 'polls', 'pool.py', 'Pool.acquire', 12, """
if self.idle: return self.idle.pop()
if self.opened < self.size:
    self.opened += 1
    return await self.connect()
while not self.idle:
    await self.sim.sleep(0.01)
return self.idle.pop()
"""),
    ('W', 'woken, then looks in idle', 'pool.py', 'Pool.acquire', 12, """
if self.idle: return self.idle.pop()
if self.opened < self.size:
    self.opened += 1
    return await self.connect()
gate = self.sim.event(); self.waiting.append(gate)
await gate
return self.idle.pop()
"""),
    ('W', 'one shared gate', 'pool.py', 'Pool.acquire', 12, """
if self.idle: return self.idle.pop()
if self.opened < self.size:
    self.opened += 1
    return await self.connect()
if not self.waiting: self.waiting.append(self.sim.event())
return await self.waiting[-1]
"""),
    ('W', 'also counts the wait as opened', 'pool.py', 'Pool.acquire', 12, """
if self.idle: return self.idle.pop()
self.opened += 1
if self.opened <= self.size:
    return await self.connect()
gate = self.sim.event(); self.waiting.append(gate)
return await gate
"""),
    ('W', 'new connection also put into idle', 'pool.py', 'Pool.acquire', 12, """
if self.idle: return self.idle.pop()
if self.opened < self.size:
    self.opened += 1
    connection = await self.connect()
    self.idle.append(connection)
    return connection
gate = self.sim.event(); self.waiting.append(gate)
return await gate
"""),
    ('W', 'opens first, idle later', 'pool.py', 'Pool.acquire', 12, """
if self.opened < self.size:
    self.opened += 1
    return await self.connect()
if self.idle: return self.idle.pop()
gate = self.sim.event(); self.waiting.append(gate)
return await gate
"""),
    ('W', 'opened goes down when idle', 'pool.py', 'Pool.release', 13, """
if self.waiting:
    self.waiting.popleft().set(connection)
else:
    self.idle.append(connection)
    self.opened -= 1
"""),
    ('W', 'opened goes down always', 'pool.py', 'Pool.release', 13, """
self.opened -= 1
if self.waiting:
    self.waiting.popleft().set(connection)
else:
    self.idle.append(connection)
"""),
    ('W', 'wakes all', 'pool.py', 'Pool.release', 13, """
if self.waiting:
    while self.waiting: self.waiting.popleft().set(connection)
else:
    self.idle.append(connection)
"""),
    ('W', 'only idle if below size', 'pool.py', 'Pool.release', 13, """
if self.waiting:
    self.waiting.popleft().set(connection)
elif self.opened < self.size:
    self.idle.append(connection)
"""),
    ('W', 'closes instead of idle', 'pool.py', 'Pool.release', 13, """
if self.waiting: self.waiting.popleft().set(connection)
"""),
    ('W', 'idle first in front', 'pool.py', 'Pool.release', 13, """
self.idle.insert(0, connection)
if self.waiting: self.waiting.popleft().set(connection)
"""),
    ('W', 'returns nothing', 'pool.py', 'Pool.use', 14, """
connection = await self.acquire()
try: await work(connection)
finally: self.release(connection)
"""),
    ('W', 'acquire inside try', 'pool.py', 'Pool.use', 14, """
try:
    connection = await self.acquire()
    return await work(connection)
finally: self.release(connection)
"""),
    ('W', 'release only on Unavailable', 'pool.py', 'Pool.use', 14, """
connection = await self.acquire()
try: result = await work(connection)
except Unavailable if "Unavailable" in globals() else ConnectionError:
    self.release(connection); raise
self.release(connection)
return result
"""),
    ('W', 'opened reduced after error', 'pool.py', 'Pool.use', 14, """
connection = await self.acquire()
try: result = await work(connection)
except Exception:
    self.opened -= 1
    raise
self.release(connection)
return result
"""),
    ('W', 'release and opened reduced', 'pool.py', 'Pool.use', 14, """
connection = await self.acquire()
try: return await work(connection)
finally:
    self.release(connection)
    self.opened -= 1
"""),
    ('W', 'idle append, queue ignored', 'pool.py', 'Pool.use', 14, """
connection = await self.acquire()
try: return await work(connection)
finally: self.idle.append(connection)
"""),
    ('W', 'swallows and returns None', 'pool.py', 'Pool.use', 14, """
connection = await self.acquire()
try: return await work(connection)
except Exception: return None
finally: self.release(connection)
"""),
    ('W', 'rounds window', 'limits.py', 'fixed_window', 15, """
window = (client, round(now / seconds))
if counts.get(window, 0) >= limit: return False
counts[window] = counts.get(window, 0) + 1
return True
"""),
    ('W', 'first always passes', 'limits.py', 'fixed_window', 15, """
window = (client, int(now // seconds))
if window not in counts:
    counts[window] = 1
    return True
if counts[window] >= limit: return False
counts[window] += 1
return True
"""),
    ('W', 'window number = second', 'limits.py', 'fixed_window', 15, """
window = (client, int(now % seconds))
if counts.get(window, 0) >= limit: return False
counts[window] = counts.get(window, 0) + 1
return True
"""),
    ('W', 'whole number int', 'limits.py', 'sliding_count', 16, """
passed = (now % seconds) / seconds
return int(before * (1 - passed) + current)
"""),
    ('W', 'floor division', 'limits.py', 'sliding_count', 16, """
left = seconds - now % seconds
return before * left // seconds + current
"""),
    ('W', 'passed rounded up', 'limits.py', 'sliding_count', 16, """
return max(before, current) * (1 - (now % seconds) / seconds) + current
"""),
    ('W', 'starts from full', 'limits.py', 'refill', 17, """
return min(size, size - tokens + (now - last) * rate)
"""),
    ('W', 'caps only the new ones', 'limits.py', 'refill', 17, """
return tokens + min(size, (now - last) * rate)
"""),
    ('W', 'last before refill', 'limits.py', 'Bucket.take', 18, """
self.last = now
self.tokens = refill(self.tokens, self.last, now, self.rate, self.size)
if self.tokens < 1: return False
self.tokens -= 1
return True
"""),
    ('W', 'refused loses fraction', 'limits.py', 'Bucket.take', 18, """
self.tokens = refill(self.tokens, self.last, now, self.rate, self.size)
self.last = now
if self.tokens >= 1:
    self.tokens -= 1
    return True
self.tokens = 0
return False
"""),
    ('W', 'takes even when refusing', 'limits.py', 'Bucket.take', 18, """
self.tokens = refill(self.tokens, self.last, now, self.rate, self.size) - 1
self.last = now
return self.tokens >= 0
"""),
    ('W', 'tokens not stored on no', 'limits.py', 'Bucket.take', 18, """
tokens = refill(self.tokens, self.last, now, self.rate, self.size)
self.last = now
if tokens < 1: return False
self.tokens = tokens - 1
return True
"""),
    ('W', 'rate and size swapped', 'limits.py', 'Bucket.take', 18, """
self.tokens = refill(self.tokens, self.last, now, self.size, self.rate)
self.last = now
if self.tokens < 1: return False
self.tokens -= 1
return True
"""),
    ('W', 'rounds tokens', 'limits.py', 'Bucket.take', 18, """
self.tokens = round(refill(self.tokens, self.last, now, self.rate, self.size))
self.last = now
if self.tokens < 1: return False
self.tokens -= 1
return True
"""),
    ('W', 'last not moved on yes', 'limits.py', 'Bucket.take', 18, """
self.tokens = refill(self.tokens, self.last, now, self.rate, self.size)
if self.tokens < 1:
    self.last = now
    return False
self.tokens -= 1
return True
"""),
    ('W', 'asks by taking', 'limits.py', 'Bucket.wait', 19, """
if self.take(now): return 0
return (1 - self.tokens) / self.rate
"""),
    ('W', 'abs', 'limits.py', 'Bucket.wait', 19, """
tokens = refill(self.tokens, self.last, now, self.rate, self.size)
return abs(1 - tokens) / self.rate
"""),
    ('W', 'rest of a token', 'limits.py', 'Bucket.wait', 19, """
tokens = refill(self.tokens, self.last, now, self.rate, self.size)
return (1 - tokens % 1) / self.rate
"""),
    ('W', 'rounds up to seconds', 'limits.py', 'Bucket.wait', 19, """
import math
tokens = refill(self.tokens, self.last, now, self.rate, self.size)
return max(0, math.ceil((1 - tokens) / self.rate))
"""),
    ('W', 'until full', 'limits.py', 'Bucket.wait', 19, """
tokens = refill(self.tokens, self.last, now, self.rate, self.size)
return max(0, (self.size - tokens) / self.rate)
"""),
    ('W', 'bucket not stored', 'limits.py', 'Limiter.check', 20, """
bucket = self.buckets.get(client) or Bucket(self.rate, self.size, now)
return 0 if bucket.take(now) else bucket.wait(now)
"""),
    ('W', 'args swapped', 'limits.py', 'Limiter.check', 20, """
if client not in self.buckets: self.buckets[client] = Bucket(self.size, self.rate, now)
b = self.buckets[client]
return 0 if b.take(now) else b.wait(now)
"""),
    ('W', 'takes twice', 'limits.py', 'Limiter.check', 20, """
b = self.buckets.setdefault(client, Bucket(self.rate, self.size, now))
if not b.take(now): return b.wait(now)
b.take(now)
return 0
"""),
    ('W', 'never takes when wait is 0', 'limits.py', 'Limiter.check', 20, """
b = self.buckets.setdefault(client, Bucket(self.rate, self.size, now))
w = b.wait(now)
if w > 0: b.take(now)
return w
"""),
    ('W', 'waits measured with old time', 'limits.py', 'Limiter.check', 20, """
b = self.buckets.setdefault(client, Bucket(self.rate, self.size, now))
last = b.last
return 0 if b.take(now) else b.wait(last)
"""),
    ('W', 'new client free, no token', 'limits.py', 'Limiter.check', 20, """
if client not in self.buckets:
    self.buckets[client] = Bucket(self.rate, self.size, now)
    return 0
b = self.buckets[client]
return 0 if b.take(now) else b.wait(now)
"""),
    ('W', 'new bucket after refusal', 'limits.py', 'Limiter.check', 20, """
b = self.buckets.setdefault(client, Bucket(self.rate, self.size, now))
if b.take(now): return 0
w = b.wait(now)
del self.buckets[client]
return w
"""),
    ('W', 'can take one = forget', 'limits.py', 'Limiter.forget', 21, """
self.buckets = {c: b for c, b in self.buckets.items() if b.wait(now) > 0}
"""),
    ('W', 'quiet since some seconds', 'limits.py', 'Limiter.forget', 21, """
self.buckets = {c: b for c, b in self.buckets.items() if now - b.last < 5}
"""),
    ('W', 'replaces by fresh', 'limits.py', 'Limiter.forget', 21, """
for c, b in list(self.buckets.items()):
    if b.take(now): del self.buckets[c]
"""),
    ('W', 'deletes while walking', 'limits.py', 'Limiter.forget', 21, """
for c, b in self.buckets.items():
    if refill(b.tokens, b.last, now, b.rate, b.size) >= b.size: del self.buckets[c]
"""),
    ('W', 'test by take twice', 'limits.py', 'Limiter.forget', 21, """
self.buckets = {c: b for c, b in self.buckets.items() if refill(b.tokens, b.last, now, self.rate, self.size) < self.size - 1}
"""),
    ('W', 'stores tokens but forgets last', 'limits.py', 'Limiter.forget', 21, """
for c, b in list(self.buckets.items()):
    b.tokens = refill(b.tokens, b.last, now, b.rate, b.size)
    if b.tokens >= b.size: del self.buckets[c]
"""),
    ('W', 'returns, does not store', 'limits.py', 'Limiter.forget', 21, """
return {c: b for c, b in self.buckets.items() if refill(b.tokens, b.last, now, b.rate, b.size) < b.size}
"""),
    ('W', 'one time per refill rate only', 'limits.py', 'Limiter.forget', 21, """
self.buckets = {c: b for c, b in self.buckets.items() if (now - b.last) * b.rate < b.size - b.tokens + 1e-9}
"""),
    ('W', 'idle one second per token', 'limits.py', 'Limiter.forget', 21, """
self.buckets = {c: b for c, b in self.buckets.items() if now - b.last < b.size - b.tokens}
"""),
    ('W', 'alphabetical, next name', 'balance.py', 'take_turns', 22, """
for s in sorted(up):
    if last is None or s > last: return s
return min(up, default=None)
"""),
    ('W', 'names compared, list order', 'balance.py', 'take_turns', 22, """
for s in servers:
    if s in up and (last is None or s > last): return s
for s in servers:
    if s in up: return s
return None
"""),
    ('W', 'last None starts at second', 'balance.py', 'take_turns', 22, """
i = servers.index(last) if last else 0
for k in range(1, len(servers) + 1):
    s = servers[(i + k) % len(servers)]
    if s in up: return s
return None
"""),
    ('W', 'three both', 'balance.py', 'observe', 23, """
health.streak = 0 if ok == health.up else health.streak + 1
if health.streak == 3: health.up, health.streak = ok, 0
"""),
    ('W', 'counters mixed: 2 down 3 up', 'balance.py', 'observe', 23, """
if ok == health.up:
    health.streak = 0; return
health.streak += 1
if health.streak >= (2 if health.up else 3): health.up, health.streak = ok, 0
"""),
    ('W', 'comes back at once', 'balance.py', 'observe', 23, """
if ok:
    health.up, health.streak = True, 0; return
health.streak += 1
if health.streak >= 3: health.up = False
"""),
    ('W', 'only known servers', 'balance.py', 'least_busy', 24, """
return min((s for s in up if s in busy), key=lambda s: (busy[s], s), default=None)
"""),
    ('W', 'last by name on tie', 'balance.py', 'least_busy', 24, """
best = None
for s in sorted(up):
    if best is None or busy.get(s, 0) <= busy.get(best, 0): best = s
return best
"""),
    ('W', 'no dash', 'balance.py', 'build_ring', 25, """
return sorted((place(f"{s}{i}"), s) for s in servers for i in range(copies))
"""),
    ('W', 'pairs turned', 'balance.py', 'build_ring', 25, """
return sorted((s, place(f"{s}-{i}")) for s in servers for i in range(copies))
"""),
    ('W', 'sorted per server', 'balance.py', 'build_ring', 25, """
ring = []
for s in servers: ring += sorted((place(f"{s}-{i}"), s) for i in range(copies))
return ring
"""),
    ('W', 'last position before the key', 'balance.py', 'owner', 26, """
i = bisect_left(ring, (place(key), ""))
return ring[i - 1][1]
"""),
    ('W', 'None at end -> last', 'balance.py', 'owner', 26, """
for p, s in ring:
    if p > place(key): return s
return ring[-1][1]
"""),
    ('W', 'no way round', 'balance.py', 'owners', 27, """
i = bisect_left(ring, (place(key), ""))
return list(dict.fromkeys(s for _, s in ring[i:]))[:n]
"""),
    ('W', 'a set, sorted', 'balance.py', 'owners', 27, """
i = bisect_left(ring, (place(key), ""))
found = set()
for _, s in ring[i:] + ring[:i]:
    found.add(s)
    if len(found) == n: break
return sorted(found)
"""),
    ('W', 'power off by base', 'faults.py', 'backoff', 28, """
return r * min(5.0, 0.1 * attempt ** 2)
"""),
    ('W', 'random between base and max', 'faults.py', 'backoff', 28, """
m = min(5.0, 0.1 * 2 ** attempt)
return 0.1 + r * (m - 0.1)
"""),
    ('W', 'returns None on yes', 'faults.py', 'Budget.spend', 29, """
if self.saved < 1: return False
self.saved -= 1
"""),
    ('W', 'attempts are retries', 'faults.py', 'retry', 30, """
for attempt in range(attempts + 1):
    try: return await work()
    except Unavailable:
        if attempt == attempts or not budget.spend(): raise
    await sim.sleep(backoff(attempt, rng.random()))
"""),
    ('W', 'waits then pays', 'faults.py', 'retry', 30, """
for attempt in range(attempts):
    try: return await work()
    except Unavailable:
        if attempt == attempts - 1: raise
        await sim.sleep(backoff(attempt, rng.random()))
        if not budget.spend(): raise
"""),
    ('W', 'new error at end', 'faults.py', 'retry', 30, """
for attempt in range(attempts):
    try: return await work()
    except Unavailable:
        if attempt == attempts - 1 or not budget.spend(): break
    await sim.sleep(backoff(attempt, rng.random()))
raise Unavailable("gave up")
"""),
    ('W', 'first error kept', 'faults.py', 'retry', 30, """
first = None
for attempt in range(attempts):
    try: return await work()
    except Unavailable as error:
        first = first or error
        if attempt == attempts - 1 or not budget.spend(): raise first
    await sim.sleep(backoff(attempt, rng.random()))
"""),
    ('W', 'pays also for first try', 'faults.py', 'retry', 30, """
for attempt in range(attempts):
    if not budget.spend(): raise Unavailable("no budget")
    try: return await work()
    except Unavailable:
        if attempt == attempts - 1: raise
    await sim.sleep(backoff(attempt, rng.random()))
"""),
    ('W', 'attempt numbered from 1', 'faults.py', 'retry', 30, """
for attempt in range(1, attempts + 1):
    try: return await work()
    except Unavailable:
        if attempt == attempts or not budget.spend(): raise
        await sim.sleep(backoff(attempt, rng.random()))
"""),
    ('W', 'recursion restarts the wait', 'faults.py', 'retry', 30, """
try: return await work()
except Unavailable:
    if attempts <= 1 or not budget.spend(): raise
await sim.sleep(backoff(0, rng.random()))
return await retry(sim, work, attempts - 1, budget, rng)
"""),
    ('W', 'earns too', 'faults.py', 'retry', 30, """
for attempt in range(attempts):
    try: return await work()
    except Unavailable:
        if attempt == attempts - 1 or not budget.spend(): raise
    getattr(budget, "earn", lambda: None)()
    await sim.sleep(backoff(attempt, rng.random()))
"""),
    ('W', 'sleep of real clock', 'faults.py', 'retry', 30, """
import time
for attempt in range(attempts):
    try: return await work()
    except Unavailable:
        if attempt == attempts - 1 or not budget.spend(): raise
    time.sleep(backoff(attempt, rng.random()))
"""),
    ('W', 'opened = first failure', 'faults.py', 'Breaker.failed', 31, """
self.failures = [t for t in self.failures if t > now - self.window] + [now]
if len(self.failures) >= self.limit: self.opened = self.failures[0]
"""),
    ('W', 'keeps last limit only, no window', 'faults.py', 'Breaker.failed', 31, """
self.failures = (self.failures + [now])[-self.limit:]
if len(self.failures) >= self.limit: self.opened = now
"""),
    ('W', 'ages by gap to previous', 'faults.py', 'Breaker.failed', 31, """
if self.failures and now - self.failures[-1] >= self.window: self.failures = []
self.failures.append(now)
if len(self.failures) >= self.limit: self.opened = now
"""),
    ('W', 'opened only if len == limit after open cleared, sets True', 'faults.py', 'Breaker.failed', 31, """
self.failures = [t for t in self.failures if t > now - self.window] + [now]
self.opened = now if len(self.failures) >= self.limit else 0
"""),
    ('W', 'also starts testing', 'faults.py', 'Breaker.failed', 31, """
self.failures = [t for t in self.failures if t > now - self.window] + [now]
if len(self.failures) >= self.limit:
    self.opened, self.testing = now, True
"""),
    ('W', 'opens again at the test', 'faults.py', 'Breaker.allow', 32, """
if self.opened is None: return True
if self.testing or now < self.opened + self.pause: return False
self.testing, self.opened = True, now
return True
"""),
    ('W', 'pause must be exceeded', 'faults.py', 'Breaker.allow', 32, """
if self.opened is None: return True
if self.testing or now - self.opened <= self.pause: return False
self.testing = True
return True
"""),
    ('W', 'testing also when closed', 'faults.py', 'Breaker.allow', 32, """
if self.testing: return False
if self.opened is not None and now < self.opened + self.pause: return False
self.testing = True
return True
"""),
    ('W', 'success needs failures below limit', 'faults.py', 'Breaker.tested', 33, """
self.testing = False
if ok: self.opened = None
else: self.failed(now)
"""),
    ('W', 'half: opened = now - pause', 'faults.py', 'Breaker.tested', 33, """
self.testing = False
if ok: self.opened, self.failures = None, []
else: self.opened = now + self.pause
"""),
    ('W', 'testing false only on ok', 'faults.py', 'Breaker.tested', 33, """
if ok: self.opened, self.failures, self.testing = None, [], False
else: self.opened = now
"""),
    ('W', 'opened 0', 'faults.py', 'Breaker.tested', 33, """
self.testing = False
self.failures = []
self.opened = 0 if ok else now
"""),
    ('W', 'failed goes through failed()', 'faults.py', 'Breaker.tested', 33, """
self.testing = False
if ok: self.opened, self.failures = None, []
else:
    self.opened = None
    self.failed(now)
"""),
    ('W', 'entry[0] without looking', 'faults.py', 'read_or_stale', 34, """
try: return await read()
except Unavailable: return cache.get(code)[0]
"""),
    ('W', 'falsy link raises', 'faults.py', 'read_or_stale', 34, """
try: return await read()
except Unavailable:
    link = (cache.get(code) or (None,))[0]
    if not link: raise
    return link
"""),
    ('W', 'missing await', 'faults.py', 'read_or_stale', 34, """
try: return read()
except Unavailable:
    entry = cache.get(code)
    if entry is None: raise
    return entry[0]
"""),
    ('W', 'old also when read gives None', 'faults.py', 'read_or_stale', 34, """
link = None
try: link = await read()
except Unavailable:
    if cache.get(code) is None: raise
if link is None:
    entry = cache.get(code)
    return entry[0] if entry else None
return link
"""),
    ('W', 'deletes unusable None entry', 'faults.py', 'read_or_stale', 34, """
try: return await read()
except Unavailable:
    entry = cache.get(code)
    if entry is None: raise
    cache.remove(code)
    return entry[0]
"""),
    ('W', 'counts itself', 'faults.py', 'should_refuse', 35, """
return (waiting + 1) / workers * seconds > patience
"""),
    ('W', 'batches of itself', 'faults.py', 'should_refuse', 35, """
return (waiting // workers + 1) * seconds > patience
"""),
    ('W', 'time in list', 'clicks.py', 'Batcher.add', 36, """
if self.since is None: self.since = now
self.items = self.items + [item]
if len(self.items) > self.size - 1: return self.items
return []
"""),
    ('W', 'keeps since after full', 'clicks.py', 'Batcher.add', 36, """
if not self.items: self.since = now
self.items.append(item)
if len(self.items) < self.size: return []
group, self.items = self.items, [item]
return group
"""),
    ('W', 'last added', 'clicks.py', 'Batcher.tick', 37, """
if self.since and now - self.since >= self.seconds: return self.flush()
return []
"""),
    ('W', 'size also needed', 'clicks.py', 'Batcher.tick', 37, """
if self.items and len(self.items) < self.size and now >= self.seconds: return self.flush()
return []
"""),
    ('W', 'round over shards-1', 'clicks.py', 'bump', 38, """
row = (code, round(r * (shards - 1)))
rows[row] = rows.get(row, 0) + clicks
"""),
    ('W', 'round clamped', 'clicks.py', 'bump', 38, """
row = (code, min(round(r * shards), shards - 1))
rows[row] = rows.get(row, 0) + clicks
"""),
    ('W', 'int over shards-1', 'clicks.py', 'bump', 38, """
row = (code, int(r * (shards - 1)))
rows[row] = rows.get(row, 0) + clicks
"""),
    ('W', 'least full row', 'clicks.py', 'bump', 38, """
row = min(((code, i) for i in range(shards)), key=lambda k: rows.get(k, 0))
rows[row] = rows.get(row, 0) + clicks
"""),
    ('W', 'text match', 'clicks.py', 'total', 39, """
return sum(n for (c, i), n in rows.items() if c == code)
"""),
    ('W', 'upto shards inclusive', 'clicks.py', 'total', 39, """
return sum(rows.get((code, i), 0) for i in range(shards + 1))
"""),
    ('W', 'asked noted only after success', 'clicks.py', 'Once.run', 40, """
if key in self.asked and self.asked[key] != request: raise ValueError("x")
if key in self.done: return self.done[key]
result = await self.flights.run(key, work)
self.asked[key] = request
self.done[key] = result
return result
"""),
    ('W', 'done first', 'clicks.py', 'Once.run', 40, """
if key in self.done: return self.done[key]
if self.asked.setdefault(key, request) != request: raise ValueError("x")
self.done[key] = await self.flights.run(key, work)
return self.done[key]
"""),
    ('W', 'error kept', 'clicks.py', 'Once.run', 40, """
if self.asked.setdefault(key, request) != request: raise ValueError("x")
if key not in self.done:
    try: self.done[key] = await self.flights.run(key, work)
    except Exception as e: self.done[key] = e
if isinstance(self.done[key], Exception): raise self.done[key]
return self.done[key]
"""),
    ('W', 'failure forgets the request always, even of done', 'clicks.py', 'Once.run', 40, """
if self.asked.setdefault(key, request) != request:
    del self.asked[key]
    raise ValueError("x")
if key not in self.done: self.done[key] = await self.flights.run(key, work)
return self.done[key]
"""),
    ('W', 'overwrites asked on conflict', 'clicks.py', 'Once.run', 40, """
old = self.asked.get(key, request)
self.asked[key] = request
if old != request: raise ValueError("x")
if key not in self.done: self.done[key] = await self.flights.run(key, work)
return self.done[key]
"""),
    ('W', 'finally clears asked', 'clicks.py', 'Once.run', 40, """
if key in self.asked and self.asked[key] != request: raise ValueError("x")
self.asked[key] = request
try:
    if key not in self.done: self.done[key] = await self.flights.run(key, work)
    return self.done[key]
finally: del self.asked[key]
"""),
    ('W', 'asked checked only by presence', 'clicks.py', 'Once.run', 40, """
if key in self.asked and key not in self.done and self.asked[key] != request: raise ValueError("x")
self.asked[key] = request
if key not in self.done: self.done[key] = await self.flights.run(key, work)
return self.done[key]
"""),
    ('W', 'last non None', 'copies.py', 'newest', 41, """
best = None
for i in items:
    if i: best = i
return best
"""),
    ('W', 'strict number then first', 'copies.py', 'newest', 41, """
best = None
for i in items:
    if i and (best is None or i[0][0] > best[0][0]): best = i
return best
"""),
    ('W', 'swallow error', 'copies.py', 'write_copies', 42, """
try: await sim.first(need, [r.write(key, item) for r in replicas])
except Exception: return False
return True
"""),
    ('W', 'only live ones asked beforehand', 'copies.py', 'write_copies', 42, """
alive = [r for r in replicas if not r.down]
await sim.first(need, [r.write(key, item) for r in alive[:need]])
"""),
    ('W', 'one by one counts', 'copies.py', 'write_copies', 42, """
saved = 0
for r in replicas:
    try:
        await r.write(key, item); saved += 1
    except Unavailable if "Unavailable" in globals() else Exception: pass
    if saved == need: return
raise Exception("x")
"""),
    ('W', 'need minus one', 'copies.py', 'write_copies', 42, """
await sim.first(max(1, need - 1), [r.write(key, item) for r in replicas])
"""),
    ('W', 'background, then wait one', 'copies.py', 'write_copies', 42, """
for r in replicas: sim.start(r.write(key, item))
await sim.sleep(max(r.seconds for r in replicas[:need]))
"""),
    ('W', 'writes only missing afterwards', 'copies.py', 'write_copies', 42, """
try: await sim.first(need, [r.write(key, item) for r in replicas[:need]])
except Exception: await sim.first(need, [r.write(key, item) for r in replicas])
"""),
    ('W', 'nones do not count', 'copies.py', 'read_copies', 43, """
async def ask(r):
    item = await r.read(key)
    if item is None: raise LookupError
    return item
try: return newest(await sim.first(need, [ask(r) for r in replicas]))
except LookupError: return None
"""),
    ('W', 'value only', 'copies.py', 'read_copies', 43, """
got = newest(await sim.first(need, [r.read(key) for r in replicas]))
return got and got[1]
"""),
    ('W', 'unavailable becomes None', 'copies.py', 'read_copies', 43, """
try: return newest(await sim.first(need, [r.read(key) for r in replicas]))
except Exception: return None
"""),
    ('W', 'max without None care', 'copies.py', 'read_copies', 43, """
return max(await sim.first(need, [r.read(key) for r in replicas]))
"""),
    ('W', 'need-1', 'copies.py', 'read_copies', 43, """
return newest(await sim.first(need - 1 or 1, [r.read(key) for r in replicas]))
"""),
    ('W', 'fix while reading', 'copies.py', 'repair', 44, """
best, fixed = None, []
for r in replicas:
    item = await r.read(key)
    if best is None or (item and item[0] > best[0]): best = item
    elif item != best:
        await r.write(key, best); fixed.append(r.name)
return fixed
"""),
    ('W', 'None not repaired', 'copies.py', 'repair', 44, """
items = [await r.read(key) for r in replicas]
best, fixed = newest(items), []
for r, i in zip(replicas, items):
    if i is not None and i != best:
        await r.write(key, best); fixed.append(r.name)
return fixed
"""),
    ('W', 'writes own items dict', 'copies.py', 'repair', 44, """
items = [await r.read(key) for r in replicas]
best, fixed = newest(items), []
for r, i in zip(replicas, items):
    if i != best:
        r.items[key] = best; fixed.append(r.name)
return fixed
"""),
    ('W', 'await write missing', 'copies.py', 'repair', 44, """
items = [await r.read(key) for r in replicas]
best, fixed = newest(items), []
for r, i in zip(replicas, items):
    if i != best:
        r.write(key, best); fixed.append(r.name)
return fixed
"""),
    ('W', "b's machines over a", 'copies.py', 'merge_counts', 45, """
new = dict(a)
new.update({k: v for k, v in b.items() if v < new.get(k, 0) or k not in new})
return new
"""),
    ('W', 'after/before by sum when equal keys', 'copies.py', 'compare', 46, """
if sum(a.values()) == sum(b.values()): return "same" if a == b else "conflict"
return "before" if sum(a.values()) < sum(b.values()) else "after"
"""),
    ('W', 'int slots', 'service.py', 'servers_needed', 47, """
return math.ceil(rate * seconds / int(slots * 0.7)) + 1
"""),
    ('W', '70 percent of the load', 'service.py', 'servers_needed', 47, """
return math.ceil(rate * seconds * 0.7 / slots) + 1
"""),
    ('W', 'floor of usable plus 2', 'service.py', 'servers_needed', 47, """
return math.floor(rate * seconds / slots / 0.7) + 2
"""),
    ('W', 'not clamped to 0 but abs', 'service.py', 'hits_needed', 48, """
return abs(1 - database_rate / rate)
"""),
    ('W', 'three digits', 'service.py', 'hits_needed', 48, """
return max(0.0, round(1 - database_rate / rate, 3))
"""),
    ('W', 'two separate limits', 'service.py', 'Service.ask_database', 49, """
if should_refuse(len(self.pool.waiting), self.pool.size, 0.05, 0.3): raise Unavailable("many")
if not self.breaker.allow(self.sim.now): raise Unavailable("open")
ok = False
try:
    c = await self.sim.within(0.5, self.pool.acquire())
    try: link = await self.sim.within(0.5, c.read(code))
    finally: self.pool.release(c)
    ok = True
    return link
finally: self.breaker.record(ok, self.sim.now)
"""),
    ('W', 'shared deadline by hand, acquire leaks when it times out', 'service.py', 'Service.ask_database', 49, """
if should_refuse(len(self.pool.waiting), self.pool.size, 0.05, 0.3): raise Unavailable("many")
if not self.breaker.allow(self.sim.now): raise Unavailable("open")
end = self.sim.now + 0.5
ok = False
try:
    c = await self.sim.within(0.5, self.pool.acquire())
    try: link = await self.sim.within(end - self.sim.now, c.read(code))
    finally: self.pool.release(c)
    ok = True
    return link
finally: self.breaker.record(ok, self.sim.now)
"""),
    ('W', 'two limits, nested pool.use', 'service.py', 'Service.ask_database', 49, """
if should_refuse(len(self.pool.waiting), self.pool.size, 0.05, 0.3): raise Unavailable("many")
if not self.breaker.allow(self.sim.now): raise Unavailable("open")
ok = False
try:
    link = await self.sim.within(0.8, self.pool.use(lambda c: self.sim.within(0.5, c.read(code))))
    ok = True
    return link
finally: self.breaker.record(ok, self.sim.now)
"""),
    ('W', 'unexpected error counts as worked', 'service.py', 'Service.ask_database', 49, """
if should_refuse(len(self.pool.waiting), self.pool.size, 0.05, 0.3): raise Unavailable("many")
if not self.breaker.allow(self.sim.now): raise Unavailable("open")
ok = True
try:
    return await self.sim.within(0.5, self.pool.use(lambda c: c.read(code)))
except Unavailable:
    ok = False
    raise
finally: self.breaker.record(ok, self.sim.now)
"""),
    ('W', 'waiting measured by idle', 'service.py', 'Service.ask_database', 49, """
if should_refuse(len(self.pool.idle), self.pool.size, 0.05, 0.3): raise Unavailable("many")
if not self.breaker.allow(self.sim.now): raise Unavailable("open")
ok = False
try:
    link = await self.sim.within(0.5, self.pool.use(lambda c: c.read(code)))
    ok = True
    return link
finally: self.breaker.record(ok, self.sim.now)
"""),
    ('W', 'connection opened by itself inside pool', 'service.py', 'Service.ask_database', 49, """
if should_refuse(len(self.pool.waiting), self.pool.size, 0.05, 0.3): raise Unavailable("many")
if not self.breaker.allow(self.sim.now): raise Unavailable("open")
ok = False
try:
    link = await self.sim.within(0.5, self.pool.use(lambda c: self.database.read(code)))
    ok = True
    return link
finally: self.breaker.record(ok, self.sim.now)
"""),
    ('W', 'records success at start', 'service.py', 'Service.ask_database', 49, """
if should_refuse(len(self.pool.waiting), self.pool.size, 0.05, 0.3): raise Unavailable("many")
if not self.breaker.allow(self.sim.now): raise Unavailable("open")
try:
    self.breaker.record(True, self.sim.now)
    return await self.sim.within(0.5, self.pool.use(lambda c: c.read(code)))
except Exception:
    self.breaker.record(False, self.sim.now)
    raise
"""),
    ('W', 'asks allow twice', 'service.py', 'Service.ask_database', 49, """
if should_refuse(len(self.pool.waiting), self.pool.size, 0.05, 0.3) or not self.breaker.allow(self.sim.now): raise Unavailable("no")
ok = False
try:
    if not self.breaker.allow(self.sim.now): raise Unavailable("open")
    link = await self.sim.within(0.5, self.pool.use(lambda c: c.read(code)))
    ok = True
    return link
finally: self.breaker.record(ok, self.sim.now)
"""),
    ('W', 'record inside work', 'service.py', 'Service.ask_database', 49, """
if should_refuse(len(self.pool.waiting), self.pool.size, 0.05, 0.3): raise Unavailable("many")
if not self.breaker.allow(self.sim.now): raise Unavailable("open")
async def read(c):
    ok = False
    try:
        link = await c.read(code)
        ok = True
        return link
    finally: self.breaker.record(ok, self.sim.now)
return await self.sim.within(0.5, self.pool.use(read))
"""),
    ('W', 'returns a refusal as None', 'service.py', 'Service.ask_database', 49, """
if should_refuse(len(self.pool.waiting), self.pool.size, 0.05, 0.3): return None
if not self.breaker.allow(self.sim.now): return None
ok = False
try:
    link = await self.sim.within(0.5, self.pool.use(lambda c: c.read(code)))
    ok = True
    return link
finally: self.breaker.record(ok, self.sim.now)
"""),
    ('W', 'failure swallowed', 'service.py', 'Service.ask_database', 49, """
if should_refuse(len(self.pool.waiting), self.pool.size, 0.05, 0.3): raise Unavailable("many")
if not self.breaker.allow(self.sim.now): raise Unavailable("open")
ok, link = False, None
try:
    link = await self.sim.within(0.5, self.pool.use(lambda c: c.read(code)))
    ok = True
except Unavailable: pass
self.breaker.record(ok, self.sim.now)
return link
"""),
    ('W', 'limit 0.05 per read', 'service.py', 'Service.ask_database', 49, """
if should_refuse(len(self.pool.waiting), self.pool.size, 0.05, 0.3): raise Unavailable("many")
if not self.breaker.allow(self.sim.now): raise Unavailable("open")
ok = False
try:
    link = await self.sim.within(0.3, self.pool.use(lambda c: c.read(code)))
    ok = True
    return link
finally: self.breaker.record(ok, self.sim.now)
"""),
    ('W', 'inverted: read_through around read_or_stale', 'service.py', 'Service.visit', 50, """
if self.limiter.check(client, self.sim.now) > 0: return 429, None
async def load(c): return await read_or_stale(self.cache, lambda: self.load(c), c)
try: link = await read_through(self.cache, load, code, self.sim, self.rng)
except Unavailable: return 503, None
return respond(link, self.sim.now)
"""),
    ('W', 'inverted, one lambda', 'service.py', 'Service.visit', 50, """
if self.limiter.check(client, self.sim.now) > 0: return 429, None
try: link = await read_through(self.cache, lambda c: read_or_stale(self.cache, lambda: self.load(c), c), code, self.sim, self.rng)
except Unavailable: return 503, None
return respond(link, self.sim.now)
"""),
    ('W', 'limiter by code', 'service.py', 'Service.visit', 50, """
if self.limiter.check(code, self.sim.now) > 0: return 429, None
try: link = await read_or_stale(self.cache, lambda: read_through(self.cache, self.load, code, self.sim, self.rng), code)
except Unavailable: return 503, None
return respond(link, self.sim.now)
"""),
    ('W', 'limiter after cache hit', 'service.py', 'Service.visit', 50, """
e = self.cache.get(code)
if e and self.sim.now < e[1]: return respond(e[0], self.sim.now)
if self.limiter.check(client, self.sim.now) > 0: return 429, None
try: link = await read_or_stale(self.cache, lambda: read_through(self.cache, self.load, code, self.sim, self.rng), code)
except Unavailable: return 503, None
return respond(link, self.sim.now)
"""),
    ('W', 'None link is 503', 'service.py', 'Service.visit', 50, """
if self.limiter.check(client, self.sim.now) > 0: return 429, None
try: link = await read_or_stale(self.cache, lambda: read_through(self.cache, self.load, code, self.sim, self.rng), code)
except Unavailable: link = None
return respond(link, self.sim.now) if link else (503, None)
"""),
    ('W', 'no except', 'service.py', 'Service.visit', 50, """
if self.limiter.check(client, self.sim.now) > 0: return 429, None
return respond(await read_or_stale(self.cache, lambda: read_through(self.cache, self.load, code, self.sim, self.rng), code), self.sim.now)
"""),
    ('W', 'limiter waits instead', 'service.py', 'Service.visit', 50, """
wait = self.limiter.check(client, self.sim.now)
if wait > 0: await self.sim.sleep(wait)
try: link = await read_or_stale(self.cache, lambda: read_through(self.cache, self.load, code, self.sim, self.rng), code)
except Unavailable: return 503, None
return respond(link, self.sim.now)
"""),
    ('W', 'own flight, own load without retry', 'service.py', 'Service.visit', 50, """
if self.limiter.check(client, self.sim.now) > 0: return 429, None
async def load(c): return await self.flights.run(c, lambda: self.ask_database(c))
try: link = await read_or_stale(self.cache, lambda: read_through(self.cache, load, code, self.sim, self.rng), code)
except Unavailable: return 503, None
return respond(link, self.sim.now)
"""),
    ('W', 'stale kept as fresh', 'service.py', 'Service.visit', 50, """
if self.limiter.check(client, self.sim.now) > 0: return 429, None
try: link = await read_through(self.cache, self.load, code, self.sim, self.rng)
except Unavailable:
    e = self.cache.get(code)
    if e is None: return 503, None
    link = e[0]
    self.cache.put(code, (link, self.sim.now + 60))
return respond(link, self.sim.now)
"""),
    ('W', 'shares one rng new each time', 'service.py', 'Service.visit', 50, """
from random import Random
if self.limiter.check(client, self.sim.now) > 0: return 429, None
try: link = await read_or_stale(self.cache, lambda: read_through(self.cache, self.load, code, self.sim, Random(1)), code)
except Unavailable: return 503, None
return respond(link, self.sim.now)
"""),
    ('W', 'lock round reading the attribute only', 'threads.py', 'SafeLimiter.check', 51, """
with self.lock:
    limiter = self.limiter
return limiter.check(client, now)
"""),
    ('W', 'no wait for lock', 'threads.py', 'SafeLimiter.check', 51, """
self.lock.acquire(blocking=False)
try: return self.limiter.check(client, now)
finally: self.lock.release()
"""),
    ('W', 'fresh lock per call', 'threads.py', 'SafeLimiter.check', 51, """
self.lock = threading.Lock()
with self.lock: return self.limiter.check(client, now)
"""),
    ('W', 'since ignored', 'clicks.py', 'Batcher.tick', 37, """
if self.items and now >= self.seconds: return self.flush()
return []
"""),
    ('W', 'pause compared with the clock, opened ignored', 'faults.py', 'Breaker.allow', 32, """
if self.opened is None: return True
if self.testing or now < self.pause: return False
self.testing = True
return True
"""),
    ('W', 'last ignored', 'limits.py', 'Bucket.wait', 19, """
tokens = min(self.size, self.tokens + now * self.rate)
return max(0, (1 - tokens) / self.rate)
"""),
    ('W', 'nones do not count', 'copies.py', 'read_copies', 43, """
async def ask(r):
    item = await r.read(key)
    if item is None: raise LookupError
    return item
try: return newest(await sim.first(need, [ask(r) for r in replicas]))
except LookupError: return None
"""),
    ('W', 'falls through on None', 'faults.py', 'read_or_stale', 34, """
link = None
try:
    link = await read()
except Unavailable:
    if cache.get(code) is None:
        raise
if link is None and cache.get(code):
    link = cache.get(code)[0]
return link
"""),
    ('W', 'count before dropping', 'faults.py', 'Breaker.failed', 31, """
self.failures.append(now)
if len(self.failures) >= self.limit: self.opened = now
self.failures = [t for t in self.failures if t > now - self.window]
"""),
    ('W', 'failed test goes through failed, failures kept', 'faults.py', 'Breaker.tested', 33, """
self.testing = False
self.opened = None
if ok: self.failures = []
else: self.failed(now)
"""),
    ('W', 'ceil of the load first', 'service.py', 'servers_needed', 47, """
at_once = math.ceil(rate * seconds)
return math.ceil(at_once / (slots * 0.7)) + 1
"""),
    ('W', 'rounds usable slots', 'service.py', 'servers_needed', 47, """
return math.ceil(rate * seconds / round(slots * 0.7)) + 1
"""),
    ('W', 'spare as 1 in rounding of division by .7 after', 'service.py', 'servers_needed', 47, """
return math.ceil(math.ceil(rate * seconds / slots) / 0.7) + 1
"""),
    ('W', 'modulo', 'clicks.py', 'bump', 38, """
row = (code, int(r * 100) % shards)
rows[row] = rows.get(row, 0) + clicks
"""),
    ('W', 'hash of code', 'clicks.py', 'bump', 38, """
row = (code, hash(code) % shards)
rows[row] = rows.get(row, 0) + clicks
"""),
    ('W', 'int division up then plus', 'faults.py', 'should_refuse', 35, """
return -(-waiting // workers) * seconds >= patience
"""),
    ('W', 'seconds forgotten rounding', 'faults.py', 'should_refuse', 35, """
return round(waiting / workers) * seconds > patience
"""),
    ('W', 'sort by busy text', 'balance.py', 'least_busy', 24, """
return min(up, key=lambda s: (str(busy.get(s, 0)), s), default=None)
"""),
    ('W', 'sum of three without clearing on agree when down', 'balance.py', 'observe', 23, """
if ok == health.up:
    if health.up: health.streak = 0
    return
health.streak += 1
if health.streak >= (3 if health.up else 2): health.up, health.streak = ok, 0
"""),
    ('W', 'first server only strictly after', 'balance.py', 'owner', 26, """
i = bisect_left(ring, (place(key) + 1, ""))
return ring[i % len(ring)][1]
"""),
    ('W', 'owner then sorted names', 'balance.py', 'owners', 27, """
first = owner(ring, key)
names = sorted({s for _, s in ring})
i = names.index(first)
return (names[i:] + names[:i])[:n]
"""),
    ('W', 'starts one after the owner', 'balance.py', 'owners', 27, """
i = bisect_left(ring, (place(key), "")) + 1
return list(dict.fromkeys(s for _, s in ring[i:] + ring[:i]))[:n]
"""),
    ('W', 'exact position skipped', 'balance.py', 'owners', 27, """
i = bisect_left(ring, (place(key) + 1, ""))
return list(dict.fromkeys(s for _, s in ring[i:] + ring[:i]))[:n]
"""),
    ('W', 'result kept by request also', 'clicks.py', 'Once.run', 40, """
if self.asked.setdefault(key, request) != request: raise ValueError("x")
for k, r in self.asked.items():
    if r == request and k in self.done: return self.done[k]
self.done[key] = await self.flights.run(key, work)
return self.done[key]
"""),
    ('W', 'retry inside on failure', 'clicks.py', 'Once.run', 40, """
if self.asked.setdefault(key, request) != request: raise ValueError("x")
if key not in self.done:
    try: self.done[key] = await self.flights.run(key, work)
    except Exception: self.done[key] = await self.flights.run(key, work)
return self.done[key]
"""),
    ('W', 'failure keeps None', 'clicks.py', 'Once.run', 40, """
if self.asked.setdefault(key, request) != request: raise ValueError("x")
if key not in self.done:
    self.done[key] = None
    self.done[key] = await self.flights.run(key, work)
return self.done[key]
"""),
    ('W', 'done marks before (follower gets KeyError)', 'clicks.py', 'Once.run', 40, """
if self.asked.setdefault(key, request) != request: raise ValueError("x")
if key in self.done: return self.done[key]
result = await self.flights.run(key, work)
self.done[key] = result
self.asked.pop(key)
return result
"""),
    ('W', 'longest by number then text writer reversed', 'copies.py', 'newest', 41, """
return max((i for i in items if i), key=lambda i: (i[0][0], [-ord(c) for c in i[0][1]]), default=None)
"""),
    ('W', 'newest of up to majority then write all behind number', 'copies.py', 'repair', 44, """
items = [await r.read(key) for r in replicas]
best = newest(items)
if best is None: return []
fixed = [r.name for r, i in zip(replicas, items) if i is None or i[0][0] < best[0][0]]
for r in replicas:
    if r.name in fixed: await r.write(key, best)
return fixed
"""),
    ('W', 'returns the healthy', 'copies.py', 'repair', 44, """
items = [await r.read(key) for r in replicas]
best, ok = newest(items), []
for r, i in zip(replicas, items):
    if i == best: ok.append(r.name)
    else: await r.write(key, best)
return ok
"""),
    ('W', 'allow before but gives test back as failure', 'service.py', 'Service.ask_database', 49, """
if not self.breaker.allow(self.sim.now): raise Unavailable("open")
ok = False
try:
    if should_refuse(len(self.pool.waiting), self.pool.size, 0.05, 0.3): raise Unavailable("many")
    link = await self.sim.within(0.5, self.pool.use(lambda c: c.read(code)))
    ok = True
    return link
finally: self.breaker.record(ok, self.sim.now)
"""),
    ('W', 'acquire, within read, remaining, release in finally of outer', 'service.py', 'Service.ask_database', 49, """
if should_refuse(len(self.pool.waiting), self.pool.size, 0.05, 0.3): raise Unavailable("many")
if not self.breaker.allow(self.sim.now): raise Unavailable("open")
start = self.sim.now
try:
    connection = await self.sim.within(0.5, self.pool.acquire())
    try:
        link = await self.sim.within(0.5 - (self.sim.now - start), connection.read(code))
    finally:
        self.pool.release(connection)
except Exception:
    self.breaker.record(False, self.sim.now)
    raise
self.breaker.record(True, self.sim.now)
return link
"""),
    ('W', 'unavailable false, else true, other error true', 'service.py', 'Service.ask_database', 49, """
if should_refuse(len(self.pool.waiting), self.pool.size, 0.05, 0.3): raise Unavailable("many")
if not self.breaker.allow(self.sim.now): raise Unavailable("open")
try: link = await self.sim.within(0.5, self.pool.use(lambda c: c.read(code)))
except Unavailable:
    self.breaker.record(False, self.sim.now); raise
except Exception:
    self.breaker.record(True, self.sim.now); raise
self.breaker.record(True, self.sim.now)
return link
"""),
    ('W', 'clears testing by hand on other errors', 'service.py', 'Service.ask_database', 49, """
if should_refuse(len(self.pool.waiting), self.pool.size, 0.05, 0.3): raise Unavailable("many")
if not self.breaker.allow(self.sim.now): raise Unavailable("open")
try: link = await self.sim.within(0.5, self.pool.use(lambda c: c.read(code)))
except Unavailable:
    self.breaker.record(False, self.sim.now); raise
finally: self.breaker.testing = False
self.breaker.record(True, self.sim.now)
return link
"""),
    ('W', 'success recorded only when testing', 'service.py', 'Service.ask_database', 49, """
if should_refuse(len(self.pool.waiting), self.pool.size, 0.05, 0.3): raise Unavailable("many")
if not self.breaker.allow(self.sim.now): raise Unavailable("open")
try: link = await self.sim.within(0.5, self.pool.use(lambda c: c.read(code)))
except Exception:
    self.breaker.failed(self.sim.now); self.breaker.testing = False; raise
self.breaker.record(True, self.sim.now)
return link
"""),
    ('W', 'limiter asked twice', 'service.py', 'Service.visit', 50, """
if self.limiter.check(client, self.sim.now) > 0: return 429, None
try: link = await read_or_stale(self.cache, lambda: read_through(self.cache, self.load, code, self.sim, self.rng), code)
except Unavailable: return 503, None
if link is None: self.limiter.check(client, self.sim.now)
return respond(link, self.sim.now)
"""),
    ('W', 'expired stale as 410 by first time', 'service.py', 'Service.visit', 50, """
if self.limiter.check(client, self.sim.now) > 0: return 429, None
try: link = await read_or_stale(self.cache, lambda: read_through(self.cache, self.load, code, self.sim, self.rng), code)
except Unavailable: return 503, None
if link is None: return 404, None
return 302, link.url
"""),
    ('W', 'stale fallback stores in cache then returns', 'service.py', 'Service.visit', 50, """
if self.limiter.check(client, self.sim.now) > 0: return 429, None
async def load(c):
    try: return await self.load(c)
    except Unavailable:
        old = self.cache.get(c)
        if old is None: raise
        return old[0]
try: link = await read_through(self.cache, load, code, self.sim, self.rng)
except Unavailable: return 503, None
return respond(link, self.sim.now)
"""),
    ('W', '10 written in', 'faults.py', 'Breaker.failed', 31, """
self.failures = [t for t in self.failures if t > now - 10] + [now]
if len(self.failures) >= self.limit: self.opened = now
"""),
    ('W', '5 written in', 'faults.py', 'Breaker.allow', 32, """
if self.opened is None: return True
if self.testing or now - self.opened < 5: return False
self.testing = True
return True
"""),
    ('W', 'whole seconds: at 4.95 no, int', 'faults.py', 'Breaker.allow', 32, """
if self.opened is None: return True
if self.testing or int(now - self.opened) < self.pause: return False
self.testing = True
return True
"""),
    ('W', 'size counted in seconds with rate of 1 left out', 'limits.py', 'Limiter.forget', 21, """
self.buckets = {c: b for c, b in self.buckets.items() if b.tokens + (now - b.last) < b.size}
"""),
    ('W', 'clamps twice, size left out', 'limits.py', 'Bucket.wait', 19, """
return max(0, (1 - self.tokens - (now - self.last)) / self.rate)
"""),
    ('W', 'one down, by size', 'pool.py', 'Pool.release', 13, """
if self.waiting: self.waiting.popleft().set(connection)
else:
    self.idle.append(connection)
    self.opened = max(0, self.opened - 1)
"""),
    ('W', 'separate limits, wait 0.3 read 0.5', 'service.py', 'Service.ask_database', 49, """
if should_refuse(len(self.pool.waiting), self.pool.size, 0.05, 0.3): raise Unavailable("many")
if not self.breaker.allow(self.sim.now): raise Unavailable("open")
connection = None
ok = False
try:
    connection = await self.sim.within(0.5, self.pool.acquire())
    link = await self.sim.within(0.5, connection.read(code))
    ok = True
    return link
finally:
    if connection is not None: self.pool.release(connection)
    self.breaker.record(ok, self.sim.now)
"""),
    ('C', 'lstrip loop over powers', 'links.py', 'encode', 1, """
power = 1
while power * 62 <= number: power *= 62
text = ""
while power:
    text += LETTERS[number // power % 62]
    power //= 62
return text
"""),
    ('C', 'peek', 'links.py', 'Shortener.next_code', 2, """
while encode(self.count + 1) in self.links: self.count += 1
self.count += 1
return encode(self.count)
"""),
    ('C', 'try get', 'links.py', 'Shortener.create', 3, """
if code is None: code = self.next_code()
elif self.links.get(code): raise ValueError("used")
end = None
if seconds is not None: end = now + seconds
self.links[code] = Link(url, end)
return code
"""),
    ('C', 'lists of conditions', 'links.py', 'respond', 4, """
if link is None: return (404, None)
end = float("inf") if link.expires is None else link.expires
return (302, link.url) if now < end else (410, None)
"""),
    ('C', 'OrderedDict style', 'cache.py', 'LRU.get', 5, """
if key in self.entries:
    entry = self.entries[key]
    del self.entries[key]
    self.entries[key] = entry
    return entry
"""),
    ('C', 'slices', 'cache.py', 'LRU.put', 6, """
rest = {k: v for k, v in self.entries.items() if k != key}
rest[key] = entry
self.entries = dict(list(rest.items())[-self.size:])
"""),
    ('C', 'uses respond', 'cache.py', 'cache_seconds', 7, """
from links import respond
return {302: 60.0, 404: 5.0, 410: 600.0}[respond(link, now)[0]]
"""),
    ('C', 'interpolation', 'cache.py', 'spread', 8, """
low = seconds * 0.8
return seconds + (low - seconds) * r
"""),
    ('C', 'try unpack', 'cache.py', 'read_through', 9, """
try: link, until = cache.get(code)
except TypeError: until = float("-inf")
if sim.now >= until:
    link = await load(code)
    keep = spread(cache_seconds(link, sim.now), rng.random())
    cache.put(code, (link, sim.now + keep))
return link
"""),
    ('C', 'caches nothing on expiry by helper', 'cache.py', 'read_through', 9, """
def fresh():
    e = cache.get(code)
    return e if e and e[1] > sim.now else None
e = fresh()
if not e:
    link = await load(code)
    e = (link, sim.now + spread(cache_seconds(link, sim.now), rng.random()))
    cache.put(code, e)
return e[0]
"""),
    ('C', 'pop on entries', 'cache.py', 'change_link', 10, """
await database.write(code, link)
cache.entries.pop(code, None)
"""),
    ('C', 'returns link', 'cache.py', 'change_link', 10, """
result = await database.write(code, link)
if code in cache.entries: cache.remove(code)
return result
"""),
    ('C', 'event-first', 'cache.py', 'SingleFlight.run', 11, """
task = self.running.get(key)
if task is None:
    async def job():
        try: return await work()
        finally: del self.running[key]
    task = self.running[key] = self.sim.start(job())
return await task
"""),
    ('C', 'only remove own', 'cache.py', 'SingleFlight.run', 11, """
task = self.running.get(key) or self.sim.start(work())
self.running[key] = task
try: return await task
finally:
    if self.running.get(key) is task: del self.running[key]
"""),
    ('C', 'nested', 'pool.py', 'Pool.acquire', 12, """
if not self.idle:
    if self.opened == self.size:
        self.waiting.append(self.sim.event())
        return await self.waiting[-1]
    self.opened = self.opened + 1
    connection = await self.connect()
    return connection
return self.idle.pop()
"""),
    ('C', 'early return', 'pool.py', 'Pool.release', 13, """
if not self.waiting:
    self.idle.append(connection)
    return
gate = self.waiting.popleft()
gate.set(connection)
"""),
    ('C', 'try', 'pool.py', 'Pool.release', 13, """
try: gate = self.waiting.popleft()
except IndexError: self.idle.append(connection)
else: gate.set(value=connection)
"""),
    ('C', 'error var', 'pool.py', 'Pool.use', 14, """
c = await self.acquire()
error = result = None
try: result = await work(c)
except Exception as e: error = e
self.release(c)
if error: raise error
return result
"""),
    ('C', 'floor via divmod', 'limits.py', 'fixed_window', 15, """
n, _ = divmod(now, seconds)
used = counts.setdefault((client, int(n)), 0) if limit > 0 else limit
if used >= limit: return False
counts[client, int(n)] += 1
return True
"""),
    ('C', 'setdefault first then compare', 'limits.py', 'fixed_window', 15, """
key = (client, now // seconds)
if counts.setdefault(key, 0) < limit:
    counts[key] += 1
    return True
return False
"""),
    ('C', 'by times', 'limits.py', 'sliding_count', 16, """
start = now // seconds * seconds
inside = seconds - (now - start)
return current + before * inside / seconds
"""),
    ('C', 'if', 'limits.py', 'refill', 17, """
tokens += rate * (now - last)
if tokens > size: tokens = size
return tokens
"""),
    ('C', 'want', 'limits.py', 'Bucket.take', 18, """
self.tokens, self.last = refill(self.tokens, self.last, now, self.rate, self.size), now
ok = self.tokens >= 1
self.tokens -= ok
return ok
"""),
    ('C', 'stored minus elapsed', 'limits.py', 'Bucket.wait', 19, """
return max(0, (1 - self.tokens) / self.rate - (now - self.last))
"""),
    ('C', 'try', 'limits.py', 'Limiter.check', 20, """
try: b = self.buckets[client]
except KeyError: b = self.buckets[client] = Bucket(self.rate, self.size, now)
if b.take(now): return 0.0
return b.wait(now)
"""),
    ('C', 'new dict', 'limits.py', 'Limiter.forget', 21, """
keep = {}
for c, b in self.buckets.items():
    if b.tokens + (now - b.last) * self.rate < self.size: keep[c] = b
self.buckets = keep
"""),
    ('C', 'refreshes both', 'limits.py', 'Limiter.forget', 21, """
for c in list(self.buckets):
    b = self.buckets[c]
    b.tokens, b.last = refill(b.tokens, b.last, now, b.rate, b.size), now
    if b.tokens == b.size: self.buckets.pop(c)
"""),
    ('C', 'index -1', 'balance.py', 'take_turns', 22, """
order = servers if last is None else servers[servers.index(last) + 1:] + servers[:servers.index(last) + 1]
return next((s for s in order if s in up), None)
"""),
    ('C', 'two branches', 'balance.py', 'observe', 23, """
if health.up:
    health.streak = 0 if ok else health.streak + 1
    if health.streak == 3: health.up, health.streak = False, 0
else:
    health.streak = health.streak + 1 if ok else 0
    if health.streak == 2: health.up, health.streak = True, 0
"""),
    ('C', 'tuples', 'balance.py', 'least_busy', 24, """
pairs = sorted((busy.get(s, 0), s) for s in up)
return pairs[0][1] if pairs else None
"""),
    ('C', 'heap', 'balance.py', 'build_ring', 25, """
import heapq
h = [(place(s + "-" + str(i)), s) for s in servers for i in range(copies)]
heapq.heapify(h)
return [heapq.heappop(h) for _ in range(len(h))]
"""),
    ('C', 'tuple of one', 'balance.py', 'owner', 26, """
i = bisect_left(ring, (place(key),))
return ring[0 if i == len(ring) else i][1]
"""),
    ('C', 'set', 'balance.py', 'owners', 27, """
i, seen, out = bisect_left(ring, (place(key),)), set(), []
while len(out) < min(n, len({s for _, s in ring})):
    s = ring[i % len(ring)][1]
    if s not in seen: seen.add(s); out.append(s)
    i += 1
return out
"""),
    ('C', 'ldexp', 'faults.py', 'backoff', 28, """
import math
return min(math.ldexp(0.1, attempt), 5) * r
"""),
    ('C', 'if yes', 'faults.py', 'Budget.spend', 29, """
if self.saved >= 1:
    self.saved = self.saved - 1
    return True
return False
"""),
    ('C', 'last try outside loop', 'faults.py', 'retry', 30, """
for attempt in range(attempts - 1):
    try: return await work()
    except Unavailable:
        if not budget.spend(): raise
    await sim.sleep(backoff(attempt, rng.random()))
return await work()
"""),
    ('C', 'sleep within except', 'faults.py', 'retry', 30, """
attempt = 0
while True:
    try: return await work()
    except Unavailable:
        if attempt >= attempts - 1 or not budget.spend(): raise
        await sim.sleep(backoff(attempt, rng.random()))
        attempt += 1
"""),
    ('C', 'reraise kept error', 'faults.py', 'retry', 30, """
last = None
for attempt in range(attempts):
    if last is not None:
        if not budget.spend(): break
        await sim.sleep(backoff(attempt - 1, rng.random()))
    try: return await work()
    except Unavailable as e: last = e
raise last
"""),
    ('C', 'append first', 'faults.py', 'Breaker.failed', 31, """
self.failures = [t for t in self.failures + [now] if now - t < self.window]
if len(self.failures) >= self.limit: self.opened = now
"""),
    ('C', 'opened only once', 'faults.py', 'Breaker.failed', 31, """
self.failures.append(now)
self.failures = [t for t in self.failures if now - t < self.window]
if self.opened is None and len(self.failures) >= self.limit: self.opened = now
"""),
    ('C', 'single return', 'faults.py', 'Breaker.allow', 32, """
if self.opened is None: return True
self_ready = not self.testing and now - self.opened >= self.pause
if self_ready: self.testing = True
return self_ready
"""),
    ('C', 'ternary', 'faults.py', 'Breaker.tested', 33, """
self.testing = False
self.opened = None if ok else now
if ok: self.failures = []
"""),
    ('C', 'fetched before', 'faults.py', 'read_or_stale', 34, """
old = cache.get(code)
try: return await read()
except Unavailable:
    if old: return old[0]
    raise
"""),
    ('C', 'time per batch', 'faults.py', 'should_refuse', 35, """
batches = waiting / workers
return batches * seconds > patience
"""),
    ('C', 'int division up', 'faults.py', 'should_refuse', 35, """
return (waiting + workers - 1) // workers * seconds > patience
"""),
    ('C', 'flush always checks', 'clicks.py', 'Batcher.add', 36, """
self.since = now if self.since is None else self.since
self.items += [item]
if len(self.items) < self.size: return []
return self.flush()
"""),
    ('C', 'ternary', 'clicks.py', 'Batcher.tick', 37, """
return self.flush() if self.since is not None and now - self.since >= self.seconds else []
"""),
    ('C', 'defaultdict style', 'clicks.py', 'bump', 38, """
i = int(shards * r)
if (code, i) not in rows: rows[code, i] = 0
rows[code, i] += clicks
"""),
    ('C', 'loop', 'clicks.py', 'total', 39, """
n = 0
for i in range(shards):
    if (code, i) in rows: n += rows[code, i]
return n
"""),
    ('C', 'nested job', 'clicks.py', 'Once.run', 40, """
if key not in self.asked: self.asked[key] = request
elif self.asked[key] != request: raise ValueError(key)
if key in self.done: return self.done[key]
async def job():
    self.done[key] = await work()
    return self.done[key]
return await self.flights.run(key, job)
"""),
    ('C', 'reduce', 'copies.py', 'newest', 41, """
from functools import reduce
return reduce(lambda a, b: b if a is None or (b is not None and b[0] > a[0]) else a, items, None)
"""),
    ('C', 'return value', 'copies.py', 'write_copies', 42, """
return await sim.first(need, [r.write(key, item) for r in replicas])
"""),
    ('C', 'map', 'copies.py', 'write_copies', 42, """
def one(replica): return replica.write(key, item)
await sim.first(need, map(one, replicas))
"""),
    ('C', 'async helper returning name', 'copies.py', 'write_copies', 42, """
async def one(r):
    await r.write(key, item)
    return r.name
names = await sim.first(need, [one(r) for r in replicas])
"""),
    ('C', 'two lines', 'copies.py', 'read_copies', 43, """
work = [r.read(key) for r in replicas]
answers = await sim.first(need, work)
return newest(answers)
"""),
    ('C', 'pairs', 'copies.py', 'repair', 44, """
pairs = []
for r in replicas: pairs.append((r, await r.read(key)))
best = newest([i for _, i in pairs])
behind = [r for r, i in pairs if i != best]
for r in behind: await r.write(key, best)
return [r.name for r in behind]
"""),
    ('C', 'loop', 'copies.py', 'merge_counts', 45, """
out = dict(a)
for k, v in b.items():
    if v > out.get(k, -1): out[k] = v
return out
"""),
    ('C', 'lists', 'copies.py', 'compare', 46, """
d = [a.get(k, 0) - b.get(k, 0) for k in {**a, **b}]
if min(d, default=0) < 0 < max(d, default=0): return "conflict"
if min(d, default=0) < 0: return "before"
if max(d, default=0) > 0: return "after"
return "same"
"""),
    ('C', 'load per server chained division', 'service.py', 'servers_needed', 47, """
return math.ceil(rate * seconds / slots / 0.7) + 1
"""),
    ('C', 'divide by 0.7 first', 'service.py', 'servers_needed', 47, """
return math.ceil(rate * seconds / 0.7 / slots) + 1
"""),
    ('C', 'usable as slots * 70 / 100', 'service.py', 'servers_needed', 47, """
return math.ceil(rate * seconds / (slots * 70 / 100)) + 1
"""),
    ('C', 'seconds times rate over share', 'service.py', 'servers_needed', 47, """
usable = 0.7 * slots
return 1 + math.ceil(seconds * rate / usable)
"""),
    ('C', 'capacity per server per second', 'service.py', 'servers_needed', 47, """
return math.ceil(rate / (slots * 0.7 / seconds)) + 1
"""),
    ('C', 'min', 'service.py', 'hits_needed', 48, """
return 1 - min(1, database_rate / rate)
"""),
    ('C', 'except and else', 'service.py', 'Service.ask_database', 49, """
if should_refuse(len(self.pool.waiting), self.pool.size, 0.05, 0.3) or not self.breaker.allow(self.sim.now):
    raise Unavailable("no")
try: link = await self.sim.within(0.5, self.pool.use(lambda c: c.read(code)))
except Exception:
    self.breaker.record(False, self.sim.now)
    raise
else:
    self.breaker.record(True, self.sim.now)
    return link
"""),
    ('C', 'deadline by hand, with acquire inside', 'service.py', 'Service.ask_database', 49, """
if should_refuse(len(self.pool.waiting), self.pool.size, 0.05, 0.3): raise Unavailable("many")
if not self.breaker.allow(self.sim.now): raise Unavailable("open")
async def ask():
    c = await self.pool.acquire()
    try: return await c.read(code)
    finally: self.pool.release(c)
worked = False
try:
    link = await self.sim.within(0.5, ask())
    worked = True
finally: self.breaker.record(worked, self.sim.now)
return link
"""),
    ('C', 'while now in variable for limiter', 'service.py', 'Service.visit', 50, """
now = self.sim.now
if self.limiter.check(client, now): return (429, None)
def read(): return read_through(self.cache, self.load, code, self.sim, self.rng)
try: link = await read_or_stale(self.cache, read, code)
except Unavailable: return (503, None)
return respond(link, self.sim.now)
"""),
    ('C', 'answer in try', 'service.py', 'Service.visit', 50, """
wait = self.limiter.check(client, self.sim.now)
if wait != 0: return 429, None
try:
    return respond(await read_or_stale(self.cache, lambda: read_through(self.cache, self.load, code, self.sim, self.rng), code), self.sim.now)
except Unavailable:
    return 503, None
"""),
    ('C', 'result var', 'threads.py', 'SafeLimiter.check', 51, """
with self.lock: answer = self.limiter.check(client, now)
return answer
"""),
]
