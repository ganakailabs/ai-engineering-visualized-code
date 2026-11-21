"""Malformed clause values never crash check(): a list or object is rejected
with a named problem. No network. Run: python3 vol1/tests/test_ch11_check.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ch11 import check  # noqa: E402

# a list or dict clause used to raise TypeError: unhashable type
list_clause = '{"decision": "deny", "clause": ["R3"], "reason": "x"}'
dict_clause = '{"decision": "deny", "clause": {"id": "R3"}, "reason": "x"}'
assert check(list_clause) == (None, "clause must be a string or null")
assert check(dict_clause) == (None, "clause must be a string or null")
# escalate still needs a string or null, not a list
esc_list = '{"decision": "escalate", "clause": ["R3"], "reason": "x"}'
assert check(esc_list) == (None, "clause must be a string or null")
# valid shapes still pass the type and membership checks
ok, err = check('{"decision": "deny", "clause": "R3", "reason": "final sale"}')
assert err is None and ok["decision"] == "deny" and ok["clause"] == "R3"
ok, err = check('{"decision": "escalate", "clause": null, "reason": "needs a person"}')
assert err is None and ok["decision"] == "escalate" and ok["clause"] is None
print("ch11 check test: OK")
