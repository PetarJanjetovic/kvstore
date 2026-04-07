import sys
from kvstore import KVStore

db = KVStore()

def print_help():
    print("""
╔══════════════════════════════════════════╗
║         KVStore CLI — Redis-like         ║
╠══════════════════════════════════════════╣
║  SET <key> <value> [ttl]                 ║
║  GET <key>                               ║
║  DEL <key>                               ║
║  EXISTS <key>                            ║
║  EXPIRE <key> <seconds>                  ║
║  TTL <key>                               ║
║  KEYS                                    ║
║  FLUSH                                   ║
║  BENCH                                   ║
║  HELP                                    ║
║  EXIT                                    ║
╚══════════════════════════════════════════╝
""")

def run_bench():
    import time
    print("\n⚡ Running benchmark...")
    n = 100_000
    start = time.perf_counter()
    for i in range(n):
        db.set(f"key:{i}", f"value:{i}")
    write_time = time.perf_counter() - start

    start = time.perf_counter()
    for i in range(n):
        db.get(f"key:{i}")
    read_time = time.perf_counter() - start

    start = time.perf_counter()
    for i in range(n):
        db.delete(f"key:{i}")
    del_time = time.perf_counter() - start

    print(f"  📝 WRITE  — {n:,} ops in {write_time:.3f}s → {int(n/write_time):,} ops/sec")
    print(f"  📖 READ   — {n:,} ops in {read_time:.3f}s → {int(n/read_time):,} ops/sec")
    print(f"  🗑️  DELETE — {n:,} ops in {del_time:.3f}s → {int(n/del_time):,} ops/sec\n")

def main():
    print("\n🔴 KVStore — In-Memory Key-Value Store")
    print("   Type HELP for commands, EXIT to quit.\n")
    while True:
        try:
            line = input("kvstore> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye!")
            break
        if not line:
            continue
        parts = line.split(" ", 3)
        cmd = parts[0].upper()

        if cmd == "EXIT":
            print("Bye!")
            break
        elif cmd == "HELP":
            print_help()
        elif cmd == "BENCH":
            run_bench()
        elif cmd == "SET":
            if len(parts) < 3:
                print("Usage: SET <key> <value> [ttl]")
            else:
                ttl = float(parts[3]) if len(parts) == 4 else None
                print(db.set(parts[1], parts[2], ttl))
        elif cmd == "GET":
            if len(parts) < 2:
                print("Usage: GET <key>")
            else:
                result = db.get(parts[1])
                print(result if result is not None else "(nil)")
        elif cmd == "DEL":
            if len(parts) < 2:
                print("Usage: DEL <key>")
            else:
                print(f"(integer) {db.delete(parts[1])}")
        elif cmd == "EXISTS":
            if len(parts) < 2:
                print("Usage: EXISTS <key>")
            else:
                print(f"(integer) {1 if db.exists(parts[1]) else 0}")
        elif cmd == "EXPIRE":
            if len(parts) < 3:
                print("Usage: EXPIRE <key> <seconds>")
            else:
                print(f"(integer) {1 if db.expire(parts[1], float(parts[2])) else 0}")
        elif cmd == "TTL":
            if len(parts) < 2:
                print("Usage: TTL <key>")
            else:
                print(f"(integer) {int(db.ttl(parts[1]))}")
        elif cmd == "KEYS":
            keys = db.keys()
            if keys:
                for k in keys:
                    print(f"  {k}")
            else:
                print("(empty)")
        elif cmd == "FLUSH":
            print(db.flush())
        else:
            print(f"Unknown command: {cmd}. Type HELP for commands.")

if __name__ == "__main__":
    main()
