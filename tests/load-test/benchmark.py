import argparse
import random
import statistics
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


def get(url):
    start = time.perf_counter()
    try:
        r = urllib.request.urlopen(url, timeout=10)
    except urllib.error.HTTPError as e:
        r = e
    except Exception:
        return 0, 0, "ERROR"
    r.read()
    ms = (time.perf_counter() - start) * 1000
    return r.status, ms, r.headers.get("X-Cache-Status", "-")


def run(name, base, ids, workers):
    with ThreadPoolExecutor(workers) as pool:
        res = list(pool.map(get, [f"{base}?mssv={m}" for m in ids]))
    ms = [t for s, t, _ in res if s]
    count = lambda xs: {x: xs.count(x) for x in sorted(set(xs))}
    print(f"\n--- {name} ({len(ids)} requests) ---")
    print("Mã trạng thái:", count([s for s, _, _ in res]))
    print("Cache status :", count([c for _, _, c in res]))
    if ms:
        print(f"Độ trễ ms    : avg {statistics.mean(ms):.0f} | median {statistics.median(ms):.0f} | max {max(ms):.0f}")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--url", required=True, help="Không kèm ?mssv=")
    p.add_argument("--mode", choices=["miss", "hit", "negative", "all"], default="all")
    p.add_argument("-n", type=int, default=30)
    p.add_argument("-w", type=int, default=1)
    p.add_argument("--mssv-file", default="mssv_list.txt")
    a = p.parse_args()

    f = Path(a.mssv_file)
    pool_ids = f.read_text().split() if f.exists() else [f"01{i:06d}" for i in range(1, 100001)]
    ids = random.sample(pool_ids, a.n)
    fake = [f"99{i:06d}" for i in random.sample(range(1_000_000), a.n)]
    url = a.url.rstrip("/")

    if a.mode in ("miss", "all"):
        run("1. MISS", url, ids, a.w)
    if a.mode in ("hit", "all"):
        if a.mode == "hit":
            run("Warm-up", url, ids, a.w)
        run("2. HIT", url, ids, a.w)
    if a.mode in ("negative", "all"):
        run("3. NEGATIVE MISS", url, fake, a.w)
        run("4. NEGATIVE HIT", url, fake, a.w)


if __name__ == "__main__":
    main()