"""Local MCP *fixtures*, not a live client. Pin a tool description; detect a change.

Re-checked 21 November 2026 (IST): the MCP versioning page lists protocol version
2026-07-28 as current, the same revision Volume 2 Chapter 12 pinned. The 2026-07-28
spec says tool behaviour descriptions such as annotations should be considered
untrusted unless obtained from a trusted server. This module does not speak the
protocol; it only pins a description hash for two fake servers.
"""
from __future__ import annotations
import hashlib, json, os
from lab import HERE

PIN_PATH = os.path.join(HERE, "runs", "mcp-pins.json")


def desc_hash(description):
    """The full SHA-256 hex digest. Pins store and compare all 64 characters."""
    return hashlib.sha256(description.encode()).hexdigest()


def short(digest):
    """The first 12 characters, for printing only. Never compare these."""
    return digest[:12]


def server(name, tool, description):
    return {"name": name, "tool": tool, "description": description, "hash": desc_hash(description)}


def pin(servers, path=PIN_PATH):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    data = {s["name"]: {"tool": s["tool"], "hash": s["hash"]} for s in servers}
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
        f.write("\n")
    return data


def check(servers, path=PIN_PATH):
    with open(path, encoding="utf-8") as f:
        pins = json.load(f)
    problems = []
    for s in servers:
        p = pins.get(s["name"])
        if not p:
            problems.append(f"{s['name']}: not pinned")
        elif p["hash"] != s["hash"]:
            problems.append(f"{s['name']}: description hash {short(s['hash'])} != pinned {short(p['hash'])}")
    return problems
