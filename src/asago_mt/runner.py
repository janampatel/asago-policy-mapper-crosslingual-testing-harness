"""Run the Policy Mapper N times per case, with a record of exactly what produced each run.

Output layout (what ``asago-mt replay`` reads)::

    <out>/<case_id>/run-<k>/risk-extraction.json   # the mapper's trace
    <out>/<case_id>/run-<k>/run.json               # the run record (this module)
    <out>/<case_id>/run-<k>/mapper.log             # stdout/stderr of every attempt
    <out>/runner.json                              # summary of the last batch

The run record holds what the trace does not: the text hash, the mapper
commit, a fingerprint of the risk catalogue, the full argument list, the
non-secret environment, token totals and cost, attempts and duration.

**Caching.** Everything in the record that can change the output is hashed
into a *cache key*: (text hash, mapper commit, catalogue fingerprint,
arguments, environment). A run directory whose record has the same key is
reused. A run directory with a *different* key is an error, not a silent
mix of configurations: use a fresh ``--out`` or ``--force`` to redo it.

The mapper stays a black box: it is called through its installed CLI.
Secrets are passed through the environment and are never written to disk.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import socket
import subprocess
import sys
import threading
import time
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, ConfigDict, Field

from asago_mt.schema import Case

TRACE_NAME = "risk-extraction.json"
RECORD_NAME = "run.json"
LOG_NAME = "mapper.log"
LOCK_NAME = "run.lock"
RECORD_VERSION = 1

_SECRET_NAME = re.compile(r"KEY|TOKEN|SECRET|PASSWORD|CREDENTIAL", re.IGNORECASE)
_ENV_PREFIXES = ("POLICY_MAPPER_", "NEXUS_")


class RunnerError(Exception):
    pass


# ---- configuration -----------------------------------------------------------


class _Loose(BaseModel):
    model_config = ConfigDict(extra="allow")


class MapperPin(_Loose):
    repo: str | None = None
    commit: str | None = None
    trace_schema_version: str | None = None


class CataloguePin(_Loose):
    package: str | None = None
    source: str | None = None
    commit: str | None = None
    version: str | None = None  # pin by package version when the catalogue comes from PyPI


class Pricing(_Loose):
    """Prices per million tokens, as the provider bills them."""

    prompt_per_mtok: float
    completion_per_mtok: float
    currency: str = "USD"


class RunConfig(_Loose):
    """A frozen mapper configuration, e.g. ``configs/frozen-openai.yaml``."""

    name: str = "unnamed"
    mapper: MapperPin = Field(default_factory=MapperPin)
    catalogue: CataloguePin = Field(default_factory=CataloguePin)
    env: dict[str, str] = Field(default_factory=dict)
    secrets: list[str] = Field(default_factory=list)
    extract_args: list[str] = Field(default_factory=list)
    runs_per_case: int | None = None
    pricing: Pricing | None = None

    @classmethod
    def load(cls, path: Path) -> RunConfig:
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        cfg = cls.model_validate(data)
        cfg.env = {k: str(v) for k, v in cfg.env.items()}
        cfg.extract_args = [str(a) for a in cfg.extract_args]
        return cfg


# ---- fingerprints ------------------------------------------------------------


def _git(repo: Path, *args: str) -> str | None:
    try:
        out = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return out.stdout.strip() if out.returncode == 0 else None


def git_state(repo: Path) -> dict[str, Any]:
    commit = _git(repo, "rev-parse", "HEAD")
    if commit is None:
        return {"commit": None, "dirty": None}
    status = _git(repo, "status", "--porcelain", "--untracked-files=no")
    return {"commit": commit, "dirty": bool(status)}


def tree_sha256(root: Path) -> tuple[str, int]:
    """Content hash over every file under ``root`` (path + bytes), ignoring ``.git``."""
    h = hashlib.sha256()
    n = 0
    for p in sorted(root.rglob("*")):
        rel = p.relative_to(root)
        if ".git" in rel.parts or not p.is_file():
            continue
        h.update(rel.as_posix().encode() + b"\0")
        h.update(hashlib.sha256(p.read_bytes()).digest())
        n += 1
    return h.hexdigest(), n


_PKG_PROBE = r"""
import hashlib, json, importlib.metadata as md
out = {}
for name in ("asago-policy-mapper", "ai-atlas-nexus"):
    try:
        d = md.distribution(name)
    except md.PackageNotFoundError:
        out[name] = None
        continue
    info = {"version": d.version}
    raw = d.read_text("direct_url.json")
    if raw:
        u = json.loads(raw)
        info["url"] = u.get("url")
        info["commit"] = (u.get("vcs_info") or {}).get("commit_id")
    if name == "ai-atlas-nexus":  # the catalogue data ships inside the package: hash it
        # Only the package's own files: console scripts in bin/ ("../../../bin/...") carry the
        # interpreter's absolute path, and .dist-info and bytecode differ between installs.
        h, n = hashlib.sha256(), 0
        for f in sorted(d.files or [], key=str):
            s = str(f)
            if s.startswith("..") or ".dist-info/" in s or "__pycache__" in s or s.endswith(".pyc"):
                continue
            p = f.locate()
            if p.is_file():
                h.update(s.encode() + b"\0")
                h.update(hashlib.sha256(p.read_bytes()).digest())
                n += 1
        info["content_sha256"], info["files"] = h.hexdigest(), n
    out[name] = info
print(json.dumps(out))
"""


def venv_python(mapper_exe: Path) -> Path:
    """The interpreter next to the mapper executable: ``python`` on POSIX, ``python.exe`` on Windows."""
    for name in ("python", "python.exe"):
        if (mapper_exe.parent / name).exists():
            return mapper_exe.parent / name
    return mapper_exe.parent / "python"


def installed_packages(mapper_exe: Path) -> dict[str, Any]:
    """Versions of the mapper and ai-atlas-nexus installed next to the mapper executable."""
    python = venv_python(mapper_exe)
    if not python.exists():
        return {}
    try:
        out = subprocess.run([str(python), "-c", _PKG_PROBE], capture_output=True, text=True, timeout=60)
        return dict(json.loads(out.stdout)) if out.returncode == 0 else {}
    except (OSError, subprocess.TimeoutExpired, json.JSONDecodeError):
        return {}


def mapper_fingerprint(mapper_exe: Path, mapper_repo: Path | None, packages: dict[str, Any]) -> dict[str, Any]:
    repo = mapper_repo if mapper_repo is not None else mapper_exe.absolute().parents[2]
    state = git_state(repo)
    pkg = packages.get("asago-policy-mapper") or {}
    return {
        "executable": str(mapper_exe),
        "repo": str(repo) if state["commit"] else None,
        "commit": state["commit"],
        "dirty": state["dirty"],
        "version": pkg.get("version"),
    }


def catalogue_fingerprint(base_dir: Path | None, packages: dict[str, Any]) -> dict[str, Any]:
    """The trace does not record the catalogue, so record what the mapper reads: the
    ``--nexus-base-dir`` checkout if one is given, and the installed ``ai-atlas-nexus`` package.

    Without a checkout (upstream main reads the catalogue from the package's own data), the
    package's version, commit and content hash are the fingerprint.
    """
    pkg = packages.get("ai-atlas-nexus") or {}
    if base_dir is None:
        return {
            "base_dir": None,
            "source": "installed package",
            "commit": pkg.get("commit"),
            "dirty": None,
            "content_sha256": pkg.get("content_sha256"),
            "files": pkg.get("files"),
            "package": packages.get("ai-atlas-nexus"),
        }
    state = git_state(base_dir)
    content, n_files = tree_sha256(base_dir)
    return {
        "base_dir": str(base_dir),
        "source": "checkout",
        "commit": state["commit"],
        "dirty": state["dirty"],
        "content_sha256": content,
        "files": n_files,
        "package": packages.get("ai-atlas-nexus"),
    }


def catalogue_id(fp: dict[str, Any]) -> str:
    """Short identifier for a catalogue fingerprint (what reports compare)."""
    pkg = fp.get("package") or {}
    basis = json.dumps([fp.get("content_sha256"), pkg.get("version"), pkg.get("commit")])
    return hashlib.sha256(basis.encode()).hexdigest()[:12]


def recordable_env(config_env: dict[str, str], secrets: list[str], environ: dict[str, str]) -> dict[str, str]:
    """Environment that can change the output and is safe to write down."""
    env = {
        k: v
        for k, v in environ.items()
        if k.startswith(_ENV_PREFIXES) and k not in secrets and not _SECRET_NAME.search(k)
    }
    env.update({k: v for k, v in config_env.items() if k not in secrets and not _SECRET_NAME.search(k)})
    return dict(sorted(env.items()))


def cache_basis(
    mapper: dict[str, Any], catalogue: dict[str, Any], args: list[str], env: dict[str, str]
) -> dict[str, Any]:
    """Everything besides the text that can change a run's output."""
    return {
        "mapper_commit": mapper.get("commit"),
        "mapper_dirty": mapper.get("dirty"),
        "mapper_version": mapper.get("version"),
        "catalogue": catalogue_id(catalogue),
        "args": args,
        "env": env,
    }


def cache_key(text_sha256: str, basis: dict[str, Any]) -> str:
    return hashlib.sha256(json.dumps({"text_sha256": text_sha256, **basis}, sort_keys=True).encode()).hexdigest()


def cost_of(token_usage: dict[str, Any], pricing: Pricing | None) -> float | None:
    if pricing is None:
        return None
    p = token_usage.get("prompt_tokens")
    c = token_usage.get("completion_tokens")
    if p is None and c is None:
        return 0.0 if not token_usage.get("calls") else None
    return round(((p or 0) * pricing.prompt_per_mtok + (c or 0) * pricing.completion_per_mtok) / 1e6, 6)


# ---- planning and execution --------------------------------------------------


@dataclass
class Job:
    case_id: str
    run: int
    text: Path
    text_sha256: str
    out_dir: Path
    key: str
    basis: dict[str, Any]
    status: str = "pending"  # cached | run | stale | conflict
    detail: str = ""


@dataclass
class Batch:
    out: Path
    args: list[str]
    env: dict[str, str]
    child_env: dict[str, str]
    mapper: dict[str, Any]
    catalogue: dict[str, Any]
    config_name: str
    pricing: Pricing | None
    jobs: list[Job] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def read_record(run_dir: Path) -> dict[str, Any] | None:
    p = run_dir / RECORD_NAME
    if not p.is_file():
        return None
    try:
        return dict(json.loads(p.read_text(encoding="utf-8")))
    except json.JSONDecodeError:
        return None


def lock_owner(run_dir: Path) -> str | None:
    """Who is running this run right now (``host:pid``), or None if nobody (stale locks are ignored)."""
    p = run_dir / LOCK_NAME
    try:
        owner = p.read_text(encoding="utf-8").strip()
    except OSError:
        return None
    host, _, pid = owner.rpartition(":")
    if host != socket.gethostname():
        return owner  # cannot check another machine's process; assume it is alive
    try:
        return owner if _pid_alive(int(pid)) else None
    except ValueError:
        return None


def _pid_alive(pid: int) -> bool:
    """Whether a local process is running. On Windows ``os.kill(pid, 0)`` is not a probe
    (signal 0 is ``CTRL_C_EVENT``), so ask the OS for the process's exit code instead."""
    if sys.platform == "win32":
        import ctypes

        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        handle = kernel32.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
        if not handle:
            return ctypes.get_last_error() == 5  # ERROR_ACCESS_DENIED: it exists, owned by someone else
        try:
            code = ctypes.c_ulong()
            return bool(kernel32.GetExitCodeProcess(handle, ctypes.byref(code))) and code.value == 259  # STILL_ACTIVE
        finally:
            kernel32.CloseHandle(handle)
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def _acquire_lock(run_dir: Path) -> bool:
    p = run_dir / LOCK_NAME
    me = f"{socket.gethostname()}:{os.getpid()}"
    for _ in range(2):
        try:
            fd = os.open(p, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            if lock_owner(run_dir) is not None:
                return False
            p.unlink(missing_ok=True)  # stale lock from a process that died
            continue
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(me)
        return True
    return False


def _classify(job: Job, force: bool) -> None:
    owner = lock_owner(job.out_dir)
    if owner is not None:
        job.status, job.detail = "busy", f"being run by {owner}"
        return
    trace = job.out_dir / TRACE_NAME
    rec = read_record(job.out_dir)
    if rec and rec.get("status") == "ok" and trace.is_file():
        if rec.get("cache_key") == job.key:
            job.status, job.detail = "cached", "same cache key"
        elif force:
            job.status, job.detail = "run", "forced: cache key differs"
        else:
            job.status, job.detail = "conflict", _key_diff(rec, job)
    elif trace.is_file() and rec is None:
        job.status = "run" if force else "conflict"
        job.detail = "trace without a run record (made outside the runner)"
    else:
        job.status, job.detail = "run", "failed earlier" if rec else "new"


def _key_diff(rec: dict[str, Any], job: Job) -> str:
    diffs = []
    if rec.get("text_sha256") != job.text_sha256:
        diffs.append("text")
    basis = rec.get("cache_basis") or {}
    diffs += [k for k, v in job.basis.items() if k in basis and basis[k] != v]
    return "cache key differs" + (f" ({', '.join(diffs)})" if diffs else "")


def plan(
    cases: dict[str, Case],
    *,
    mapper_exe: Path,
    catalogue_dir: Path | None,
    out: Path,
    runs: int,
    extra_args: list[str],
    config: RunConfig | None = None,
    mapper_repo: Path | None = None,
    force: bool = False,
    environ: dict[str, str] | None = None,
    strict_pins: bool = True,
    set_env: dict[str, str] | None = None,
) -> Batch:
    environ = dict(os.environ if environ is None else environ)
    cfg = config or RunConfig()
    if set_env:  # explicit overrides beat the config (e.g. a second local model server)
        cfg = cfg.model_copy(update={"env": {**cfg.env, **set_env}})
    if not mapper_exe.exists():
        raise RunnerError(f"mapper executable not found: {mapper_exe}")
    if catalogue_dir is not None and not catalogue_dir.is_dir():
        raise RunnerError(f"catalogue directory not found: {catalogue_dir}")
    if "--nexus-base-dir" in extra_args or "--nexus-base-dir" in cfg.extract_args:
        raise RunnerError("pass the catalogue with --catalogue, not --nexus-base-dir (it is fingerprinted)")

    packages = installed_packages(mapper_exe)
    mapper = mapper_fingerprint(mapper_exe, mapper_repo, packages)
    catalogue = catalogue_fingerprint(catalogue_dir.absolute() if catalogue_dir else None, packages)
    warnings: list[str] = []

    def pin_problem(msg: str) -> None:
        if strict_pins:
            raise RunnerError(msg + " (use --no-strict-pins to run anyway)")
        warnings.append(msg)

    if mapper["commit"] is None:
        pin_problem(f"cannot read the mapper commit from {mapper['repo'] or mapper_exe}; pass --mapper-repo")
    elif cfg.mapper.commit and mapper["commit"] != cfg.mapper.commit:
        pin_problem(f"mapper is at {mapper['commit'][:12]}, config {cfg.name!r} pins {cfg.mapper.commit[:12]}")
    if mapper["dirty"]:
        pin_problem("mapper checkout has uncommitted changes")
    if cfg.catalogue.commit and catalogue["commit"] != cfg.catalogue.commit:
        where = "checkout" if catalogue_dir else "installed package"
        pin_problem(f"catalogue {where} is at {catalogue['commit']}, config pins {cfg.catalogue.commit}")
    pinned_version = cfg.catalogue.version
    installed_version = (catalogue.get("package") or {}).get("version")
    if pinned_version and installed_version != str(pinned_version):
        pin_problem(f"ai-atlas-nexus {installed_version} is installed, config pins {pinned_version}")
    if catalogue_dir is None and catalogue["content_sha256"] is None:
        pin_problem("no --catalogue given and the installed ai-atlas-nexus package could not be fingerprinted")
    if catalogue["dirty"]:
        pin_problem("catalogue checkout has uncommitted changes")
    pkg_commit = (catalogue.get("package") or {}).get("commit")
    if pkg_commit and catalogue["commit"] and pkg_commit != catalogue["commit"]:
        warnings.append(
            f"installed ai-atlas-nexus package ({pkg_commit[:12]}) and catalogue checkout "
            f"({catalogue['commit'][:12]}) are at different commits"
        )

    missing = [s for s in cfg.secrets if not environ.get(s)]
    if missing:
        raise RunnerError(f"config {cfg.name!r} needs these environment variables: {', '.join(missing)}")

    args = [*cfg.extract_args, *extra_args]
    if catalogue_dir is not None:
        args += ["--nexus-base-dir", str(catalogue_dir.absolute())]
    env = recordable_env(cfg.env, cfg.secrets, environ)
    child_env = {**environ, **cfg.env}
    batch = Batch(
        out=out,
        args=args,
        env=env,
        child_env=child_env,
        mapper=mapper,
        catalogue=catalogue,
        config_name=cfg.name,
        pricing=cfg.pricing,
        warnings=warnings,
    )
    basis = cache_basis(mapper, catalogue, args, env)
    for cid, case in sorted(cases.items()):
        key = cache_key(case.text_sha256, basis)
        for k in range(1, runs + 1):
            job = Job(cid, k, case.text_path, case.text_sha256, out / cid / f"run-{k}", key, basis)
            _classify(job, force)
            batch.jobs.append(job)
    return batch


def _now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def execute_job(
    batch: Batch,
    job: Job,
    *,
    retries: int = 2,
    retry_delay: float = 10.0,
    timeout: float | None = None,
    sleep: Callable[[float], None] = time.sleep,
) -> dict[str, Any]:
    d = job.out_dir
    d.mkdir(parents=True, exist_ok=True)
    if not _acquire_lock(d):
        return {"status": "busy", "case_id": job.case_id, "run": job.run, "seconds": 0.0, "token_usage": {}}
    try:
        return _execute_locked(batch, job, retries=retries, retry_delay=retry_delay, timeout=timeout, sleep=sleep)
    finally:
        (d / LOCK_NAME).unlink(missing_ok=True)


def _execute_locked(
    batch: Batch,
    job: Job,
    *,
    retries: int,
    retry_delay: float,
    timeout: float | None,
    sleep: Callable[[float], None],
) -> dict[str, Any]:
    d = job.out_dir
    trace = d / TRACE_NAME
    for stale in (trace, d / RECORD_NAME):
        stale.unlink(missing_ok=True)
    cmd = [str(batch.mapper["executable"]), "extract", str(job.text.absolute()), "-o", str(d.absolute()), *batch.args]
    started = _now()
    t0 = time.monotonic()
    attempts: list[dict[str, Any]] = []
    with open(d / LOG_NAME, "a", encoding="utf-8") as log:
        for attempt in range(1, retries + 2):
            log.write(f"\n=== attempt {attempt} at {_now()}: {' '.join(cmd)}\n")
            log.flush()
            a0 = time.monotonic()
            try:
                rc = subprocess.call(cmd, stdout=log, stderr=log, env=batch.child_env, timeout=timeout)
                note = ""
            except subprocess.TimeoutExpired:
                rc, note = -1, f"timed out after {timeout:g}s"
            ok = rc == 0 and trace.is_file()
            if rc == 0 and not ok:
                note = f"exit 0 but no {TRACE_NAME}"
            attempts.append({"attempt": attempt, "returncode": rc, "seconds": round(time.monotonic() - a0, 1)})
            if note:
                attempts[-1]["note"] = note
                log.write(f"=== {note}\n")
            if ok:
                break
            if trace.is_file():  # keep a failed attempt's output out of replay's reach
                trace.replace(d / f"risk-extraction.failed-{attempt}.json")
            if attempt <= retries:
                sleep(retry_delay * 2 ** (attempt - 1))
    token_usage: dict[str, Any] = {}
    trace_version = None
    from asago_mt.runs import indexed_risks_from_log  # local import: runs.py imports the adapter only

    indexed = indexed_risks_from_log(d / LOG_NAME) if ok else None
    if ok:
        data = json.loads(trace.read_text(encoding="utf-8"))
        token_usage = dict(data.get("token_usage") or {})
        trace_version = data.get("version")
    record = {
        "record_version": RECORD_VERSION,
        "status": "ok" if ok else "failed",
        "case_id": job.case_id,
        "run": job.run,
        "text": str(job.text),
        "text_sha256": job.text_sha256,
        "cache_key": job.key,
        "cache_basis": job.basis,
        "config": batch.config_name,
        "mapper": batch.mapper,
        "catalogue": {**batch.catalogue, "id": catalogue_id(batch.catalogue)},
        "args": batch.args,
        "env": batch.env,
        "trace_version": trace_version,
        "indexed_risks": indexed,
        "token_usage": token_usage,
        "cost": cost_of(token_usage, batch.pricing),
        "currency": batch.pricing.currency if batch.pricing else None,
        "started": started,
        "finished": _now(),
        "seconds": round(time.monotonic() - t0, 1),
        "attempts": attempts,
    }
    (d / RECORD_NAME).write_text(json.dumps(record, indent=2, ensure_ascii=False), "utf-8")
    return record


def execute(
    batch: Batch,
    *,
    jobs: int = 2,
    retries: int = 2,
    retry_delay: float = 10.0,
    timeout: float | None = None,
    echo: Callable[[str], None] = print,
    sleep: Callable[[float], None] = time.sleep,
) -> dict[str, Any]:
    conflicts = [j for j in batch.jobs if j.status == "conflict"]
    if conflicts:
        lines = [f"  {j.out_dir}: {j.detail}" for j in conflicts[:10]]
        raise RunnerError(
            f"{len(conflicts)} run(s) in {batch.out} were made differently; use a fresh --out, or --force to redo:\n"
            + "\n".join(lines)
        )
    todo = [j for j in batch.jobs if j.status == "run"]
    records: list[dict[str, Any]] = []
    lock = threading.Lock()

    def one(job: Job) -> dict[str, Any]:
        rec = execute_job(batch, job, retries=retries, retry_delay=retry_delay, timeout=timeout, sleep=sleep)
        with lock:
            n = len(records) + 1
            status = {"ok": "ok", "busy": "skipped, another runner has it"}.get(
                rec["status"], f"FAILED, see {job.out_dir / LOG_NAME}"
            )
            tok = rec["token_usage"].get("total_tokens")
            extra = f", {tok} tokens" if tok else ""
            echo(f"[{n}/{len(todo)}] {job.case_id} run-{job.run}: {status} in {rec['seconds']:.0f}s{extra}")
            if rec["status"] != "busy":
                records.append(rec)
        return rec

    with ThreadPoolExecutor(max_workers=max(1, jobs)) as pool:
        list(pool.map(one, todo))

    all_records = [r for j in batch.jobs if (r := read_record(j.out_dir))]
    summary = summarise(batch, all_records, ran=len(todo))
    batch.out.mkdir(parents=True, exist_ok=True)
    (batch.out / "runner.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), "utf-8")
    return summary


def summarise(batch: Batch, records: list[dict[str, Any]], *, ran: int) -> dict[str, Any]:
    ok = [r for r in records if r.get("status") == "ok"]
    tokens: dict[str, int] = {}
    for r in ok:
        for k, v in (r.get("token_usage") or {}).items():
            if isinstance(v, int | float):
                tokens[k] = tokens.get(k, 0) + int(v)
    costs = [r.get("cost") for r in ok]
    return {
        "finished": _now(),
        "config": batch.config_name,
        "mapper": batch.mapper,
        "catalogue": {**batch.catalogue, "id": catalogue_id(batch.catalogue)},
        "args": batch.args,
        "env": batch.env,
        "planned": len(batch.jobs),
        "ran": ran,
        "cached": sum(1 for j in batch.jobs if j.status == "cached"),
        "busy": sum(1 for j in batch.jobs if j.status == "busy"),
        "ok": len(ok),
        "failed": sorted(f"{r['case_id']}/run-{r['run']}" for r in records if r.get("status") != "ok"),
        "token_usage": tokens,
        "cost": round(sum(c for c in costs if c is not None), 6) if costs and None not in costs else None,
        "currency": batch.pricing.currency if batch.pricing else None,
        "seconds": round(sum(r.get("seconds", 0) for r in ok), 1),
        "warnings": batch.warnings,
    }
