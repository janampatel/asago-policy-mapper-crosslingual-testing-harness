"""Property oracle for the meaning-changing relations: superset, subset, changes.

Notation: S = the source version's runs, F = the follow-up version's runs; the
relation is stated from the follow-up's side (``superset``: M(F) ⊇ M(S)).

**Containment** (superset, subset). Let X be the side that should be contained
and Y the side that should contain it. Retention

    R(X → Y) = Σ |x ∩ y| / Σ |x|   over every (x in X, y in Y) run pair

is compared with how well X's own reruns retain each other, R_rerun(X), over
ordered pairs of distinct runs of X. The property requires
``R_rerun(X) - R(X → Y) <= ε_c`` and is decided like invariance (bootstrap
interval over runs, non-inferiority, exact for identical reruns).

**Expected effect** (sensitivity). For each expected risk (or catalogue group,
present when any of its risks is), the presence rates p_S and p_F give
d = p_F - p_S for an expected appearance and d = p_S - p_F for an expected
disappearance. With Newcombe's interval [L, U] for d and minimum effect δ:
PASS if L >= δ, FAIL if U < δ, else INCONCLUSIVE (exact when reruns are
identical; INCONCLUSIVE below ``min_runs``). An item whose source rate leaves no
room for the effect (an expected appearance already listed in more than 1 - δ
of the source runs, or an expected disappearance listed in fewer than δ of them)
is *not testable* and reported as such. The effect check needs ``all`` testable
items to pass, or ``any`` one, and is INCONCLUSIVE when none is testable.

**Changes**: the expected effect must hold, and outside the expected scope the
outputs must stay invariant (``jaccard_drop`` on the risks outside the scope),
so that unrelated differences do not count as the expected change.

Without a declared expected effect, superset and subset are checked for
containment only and the result says that sensitivity was not checked: a mapper
that always returns the same risks would satisfy containment.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from itertools import permutations
from typing import Any

from asago_mt.metrics import EmptyPolicy
from asago_mt.properties.oracle import Check, combine, decide_invariant, evaluate_invariant
from asago_mt.properties.spec import PropertySpec, Verdict
from asago_mt.schema import ExpectedEffect
from asago_mt.stats import Interval, bootstrap_ci, newcombe_difference

GroupMembers = Callable[[str], frozenset[str]]


def _no_groups(group: str) -> frozenset[str]:
    return frozenset()


@dataclass
class Containment:
    """Retention of X's risks in Y's runs, against X's own rerun retention."""

    x: list[frozenset[str]]
    y: list[frozenset[str]]

    def rerun(self, idx: Sequence[Sequence[int]]) -> float | None:
        ix = list(idx[0])
        kept = total = 0
        for i, j in permutations(range(len(ix)), 2):
            if ix[i] == ix[j]:
                continue
            a, b = self.x[ix[i]], self.x[ix[j]]
            kept += len(a & b)
            total += len(a)
        return kept / total if total else None

    def cross(self, idx: Sequence[Sequence[int]]) -> float | None:
        kept = total = 0
        for i in idx[0]:
            for j in idx[1]:
                kept += len(self.x[i] & self.y[j])
                total += len(self.x[i])
        return kept / total if total else None

    def drop(self, idx: Sequence[Sequence[int]]) -> float | None:
        r, c = self.rerun(idx), self.cross(idx)
        return None if r is None or c is None else r - c


def _deterministic(groups: Sequence[Sequence[frozenset[str]]], min_runs: int) -> bool:
    return all(len(g) >= min_runs and len(set(g)) == 1 for g in groups)


def containment_check(
    spec: PropertySpec, contained: Sequence[frozenset[str]], container: Sequence[frozenset[str]], label: str
) -> tuple[Check, dict[str, Interval]]:
    st, eps = spec.statistics, spec.tolerance.containment_drop
    c = Containment(list(contained), list(container))
    sizes = (len(c.x), len(c.y))

    def ci(f: Callable[[Sequence[Sequence[int]]], float | None]) -> Interval:
        return bootstrap_ci(sizes, f, confidence=st.confidence_level, n_resamples=st.bootstrap_resamples, seed=st.seed)

    ev = {"containment_rerun": ci(c.rerun), "containment_cross": ci(c.cross), "containment_drop": ci(c.drop)}
    statistic = f"R_rerun - R_cross ({label})"
    if eps is None:
        return Check("containment_drop", None, "no containment tolerance declared", None, statistic=statistic), ev
    all_empty = not any(c.x) and not any(c.y)
    verdict, reason = decide_invariant(
        ev["containment_drop"],
        eps,
        runs=sizes,
        min_runs=st.min_runs,
        deterministic=_deterministic([c.x, c.y], st.deterministic_min_runs),
        all_empty=all_empty,
    )
    if not any(c.x) and not all_empty:
        verdict, reason = Verdict.INCONCLUSIVE, "the contained side has no risks in any run; containment is vacuous"
    reason = reason.replace("ΔJ", "ΔR")
    return Check("containment_drop", verdict, reason, eps, ev["containment_drop"], statistic=statistic), ev


Near = Callable[[str], Any]


def _exact(rid: str) -> frozenset[str]:
    return frozenset({rid})


def _present(run: frozenset[str], item: str, is_group: bool, members: GroupMembers, near: Near = _exact) -> bool:
    return bool(run & members(item)) if is_group else bool(run & set(near(item)))


def effect_check(
    spec: PropertySpec,
    source: Sequence[frozenset[str]],
    follow: Sequence[frozenset[str]],
    expected: ExpectedEffect,
    members: GroupMembers = _no_groups,
    near: Near = _exact,
) -> tuple[Check, list[dict[str, Any]]]:
    """Did every expected risk / group change its presence rate by at least δ in the expected direction?

    ``near(r)``: the risks that count as ``r`` (just ``r`` itself for exact matching)."""
    st, tol = spec.statistics, spec.tolerance
    delta = tol.min_effect
    deterministic = _deterministic([source, follow], st.deterministic_min_runs)
    items = (
        [(r, False, "present") for r in expected.present]
        + [(r, False, "absent") for r in expected.absent]
        + [(g, True, "present") for g in expected.groups_present]
        + [(g, True, "absent") for g in expected.groups_absent]
    )
    rows: list[dict[str, Any]] = []
    for item, is_group, direction in items:
        ks = sum(_present(r, item, is_group, members, near) for r in source)
        kf = sum(_present(r, item, is_group, members, near) for r in follow)
        ns, nf = len(source), len(follow)
        if is_group and not members(item):
            verdict, reason = None, "unknown catalogue group"
        elif not ns or not nf:
            verdict, reason = None, "no runs"
        else:
            ps = ks / ns
            room = ps <= 1 - delta if direction == "present" else ps >= delta
            if not room:
                verdict, reason = (
                    None,
                    (
                        f"not testable: listed in {ks}/{ns} source runs, so it cannot "
                        f"{'appear' if direction == 'present' else 'disappear'} by δ = {delta}"
                    ),
                )
            else:
                diff = (
                    newcombe_difference(kf, nf, ks, ns, st.confidence_level)
                    if direction == "present"
                    else newcombe_difference(ks, ns, kf, nf, st.confidence_level)
                )
                d = diff.estimate or 0.0
                assert diff.lower is not None and diff.upper is not None
                if deterministic:
                    verdict = Verdict.PASS if d >= delta else Verdict.FAIL
                    reason = f"identical reruns: change {d:.2f} {'≥' if d >= delta else '<'} δ = {delta}"
                elif min(ns, nf) < st.min_runs:
                    verdict, reason = Verdict.INCONCLUSIVE, f"needs ≥ {st.min_runs} runs per version"
                elif diff.lower >= delta:
                    verdict, reason = Verdict.PASS, f"change {d:.2f}, CI [{diff.lower:.2f}, {diff.upper:.2f}] ≥ δ"
                elif diff.upper < delta:
                    verdict, reason = Verdict.FAIL, f"change {d:.2f}, CI [{diff.lower:.2f}, {diff.upper:.2f}] < δ"
                else:
                    verdict = Verdict.INCONCLUSIVE
                    reason = f"change {d:.2f}, CI [{diff.lower:.2f}, {diff.upper:.2f}] contains δ = {delta}"
        rows.append(
            {
                "item": item,
                "kind": "group" if is_group else "risk",
                "expected": direction,
                "source": [ks, len(source)],
                "follow_up": [kf, len(follow)],
                "testable": verdict is not None,
                "verdict": verdict.value if verdict else None,
                "reason": reason,
            }
        )
    testable = [r for r in rows if r["testable"]]
    counts = {v: sum(1 for r in testable if r["verdict"] == v.value) for v in Verdict}
    summary = (
        f"{len(testable)} of {len(rows)} expected items testable"
        + (": " + ", ".join(f"{n} {v.value}" for v, n in counts.items() if n) if testable else "")
        + f" (δ = {delta}, {tol.effect})"
    )
    if not testable:
        verdict = Verdict.INCONCLUSIVE
    elif tol.effect == "any":
        verdict = (
            Verdict.PASS
            if counts[Verdict.PASS]
            else (Verdict.INCONCLUSIVE if counts[Verdict.INCONCLUSIVE] else Verdict.FAIL)
        )
    else:
        verdict = (
            Verdict.FAIL
            if counts[Verdict.FAIL]
            else (Verdict.INCONCLUSIVE if counts[Verdict.INCONCLUSIVE] else Verdict.PASS)
        )
    return Check("expected_effect", verdict, summary, delta, statistic="presence change of each expected item"), rows


def scope_of(expected: ExpectedEffect, members: GroupMembers, near: Near = _exact) -> frozenset[str]:
    """Every risk the expected effect is about: named risks (and what counts as them) and group members."""
    out: set[str] = set()
    for r in expected.present + expected.absent:
        out |= set(near(r))
    for g in expected.groups_present + expected.groups_absent:
        out |= members(g)
    return frozenset(out)


def evaluate_relation(
    spec: PropertySpec,
    source: Sequence[frozenset[str]],
    follow: Sequence[frozenset[str]],
    *,
    expected: ExpectedEffect | None = None,
    members: GroupMembers = _no_groups,
    universe: int | None = None,
    empty: EmptyPolicy = "one",
    stable_threshold: float = 1.0,
    severity: Any = None,
    levels: Any = None,
) -> dict[str, Any]:
    """Evaluate a property of any relation kind on source and follow-up runs.

    ``severity`` adds critical-risk preservation (risks the relation expects to change excluded);
    ``levels`` adds every agreement level as evidence and serves non-exact expected-effect matching.
    A verdict that rests on an unreviewed severity policy or expected effect is marked provisional.
    """
    from asago_mt.properties.severity_checks import severity_check

    if spec.relation == "invariant":
        res = evaluate_invariant(
            spec,
            source,
            follow,
            universe=universe,
            empty=empty,
            stable_threshold=stable_threshold,
            severity=severity,
            levels=levels,
        )
        res["sensitivity_checked"] = False
        return _provisional(res, severity, None)
    near: Near = _exact
    if expected is not None and expected.match != "exact":
        if levels is None:
            raise ValueError(f"{expected.match} matching of expected effects needs the risk catalogue")
        match = expected.match

        def near(rid: str) -> set[str]:
            return set(levels.near(match, rid))

    checks: list[Check] = []
    evidence: dict[str, Any] = {}
    effects: list[dict[str, Any]] = []
    notes: list[str] = []
    has_effect = expected is not None and not expected.empty
    if spec.relation in ("superset", "subset"):
        if spec.relation == "superset":
            check, ev = containment_check(spec, source, follow, "source in follow-up")
        else:
            check, ev = containment_check(spec, follow, source, "follow-up in source")
        checks.append(check)
        evidence.update({k: v.as_dict() for k, v in ev.items()})
    if spec.relation == "changes":
        if not has_effect:
            checks.append(Check("expected_effect", None, "a changes relation needs a declared expected effect"))
        else:
            assert expected is not None
            scope = scope_of(expected, members, near)
            outside = evaluate_invariant(
                spec.model_copy(update={"relation": "invariant"}),
                [s - scope for s in source],
                [s - scope for s in follow],
                universe=None if universe is None else max(universe - len(scope), 1),
                empty=empty,
                stable_threshold=stable_threshold,
            )
            for c in outside["checks"]:
                if c["check"] == "jaccard_drop":
                    interval = (
                        Interval(c["estimate"], c["lower"], c["upper"], c["confidence_level"], c["method"])
                        if "estimate" in c
                        else None
                    )
                    checks.append(
                        Check(
                            "outside_scope_invariance",
                            Verdict(c["verdict"]) if c["verdict"] else None,
                            c["reason"],
                            c["tolerance"],
                            interval,
                            statistic=f"J_rerun - J_cross outside the {len(scope)} risks in scope",
                        )
                    )
            evidence["outside_scope"] = outside["evidence"]
    if has_effect:
        assert expected is not None
        check, effects = effect_check(spec, source, follow, expected, members, near)
        checks.append(check)
    elif spec.relation != "changes":
        notes.append("sensitivity not checked: no expected effect declared, so a constant mapper would pass")
    # Critical risks the relation expects to change do not have to be preserved.
    exclude: frozenset[str] = frozenset()
    if expected is not None and spec.relation == "changes":
        exclude = scope_of(expected, members, near)
    elif expected is not None and spec.relation == "subset":
        exclude = frozenset(x for r in expected.absent for x in near(r)) | frozenset(
            x for g in expected.groups_absent for x in members(g)
        )
    sev_check, sev_ev = severity_check(
        spec, source, follow, severity, exclude=exclude, stable_threshold=stable_threshold
    )
    if sev_check is not None:
        checks.append(sev_check)
    if sev_ev is not None:
        evidence["severity"] = sev_ev
    if levels is not None:
        from asago_mt.properties.evidence import TwoGroups, level_evidence

        st = spec.statistics
        evidence["agreement_levels"] = level_evidence(
            TwoGroups(list(source), list(follow), empty=empty, stable_threshold=stable_threshold, levels=levels),
            confidence=st.confidence_level,
            n_resamples=st.bootstrap_resamples,
            seed=st.seed,
        )
    verdict, reason = combine(checks)
    res = {
        "property_id": spec.id,
        "relation": spec.relation,
        "transformation": spec.transformation,
        "runs": [len(source), len(follow)],
        "deterministic": _deterministic([source, follow], spec.statistics.deterministic_min_runs),
        "verdict": verdict.value,
        "reason": reason,
        "checks": [c.as_dict() for c in checks],
        "evidence": evidence,
        "expected_effect": effects,
        "expected_basis": expected.basis if expected else None,
        "expected_reviewed": expected.reviewed if expected else None,
        "sensitivity_checked": has_effect,
        "notes": notes,
    }
    return _provisional(res, severity, expected if has_effect else None)


def _provisional(res: dict[str, Any], severity: Any, expected: ExpectedEffect | None) -> dict[str, Any]:
    """Mark a verdict that rests on an unreviewed severity policy or expected effect."""
    why = []
    if severity is not None and not severity.policy.reviewed:
        why.append("severity policy not reviewed")
    if expected is not None and not expected.reviewed:
        why.append("expected effect not reviewed")
    res["provisional"] = []
    return add_provisional(res, why)


def add_provisional(res: dict[str, Any], why: list[str]) -> dict[str, Any]:
    """Add reasons why a verdict is provisional, keeping one ``provisional (...)`` prefix on the reason."""
    old = list(res.get("provisional") or [])
    base = res["reason"].split("): ", 1)[1] if old and res["reason"].startswith("provisional (") else res["reason"]
    allw = old + [w for w in why if w not in old]
    res["provisional"] = allw
    res["reason"] = f"provisional ({'; '.join(allw)}): {base}" if allw else base
    return res
