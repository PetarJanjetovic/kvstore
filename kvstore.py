import time
import threading
import json
import os

class KVStore:
    def __init__(self, aof_file="appendonly.aof"):
        self._store = {}
        self._expires = {}
        self._lock = threading.RLock()
        self._aof_file = aof_file
        self._load_aof()

    def set(self, key, value, ttl=None):
        with self._lock:
            self._store[key] = value
            if ttl:
                self._expires[key] = time.time() + ttl
            elif key in self._expires:
                del self._expires[key]
            self._aof_write(f"SET {key} {json.dumps(value)} {ttl or ''}\n")
        return "OK"

    def get(self, key):
        with self._lock:
            if self._is_expired(key):
                self._delete(key)
                return None
            return self._store.get(key)

    def delete(self, key):
        with self._lock:
            result = self._delete(key)
            self._aof_write(f"DEL {key}\n")
            return result

    def exists(self, key):
        with self._lock:
            if self._is_expired(key):
                self._delete(key)
                return False
            return key in self._store

    def expire(self, key, ttl):
        with self._lock:
            if key in self._store:
                self._expires[key] = time.time() + ttl
                self._aof_write(f"EXPIRE {key} {ttl}\n")
                return True
            return False

    def ttl(self, key):
        with self._lock:
            if key not in self._store:
                return -2
            if key not in self._expires:
                return -1
            remaining = self._expires[key] - time.time()
            return max(0, remaining)

    def keys(self):
        with self._lock:
            return [k for k in self._store if not self._is_expired(k)]

    def flush(self):
        with self._lock:
            self._store.clear()
            self._expires.clear()
            self._aof_write("FLUSH\n")
        return "OK"

    def _delete(self, key):
        existed = key in self._store
        self._store.pop(key, None)
        self._expires.pop(key, None)
        return 1 if existed else 0

    def _is_expired(self, key):
        if key in self._expires:
            return time.time() > self._expires[key]
        return False

    def _aof_write(self, line):
        with open(self._aof_file, "a") as f:
            f.write(line)

    def _load_aof(self):
        if not os.path.exists(self._aof_file):
            return
        with open(self._aof_file, "r") as f:
            for line in f:
                parts = line.strip().split(" ", 3)
                if not parts:
                    continue
                cmd = parts[0]
                if cmd == "SET" and len(parts) >= 3:
                    key = parts[1]
                    value = json.loads(parts[2])
                    ttl = float(parts[3]) if len(parts) == 4 and parts[3] else None
                    self._store[key] = value
                    if ttl:
                        self._expires[key] = ttl
                elif cmd == "DEL" and len(parts) == 2:
                    self._store.pop(parts[1], None)
                elif cmd == "FLUSH":
                    self._store.clear()
                    self._expires.clear()
