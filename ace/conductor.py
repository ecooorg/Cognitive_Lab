"""Unattended continuation of ACE experiments (audit 3, P1): the decision logic of the conductor workflow.

The workflow runs trusted code from main only. This module decides whether to dispatch ONE more bounded experiment now.
It never loops inside a runner: every experiment is a separate, independently limited workflow run that the trusted
finalization workflow validates before anything reaches the ledger. Limits are in ``.github/ace-conductor.json``; the
repository variable ``ACE_CONDUCTOR_DISABLED=true`` switches it off at any time.
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

SCHEMA = "ace-status@1"
CONFIG_PATH = ".github/ace-conductor.json"
BOUNDS = {"max_runs_per_24h": (1, 1000), "max_failure_streak": (1, 10), "max_ledger_entries": (1, 5000)}
DEFAULTS: dict[str, Any] = {"enabled": True, "experiment_config": "experiments/configs/curriculum_v1.json", "max_runs_per_24h": 700,
                            "max_failure_streak": 3, "max_ledger_entries": 3000,
                            "stop_at": ""}  # UTC ISO time after which nothing starts: frozen (owner decision 2026-12-14)
# Automatic recovery (0.27): after a failure streak the watchdog may start ONE probe experiment per cooldown; a persistent
# cause stops at the cap and waits for force=true. A failed finalization counts as a failure (it records nothing).
RECOVER_COOLDOWN_MINUTES = 20
RECOVER_STREAK_CAP = 12
ACTIVE = {"queued", "in_progress", "waiting", "pending", "requested"}


class ConfigError(ValueError):
    """The configuration is missing, malformed or outside its bounds."""


def parse_config(text: str) -> dict[str, Any]:
    try:
        data = json.loads(text)
    except ValueError as exc:
        raise ConfigError("configuration is not valid JSON") from exc
    if not isinstance(data, dict) or set(data) != set(DEFAULTS):
        raise ConfigError(f"configuration keys must be exactly {sorted(DEFAULTS)}")
    if not isinstance(data["enabled"], bool):
        raise ConfigError("enabled must be true or false")
    path = data["experiment_config"]
    if not isinstance(path, str) or not path.startswith("experiments/configs/") or not path.endswith(".json") or ".." in path:
        raise ConfigError("experiment_config must be a .json file under experiments/configs/")
    for key, (low, high) in BOUNDS.items():
        value = data[key]
        if isinstance(value, bool) or not isinstance(value, int) or not low <= value <= high:
            raise ConfigError(f"{key} must be an integer from {low} to {high}")
    if not isinstance(data["stop_at"], str):
        raise ConfigError("stop_at must be a UTC ISO time or empty")
    if data["stop_at"]:
        try:
            _time(data["stop_at"])
        except ValueError as exc:
            raise ConfigError("stop_at must be a UTC ISO time or empty") from exc
    return data


def _time(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def _streak(done: list[dict[str, Any]]) -> int:
    streak = 0
    for run in done:
        if run["conclusion"] in {"failure", "timed_out"}:
            streak += 1
        elif run["conclusion"] == "success":
            break
    return streak


def _finished(runs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    runs = sorted((r for r in runs if r.get("head_branch", "main") == "main"), key=lambda r: r["created_at"], reverse=True)
    return [r for r in runs if r.get("status") == "completed" and r.get("conclusion") in {"success", "failure", "timed_out", "cancelled"}]


def run_facts(runs: list[dict[str, Any]], now: datetime, finalize_runs: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    runs = sorted((r for r in runs if r.get("head_branch", "main") == "main"), key=lambda r: r["created_at"], reverse=True)
    done = [r for r in runs if r.get("status") == "completed" and r.get("conclusion") in {"success", "failure", "timed_out", "cancelled"}]
    finalize_done = _finished(finalize_runs or [])
    streak = max(_streak(done), _streak(finalize_done))  # a finalization that keeps failing records nothing: it stops the loop too
    last = max((r for r in (done[:1] + finalize_done[:1])), key=lambda r: r.get("updated_at") or r["created_at"], default=None)
    since = now - timedelta(hours=24)
    return {"active": sum(1 for r in runs if r.get("status") in ACTIVE), "failure_streak": streak,
            "last_completed": done[0]["conclusion"] if done else None,
            "last_completed_at": (last.get("updated_at") or last["created_at"]) if last else None,
            "runs_24h": sum(1 for r in runs if _time(r["created_at"]) >= since)}


def rearm(config: dict[str, Any], facts: dict[str, Any], disabled_variable: bool) -> bool:
    """Whether the watchdog should keep watching: not when switched off, manually stopped, out of ledger budget or given up."""
    return not (disabled_variable or not config["enabled"] or facts.get("frozen") or facts["last_completed"] == "cancelled"
                or facts["ledger_seq"] >= config["max_ledger_entries"] or facts["failure_streak"] >= RECOVER_STREAK_CAP)


def decide(config: dict[str, Any], runs: list[dict[str, Any]], ledger: dict[str, Any], now: datetime, event: str,
           disabled_variable: bool, force: bool, tasks: list[str], recover: bool = False,
           finalize_runs: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    """``ledger`` has ``seq`` (entries recorded) and ``skill_ids``. ``tasks`` are the task names of the configured experiment."""
    facts = run_facts(runs, now, finalize_runs)
    seq = ledger.get("seq", 0) if isinstance(ledger.get("seq", 0), int) else 0
    have = ledger.get("skill_ids", []) if isinstance(ledger.get("skill_ids", []), list) else []
    learned = sorted(set(tasks) & {str(item) for item in have})  # skills of other task sets do not count as progress here
    task_count = len(tasks)
    skills = len(learned)
    facts.update({"ledger_seq": seq, "skills": skills, "tasks": task_count,
                  "frozen": bool(config.get("stop_at")) and now >= _time(config["stop_at"])})
    start = {"config": config["experiment_config"], "seed": seq}  # the seed follows the ledger, so consecutive runs differ

    def result(action: str, reason: str) -> dict[str, Any]:
        return {"action": action, "reason": reason, "facts": facts, "experiment": start if action == "start" else None,
                "rearm_watchdog": rearm(config, facts, disabled_variable)}

    if event == "workflow_run":
        return result("skip", "status refresh only")
    if disabled_variable:
        return result("skip", "switched off by the repository variable ACE_CONDUCTOR_DISABLED")
    if not config["enabled"]:
        return result("skip", "switched off in .github/ace-conductor.json")
    if facts["frozen"]:
        return result("skip", f"frozen: the experiment period ended at {config['stop_at']} (ACE continues in ecooorg/Aether_Lab)")
    if facts["active"]:
        return result("skip", "an experiment run is already queued or running")
    if task_count and skills >= task_count:
        return result("skip", "every task of the configured set already has a verified skill; nothing left to learn")
    if facts["runs_24h"] >= config["max_runs_per_24h"]:
        return result("skip", "daily limit of experiment runs reached")
    if seq >= config["max_ledger_entries"]:
        return result("skip", "ledger entry budget reached; the owner decides whether to raise it")
    if force:
        return result("start", "forced by the owner (failure and stop rules are bypassed, budgets are not)")
    if facts["last_completed"] == "cancelled":
        return result("skip", "the last experiment run was cancelled (manual stop); dispatch with force=true to resume")
    if facts["failure_streak"] >= config["max_failure_streak"]:
        waited = (now - _time(facts["last_completed_at"])).total_seconds() / 60 if facts["last_completed_at"] else 0.0
        if recover and facts["failure_streak"] < RECOVER_STREAK_CAP and waited >= RECOVER_COOLDOWN_MINUTES:
            return result("start", f"automatic recovery probe after {facts['failure_streak']} failed runs (waited {int(waited)} min)")
        if recover and facts["failure_streak"] >= RECOVER_STREAK_CAP:
            return result("skip", f"{facts['failure_streak']} failed runs in a row; automatic recovery gave up, fix the cause, then dispatch with force=true")
        return result("skip", f"{facts['failure_streak']} failed experiment runs in a row; fix the cause, then dispatch with force=true")
    return result("start", "open goals remain, no active run, limits not reached")


def build_status(decision: dict[str, Any], runs: list[dict[str, Any]], main_sha: str, now: datetime) -> dict[str, Any]:
    recent = sorted(runs, key=lambda r: r["created_at"], reverse=True)[:10]
    return {"schema": SCHEMA, "generated_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "main_sha": main_sha,
            "decision": {"action": decision["action"], "reason": decision["reason"], "experiment": decision["experiment"]},
            "facts": decision["facts"],
            "recent_experiment_runs": [{"run_id": r.get("id"), "created_at": r.get("created_at"), "status": r.get("status"),
                                        "conclusion": r.get("conclusion")} for r in recent]}


def _load(path: str | None, default: Any) -> Any:
    if not path:
        return default
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else "")
    parser.add_argument("--config", type=Path, default=Path(CONFIG_PATH))
    parser.add_argument("--runs")
    parser.add_argument("--ledger")
    parser.add_argument("--event", default="schedule")
    parser.add_argument("--now", default=None)
    parser.add_argument("--main-sha", default="")
    parser.add_argument("--disabled", default="")
    parser.add_argument("--force", default="")
    parser.add_argument("--recover", default="")
    parser.add_argument("--finalize-runs")
    parser.add_argument("--decision-out", type=Path, required=True)
    parser.add_argument("--status-out", type=Path, required=True)
    args = parser.parse_args(argv)
    now = _time(args.now) if args.now else datetime.now(timezone.utc)
    try:
        config = parse_config(args.config.read_text(encoding="utf-8"))
    except (OSError, ConfigError) as exc:
        config = dict(DEFAULTS, enabled=False)
        print(f"Invalid conductor configuration, staying off: {exc}")
    runs = _load(args.runs, [])
    runs = [r for r in runs if isinstance(r, dict) and "created_at" in r] if isinstance(runs, list) else []
    finalize_runs = _load(args.finalize_runs, [])
    finalize_runs = [r for r in finalize_runs if isinstance(r, dict) and "created_at" in r] if isinstance(finalize_runs, list) else []
    ledger = _load(args.ledger, {})
    ledger = ledger if isinstance(ledger, dict) else {}
    try:
        tasks = [str(t) for t in json.loads(Path(config["experiment_config"]).read_text(encoding="utf-8"))["tasks"]]
    except (OSError, ValueError, KeyError, TypeError):
        tasks = []
    decision = decide(config, runs, ledger, now, args.event, args.disabled.lower() == "true", args.force.lower() == "true", tasks,
                      args.recover.lower() == "true" or args.event == "schedule", finalize_runs)
    args.decision_out.write_text(json.dumps(decision, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    args.status_out.write_text(json.dumps(build_status(decision, runs, args.main_sha, now), indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"{decision['action']}: {decision['reason']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
