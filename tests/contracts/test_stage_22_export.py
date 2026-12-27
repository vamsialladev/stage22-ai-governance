"""What other projects may rely on. Each small reader uses only the fields it needs."""

from __future__ import annotations

import json

import pytest
from jsonschema import Draft202012Validator

from meridian import paths
from meridian.core import exports
from meridian.stages import s22_export, s22_inputs
from meridian.stages.s22_config import check_claims


def load(run, name):
    return json.loads((run[1] / "exports" / "stage-22" / f"{name}.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("name", (*s22_export.RECORDS, "manifest"))
def test_stage22_export_schema(demo22_run, name):
    file = paths.CONTRACTS / f"stage-22-{name.replace('_', '-')}.schema.json"
    schema = json.loads(file.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    errors = [f"{list(e.path)}: {e.message}" for e in Draft202012Validator(schema).iter_errors(load(demo22_run, name))]
    assert not errors, errors[:3]
    if name != "manifest":
        check_claims(json.dumps(load(demo22_run, name)))


def test_the_export_reads_back_with_every_checksum(demo22_run):
    folder = demo22_run[1] / "exports" / "stage-22"
    got = exports.read(22, folder=folder)
    assert got["problems"] == [] and set(got["records"]) == set(s22_export.RECORDS)
    manifest = load(demo22_run, "manifest")
    assert manifest["fixture_inputs"] == [] and [i["stage"] for i in manifest["inputs"]] == [23, 24, 28, 29]


def test_stage29_finds_the_versions_it_must_judge(demo22_run):
    """Its verdict has to name the subject, the version and the build hash given here."""
    rows = load(demo22_run, "release_candidates")["records"]
    assert [r["version"] for r in rows] == ["1.1.0", "1.2.0"]
    assert all(len(r["artifact_hash"]) == 64 and r["test_runs"] for r in rows)
    verdicts = {(v["subject"], v["version"], v["artifact_hash"]) for v in s22_inputs.verdicts()["records"]}
    assert {(r["subject"], r["version"], r["artifact_hash"]) for r in rows} == verdicts


def test_stage30_sees_owners_status_and_open_issues(demo22_run):
    states = {r["version"]: r for r in load(demo22_run, "review_status")["records"]}
    assert states["1.1.0"]["state"] == "released" and states["1.1.0"]["approval_counts"]
    assert states["1.2.0"]["state"] == "refused" and not states["1.2.0"]["approval_counts"]
    assert all(a["owner"] for a in load(demo22_run, "inventory")["records"])
    assert {i["status"] for i in load(demo22_run, "issues")["records"]} == {"resolved"}


def test_every_decision_leads_to_current_evidence(demo22_run):
    have = {e["evidence_id"] for e in load(demo22_run, "evidence")["records"]}
    ds = load(demo22_run, "decisions")["records"]
    assert len(ds) == 3 and all(set(d["evidence_ids"]) <= have and d["dissent"] and d["rollback_trigger"] for d in ds)
