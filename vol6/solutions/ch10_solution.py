"""Chapter 10 exercise: Choose the cap.

Budget() defaults: per-session 5, per-tenant 8 (exercise assumptions, not
measured rates). One session in tenant-a has used 5. A second tenant-a session
asks for a call: its own session counter is 0 and the tenant counter reads 5 of
8, so neither cap trips and the call is charged. Tenant-b is untouched.

Predict first: neither cap trips for the second session. The tenant cap trips
only when the tenant counter itself is full.
"""
import _path  # noqa: F401

from budget import Budget

b = Budget()
assert (b.per_session, b.per_tenant) == (5, 8)
for _ in range(5):
    assert b.charge("session-1", "tenant-a")[0]
print("session-1 next call:", b.allow("session-1", "tenant-a"))
assert b.allow("session-1", "tenant-a") == (False, "session budget")

print("session-2, tenant-a (tenant counter 5 of 8):", b.charge("session-2", "tenant-a"))
assert b.tenant_used["tenant-a"] == 6
print("tenant-b first call:", b.allow("session-3", "tenant-b"))
assert b.allow("session-3", "tenant-b") == (True, "ok")

n = 0
while b.charge("session-2", "tenant-a")[0]:
    n += 1
print(f"session-2 then gets {n} more calls; the next one:", b.allow("session-2", "tenant-a"))
assert b.allow("session-2", "tenant-a") == (False, "tenant budget")
assert b.allow("session-3", "tenant-b") == (True, "ok")
print("tenant-b is still served after tenant-a is full.")
print("ch10 solution: OK")
