"""Build case families from the upstream asago policy examples.

A family holds every version of one policy listed in ``text/<name>/provenance.yaml``:
language versions, meaning-preserving variants (all invariant to each other) and
meaning-changing versions made by a transformation (related only to their source,
by the transformation's relation, with an expected effect).
"""

from __future__ import annotations

import difflib
import os
import re
from pathlib import Path
from typing import Any

import yaml

from asago_mt.clauses import AlignedPair, align
from asago_mt.review import construct, import_log, load_review, review_path, save_review, template, validity
from asago_mt.schema import (
    REVERSE,
    Case,
    Context,
    ExpectedEffect,
    Gold,
    Relation,
    TransformationRef,
    sha256_file,
    sha256_text,
    sha256_text_file,
)
from asago_mt.transformations import REGISTRY
from asago_mt.transformations import generators as gen


def _rel(target: Path, start: Path) -> str:
    return Path(os.path.relpath(target, start)).as_posix()


# ---- asago policy examples (upstream policy_examples + evals/ground_truth) ----

UPSTREAM_REPO = "https://github.com/asago-ai/asago-policy-mapper"


def write_examples_manifest(root: Path, upstream_commit: str) -> dict:
    """Record where each copied upstream policy and ground-truth file came from."""
    manifest = {
        "upstream": UPSTREAM_REPO,
        "commit": upstream_commit,
        "note": (
            "Copied unchanged from policy_examples/ and evals/ground_truth/. The policies are third-party "
            "documents; check redistribution rights before publishing this repository."
        ),
        "originals": {p.name: sha256_file(p) for p in sorted((root / "originals").iterdir()) if p.is_file()},
        "ground_truth": {p.name: sha256_file(p) for p in sorted((root / "ground_truth").glob("*.yaml"))},
    }
    (root / "manifest.yaml").write_text(yaml.safe_dump(manifest, sort_keys=False), "utf-8")
    return manifest


def upstream_gold(ground_truth: Path) -> list[str]:
    """Risk IDs of an upstream ground-truth file (``risks: [{id, name, evidence}]``)."""
    data = yaml.safe_load(ground_truth.read_text(encoding="utf-8")) or {}
    return sorted({r["id"] for r in data.get("risks") or []})


TRANSLATION_METHODS = {"machine-translation", "human-translation"}
PARAPHRASE_METHODS = {"machine-paraphrase", "human-paraphrase"}
# Least share of words a paraphrase must change (word-level diff against its source), by strength,
# and how much more a heavy one must change than a light one. Set from the guy-nhs paraphrases:
# about a quarter of a policy must stay verbatim (quotations, cited titles, law names, tables,
# terms of art), and the measure counts shared function words, so 0.24 / 0.34 is what natural
# light / heavy rewording reached there.
MIN_CHANGED_SHARE = {"light": 0.15, "heavy": 0.30}
MIN_HEAVY_MARGIN = 0.05


def version_file(key: str) -> str:
    """``en`` -> ``en.md``; ``en/para_light`` -> ``en.para_light.md``."""
    return key.replace("/", ".") + ".md"


def version_case_id(name: str, key: str) -> str:
    """``guy-nhs`` + ``en/para_light`` -> ``guy-nhs-en-para-light``."""
    return f"{name}-" + key.replace("/", "-").replace("_", "-")


def changed_word_share(source: str, other: str) -> float:
    """Share of words that differ between two texts (1 − difflib ratio over lower-cased words)."""
    tok = re.compile(r"\w+")
    a, b = tok.findall(source.lower()), tok.findall(other.lower())
    return 1.0 - difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()


def build_policy_family(root: Path, name: str, cases_dir: Path) -> list[Case]:
    """Write one case per version of an upstream policy example.

    Texts live in ``<root>/text/<name>/`` and their provenance in its ``provenance.yaml``, keyed
    by version: a language (``en``, ``de``: ``<lang>.md``) or a language plus a same-language
    variant (``en/para_light``: ``en.para_light.md``). Every case shares the upstream English
    ground truth as gold, because all versions are invariant to each other. Machine-made
    translations and paraphrases are marked as such.
    """
    text_dir = root / "text" / name
    prov = yaml.safe_load((text_dir / "provenance.yaml").read_text(encoding="utf-8"))
    langs = list(prov["versions"])

    def changing(key: str) -> bool:
        t = (prov["versions"][key] or {}).get("transformation")
        return t is not None and not REGISTRY[t["id"]].meaning_preserving

    invariant_keys = [k for k in langs if not changing(k)]
    gt_path = root / "ground_truth" / f"{name}.yaml"
    gold = (
        Gold(
            required=upstream_gold(gt_path),
            note=f"upstream asago ground truth evals/ground_truth/{name}.yaml, shared by all language versions",
            source=_rel(gt_path, cases_dir),
        )
        if gt_path.is_file()
        else None
    )
    cases_dir.mkdir(parents=True, exist_ok=True)
    ids = {key: version_case_id(name, key) for key in langs}
    written = []
    # Back edges from a source version to the meaning-changing versions made from it.
    back: dict[str, dict[str, Relation]] = {}
    for key in langs:
        if changing(key):
            v = prov["versions"][key]
            rel = v.get("relation") or REGISTRY[v["transformation"]["id"]].relation
            back.setdefault(v["transformation"]["source"], {})[ids[key]] = Relation(kind=REVERSE[rel])  # type: ignore[arg-type]
    for key in langs:
        v = prov["versions"][key]
        lang, _, variant = key.partition("/")
        text_path = text_dir / version_file(key)
        method = v.get("method")
        extra = {"translation": "machine" if method == "machine-translation" else "none"}
        if method in PARAPHRASE_METHODS:
            extra["paraphrase"] = "machine" if method == "machine-paraphrase" else "human"
        t = v.get("transformation")
        transformation = (
            TransformationRef(
                id=t["id"], source=ids[t["source"]], params=t.get("params") or {}, generator=t.get("generator")
            )
            if t
            else None
        )
        case_gold = gold
        if changing(key):
            rel_kind = v.get("relation") or REGISTRY[t["id"]].relation
            expected = ExpectedEffect.model_validate(v["expected"]) if v.get("expected") else None
            siblings = {ids[t["source"]]: Relation(kind=rel_kind, expected=expected)}
            if gold is not None:
                required = set(gold.required)
                if expected is not None:
                    required = (required - set(expected.absent)) | set(expected.present)
                case_gold = Gold(
                    required=sorted(required),
                    placeholder=expected is None or not expected.reviewed,
                    note=f"derived from the {t['source']} ground truth by the expected effect of {t['id']}",
                )
        else:
            siblings = {
                ids[o]: Relation(kind="invariant", note="same policy, other version")
                for o in invariant_keys
                if o != key
            }
        siblings.update(back.get(key, {}))
        case = Case(
            case=ids[key],
            intent=name,
            context=Context(
                language=lang,
                extra={"document": prov.get("document", name)}
                | ({"domain": prov["domain"]} if prov.get("domain") else {}),
            ),
            variant=variant or None,
            text=_rel(text_path, cases_dir),
            text_sha256=sha256_text_file(text_path),
            gold=case_gold,
            siblings=siblings,
            transformation=transformation,
            provenance={k: str(val) for k, val in v.items() if k not in ("transformation", "expected", "relation")}
            | extra,
        )
        data = case.model_dump(mode="json", exclude_none=True, exclude={"path"})
        for rel in data["siblings"].values():
            rel.pop("note", None)
            if "expected" in rel:  # keep only what is declared
                rel["expected"] = {
                    k: v for k, v in rel["expected"].items() if v not in ([], None) and (k, v) != ("match", "exact")
                }
        header = f"# {name} ({key}) · {prov.get('title', name)}\n"
        (cases_dir / f"{case.case}.yaml").write_text(
            header + yaml.safe_dump(data, sort_keys=False, allow_unicode=True), "utf-8"
        )
        written.append(case)
    return written


# ---- alignment of translated language versions --------------------------------

_SECTION_NO = re.compile(r"(?<![\w.])\d+(?:\.\d+)+[a-z]?(?![\w.])")
_URL = re.compile(r"(?:https?://|www\.)\S+|[\w.-]+\.(?:nhs\.uk|nhs\.net|com|org|gov\.uk)\b")
_HEADING = re.compile(r"^(#+)\s")
_LIST = re.compile(r"^(\s*)(- o |- |\* |\d+\. )")


def _is_separator(line: str) -> bool:
    return line.strip().startswith("|") and set(line.replace("|", "").strip()) <= set("-: ")


def _norm_separator(line: str) -> str:
    """Separator rows may differ in dash padding; alignment markers (:) and column count matter."""
    return re.sub(r"-+", "-", line.replace(" ", ""))


def check_alignment(source: str, translation: str) -> list[str]:
    """Problems that would make a translation not line-aligned with its source.

    Line-aligned versions let the report compare the same block across languages
    and catch dropped or merged content. Checked per line: blank lines, heading
    level, list marker, table shape, section numbers, and URLs / domains. Wording
    is not checked; that needs a bilingual review.
    """
    a, b = source.split("\n"), translation.split("\n")
    if len(a) != len(b):
        return [f"line count differs: {len(a)} vs {len(b)}"]
    problems = []
    for i, (x, y) in enumerate(zip(a, b, strict=True), start=1):
        if (x.strip() == "") != (y.strip() == ""):
            problems.append(f"line {i}: blank in one version only")
            continue
        hx, hy = _HEADING.match(x), _HEADING.match(y)
        if (hx and hx.group(1)) != (hy and hy.group(1)):
            problems.append(f"line {i}: heading level differs")
        lx, ly = _LIST.match(x), _LIST.match(y)
        if (lx and lx.group(0)) != (ly and ly.group(0)):
            problems.append(f"line {i}: list marker differs")
        if x.count("|") != y.count("|"):
            problems.append(f"line {i}: table columns differ ({x.count('|')} vs {y.count('|')} pipes)")
        elif _is_separator(x) and _norm_separator(x) != _norm_separator(y):
            problems.append(f"line {i}: table separator row changed")
        if sorted(_SECTION_NO.findall(x)) != sorted(_SECTION_NO.findall(y)):
            problems.append(f"line {i}: section numbers differ {_SECTION_NO.findall(x)} vs {_SECTION_NO.findall(y)}")
        if sorted(_URL.findall(x)) != sorted(_URL.findall(y)):
            problems.append(f"line {i}: URLs or domains differ")
    if source.endswith("\n") != translation.endswith("\n"):
        problems.append("trailing newline differs")
    return problems


def check_family_alignment(root: Path, name: str) -> dict[str, list[str]]:
    """Problems of every translated or paraphrased version of ``text/<name>/`` against its source.

    Every such version must be line-aligned with its source. A paraphrase must also change at
    least the share of words its ``strength`` requires (:data:`MIN_CHANGED_SHARE`), so a
    "paraphrase" cannot quietly be the original; a heavy one must change more than a light one.
    """
    text_dir = root / "text" / name
    prov = yaml.safe_load((text_dir / "provenance.yaml").read_text(encoding="utf-8"))
    out: dict[str, list[str]] = {}
    shares: dict[str, float] = {}
    for key, v in prov["versions"].items():
        method = v.get("method")
        if method not in TRANSLATION_METHODS | PARAPHRASE_METHODS:
            continue
        src = (text_dir / Path(v.get("source", "en.md")).name).read_text(encoding="utf-8")
        text = (text_dir / version_file(key)).read_text(encoding="utf-8")
        out[key] = check_alignment(src, text)
        if method in PARAPHRASE_METHODS:
            strength = v.get("strength")
            share = changed_word_share(src, text)
            shares[str(strength)] = share
            floor = MIN_CHANGED_SHARE.get(str(strength))
            if floor is None:
                out[key].append(f"paraphrase strength must be one of {sorted(MIN_CHANGED_SHARE)}, not {strength!r}")
            elif share < floor:
                out[key].append(f"only {share:.0%} of words changed; a {strength} paraphrase needs {floor:.0%}")
    if "light" in shares and "heavy" in shares and shares["heavy"] < shares["light"] + MIN_HEAVY_MARGIN:
        heavy = next(k for k, v in prov["versions"].items() if v.get("strength") == "heavy")
        out[heavy].append(
            f"the heavy paraphrase changes {shares['heavy']:.0%} of words, "
            f"not at least {MIN_HEAVY_MARGIN:.0%} more than the light one ({shares['light']:.0%})"
        )
    return out


# ---- transformed versions ----------------------------------------------------------------------


class MutateError(ValueError):
    pass


def mutate_policy(
    root: Path,
    name: str,
    *,
    source: str,
    transformation: str,
    variant: str,
    params: dict[str, Any],
    clause: str | None = None,
    edited_text: str | None = None,
    expected: ExpectedEffect | None = None,
    note: str | None = None,
) -> tuple[Path, dict[str, Any]]:
    """Make a new version ``<lang>/<variant>`` of policy ``name`` from version ``source`` and record it.

    Deterministic transformations are generated here; ``human`` / ``model`` ones take the edited
    text as given. The text goes to ``text/<name>/<lang>.<variant>.md`` and a version entry with the
    transformation, parameters, source hash and expected effect is appended to ``provenance.yaml``
    (nothing above it is rewritten). For a clause deletion the expected effect is derived from the
    ground truth unless one is given; a meaning-changing transformation needs one either way.
    Rebuild the family with :func:`build_policy_family` afterwards.
    """
    info = REGISTRY.get(transformation)
    if info is None:
        raise MutateError(f"unknown transformation {transformation!r}; known: {', '.join(REGISTRY)}")
    text_dir = root / "text" / name
    prov_path = text_dir / "provenance.yaml"
    prov = yaml.safe_load(prov_path.read_text(encoding="utf-8"))
    if source not in prov["versions"]:
        raise MutateError(f"no version {source!r} of {name}")
    lang = source.split("/")[0]
    key = f"{lang}/{variant}"
    if key in prov["versions"]:
        raise MutateError(f"version {key!r} already exists")
    if not re.fullmatch(r"[a-z0-9_]+", variant):
        raise MutateError("variant must match [a-z0-9_]+")
    src_text = (text_dir / version_file(source)).read_text(encoding="utf-8")
    breakdown: dict[str, list[str]] | None = None
    if info.method == "deterministic":
        if transformation == "section_reorder":
            res = gen.section_reorder(src_text, **params)
        elif transformation == "formatting":
            res = gen.formatting(src_text, **params)
        elif transformation == "clause_delete":
            res = gen.clause_delete(src_text, **params)
        elif transformation == "clause_add":
            if not clause:
                raise MutateError("clause_add needs the clause text")
            res = gen.clause_add(src_text, clause=clause, **params)
        else:  # pragma: no cover - every deterministic registry entry is handled above
            raise MutateError(f"no generator for {transformation}")
        new_text, rec_params, generator = res.text, res.params, res.generator
        if transformation == "clause_delete" and expected is None:
            gt = root / "ground_truth" / f"{name}.yaml"
            if gt.is_file():
                lo, hi = res.notes["deleted_lines"]
                expected, breakdown = gen.expected_absent_from_ground_truth(gt, src_text, (lo, hi))
    else:
        if edited_text is None:
            raise MutateError(f"{transformation} is made by a {info.method}: give the edited text")
        new_text, rec_params, generator = edited_text, dict(params), None
    if not info.meaning_preserving and (expected is None or expected.empty):
        raise MutateError(f"{transformation} changes meaning: declare the expected effect")
    if new_text == src_text:
        raise MutateError("the transformation did not change the text")
    out = text_dir / version_file(key)
    out.write_text(new_text, encoding="utf-8")
    entry: dict[str, Any] = {
        "method": f"transformation ({info.method})",
        "source": version_file(source),
        "source_sha256": sha256_text(src_text),
        "transformation": {
            "id": transformation,
            "source": source,
            "params": {k: v for k, v in rec_params.items() if v is not None},
            **({"generator": generator} if generator else {}),
        },
        "relation": info.relation,
    }
    if expected is not None:
        entry["expected"] = expected.model_dump(mode="json", exclude_defaults=True)
    if note:
        entry["note"] = note
    block = yaml.safe_dump({key: entry}, sort_keys=False, allow_unicode=True, width=100)
    with prov_path.open("a", encoding="utf-8") as f:
        f.write("".join("  " + line + "\n" for line in block.splitlines()))
    if info.method == "deterministic":
        make_review(root, name, key, "construct")
    return out, {"version": key, "expected": entry.get("expected"), "breakdown": breakdown}


def regenerate(root: Path, name: str, key: str) -> str | None:
    """The text of a deterministic transformed version, regenerated from its provenance (None otherwise)."""
    text_dir = root / "text" / name
    prov = yaml.safe_load((text_dir / "provenance.yaml").read_text(encoding="utf-8"))
    t = (prov["versions"].get(key) or {}).get("transformation")
    if not t or REGISTRY[t["id"]].method != "deterministic":
        return None
    src = (text_dir / version_file(t["source"])).read_text(encoding="utf-8")
    return gen.apply(t["id"], src, dict(t.get("params") or {})).text


def check_transformed_versions(root: Path, name: str) -> dict[str, list[str]]:
    """Problems with each transformed version: source changed since, or text not reproducible."""
    text_dir = root / "text" / name
    prov = yaml.safe_load((text_dir / "provenance.yaml").read_text(encoding="utf-8"))
    out: dict[str, list[str]] = {}
    for key, v in prov["versions"].items():
        t = (v or {}).get("transformation")
        if not t:
            continue
        probs = []
        src_text = (text_dir / version_file(t["source"])).read_text(encoding="utf-8")
        if v.get("source_sha256") and sha256_text(src_text) != v["source_sha256"]:
            probs.append(f"source {t['source']} changed since this version was made")
        else:
            try:
                regen = regenerate(root, name, key)
            except (gen.TransformError, TypeError) as e:
                probs.append(f"cannot regenerate: {e}")
                regen = None
            if regen is not None and regen != (text_dir / version_file(key)).read_text(encoding="utf-8"):
                probs.append("text differs from what its recorded transformation generates")
        if probs:
            out[key] = probs
    return out


# ---- semantic-equivalence reviews --------------------------------------------------------------


def version_alignment(root: Path, name: str, key: str) -> tuple[str, str, str, list[AlignedPair]] | None:
    """(source version, source text, follow-up text, aligned clause pairs) for a version made from
    another; None for an original (a conversion of the source document)."""
    text_dir = root / "text" / name
    prov = yaml.safe_load((text_dir / "provenance.yaml").read_text(encoding="utf-8"))
    v = prov["versions"][key] or {}
    t = v.get("transformation")
    if t:
        source_key = t["source"]
    elif v.get("method") in TRANSLATION_METHODS | PARAPHRASE_METHODS and v.get("source"):
        source_key = str(v["source"]).removesuffix(".md").replace(".", "/")
    else:
        return None
    source = (text_dir / version_file(source_key)).read_text(encoding="utf-8")
    follow = (text_dir / version_file(key)).read_text(encoding="utf-8")
    line_map = None
    if t and REGISTRY[t["id"]].method == "deterministic":
        line_map = gen.apply(t["id"], source, dict(t.get("params") or {})).notes["line_map"]
    return source_key, source, follow, align(source, follow, line_map)


def make_review(root: Path, name: str, key: str, mode: str) -> Path:
    """Write ``text/<name>/review/<version>.yaml``: ``construct`` (deterministic transformations),
    ``import`` (from the version's ``review_log``) or ``template`` (for a person to fill in)."""
    text_dir = root / "text" / name
    found = version_alignment(root, name, key)
    if found is None:
        raise MutateError(f"{key} is an original, not made from another version: nothing to review")
    source_key, source, follow, pairs = found
    prov = yaml.safe_load((text_dir / "provenance.yaml").read_text(encoding="utf-8"))
    v = prov["versions"][key] or {}
    t = v.get("transformation")
    if mode == "construct":
        if not t or REGISTRY[t["id"]].method != "deterministic":
            raise MutateError(f"{key} was not made by a deterministic generator")
        review = construct(key, source_key, source, follow, pairs, t.get("generator") or t["id"])
    elif mode == "import":
        if not v.get("review_log"):
            raise MutateError(f"{key} has no review_log in provenance.yaml")
        review = import_log(key, source_key, source, follow, text_dir / v["review_log"])
    elif mode == "template":
        review = template(key, source_key, source, follow, pairs)
    else:
        raise MutateError(f"unknown review mode {mode!r}")
    out = review_path(text_dir / version_file(key))
    if mode == "template":
        out = out.with_suffix(".template.yaml")
    return save_review(review, out)


def check_reviews(root: Path, name: str) -> dict[str, list[str]]:
    """Problems with each version's review: unreadable, about other texts (stale), unknown clauses."""
    text_dir = root / "text" / name
    prov = yaml.safe_load((text_dir / "provenance.yaml").read_text(encoding="utf-8"))
    out: dict[str, list[str]] = {}
    for key in prov["versions"]:
        path = review_path(text_dir / version_file(key))
        if not path.is_file():
            continue
        probs: list[str] = []
        try:
            review = load_review(path)
        except (ValueError, TypeError) as e:
            out[key] = [f"review {path.name} is invalid: {e}"]
            continue
        found = version_alignment(root, name, key)
        if review is None or found is None:
            out[key] = [f"review {path.name} exists but {key} is not made from another version"]
            continue
        source_key, source, follow, pairs = found
        if review.version != key or review.source_version != source_key:
            probs.append(
                f"review is of {review.version} against {review.source_version}, not {key} against {source_key}"
            )
        v = validity(review, source, follow, pairs)
        if v["stale"]:
            probs.append("review is stale: a text changed since it was reviewed")
        elif v.get("unknown_clauses"):
            probs.append(f"review names clauses that are not aligned: {', '.join(v['unknown_clauses'][:5])}")
        if probs:
            out[key] = probs
    return out
