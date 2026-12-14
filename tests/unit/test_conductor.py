import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from ace import conductor

NOW = datetime(2026, 12, 12, 12, 0, tzinfo=timezone.utc)
CONFIG = dict(conductor.DEFAULTS)


def run(minutes_ago, status="completed", conclusion="success", number=1):
    created = (NOW - timedelta(minutes=minutes_ago)).strftime("%Y-%m-%dT%H:%M:%SZ")
    return {"id": number, "status": status, "conclusion": conclusion, "created_at": created, "updated_at": created, "head_branch": "main"}


TASKS = ["a", "b", "c", "d", "e", "f"]


def decide(runs=(), ledger=None, event="schedule", disabled=False, force=False, tasks=None, **config):
    return conductor.decide({**CONFIG, **config}, list(runs), ledger if ledger is not None else {"seq": 1, "skill_ids": ["a", "b"]}, NOW, event, disabled, force, tasks or TASKS)


def test_it_starts_one_experiment_with_a_seed_that_follows_the_ledger():
    result = decide([run(400)], {"seq": 7, "skill_ids": ["a"]})
    assert result["action"] == "start"
    assert result["experiment"] == {"config": "experiments/configs/curriculum_v1.json", "seed": 7}


def test_nothing_starts_while_a_run_is_active_even_when_forced():
    active = [run(5, status="in_progress", conclusion=None)]
    assert decide(active)["action"] == "skip" and decide(active, force=True)["action"] == "skip"


def test_switches_and_status_refresh_never_start_anything():
    assert "variable" in decide(disabled=True)["reason"]
    assert "ace-conductor.json" in decide(enabled=False)["reason"]
    assert decide(disabled=True, force=True)["action"] == "skip"
    assert decide(event="workflow_run", force=True)["action"] == "skip"


def test_skills_of_other_task_sets_do_not_count_as_progress():
    result = decide(ledger={"seq": 3, "skill_ids": ["x", "y", "z", "u", "v", "w"]})
    assert result["action"] == "start" and result["facts"]["skills"] == 0


def test_it_stops_when_every_task_is_learned_and_budgets_hold_even_when_forced():
    assert "nothing left" in decide(ledger={"seq": 3, "skill_ids": TASKS})["reason"]
    assert decide(ledger={"seq": 3, "skill_ids": TASKS}, force=True)["action"] == "skip"
    many = [run(10 + i, number=i) for i in range(conductor.DEFAULTS["max_runs_per_24h"])]
    assert decide(many)["action"] == "skip" and decide(many, force=True)["action"] == "skip"
    full = conductor.DEFAULTS["max_ledger_entries"]
    assert decide(ledger={"seq": full, "skill_ids": ["a"]})["action"] == "skip"
    assert decide(ledger={"seq": full, "skill_ids": ["a"]}, force=True)["action"] == "skip"


def test_manual_stop_and_failure_streak_pause_until_forced_and_success_resets():
    assert decide([run(60, conclusion="cancelled", number=2)])["action"] == "skip"
    assert decide([run(60, conclusion="cancelled", number=2)], force=True)["action"] == "start"
    failed = [run(60 * i, conclusion="failure", number=i) for i in range(1, 4)]
    assert decide(failed)["action"] == "skip" and decide(failed, force=True)["action"] == "start"
    assert decide([run(30, number=9)] + failed)["facts"]["failure_streak"] == 0


def test_configuration_is_validated_and_the_committed_one_is_valid():
    committed = conductor.parse_config(Path(conductor.CONFIG_PATH).read_text())
    assert committed == dict(conductor.DEFAULTS, stop_at="2026-12-15T15:42:00Z")  # freeze, owner decision 2026-12-14
    good = dict(conductor.DEFAULTS)
    for bad in ("nope", "[]", json.dumps({**good, "extra": 1}), json.dumps({**good, "enabled": 1}),
                json.dumps({**good, "experiment_config": "../x.json"}), json.dumps({**good, "experiment_config": "experiments/configs/../../x.json"}),
                json.dumps({**good, "experiment_config": "experiments/configs/x.txt"}), json.dumps({**good, "max_runs_per_24h": 0}), json.dumps({**good, "max_runs_per_24h": 1001}),
                json.dumps({**good, "max_ledger_entries": 5001}), json.dumps({**good, "max_failure_streak": True}),
                json.dumps({**good, "stop_at": 5}), json.dumps({**good, "stop_at": "soon"})):
        with pytest.raises(conductor.ConfigError):
            conductor.parse_config(bad)


def test_command_line_stays_off_with_a_broken_configuration_and_writes_status(tmp_path):
    (tmp_path / "bad.json").write_text("{}")
    args = ["--config", str(tmp_path / "bad.json"), "--decision-out", str(tmp_path / "d.json"), "--status-out", str(tmp_path / "s.json")]
    assert conductor.main(args) == 0
    assert json.loads((tmp_path / "d.json").read_text())["action"] == "skip"
    assert json.loads((tmp_path / "s.json").read_text())["schema"] == conductor.SCHEMA


WORKFLOW = Path(".github/workflows/ace_conductor.yml").read_text()


def test_workflow_runs_trusted_code_without_secrets_and_dispatches_only_the_experiment():
    assert "ref: main" in WORKFLOW and "persist-credentials: false" in WORKFLOW
    assert "secrets." not in WORKFLOW
    assert sorted(re.findall(r"gh workflow run (\S+)", WORKFLOW)) == ["ace_experiment.yml", "ace_watchdog.yml", "health-check.yml"]  # health-check.yml: owner request 2026-12-13 (read-only checks, one issue)
    assert "contents: write" not in WORKFLOW and "git push" not in WORKFLOW  # only the finalizers write to the repository
    assert "${{ inputs" not in "\n".join(line for line in WORKFLOW.splitlines() if line.strip().startswith(("run:", "python", "gh ")))
    for line in WORKFLOW.splitlines():
        if "uses:" in line:
            assert re.search(r"@[0-9a-f]{40}\b", line)


def test_the_watchdog_recovers_one_probe_per_cooldown_and_gives_up_at_the_cap():
    failed = [run(30 + 10 * i, conclusion="failure", number=i) for i in range(1, 4)]
    assert decide(failed)["action"] == "skip"
    probe = conductor.decide(CONFIG, failed, {"seq": 1, "skill_ids": []}, NOW, "schedule", False, False, TASKS, True)
    assert probe["action"] == "start" and "recovery probe" in probe["reason"]
    fresh = [run(5, conclusion="failure", number=9)] + failed
    assert conductor.decide(CONFIG, fresh, {"seq": 1}, NOW, "schedule", False, False, TASKS, True)["action"] == "skip"
    many = [run(30 + 10 * i, conclusion="failure", number=i) for i in range(1, conductor.RECOVER_STREAK_CAP + 1)]
    gave_up = conductor.decide(CONFIG, many, {"seq": 1}, NOW, "schedule", False, False, TASKS, True)
    assert gave_up["action"] == "skip" and "gave up" in gave_up["reason"] and gave_up["rearm_watchdog"] is False
    stopped = [run(5, conclusion="cancelled", number=5)] + failed
    assert conductor.decide(CONFIG, stopped, {"seq": 1}, NOW, "schedule", False, False, TASKS, True)["action"] == "skip"


def test_a_failing_finalization_counts_as_a_failure_and_the_watchdog_rules_for_rearming():
    finalize = [run(30 + 10 * i, conclusion="failure", number=i) for i in range(1, 4)]
    result = conductor.decide(CONFIG, [run(5)], {"seq": 1}, NOW, "schedule", False, False, TASKS, False, finalize)
    assert result["action"] == "skip" and result["facts"]["failure_streak"] == 3
    assert decide([run(30)])["rearm_watchdog"] is True
    assert decide([run(30)], disabled=True)["rearm_watchdog"] is False
    assert decide([run(30, conclusion="cancelled")])["rearm_watchdog"] is False
    assert decide(ledger={"seq": conductor.DEFAULTS["max_ledger_entries"], "skill_ids": []})["rearm_watchdog"] is False


WATCHDOG = Path(".github/workflows/ace_watchdog.yml").read_text()


def test_the_watchdog_workflow_is_manual_only_unprivileged_and_pinned():
    assert "workflow_dispatch:" in WATCHDOG and not re.search(r"\n  (schedule|push|pull_request|workflow_run):", WATCHDOG)
    assert "ref: main" in WATCHDOG and "persist-credentials: false" in WATCHDOG
    assert "contents: read" in WATCHDOG and "contents: write" not in WATCHDOG and "secrets." not in WATCHDOG and "${{ inputs" not in WATCHDOG
    assert sorted(re.findall(r"gh workflow run (\S+)", WATCHDOG)) == ["ace_conductor.yml", "ace_watchdog.yml"]
    assert "group: ace-watchdog" in WATCHDOG and "cancel-in-progress: false" in WATCHDOG
    for line in WATCHDOG.splitlines():
        if "uses:" in line:
            assert re.search(r"@[0-9a-f]{40}\b", line)


def test_the_watchdog_keeps_watching_only_while_ace_should_run():
    assert decide([run(30)])["rearm_watchdog"] is True
    assert decide([run(30)], disabled=True)["rearm_watchdog"] is False
    assert decide([run(30, conclusion="cancelled")])["rearm_watchdog"] is False
    assert decide(ledger={"seq": conductor.DEFAULTS["max_ledger_entries"], "skill_ids": []})["rearm_watchdog"] is False


def test_after_stop_at_nothing_starts_not_even_forced_and_the_watchdog_stops():
    for force in (False, True):
        result = decide([run(400)], stop_at="2026-12-12T11:00:00Z", force=force)
        assert result["action"] == "skip" and "frozen" in result["reason"] and result["rearm_watchdog"] is False
    assert decide([run(400)], stop_at="2026-12-13T00:00:00Z")["action"] == "start"
