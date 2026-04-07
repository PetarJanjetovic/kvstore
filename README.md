# KVStore — In-Memory Key-Value Store

A Redis-like in-memory key-value store built from scratch in Python. Supports GET/SET/DELETE, key expiration (TTL), thread-safe concurrent access, and AOF-style persistence.

## Benchmark Results

- WRITE: 1M+ ops/sec
- READ:  1M+ ops/sec  
- DELETE: 1M+ ops/sec

Benchmarked on 100,000 entries with sub-millisecond average latency.

## Features

- GET / SET / DEL — core operations
- EXPIRE / TTL — key expiration
- EXISTS / KEYS / FLUSH — utility commands
- Thread-safe with RLock
- AOF Persistence — replayed on restart
- Built-in BENCH command
- Interactive Redis-style CLI

## Usage

    python3 cli.py

## Project Structure

    kvstore/
    ├── kvstore.py   # Core engine
    ├── cli.py       # CLI + benchmarking
    └── README.md

## Author

Petar Janjetovic
