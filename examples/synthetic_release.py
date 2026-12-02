"""A synthetic data release with stand-in Module 2 outputs, for the demo and the tests.

Everything here is generated: source CSVs from ``modules.module_2.synthetic``, the real data-platform build,
and Module 2 scoring with ``StubBundle`` (a deterministic stand-in for a frozen model, so no model is fitted).
The health evidence is a consistent synthetic fixture. The release is published as ``Synthetic_demo`` and is
never a model result.

Needs the ``module2`` extra (pyarrow and scikit-learn).
"""

import hashlib
import json
from datetime import date
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

EVIDENCE = {}      # filled from the workflow's real plan (build_demo_release or a test's setUpClass)


class StubBundle:
    """Deterministic stand-in for a frozen model; scoring code itself is real.

    Its identity is the SHA-256 of the fixture bundle manifest, like a real bundle."""

    eligibility_status = "Validation_passed"

    def __init__(self, directory):
        self.directory = Path(directory)
        bundle = EVIDENCE["default"]["bundle"]
        self.manifest = {"model_version": bundle["model_version"], "feature_version": "oos_features.v1-complete",
                         "algorithm": bundle["algorithm"], "candidate_id": bundle["candidate_id"],
                         "source": dict(bundle["source"])}
        self.manifest_sha256 = EVIDENCE["default"]["bundle_sha"]

    def predict(self, frame):
        from modules.module_2.training import segment_keys
        cover = pd.to_numeric(frame["days_cover_observed"], errors="coerce").fillna(3.0).to_numpy(float)
        probability = 1 / (1 + np.exp(cover - 4))
        segments = segment_keys(frame)
        threshold = np.full(len(frame), 0.5)
        return {"raw": probability, "probability": probability, "threshold": threshold,
                "route": np.full(len(frame), "global_fallback", dtype=object), "segment": segments.to_numpy(),
                "decision": probability >= threshold}

    def eligibility(self):
        return {"status": self.eligibility_status}


def canonical(value):
    return json.dumps(value, indent=2, sort_keys=True).encode()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def group(kind, gid, tp, fp, fn, tn, auc):
    rows = tp + fp + fn + tn
    return {"group_kind": kind, "group_id": gid, "rows": rows, "positives": tp + fn, "tp": tp, "fp": fp, "fn": fn,
            "tn": tn, "alerts": tp + fp, "precision": tp / (tp + fp) if tp + fp else None,
            "recall": tp / (tp + fn) if tp + fn else None, "roc_auc": auc, "average_precision": 0.7,
            "brier": 0.05, "ece": 0.01, "meets_numeric_targets": bool(tp + fp and tp / (tp + fp) >= .75
                                                                       and tp / (tp + fn) >= .70 and auc >= .80)}


def make_evidence(plan, model_version="m2-stub-synthetic"):
    """Coherent bundle/benchmark identities for one model under the given historical plan."""
    p = plan
    source = {"dataset_hash": p["source"]["dataset_hash"], "source_build_id": p["source"]["source_build_id"],
              "plan_sha256": p["plan_sha256"]}
    results = [group("all", "all", 80, 20, 20, 880, 0.9), group("segment", '["Modern Trade","Tier 1"]', 30, 5, 10, 455, 0.92)]
    benchmark = {"version": "module2.benchmark_report.v1", "run_id": "stub-run", "plan_sha256": p["plan_sha256"],
                 "fold_candidates": {"rolling_dev_1": 2000, "rolling_dev_2": 2000}, "status": "Complete",
                 "selection": {"winner": "stub-000"},
                 "trials": [{"algorithm": "stub", "trial_id": "stub-000", "params": {"depth": 3}, "status": "Complete",
                             "fit_seconds": {"rolling_dev_1": 1.0, "rolling_dev_2": 1.5},
                             "dev1": {"results": results}, "dev2": {"results": results}},
                            {"algorithm": "stub", "trial_id": "stub-001", "params": {"depth": 9}, "status": "Timeout",
                             "fit_seconds": {}}]}
    benchmark_bytes = canonical(benchmark)
    bundle = {"model_version": model_version, "candidate_id": "stub-000", "algorithm": "stub", "params": {"depth": 3},
              "fit_seconds": 2.0, "source": source, "temporal_plan": p,
              "selection": {"benchmark_report_sha256": sha(benchmark_bytes)}}
    bundle_bytes = canonical(bundle)
    return {"plan": p, "source": source, "benchmark": benchmark, "benchmark_bytes": benchmark_bytes,
            "bundle": bundle, "bundle_bytes": bundle_bytes, "bundle_sha": sha(bundle_bytes)}


def report(kind, ev, *, passed=True, bundle_sha=None, source=None):
    from data_platform.temporal_plan import TemporalPlan
    fold = next(r for r in TemporalPlan.from_dict(ev["plan"]).development_folds() if r[0] == "rolling_validation")
    test = ev["plan"]["test"]
    window = ({"scoring_start": fold[2], "scoring_end": fold[3], "outcome_end": fold[4]} if kind == "iterative_validation"
              else {"scoring_start": test["calendar_eligible_start"], "scoring_end": test["calendar_eligible_end"],
                    "outcome_end": test["outcome_end"]})
    overall = group("all", "all", *((80, 20, 20, 880) if passed else (40, 60, 60, 840)), 0.9 if passed else 0.7)
    return {"version": "module2.evaluation_report.v2", "kind": kind, "status": "Evaluated",
            "bundle_manifest_sha256": bundle_sha or ev["bundle_sha"], **(source or ev["source"]),
            "model_version": ev["bundle"]["model_version"], "candidate_id": "stub-000", "algorithm": "stub",
            "window": window, "candidate_rows": 2000, "eligible_rows": 1000, "limitations": ["synthetic fixture"],
            "numeric_gate_passed": passed,
            "results": [overall, group("current_status", "not_oos", 50, 10, 15, 625, 0.88),
                        group("current_status", "oos", 30, 10, 5, 255, 0.9)]}


def health_package(directory, *, status="Available", eligibility="Validation_passed", synthetic=True,
                   reports=("validation",), passed=True, report_bundle=None, report_source=None, evidence=None,
                   declared_bundle=None, evaluation_source=None, mutate_rows=None):
    """Write a health package; by default fully consistent, rows derived by the shared function."""
    from data_platform.model_outputs import derive_model_health
    from modules.module_2 import publishing
    from modules.module_2.contracts import sha256_file, write_json
    ev = evidence or EVIDENCE["default"]
    directory = Path(directory)
    directory.mkdir(parents=True)
    files, evidence_map = {}, {}

    def put(role, name, data):
        (directory / name).write_bytes(data)
        files[name] = sha256_file(directory / name)
        evidence_map[role] = {"file": name, "sha256": files[name]}
    put("bundle_manifest", "bundle.json", ev["bundle_bytes"])
    put("benchmark_report", "benchmark-report.json", ev["benchmark_bytes"])
    for role in reports:
        kind = "iterative_validation" if role == "validation" else "holdout_confirmation"
        put(f"{role}_report", f"{role}-report.json",
            canonical(report(kind, ev, passed=passed, bundle_sha=report_bundle, source=report_source)))
    manifest = {"version": "module2.health_package.v1", "status": "Accepted", "synthetic": synthetic,
                "eligibility_status": eligibility, "model_outputs_status": status,
                "bundle": declared_bundle or {"manifest_sha256": ev["bundle_sha"],
                                              **{k: ev["bundle"][k] for k in ("model_version", "candidate_id", "algorithm")}},
                "evaluation_source": dict(evaluation_source or ev["source"]), "evaluation_plan": ev["plan"],
                "evidence": evidence_map, "files": files}
    try:
        frame = derive_model_health(directory, manifest)
    except ValueError:
        frame = pd.DataFrame(columns=publishing.HEALTH_COLUMNS)     # deliberately inconsistent negative fixture
    if mutate_rows is not None:
        frame = mutate_rows(frame)
    frame.to_parquet(directory / "model_health.parquet", index=False)
    files["model_health.parquet"] = sha256_file(directory / "model_health.parquet")
    write_json(directory / "manifest.json", manifest)
    return directory


def build_demo_release(root):
    """Build the synthetic demo release under ``root`` (an empty folder).

    Returns the paths the demo and the tests use: ``base`` (release without model outputs), ``model`` (the
    published Synthetic_demo release with Module 2 outputs and demo scopes), ``scope_file``, ``scope`` and
    ``stores``."""
    import duckdb
    from data_platform.artifacts import verified_artifact
    from data_platform.model_outputs import build_serving_with_model_outputs
    from data_platform.workflow import build_all
    from modules.module_2 import inputs, ranking, scoring, synthetic
    from modules.module_2.contracts import write_json
    from modules.module_2.service import demo_scope

    root = Path(root)
    synthetic.generate(root / "raw", stores_per_segment=1, skus=4)
    write_json(root / "scope0.json", {"version": "none", "assignments": []})
    build_all(date(2026, 6, 30), root / "workflow", source_dir=root / "raw", snapshot_root=root / "snapshots",
              access_policy=root / "scope0.json", rolling_evaluation=True, assume_complete_snapshot=True, threads=1,
              memory_limit="512MB")
    workflow = inputs.load_workflow(next((root / "workflow" / "runs").glob("*/run.json")))
    base = workflow["components"]["serving"]["directory"]
    EVIDENCE["default"] = make_evidence(workflow["plan"].to_dict())
    with patch.object(scoring.bundles, "load_bundle", lambda d: StubBundle(d)):
        scoring.score(workflow, root / "bundle", root / "scoring", synthetic=True)
    _, db, _ = verified_artifact(base, kind="serving")
    with duckdb.connect(str(db), read_only=True) as con:
        products = con.execute("SELECT sku_id,list_price,is_msl FROM gold.dim_products").df()
        stores = con.execute("SELECT store_id FROM gold.dim_stores").df()
    ranking.rank(root / "scoring", products, stores, root / "ranking")
    health_package(root / "health")
    store_ids = sorted(stores["store_id"])
    scope = demo_scope(store_ids)
    scope["assignments"] += [{"principal_id": "demo:partial-manager", "store_id": s, "role": "manager"}
                             for s in store_ids[:3]]
    write_json(root / "scope.json", scope)
    published = build_serving_with_model_outputs(
        base, root / "scoring", root / "ranking", root / "candidate", health_package_dir=root / "health",
        access_policy=root / "scope.json", publish=True, publication_kind="Synthetic_demo")
    return {"root": root, "base": base, "model": published["directory"], "scope_file": root / "scope.json",
            "scope": scope, "stores": store_ids}
