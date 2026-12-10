"""The milestone-2 runner, driven against a fake mapper executable.

The fake mapper lives at ``<repo>/.venv/bin/asago-policy-mapper`` (a ``.cmd``
launcher in ``.venv/Scripts`` on Windows) inside a
throwaway git repo, like a real ``uv sync``-ed checkout, so the runner can read
its commit. It writes a schema-faithful trace (from ``tests.factory``) and can
be told to fail its first attempt or to echo its environment.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest
import yaml
from typer.testing import CliRunner

from asago_mt.cli import app
from asago_mt.runner import RunConfig, RunnerError, execute, plan, recordable_env
from asago_mt.runs import load_runs
from asago_mt.schema import load_cases, sha256_text
from tests.factory import make_trace

FAKE_MAPPER = r"""#!{python}
import json, os, sys
from pathlib import Path
sys.path.insert(0, {root!r})
from tests.factory import make_trace

args = sys.argv[1:]
assert args[0] == "extract", args
text, out = Path(args[1]), Path(args[args.index("-o") + 1])
counter = out / "attempts.txt"
n = int(counter.read_text()) + 1 if counter.exists() else 1
counter.write_text(str(n))
mode = os.environ.get("FAKE_MODE", "")
if mode == "fail" or (mode == "fail-once" and n == 1):
    (out / "risk-extraction.json").write_text("{{}}")  # partial output from a crash
    sys.exit(3)
trace = make_trace(["a", "b"] if "-en" in text.name else ["a"], retrieved=["a", "b", "c"])
trace["token_usage"] = {{"prompt_tokens": 1000, "completion_tokens": 200, "total_tokens": 1200, "calls": 4}}
trace["metadata"]["argv"] = args
trace["metadata"]["seen_key"] = os.environ.get("POLICY_MAPPER_API_KEY", "")
(out / "risk-extraction.json").write_text(json.dumps(trace))
"""


def _install_fake_mapper(venv: Path, root: Path) -> Path:
    """Install the fake mapper as a console script: a shebang script on POSIX, a ``.cmd`` launcher on Windows."""
    script = FAKE_MAPPER.format(python=sys.executable, root=str(root))
    if sys.platform == "win32":
        scripts = venv / "Scripts"
        scripts.mkdir(parents=True)
        (scripts / "fake_mapper.py").write_text(script)
        exe = scripts / "asago-policy-mapper.cmd"
        exe.write_text(f'@"{sys.executable}" "%~dp0fake_mapper.py" %*\n')
        return exe
    exe = venv / "bin" / "asago-policy-mapper"
    exe.parent.mkdir(parents=True)
    exe.write_text(script)
    exe.chmod(0o755)
    return exe


def _git_repo(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "init", "-q", str(path)], check=True)
    subprocess.run(["git", "-C", str(path), "add", "-A"], check=True)
    subprocess.run(
        ["git", "-C", str(path), "-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", "x"],
        check=True,
    )


def _commit(path: Path) -> str:
    return subprocess.run(["git", "-C", str(path), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()


@pytest.fixture
def env(tmp_path):
    root = Path(__file__).resolve().parents[1]
    mapper_repo = tmp_path / "mapper"
    (mapper_repo / "README").parent.mkdir(parents=True)
    (mapper_repo / "README").write_text("fake mapper\n")
    (mapper_repo / ".gitignore").write_text(".venv/\n")
    _git_repo(mapper_repo)
    exe = _install_fake_mapper(mapper_repo / ".venv", root)

    nexus = tmp_path / "nexus"
    (nexus / "src").mkdir(parents=True)
    (nexus / "src" / "risks.yaml").write_text("risks: [a, b, c]\n")
    _git_repo(nexus)

    cases_dir = tmp_path / "cases"
    cases_dir.mkdir()
    for lang, other in (("en", "es"), ("es", "en")):
        cid = f"X-{lang}"
        text = f"text of {cid}\n"
        (cases_dir / f"{cid}.txt").write_text(text)
        case = {
            "case": cid,
            "intent": "X",
            "context": {"language": lang},
            "text": f"{cid}.txt",
            "text_sha256": sha256_text(text),
            "siblings": {f"X-{other}": "invariant"},
        }
        (cases_dir / f"{cid}.yaml").write_text(yaml.safe_dump(case))
    return {"exe": exe, "repo": mapper_repo, "nexus": nexus, "cases": cases_dir, "out": tmp_path / "runs"}


def _plan(env, **kw):
    kw.setdefault("runs", 2)
    kw.setdefault("extra_args", ["--no-judge"])
    kw.setdefault("environ", {"PATH": "/usr/bin:/bin"})
    return plan(load_cases(env["cases"]), mapper_exe=env["exe"], catalogue_dir=env["nexus"], out=env["out"], **kw)


def _run(env, batch, **kw):
    kw.setdefault("echo", lambda _: None)
    kw.setdefault("sleep", lambda _: None)
    return execute(batch, **kw)


def test_runs_write_traces_and_records(env):
    batch = _plan(env)
    assert [j.status for j in batch.jobs] == ["run"] * 4
    summary = _run(env, batch)
    assert summary["ok"] == 4 and summary["failed"] == []
    assert summary["token_usage"]["total_tokens"] == 4 * 1200

    rec = json.loads((env["out"] / "X-en" / "run-1" / "run.json").read_text())
    assert rec["status"] == "ok"
    assert rec["mapper"]["commit"] == _commit(env["repo"]) and rec["mapper"]["dirty"] is False
    assert rec["catalogue"]["commit"] == _commit(env["nexus"])
    assert rec["catalogue"]["files"] == 1 and len(rec["catalogue"]["content_sha256"]) == 64
    assert rec["args"][-2:] == ["--nexus-base-dir", str(env["nexus"].absolute())]
    assert rec["args"][0] == "--no-judge"
    assert rec["cost"] is None  # no pricing configured

    # replay sees the records
    runset = load_runs(env["out"], ["X-en", "X-es"])
    assert all(r.record["status"] == "ok" for rs in runset.runs.values() for r in rs)


def test_second_batch_is_cached(env):
    _run(env, _plan(env))
    again = _plan(env)
    assert [j.status for j in again.jobs] == ["cached"] * 4
    assert _run(env, again)["ran"] == 0
    # more runs per case only adds the new ones
    more = _plan(env, runs=3)
    assert [j.status for j in more.jobs].count("run") == 2


def test_changed_inputs_conflict_instead_of_mixing(env):
    _run(env, _plan(env))
    changed = _plan(env, extra_args=["--no-grounding"])
    assert {j.status for j in changed.jobs} == {"conflict"}
    assert "args" in changed.jobs[0].detail
    with pytest.raises(RunnerError, match="made differently"):
        _run(env, changed)
    # a changed catalogue is also a different cache key
    (env["nexus"] / "src" / "risks.yaml").write_text("risks: [a, b, c, d]\n")
    with pytest.raises(RunnerError, match="uncommitted"):
        _plan(env)
    assert {j.status for j in _plan(env, strict_pins=False).jobs} == {"conflict"}
    forced = _plan(env, strict_pins=False, force=True)
    assert {j.status for j in forced.jobs} == {"run"}
    assert _run(env, forced)["ok"] == 4


def test_traces_made_outside_the_runner_are_not_adopted(env):
    d = env["out"] / "X-en" / "run-1"
    d.mkdir(parents=True)
    (d / "risk-extraction.json").write_text(json.dumps(make_trace(["a"])))
    jobs = {(j.case_id, j.run): j for j in _plan(env).jobs}
    assert jobs[("X-en", 1)].status == "conflict"
    assert "without a run record" in jobs[("X-en", 1)].detail


def test_retry_after_failure(env):
    batch = _plan(env, environ={"PATH": "/usr/bin:/bin", "FAKE_MODE": "fail-once"})
    summary = _run(env, batch, retries=1)
    assert summary["ok"] == 4
    d = env["out"] / "X-en" / "run-1"
    rec = json.loads((d / "run.json").read_text())
    assert [a["returncode"] for a in rec["attempts"]] == [3, 0]
    assert (d / "risk-extraction.failed-1.json").is_file()
    assert "attempt 2" in (d / "mapper.log").read_text()


def test_persistent_failure_leaves_nothing_for_replay(env):
    batch = _plan(env, environ={"PATH": "/usr/bin:/bin", "FAKE_MODE": "fail"})
    summary = _run(env, batch, retries=1)
    assert summary["ok"] == 0 and len(summary["failed"]) == 4
    assert not list(env["out"].rglob("risk-extraction.json"))
    assert load_runs(env["out"], ["X-en", "X-es"]).runs == {}
    # a later healthy batch picks the failed runs up again
    healthy = _plan(env)
    assert {j.status for j in healthy.jobs} == {"run"}
    assert _run(env, healthy)["ok"] == 4


def test_config_pins_secrets_and_pricing(env, tmp_path):
    cfg = RunConfig(
        name="t",
        mapper={"commit": _commit(env["repo"])},
        catalogue={"commit": _commit(env["nexus"])},
        env={"POLICY_MAPPER_MODEL": "m-1"},
        secrets=["POLICY_MAPPER_API_KEY"],
        extract_args=["--temperature", "1.0"],
        pricing={"prompt_per_mtok": 2.0, "completion_per_mtok": 10.0},
    )
    with pytest.raises(RunnerError, match="POLICY_MAPPER_API_KEY"):
        _plan(env, config=cfg)
    environ = {"PATH": "/usr/bin:/bin", "POLICY_MAPPER_API_KEY": "sk-secret", "POLICY_MAPPER_MODEL": "other"}
    summary = _run(env, _plan(env, config=cfg, environ=environ))
    assert summary["cost"] == pytest.approx(4 * (1000 * 2.0 + 200 * 10.0) / 1e6)

    d = env["out"] / "X-en" / "run-1"
    trace = json.loads((d / "risk-extraction.json").read_text())
    assert trace["metadata"]["seen_key"] == "sk-secret"  # the mapper got the secret ...
    assert trace["metadata"]["argv"][4:6] == ["--temperature", "1.0"]
    for f in env["out"].rglob("*.json"):
        if f.name != "risk-extraction.json":
            assert "sk-secret" not in f.read_text()  # ... and nothing we wrote contains it
    rec = json.loads((d / "run.json").read_text())
    assert rec["env"] == {"POLICY_MAPPER_MODEL": "m-1"}  # the config wins over the shell

    bad = cfg.model_copy(update={"mapper": cfg.mapper.model_copy(update={"commit": "0" * 40})})
    with pytest.raises(RunnerError, match="pins"):
        _plan(env, config=bad, environ=environ)


def test_recordable_env_drops_secret_looking_names():
    env = recordable_env(
        {"POLICY_MAPPER_MODEL": "m"},
        ["MY_SECRET"],
        {"POLICY_MAPPER_BI_ENCODER_API_KEY": "x", "POLICY_MAPPER_TOKEN": "y", "HOME": "/h", "NEXUS_BASE_DIR": "/n"},
    )
    assert env == {"NEXUS_BASE_DIR": "/n", "POLICY_MAPPER_MODEL": "m"}


def test_cli_run_then_replay(env, tmp_path):
    cli = CliRunner()
    common = ["--mapper", str(env["exe"]), "--catalogue", str(env["nexus"]), "--cases", str(env["cases"])]
    res = cli.invoke(app, ["run", *common, "--out", str(env["out"]), "--runs", "2", "--dry-run", "--", "--no-judge"])
    assert res.exit_code == 0, res.output
    assert "4 to run" in res.output and not env["out"].exists()

    res = cli.invoke(app, ["run", *common, "--out", str(env["out"]), "--runs", "2", "--", "--no-judge"])
    assert res.exit_code == 0, res.output
    assert "done: 4/4 ok" in res.output

    out = tmp_path / "report"
    res = cli.invoke(app, ["replay", "--runs", str(env["out"]), "--cases", str(env["cases"]), "--out", str(out)])
    assert res.exit_code == 0, res.output
    prov = json.loads((out / "report.json").read_text())["inventory"]["provenance"]
    assert prov["runs_with_record"] == 4 and prov["runs_without_record"] == 0
    assert prov["mapper_commits"] == [_commit(env["repo"])]
    assert prov["token_usage"]["total_tokens"] == 4800
    md = (out / "detailed_results.md").read_text()
    assert "Runs with a run record | 4 of 4" in md
    assert "no run record" not in md

    res = cli.invoke(app, ["run", *common, "--out", str(env["out"]), "--case", "nope"])
    assert res.exit_code == 2 and "unknown case IDs" in res.output


def test_runs_in_progress_elsewhere_are_not_started_twice(env):
    import os
    import socket

    d = env["out"] / "X-en" / "run-1"
    d.mkdir(parents=True)
    (d / "run.lock").write_text(f"{socket.gethostname()}:{os.getpid()}")  # a live process owns it
    jobs = {(j.case_id, j.run): j for j in _plan(env).jobs}
    assert jobs[("X-en", 1)].status == "busy"
    summary = _run(env, _plan(env))
    assert summary["busy"] == 1 and summary["ok"] == 3
    assert not (d / "risk-extraction.json").exists()

    (d / "run.lock").write_text(f"{socket.gethostname()}:999999999")  # its owner has died
    again = _plan(env)
    assert {(j.case_id, j.run): j.status for j in again.jobs}[("X-en", 1)] == "run"
    assert _run(env, again)["ok"] == 4
    assert not list(env["out"].rglob("run.lock"))  # locks are released


def test_set_env_overrides_the_config_and_is_recorded(env):
    cfg = RunConfig(name="t", env={"POLICY_MAPPER_BASE_URL": "http://a/v1"})
    batch = _plan(env, config=cfg, set_env={"POLICY_MAPPER_BASE_URL": "http://b/v1"})
    assert batch.env["POLICY_MAPPER_BASE_URL"] == "http://b/v1"
    assert batch.child_env["POLICY_MAPPER_BASE_URL"] == "http://b/v1"
    assert batch.jobs[0].key != _plan(env, config=cfg).jobs[0].key


def test_without_a_catalogue_checkout_the_installed_package_is_the_fingerprint(env):
    # the fake mapper has no python next to it, so the package cannot be fingerprinted: strict pins refuse
    with pytest.raises(RunnerError, match="could not be fingerprinted"):
        plan(load_cases(env["cases"]), mapper_exe=env["exe"], catalogue_dir=None, out=env["out"], runs=1, extra_args=[])
    batch = plan(
        load_cases(env["cases"]),
        mapper_exe=env["exe"],
        catalogue_dir=None,
        out=env["out"],
        runs=1,
        extra_args=["--no-judge"],
        strict_pins=False,
        environ={"PATH": "/usr/bin:/bin"},
    )
    assert "--nexus-base-dir" not in batch.args
    assert batch.catalogue["source"] == "installed package" and batch.catalogue["base_dir"] is None
    assert any("could not be fingerprinted" in w for w in batch.warnings)
    assert _run(env, batch)["ok"] == 2


def test_catalogue_fingerprint_from_package_data():
    from asago_mt.runner import catalogue_fingerprint, catalogue_id

    pkg = {"ai-atlas-nexus": {"version": "1.2.5", "content_sha256": "f" * 64, "files": 171}}
    fp = catalogue_fingerprint(None, pkg)
    assert (fp["source"], fp["content_sha256"], fp["files"]) == ("installed package", "f" * 64, 171)
    other = catalogue_fingerprint(None, {"ai-atlas-nexus": {**pkg["ai-atlas-nexus"], "version": "1.2.6"}})
    assert catalogue_id(fp) != catalogue_id(other)
