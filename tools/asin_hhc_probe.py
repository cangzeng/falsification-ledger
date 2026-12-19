#!/usr/bin/env python3
"""Probe for the ASIN-HHC QUEST-004 external evidence assertion.

It turns the frozen 2026-12-13 evidence package (judgment-factory case
ASIN-HHC-QUEST-004-2026-12-13) into a reusable, self-checking observer:

  * input: a snapshot directory containing ledger.json and optionally
    ledger_head.json, payout_mandates.json, quests.json;
  * self-check: seq continuity, prev_hash linkage, modern (seq >= 16) v1
    canon hash recomputation, and head == last entry if ledger_head.json exists;
  * metrics:
      asin_hhc_footprint_count = tx_hits + escrow_paid_hits + mandate_hits
      asin_hhc_head_seq        = last verified sequence number
    where tx_hits counts entries containing the first 8 hex digits of the
    declared settlement tx (b366ea01), escrow_paid_hits counts hhc_escrow_paid
    entries naming escrow esc_3cb1d1e003e8, and mandate_hits counts anchored
    real mandates[] entries naming QUEST-004 or that escrow.

Usage:
    python tools/asin_hhc_probe.py --from <snapshot_dir> [--json]
    python tools/asin_hhc_probe.py --fetch <new_dir> [--json]

Offline `--from` is deterministic; `--fetch` only downloads the public JSON
endpoints and writes a MANIFEST.txt in the new directory.  A failed self-check
prints INVALID and exits 2: no metric is emitted from a broken snapshot.
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request

BASE = "https://asin-hhc.org"
TX = "0xb366ea011651c4093f605edbfb8e1feb36866a7ac5705d50b7972d4fb14fac3e"
TX_PREFIX_8HEX = "b366ea01"
ESCROW_ID = "esc_3cb1d1e003e8"
ENDPOINTS = {
    "/ledger/head": "ledger_head.json",
    "/ledger": "ledger.json",
    "/quests.json": "quests.json",
    "/payout/mandates": "payout_mandates.json",
}


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def _download(url):
    """Use system curl when present (same transport as the 12-13 evidence pull),
    otherwise stdlib urllib."""
    curl = shutil.which("curl") or shutil.which("curl.exe")
    if curl:
        r = subprocess.run([curl, "-fsSL", "--max-time", "60", url],
                           capture_output=True)
        if r.returncode != 0:
            raise RuntimeError("curl failed for %s: %s" % (url, r.stderr.decode("utf-8", "replace")[:200]))
        return r.stdout
    req = urllib.request.Request(url, headers={"User-Agent": "asin-hhc-probe/1"})
    with urllib.request.urlopen(req, timeout=40) as resp:
        return resp.read()


def fetch_snapshot(dest):
    os.makedirs(dest, exist_ok=True)
    lines = ["# fetched by tools/asin_hhc_probe.py at %s"
             % time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), ""]
    for path, name in ENDPOINTS.items():
        try:
            b = _download(BASE + path)
        except Exception as exc:
            if name == "payout_mandates.json":
                print("WARN optional endpoint %s unavailable: %s" % (path, exc))
                continue
            raise
        with open(os.path.join(dest, name), "wb") as f:
            f.write(b)
        lines.append("%s  %s" % (sha256_bytes(b), name))
    with open(os.path.join(dest, "MANIFEST.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")


def canon_hash(e):
    s = json.dumps({"ts": e["ts"], "actor": e["actor"], "kind": e["kind"],
                    "payload": e["payload"], "prev_hash": e["prev_hash"]},
                   sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(s.encode("ascii")).hexdigest()


def verify_snapshot(d):
    led = json.load(open(os.path.join(d, "ledger.json"), encoding="utf-8"))
    entries = led["entries"] if isinstance(led, dict) and "entries" in led else led
    if not isinstance(entries, list) or not entries:
        return None, "ledger entries missing or empty"
    if len(entries) != len({e.get("seq") for e in entries}):
        return None, "duplicate seq"
    modern_ok = 0
    legacy_v0 = 0
    for i, e in enumerate(entries):
        if e.get("seq") != i + 1:
            return None, "seq discontinuity at index %d" % i
        if i > 0 and e.get("prev_hash") != entries[i - 1].get("hash"):
            return None, "prev_hash linkage break at seq %s" % e.get("seq")
        seq = e["seq"]
        if seq <= 15:
            legacy_v0 += 1
            continue
        if e.get("hash") != canon_hash(e):
            return None, "modern canon hash mismatch at seq %s" % seq
        modern_ok += 1
    head_file = os.path.join(d, "ledger_head.json")
    if os.path.exists(head_file):
        head = json.load(open(head_file, encoding="utf-8"))
        if head.get("head_seq") != entries[-1]["seq"]:
            return None, "head_seq %r != last entry seq %r" % (head.get("head_seq"), entries[-1]["seq"])
        if head.get("entry_count") not in (None, len(entries)):
            return None, "entry_count %r != len(entries) %d" % (head.get("entry_count"), len(entries))
        if head.get("head_hash") != entries[-1].get("hash"):
            return None, "head_hash != last entry hash"
    info = {"head_seq": entries[-1]["seq"], "entries": len(entries),
            "modern_hash_ok": modern_ok, "legacy_v0": legacy_v0}
    return (entries, info), None


def footprint(entries, d):
    tx_hits, paid_hits, mandate_hits = [], [], []
    for e in entries:
        blob = json.dumps(e, ensure_ascii=False, sort_keys=True).lower()
        if TX_PREFIX_8HEX in blob:
            tx_hits.append(e.get("seq"))
        if e.get("kind") == "hhc_escrow_paid":
            payload = json.dumps(e.get("payload", ""), ensure_ascii=False).lower()
            if ESCROW_ID in payload or TX.lower() in payload or TX_PREFIX_8HEX in payload:
                paid_hits.append(e.get("seq"))
    mf = os.path.join(d, "payout_mandates.json")
    if os.path.exists(mf):
        md = json.load(open(mf, encoding="utf-8"))
        for m in md.get("mandates") or []:
            if m.get("anchored_at") and m.get("anchor_ledger_seq"):
                blob = json.dumps(m, ensure_ascii=False).lower()
                if ESCROW_ID in blob or "quest-004" in blob or "quest_004" in blob:
                    mandate_hits.append(m.get("binding_hash") or "anchored")
    return {"tx_hits": tx_hits, "escrow_paid_hits": paid_hits,
            "mandate_hits": mandate_hits,
            "footprint_count": len(tx_hits) + len(paid_hits) + len(mandate_hits)}


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--from", dest="src", help="existing snapshot directory")
    g.add_argument("--fetch", dest="dst", help="fetch fresh snapshot into this new directory")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if a.dst:
        fetch_snapshot(a.dst)
        d = a.dst
    else:
        d = a.src
    res, err = verify_snapshot(d)
    if err:
        print("INVALID " + err)
        return 2
    entries, info = res
    fp = footprint(entries, d)
    out = {"snapshot": os.path.abspath(d), **info, **fp}
    if a.json:
        print(json.dumps(out, ensure_ascii=False, sort_keys=True))
    else:
        print("SNAPSHOT head_seq=%(head_seq)d entries=%(entries)d modern_hash_ok=%(modern_hash_ok)d "
              "legacy_v0=%(legacy_v0)d tx_hits=%(footprint_count_tx)d escrow_paid_hits=%(footprint_count_paid)d "
              "mandate_hits=%(mandate_hits_n)d footprint_count=%(footprint_count)d"
              % {"head_seq": info["head_seq"], "entries": info["entries"],
                 "modern_hash_ok": info["modern_hash_ok"], "legacy_v0": info["legacy_v0"],
                 "footprint_count_tx": len(fp["tx_hits"]),
                 "footprint_count_paid": len(fp["escrow_paid_hits"]),
                 "mandate_hits_n": len(fp["mandate_hits"]),
                 "footprint_count": fp["footprint_count"]})
        print("METRICS asin_hhc_footprint_count=%(footprint_count)d asin_hhc_head_seq=%(head_seq)d"
              % {"footprint_count": fp["footprint_count"], "head_seq": info["head_seq"]})
    return 0


if __name__ == "__main__":
    sys.exit(main())