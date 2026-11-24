"""Open the sealed test once (Chapter 11). Every open is logged."""
import json
import os

from ledger import now_ist


class Sealed:
    def __init__(self, log_path, seal_hash):
        self.log_path, self.seal_hash = log_path, seal_hash

    def opens(self):
        if not os.path.exists(self.log_path):
            return []
        with open(self.log_path, encoding="utf-8") as f:
            return [json.loads(x) for x in f if x.strip()]

    def open(self, who, reason, actual_hash):
        if actual_hash != self.seal_hash:
            raise ValueError(f"sealed set changed: {actual_hash} != {self.seal_hash}")
        prior = self.opens()
        entry = {"when": now_ist(), "who": who, "reason": reason,
                 "open_number": len(prior) + 1,
                 "status": "clean" if not prior else "contaminated"}
        with open(self.log_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")
        return entry
