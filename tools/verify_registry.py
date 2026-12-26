#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""petro-registry 数据口径校验（零依赖，本地与 CI 通用）。

校验 data/repos.csv ↔ data/summary.json ↔ evidence/anchors.json：
行数、仓库名去重、四态状态分布、tier 分组、live_count、锚点覆盖。
任一不符即以非零码退出。

用法：python3 tools/verify_registry.py
"""
import collections
import csv
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COLUMNS = ["name", "tier", "kind", "axis", "purpose", "state", "n_files", "n_commits",
           "n_prs", "n_issues", "size_kb", "stars", "forks", "language", "created_at",
           "pushed_at", "readme_size", "out_links", "in_links", "evidence"]
STATES = ["proposed", "building", "active", "archived"]
TIERS = ["0", "1", "2"]
EV_LEVELS = ["infrastructure", "unregistered", "internally_consistent",
             "numerically_reproduced", "externally_validated", "pilot_demonstrated"]

errors = []


def check(cond, msg):
    if not cond:
        errors.append(msg)


def load_json(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return json.load(f)


def main():
    with open(os.path.join(ROOT, "data", "repos.csv"), encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    check(bool(rows), "data/repos.csv 为空")
    if rows:
        missing = [c for c in COLUMNS if c not in rows[0]]
        check(not missing, "data/repos.csv 缺列：%s" % missing)

    names = [r["name"] for r in rows]
    dup = sorted(n for n, c in collections.Counter(names).items() if c > 1)
    check(not dup, "data/repos.csv 仓库名重复：%s" % dup)
    check(all(n.strip() for n in names), "data/repos.csv 存在空仓库名")
    bad_tier = sorted(set(r["tier"] for r in rows) - set(TIERS))
    check(not bad_tier, "tier 越界：%s" % bad_tier)
    bad_state = sorted(set(r["state"] for r in rows) - set(STATES))
    check(not bad_state, "state 越界：%s" % bad_state)
    bad_ev = sorted(set(r["evidence"] for r in rows) - set(EV_LEVELS))
    check(not bad_ev, "evidence 越界：%s" % bad_ev)

    summary = load_json("data/summary.json")
    srepos = summary.get("repos", [])
    check(len(srepos) == len(rows),
          "summary.json repos 行数 %d ≠ repos.csv %d" % (len(srepos), len(rows)))
    check(summary.get("live_count") == len(rows),
          "summary.json live_count %r ≠ repos.csv 行数 %d" % (summary.get("live_count"), len(rows)))
    by_name = {r["name"]: r for r in rows}
    for s in srepos:
        r = by_name.get(s.get("name"))
        if r is None:
            errors.append("summary.json 含 repos.csv 中不存在的仓：%s" % s.get("name"))
            continue
        for k in ("tier", "kind", "purpose", "state"):
            check(s.get(k) == r[k],
                  "summary.json %s.%s=%r ≠ repos.csv %r" % (s["name"], k, s.get(k), r[k]))

    anchors = load_json("evidence/anchors.json").get("anchors", [])
    anames = [a.get("repo") for a in anchors]
    adup = sorted(n for n, c in collections.Counter(anames).items() if c > 1)
    check(not adup, "evidence/anchors.json 锚点重复：%s" % adup)
    extra_anchor = sorted(set(anames) - set(names))
    check(not extra_anchor, "evidence/anchors.json 含 repos.csv 之外的仓：%s" % extra_anchor)

    if errors:
        for e in errors:
            print("FAIL: %s" % e, file=sys.stderr)
        return 1

    dist = collections.Counter(r["state"] for r in rows)
    tiers = collections.Counter(r["tier"] for r in rows)
    print(json.dumps({"rows": len(rows),
                      "by_state": {s: dist.get(s, 0) for s in STATES},
                      "by_tier": {t: tiers.get(t, 0) for t in TIERS},
                      "anchors": len(anchors)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
