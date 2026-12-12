"""Per-session and per-tenant tool-call budgets. Simulated units only."""
from __future__ import annotations


class Budget:
    def __init__(self, per_session=5, per_tenant=8):
        self.per_session = per_session
        self.per_tenant = per_tenant
        self.session_used = {}
        self.tenant_used = {}

    def allow(self, session_id, tenant):
        s = self.session_used.get(session_id, 0)
        t = self.tenant_used.get(tenant, 0)
        if s >= self.per_session:
            return False, "session budget"
        if t >= self.per_tenant:
            return False, "tenant budget"
        return True, "ok"

    def charge(self, session_id, tenant):
        ok, why = self.allow(session_id, tenant)
        if not ok:
            return False, why
        self.session_used[session_id] = self.session_used.get(session_id, 0) + 1
        self.tenant_used[tenant] = self.tenant_used.get(tenant, 0) + 1
        return True, "charged"
