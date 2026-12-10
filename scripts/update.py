#!/usr/bin/env python3
"""Mirror upstream filter lists, validate them, and write manifest.json.

Exit 0 with no file changes when nothing changed upstream; exit 1 when a list
fails validation, so the previous release stays live.
"""
import hashlib
import json
import os
import sys
import time
import urllib.request
from datetime import datetime, timezone

REPO = "Lumuro/xprivate-filters"
SCHEMA = 1
# A list that shrinks or grows this much at once is far more likely broken
# upstream than genuinely changed.
MIN_KEEP_RATIO = 0.5
MAX_GROWTH_RATIO = 2.0

LISTS = [
    {"id": "2", "type": "ads", "name": "AdGuard Base filter",
     "upstream": "https://filters.adtidy.org/ios/filters/2_optimized.txt", "license": "GPL-3.0"},
    {"id": "11", "type": "ads", "name": "AdGuard Mobile Ads filter",
     "upstream": "https://filters.adtidy.org/ios/filters/11_optimized.txt", "license": "GPL-3.0"},
    {"id": "255", "type": "security", "name": "Phishing URL Blocklist",
     "upstream": "https://filters.adtidy.org/ios/filters/255_optimized.txt", "license": "CC-BY-SA-4.0"},
    {"id": "10004", "type": "adult", "name": "oisd nsfw_small",
     "upstream": "https://raw.githubusercontent.com/sjhgvr/oisd/main/abp_nsfw_small.txt", "license": "GPL-3.0"},
]


def fetch(url: str) -> bytes:
    last = None
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "xprivate-filters-mirror"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"fetch failed: {url}: {last}")


def rule_count(text: str) -> int:
    return sum(1 for line in text.splitlines() if line.strip() and not line.startswith("!"))


def blanket_rule(line: str) -> bool:
    """A rule matching every URL on every site, e.g. `||*^` or `@@*$document`:
    one of these would block, or unblock, the whole web for every user."""
    rule = line.strip()
    if not rule or rule.startswith("!"):
        return False
    pattern, _, options = rule.partition("$")
    if "#" in pattern:  # cosmetic rule
        return False
    if pattern.startswith("@@"):
        pattern = pattern[2:]
    return pattern.strip("|*^.") == "" and "domain=" not in options


def validate(item: dict, text: str, previous: dict | None) -> int:
    head = text[:4000]
    if "! Title" not in head:
        raise ValueError(f"{item['id']}: no '! Title' header")
    count = rule_count(text)
    if count == 0:
        raise ValueError(f"{item['id']}: no rules")
    if previous and count < previous["entries"] * MIN_KEEP_RATIO:
        raise ValueError(f"{item['id']}: {count} rules, was {previous['entries']}")
    if previous and count > previous["entries"] * MAX_GROWTH_RATIO:
        raise ValueError(f"{item['id']}: {count} rules, was {previous['entries']}")
    blanket = [l.strip() for l in text.splitlines() if blanket_rule(l)]
    if blanket:
        raise ValueError(f"{item['id']}: blanket rules {blanket[:3]}")
    return count


def main() -> int:
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    manifest_path = os.path.join(root, "manifest.json")
    old = {}
    if os.path.exists(manifest_path):
        with open(manifest_path) as f:
            old = {l["id"]: l for l in json.load(f)["lists"]}

    fetched = []
    for item in LISTS:
        data = fetch(item["upstream"])
        text = data.decode("utf-8")
        count = validate(item, text, old.get(item["id"]))
        fetched.append((item, data, count, hashlib.sha256(data).hexdigest()))

    if old and all(old.get(i["id"], {}).get("sha256") == sha for i, _, _, sha in fetched):
        print("unchanged")
        return 0

    version = int(datetime.now(timezone.utc).strftime("%Y%m%d%H%M"))
    lists = []
    for item, data, count, sha in fetched:
        path = f"lists/{item['id']}.txt"
        with open(os.path.join(root, path), "wb") as f:
            f.write(data)
        lists.append({
            "id": item["id"],
            "type": item["type"],
            "name": item["name"],
            "url": f"https://cdn.jsdelivr.net/gh/{REPO}@v{version}/{path}",
            "sha256": sha,
            "size": len(data),
            "entries": count,
            "license": item["license"],
        })
    with open(manifest_path, "w") as f:
        json.dump({"schema": SCHEMA, "version": version, "lists": lists}, f, indent=2)
        f.write("\n")
    print(f"version {version}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:  # noqa: BLE001
        print(f"error: {e}", file=sys.stderr)
        sys.exit(1)
