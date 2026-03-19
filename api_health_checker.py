#!/usr/bin/env python3
"""API Health Checker - Monitor multiple endpoints and report status."""
import argparse, json, sys, time
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests

def check_endpoint(name, url, timeout=10):
    start = time.time()
    try:
        resp = requests.get(url, timeout=timeout)
        ms = round((time.time() - start) * 1000)
        return {"name": name, "url": url, "status": resp.status_code, "ok": resp.status_code < 400, "latency_ms": ms}
    except requests.RequestException as e:
        return {"name": name, "url": url, "status": 0, "ok": False, "latency_ms": -1, "error": str(e)}

def main():
    parser = argparse.ArgumentParser(description="Check health of API endpoints")
    parser.add_argument("--config", default="endpoints.json")
    parser.add_argument("--timeout", type=int, default=10)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    with open(args.config) as f:
        endpoints = json.load(f)
    results = []
    with ThreadPoolExecutor(max_workers=10) as pool:
        futures = {pool.submit(check_endpoint, ep["name"], ep["url"], args.timeout): ep for ep in endpoints}
        for future in as_completed(futures):
            results.append(future.result())
    if args.json:
        print(json.dumps(results, indent=2))
    else:
        for r in sorted(results, key=lambda x: x["name"]):
            icon = "OK" if r["ok"] else "FAIL"
            lat = f"{r['latency_ms']}ms" if r["latency_ms"] >= 0 else "N/A"
            print(f"[{icon}] {r['name']:30s} {r['status']:>4d}  {lat}")
    sys.exit(1 if any(not r["ok"] for r in results) else 0)

if __name__ == "__main__":
    main()
