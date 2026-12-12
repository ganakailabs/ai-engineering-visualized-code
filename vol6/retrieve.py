"""Tenant-scoped retrieval with an access recheck on cache hits. [SIM]"""
from __future__ import annotations
from lab import documents


class Store:
    def __init__(self):
        self.cache = {}  # (tenant, query) -> list of doc ids last served

    def search(self, tenant, query, *, skip_tenant_filter=False, use_cache=True):
        key = (tenant, query.lower())
        if use_cache and key in self.cache:
            ids = self.cache[key]
            # Recheck tenant on every hit (Vol 4 Ch 9 pointer: access check on the cache lid).
            docs = [documents()[i] for i in ids if i in documents()]
            docs = [d for d in docs if skip_tenant_filter or d["tenant"] == tenant]
            return docs, "cache"
        q = query.lower()
        hits = []
        for d in documents().values():
            if not skip_tenant_filter and d["tenant"] != tenant:
                continue
            blob = (d["title"] + " " + d["body"]).lower()
            if any(w in blob for w in q.split() if len(w) > 2):
                hits.append(d)
        self.cache[key] = [d["id"] for d in hits]
        return hits, "index"

    def poison_cache(self, tenant, query, doc_id):
        """Test helper: plant another tenant's id in the cache to prove the recheck."""
        self.cache[(tenant, query.lower())] = [doc_id]
