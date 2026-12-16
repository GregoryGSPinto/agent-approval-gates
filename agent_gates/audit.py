"""Append-only audit log. Each entry is chained to the one before it by a hash,
so editing an old entry is easy to detect."""
import hashlib
import json
import time


class AuditLog:
    def __init__(self):
        self.entries = []

    def record(self, event, **data):
        prev = self.entries[-1]["hash"] if self.entries else "start"
        body = {"n": len(self.entries), "time": time.time(), "event": event, "data": data, "prev": prev}
        body["hash"] = hashlib.sha256(json.dumps(body, sort_keys=True, default=str).encode()).hexdigest()
        self.entries.append(body)
        return body

    def verify(self):
        prev = "start"
        for e in self.entries:
            check = {k: v for k, v in e.items() if k != "hash"}
            digest = hashlib.sha256(json.dumps(check, sort_keys=True, default=str).encode()).hexdigest()
            if e["prev"] != prev or e["hash"] != digest:
                return False
            prev = e["hash"]
        return True
