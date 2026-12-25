#!/usr/bin/env python3
"""Build the v10 edition from the v9 corpus, then run the gate.

    python3 -m v10.build_v10            # build + gate
    python3 -m v10.build_v10 --no-gate  # build only

Outputs (under audit/pension-v9/out/):
    pension-v10.items.json   rebuilt item records
    pension-v10.pdf          the edition
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, ROOT)

from v10 import render, transform          # noqa: E402  (path setup must precede)
from v10 import content as C               # noqa: E402

OUT = os.path.join(ROOT, "out")


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-gate", action="store_true")
    ap.add_argument("--swarm", action="store_true", help="run the review swarm after the gate")
    args = ap.parse_args(argv)

    src = os.path.join(OUT, "pension-v9.items.json")
    items = json.load(open(src, encoding="utf-8"))["items"]
    print(f"source : {src} ({len(items)} items)")

    records, meta = transform.build(items)
    log = meta["log"]
    print(f"items  : {meta['stats']['items']} rebuilt "
          f"({meta['stats']['mcq']} MCQ / {meta['stats']['msq']} MSQ, "
          f"{meta['stats']['calc']} calculations)")

    items_path = os.path.join(OUT, "pension-v10.items.json")
    def enc(o):
        if isinstance(o, set):
            return sorted(o)
        return str(o)

    with open(items_path, "w", encoding="utf-8") as fh:
        json.dump({"build": {k: str(v) for k, v in C.BUILD.items()},
                   "stats": meta["stats"], "items": records},
                  fh, indent=1, ensure_ascii=False, default=enc)
    print(f"wrote  : {items_path}")

    build_id = sha256(items_path)[:12]
    pdf_path = os.path.join(OUT, "pension-v10.pdf")
    t0 = time.time()
    info = render.render(pdf_path, records, log, build_id)
    print(f"pdf    : {pdf_path} ({os.path.getsize(pdf_path) / 1024:.0f} KB, "
          f"{info['pages']} pages, {time.time() - t0:.1f}s, "
          f"{info['attempts']} layout pass(es))")

    if args.no_gate:
        return 0

    gate = os.path.join(ROOT, "tools", "checks_v10.py")
    cmd = [sys.executable, gate, "--items", items_path, "--pdf", pdf_path]
    print("\n--- gate ---")
    rc = subprocess.call(cmd)
    if args.swarm:
        print("\n--- review swarm ---")
        rc = subprocess.call([sys.executable, "-m", "v10.swarm", "--strict"]) or rc
    return rc


if __name__ == "__main__":
    sys.exit(main())
