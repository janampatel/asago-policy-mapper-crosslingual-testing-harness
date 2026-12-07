"""Build cross-lingual case families from the upstream asago policy examples."""

from __future__ import annotations

import difflib
import os
import re
from pathlib import Path

import yaml

from asago_mt.schema import Case, Context, Gold, Relation, sha256_file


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
    for key in langs:
        v = prov["versions"][key]
        lang, _, variant = key.partition("/")
        text_path = text_dir / version_file(key)
        method = v.get("method")
        extra = {"translation": "machine" if method == "machine-translation" else "none"}
        if method in PARAPHRASE_METHODS:
            extra["paraphrase"] = "machine" if method == "machine-paraphrase" else "human"
        case = Case(
            case=ids[key],
            intent=name,
            context=Context(language=lang, extra={"document": prov.get("document", name)}),
            variant=variant or None,
            text=_rel(text_path, cases_dir),
            text_sha256=sha256_file(text_path),
            gold=gold,
            siblings={ids[o]: Relation(kind="invariant", note="same policy, other version") for o in langs if o != key},
            provenance={k: str(val) for k, val in v.items()} | extra,
        )
        data = case.model_dump(mode="json", exclude_none=True, exclude={"path"})
        for rel in data["siblings"].values():
            rel.pop("note", None)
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
