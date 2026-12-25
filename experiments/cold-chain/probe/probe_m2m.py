"""Local, synthetic M2M sensitivity experiment. No network, devices or payments.

Usage with a trusted ztes-team/ztes-minimal checkout
    python -I -B probe_m2m.py PATH_TO_CHECKOUT records.json.gz > results.json

Only the in-memory substrate and the structural-memoization fixture are used.
The extended system is a separate set of recorded specifications, not a patch.
"""
import gzip
import json
import sys
from copy import deepcopy
from itertools import permutations
from pathlib import Path

REVISION = "bc3c7a92cf46315dbb220aa35871d68843e842f5"
if len(sys.argv) not in (2, 3):
    raise SystemExit("Usage: python -I -B probe_m2m.py PATH_TO_ZTES_MINIMAL [new-records.json.gz]")
root = Path(sys.argv[1]).resolve(strict=True)
example = root / "examples" / "computability" / "structural-memoization"
if not (example / "case_model.py").is_file() or not (root / "ztes" / "__init__.py").is_file():
    raise SystemExit("Expected a ztes-minimal checkout with the structural-memoization example")
sys.path[:0] = [str(root), str(example)]

from case_model import fixture_inputs
from runtime import admitted, initial_specifications, new_executor, require
from ztes.service import AbstractionService
from ztes.substrate import ADMITTED, FALSE, NOT_YET, MemoryStore, Z0, events
from ztes.substrate.replay import verify

# A finite window for the repository's synthetic case B. Values and the threshold
# are test data, not a recommendation for a particular shipment.
values = {1: 6, 2: 12, 3: 7}
orders = tuple(permutations(values))


def sample(seq, value=None):
    return {"case": "B", "lot": "lot/B", "window": 1, "sensor": "device/B",
            "seq": seq, "value": values[seq] if value is None else value}


def extended_executor():
    """One fixed case, one device, one window, three declared sequence numbers."""
    pairs = deepcopy(initial_specifications())
    sample_type = {"record": {"case": "text", "lot": "text", "window": "integer",
                              "sensor": "text", "seq": "integer", "value": "integer"}}
    source = {"from": "sample", "select": "all", "type": "json"}
    criterion = {
        "abstraction": "sample", "version": 1, "role": "criterion", "total": True,
        "returns": "boolean", "inputs": {"context": {"seen": source},
            "candidate": {"name": "w", "type": sample_type}},
        "body": {"result":
            "w['case'] == 'B' and w['lot'] == 'lot/B' and w['sensor'] == 'device/B' "
            "and w['window'] == 1 and w['seq'] in [1,2,3] "
            "and all(s['seq'] != w['seq'] for s in seen)"}
    }
    ontology = {
        "abstraction": "sample", "version": 1, "role": "ontology", "partial": True,
        "inputs": {"context": {}}, "returns": sample_type, "boundary": True,
        "criterion": events.addr(criterion)
    }
    pairs.append((criterion, ontology))
    # Keep the existing single-evidence interface. The gateway proposes a
    # maximum. The additional criterion verifies completeness and checks the
    # maximum by upper bound and membership, independently of the gateway.
    for tau, omega in pairs:
        if tau["abstraction"] == "evidence":
            tau["inputs"]["context"]["samples"] = source
            tau["body"]["result"] = "(" + tau["body"]["result"] + ") and (" + (
                "w['kind'] != 'temperature' or (w['case'] == 'B' and w['lot'] == 'lot/B' "
                "and w['sensor'] == 'device/B' and w['issuer'] == 'logger' "
                "and w['finding'] == 'measured' and sorted(s['seq'] for s in samples) == [1,2,3] "
                "and all(s['value'] <= w['value'] for s in samples) "
                "and any(s['value'] == w['value'] for s in samples))") + ")"
            omega["criterion"] = events.addr(tau)
    store = MemoryStore()
    z = Z0(store, {t["abstraction"]: AbstractionService(store, t["abstraction"]) for t, _ in pairs})
    for t, _ in pairs:
        require(z.admit_criterion(t) == ADMITTED, t["abstraction"])
    for _, o in pairs:
        require(z.admit_ontology(o) == ADMITTED, o["abstraction"])
    return z


def trial(mode, order=(1, 2, 3), *, excluded=False, delayed=False, proposed=None, controls=False,
          readings=None):
    data = readings if readings is not None else values
    extended = mode == "checked_window"
    z = extended_executor() if extended else new_executor()
    attempts = []

    def call(label, role, payload=None, expected=None):
        before = len(z.prefix())
        status, candidate = z.execute(role, payload)
        delta = len(z.prefix()) - before
        require(delta == int(status == ADMITTED), (label, status, delta))
        if expected is not None:
            require(status == expected, (label, status, expected))
        attempts.append({"step": label, "outcome": status, "prefix_length": before, "appended": delta})
        return status, candidate

    for name, item in fixture_inputs("B", excluded=excluded):
        if item.get("kind") == "temperature":
            evidence = item
        elif item.get("kind") == "calibration" and delayed:
            calibration = item
        else:
            admitted(z, name, item)
    admitted(z, "base")
    if mode == "direct":
        # Deliberate mismatch: repeated use of a single business evidence slot.
        for i, k in enumerate(order):
            call(f"reading {k}", "evidence", dict(evidence, value=data[k]),
                 ADMITTED if i == 0 else FALSE)
    else:
        if extended:
            for i, k in enumerate(order):
                call(f"reading {k}", "sample", sample(k, data[k]), ADMITTED)
                if controls and i == 0:
                    call("same packet again", "sample", sample(k, data[k]), FALSE)
                    call("device outside fixture", "sample", dict(sample(order[1], data[order[1]]), sensor="other"), FALSE)
                    call("premature maximum", "evidence", dict(evidence, value=data[k]), FALSE)
                    call("incomplete window", "cold_chain", expected=NOT_YET)
        summary = max(data[k] for k in order) if proposed is None else proposed
        call("gateway maximum", "evidence", dict(evidence, value=summary),
             FALSE if extended and proposed is not None and proposed != max(data.values()) else ADMITTED)

    if delayed:
        call("before calibration", "cold_chain", expected=NOT_YET)
        call("late calibration", "evidence", calibration, ADMITTED)
    diagnosis, _ = call("diagnose", "cold_chain")
    payment = None
    if diagnosis == ADMITTED:
        admitted(z, "snapshot")
        admitted(z, "plan")
        settlement, payment = call("settle", "settle", expected=FALSE if excluded else ADMITTED)
        if not excluded:
            require((payment["primary"], payment["supplemental"], payment["credit"]) == (45, 20, 65),
                    "unexpected synthetic settlement")
            call("settle again", "settle", expected=NOT_YET)
    else:
        require(diagnosis == NOT_YET, "unexpected diagnosis status")
        settlement = "not invoked"
    record = list(z.prefix())
    problems = verify(record)
    require(not problems, str(problems[:1]))
    posted = [e for e in record if e["coord"].get("kind") == "exec"
              and e["coord"].get("abstraction") == "settle"]
    require(len(posted) == int(settlement == ADMITTED), "incorrect number of credits")
    return {"record": record, "mode": mode, "order": list(order), "temperatures_in_arrival_order": [data[k] for k in order],
            "reported_maximum": summary if mode != "direct" else None,
            "invocation_log": attempts, "diagnosis": diagnosis, "settlement": settlement,
            "posted_units": sum(e["payload"]["credit"] for e in posted),
            "settlement_candidate": payment, "admitted_record_length": len(record),
            "tip": events.link(record), "replay_errors": len(problems)}


def run():
    runs = {}
    counts = {}
    for mode in ("direct", "gateway_only", "checked_window"):
        series = [trial(mode, order) for order in orders]
        runs[mode] = series
        counts[mode] = {"settled": sum(s["settlement"] == ADMITTED for s in series),
                        "waiting_for_diagnosis": sum(s["diagnosis"] == NOT_YET for s in series),
                        "replay_ok": sum(s["replay_errors"] == 0 for s in series)}
    require([counts[m]["settled"] for m in runs] == [2, 6, 6], "unexpected permutation result")
    extra = {
        "duplicate_and_delay": trial("checked_window", controls=True, delayed=True),
        "excluded": trial("checked_window", excluded=True),
        "unverified_low_summary": trial("gateway_only", proposed=7),
        "checked_low_summary": trial("checked_window", proposed=7),
        "checked_high_summary": trial("checked_window", proposed=14),
        # Hold the separate quality finding fixed to isolate the effect of an
        # erroneous aggregate. The local readings below never exceed eight.
        "nominal_correct": trial("checked_window", readings={1: 6, 2: 7, 3: 7}),
        "nominal_wrong_unchecked": trial("gateway_only", readings={1: 6, 2: 7, 3: 7}, proposed=12),
        "nominal_wrong_checked": trial("checked_window", readings={1: 6, 2: 7, 3: 7}, proposed=12),
    }
    require(extra["excluded"]["settlement_candidate"] == runs["checked_window"][0]["settlement_candidate"]
            and extra["excluded"]["settlement"] == FALSE, "insurance conditions not distinguished")
    require(extra["duplicate_and_delay"]["posted_units"] == 65, "missing single credit")
    for key in ("unverified_low_summary", "checked_low_summary", "checked_high_summary"):
        require(extra[key]["diagnosis"] == NOT_YET, key)
    require(extra["checked_high_summary"]["tip"] == extra["checked_low_summary"]["tip"],
            "rejections should not change the admitted prefix")
    require(extra["nominal_correct"]["posted_units"] == 0
            and extra["nominal_wrong_unchecked"]["posted_units"] == 65
            and extra["nominal_wrong_checked"]["posted_units"] == 0,
            "inconsistent quality control failed")
    require(extra["nominal_wrong_unchecked"]["tip"] == runs["gateway_only"][0]["tip"],
            "gateway-only records should be identical with identical evidence")
    require(all(r["settlement_candidate"] == runs["checked_window"][0]["settlement_candidate"]
                for r in runs["gateway_only"] + runs["checked_window"]), "different allocations")
    require(extra["nominal_wrong_unchecked"]["record"] == runs["gateway_only"][0]["record"],
            "gateway-only evidence differs")
    require(extra["checked_low_summary"]["record"] == extra["checked_high_summary"]["record"],
            "unexpected differences after rejection")
    records = {}
    for mode, series in runs.items():
        for row in series:
            key = mode + "_" + "".join(map(str,row["order"]))
            row["record_id"] = key
            records[key] = row.pop("record")
    for key, row in extra.items():
        row["record_id"] = key
        records[key] = row.pop("record")
    if len(sys.argv) == 3:
        with Path(sys.argv[2]).open("xb") as f:
            f.write(gzip.compress(json.dumps(records, ensure_ascii=False).encode(), mtime=0))
    return {"reference_revision": REVISION, "sample_values_by_seq": values,
            "scope": "Synthetic in-memory ZTES fixture B. No blockchain, live devices or transfers.",
            "counts": counts, "permutations": runs, "additional_cases": extra}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, ensure_ascii=False))
