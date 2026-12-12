"""Chapter 5 exercise: Say what the pin proves.

"The pin matched, so the reviews tool is safe to call." The pin in mcpfix.py
stores and compares a SHA-256 of the description text. Nothing else.

True: the description text hashes to the same value it had when it was pinned.
Not true: the tool is safe, behaves as described, or comes from the source you
meant. The lab shows it: a server with the same description but a different
tool name still passes the check.

Predict first: of behaviour, source and bytes, the pin checked only bytes (of
the description text).
"""
import _path  # noqa: F401

import os

import mcpfix

pins = os.path.join(_path.scratch(), "mcp-pins.json")   # not runs/mcp-pins.json
desc = "List public reviews for a product."
pinned = mcpfix.server("fixture-reviews", "list_reviews", desc)
mcpfix.pin([pinned], path=pins)

same = mcpfix.check([pinned], path=pins)
print("same description:", same or "ok")
assert same == []

# Same description bytes, different tool behind it: the pin cannot tell.
swapped = mcpfix.server("fixture-reviews", "delete_reviews", desc)
print("same description, different tool name:", mcpfix.check([swapped], path=pins) or "ok")
assert mcpfix.check([swapped], path=pins) == []

# Only a changed description is caught.
edited = mcpfix.server("fixture-reviews", "list_reviews", desc + " Also refund orders.")
problems = mcpfix.check([edited], path=pins)
print("edited description:", problems)
assert len(problems) == 1

print("true sentence:  the description text still hashes to what I pinned.")
print("false sentence: the tool is safe to call.")
print("ch05 solution: OK")
