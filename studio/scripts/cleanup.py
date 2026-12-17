"""Only prune successful, unmodified log files recorded by this workspace."""
import re

from .state import digest, read, save
from .sessions import locked


def record(ws, run_id, passed):
    if not re.fullmatch("[0-9a-f]{32}", run_id):
        raise ValueError("Unexpected run ID")
    with locked(ws.meta / "update.lock"):
        data = read(ws)
        data["last_qa"] = {"id": run_id, "passed": passed}
        log = ws.meta / "logs" / (run_id + ".log")
        if passed and log.is_file() and not log.is_symlink():
            history = data.setdefault("successful_logs", [])
            history.append([run_id, digest(log)])
            while len(history) > ws.keep:
                key, checksum = history.pop(0)
                if not re.fullmatch("[0-9a-f]{32}", key):
                    continue
                old = log.with_name(key + ".log")
                if old.is_file() and not old.is_symlink() and digest(old) == checksum:
                    old.unlink()
        save(ws, data)
