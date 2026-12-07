"""Locate recorded mapper outputs for each case.

Default layout (what ``asago-mt run`` writes)::

    <runs>/<case_id>/<run_name>/risk-extraction.json
    <runs>/<case_id>/<run_name>/run.json       # optional run record, see runner.py

Any other layout, such as an existing set of outputs from an earlier
experiment, can be replayed through an index file::

    # runs-index.yaml — paths are relative to this file
    guy-nhs-en: [old/en/run1, old/en/run2]
    guy-nhs-de: [old/de/run1/risk-extraction.json, ...]
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from asago_mt.adapters.policy_mapper import RunTrace, load_trace

TRACE_NAME = "risk-extraction.json"
RECORD_NAME = "run.json"
LOG_NAME = "mapper.log"


@dataclass
class RunSet:
    runs: dict[str, list[RunTrace]]
    missing_cases: list[str] = field(default_factory=list)
    unknown_dirs: list[str] = field(default_factory=list)


def _resolve(p: Path) -> Path:
    return p / TRACE_NAME if p.is_dir() else p


def _load(path: Path, case_id: str, run_id: str) -> RunTrace:
    trace = load_trace(path, case_id=case_id, run_id=run_id)
    rec = path.parent / RECORD_NAME
    if rec.is_file():
        try:
            trace.record = json.loads(rec.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            pass
    if "indexed_risks" not in trace.record:  # runs recorded before the runner saved it
        n = indexed_risks_from_log(path.parent / LOG_NAME)
        if n is not None:
            trace.record["indexed_risks"] = n
    return trace


_INDEX_LINE = re.compile(r"index built: (\d+) risks")
_COLLAPSE_LINE = re.compile(r"Collapsed (\d+) variant risks into (\d+) parent groups")


def indexed_risks_from_log(log: Path) -> int | None:
    """Number of risk IDs the mapper could output, from its log (the trace does not record it).

    The index collapses variant risks (``parent---variant``) into parent groups, and the final
    list expands them again, so the output universe is index entries - groups + variants.
    """
    try:
        text = log.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None
    found = _INDEX_LINE.findall(text)
    if not found:
        return None
    n = int(found[-1])
    collapsed = _COLLAPSE_LINE.findall(text)
    if collapsed:
        variants, groups = map(int, collapsed[-1])
        n += variants - groups
    return n


def load_runs(runs_dir: Path, case_ids: list[str], index: Path | None = None) -> RunSet:
    runs: dict[str, list[RunTrace]] = {}
    unknown: list[str] = []
    if index is not None:
        mapping = yaml.safe_load(index.read_text(encoding="utf-8")) or {}
        base = index.parent
        unknown = sorted(k for k in mapping if k not in case_ids)
        for cid in case_ids:
            paths = [_resolve(base / p) for p in mapping.get(cid) or []]
            runs[cid] = [_load(p, cid, f"{cid}#{i + 1}") for i, p in enumerate(paths) if p.is_file()]
            missing = [str(p) for p in paths if not p.is_file()]
            if missing:
                raise FileNotFoundError(f"{cid}: trace files not found: {missing}")
    else:
        if runs_dir.is_dir():
            unknown = sorted(p.name for p in runs_dir.iterdir() if p.is_dir() and p.name not in case_ids)
        for cid in case_ids:
            case_dir = runs_dir / cid
            traces = sorted(case_dir.rglob(TRACE_NAME)) if case_dir.is_dir() else []
            runs[cid] = [
                _load(p, cid, f"{cid}#{p.parent.relative_to(case_dir).as_posix() if p.parent != case_dir else '1'}")
                for p in traces
            ]
    missing_cases = [c for c in case_ids if not runs.get(c)]
    return RunSet(runs={c: r for c, r in runs.items() if r}, missing_cases=missing_cases, unknown_dirs=unknown)
