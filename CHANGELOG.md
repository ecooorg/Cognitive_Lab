# Changelog

## 0.33.11 - Final note before archiving

- README states the final state: frozen at 2026-12-15 15:42 UTC, successor ecooorg/Aether_Lab (code and experiment loop), data kept on `ace-ledger` and `workflow-logs`. Documentation only.

## 0.33.10 - Freeze at the end of cycle C5.0 (0.33.9 is the library-cap change in Aether_Lab)

- Owner decision 2026-12-14: ACE moved to ecooorg/Aether_Lab (`cognitive/`, with its full history). Experiments here keep running back to back until `stop_at` (`2026-12-15T15:42:00Z`, new key in `.github/ace-conductor.json`); after that the conductor starts nothing, not even when forced, and the watchdog stops. Data on `ace-ledger` and `workflow-logs` is kept and never deleted.

## 0.33.8 - MIT license

- Owner decision 2026-12-14: the repository uses the MIT license, as Aether_Reverse does, so ACE can move into the shared Aether_Lab proving ground with its history.
- No code change.

## 0.33.8 - Type annotation fix in the synthesizer behaviour probe

- `synthesizer._behaviour()`: `value` is annotated `object`, so mypy accepts the `"error"` marker next to evaluator results (CI `mypy ace` was failing). No behaviour change; gates, limits and DSL unchanged.

## 0.33.7 - The searched library is bounded; actions record their planner

- Owner decisions 2026-12-14, from the 48-hour audit: success fell from 54 % to 20 %, and at fixed depth from 48 % to 37 % (depth 3) and from 28 % to 10 % (depth 4) while the library grew to 2618 skills, each an extra unary operation in every enumeration.
- `synthesizer.select_library()`: skills that behave alike on ten fixed probe lists, or like a built-in list operation, are dropped; of the rest the smallest `MAX_LIBRARY_OPS` (200) are searched. Deterministic; the stored library is not changed or pruned.
- Every action in the experiment record now carries `planner`, so planner comparisons (E5/E6) can be read per action.
- Not changed: gates, limits, DSL, ledger format. Open: a fixed held-out task set for E5/E6, and an A/B run of the cap on a fixed set.

## 0.33.6 - Ledger writes cannot follow symbolic links; DSL inputs obey the integer range

- Audit findings P1 (owner request 2026-12-14), both reproduced before the fix. (1) `ace/memory/transaction.py`: `_safe()` rejected `..` and absolute paths but not a symbolic link inside the ledger, so a staged write or delete could land outside it. It now also requires the resolved path to stay inside the resolved root and out of `.tx`, and a symlinked `.tx` is refused by `commit` and `recover`. (2) `ace/program_learning/dsl/interpreter.py`: `_freeze()` accepted any int, so pass-through operations (`reverse`, `sort`, `take`, ...) could return values beyond `MAX_ABS` (10^9). Every input element is now range-checked (`EvalError`). Tests in `tests/security/test_ledger_transaction.py` and `tests/security/test_dsl_hostile.py` fail without the change.
- Unchanged: ledger format, gates, limits, DSL operations.

## 0.33.5 - Task difficulty is recorded; archiver catches up

- Owner command 2026-12-13 (24-hour control of the 48-hour trial). Finding: the solve rate fell from 54 % to 22 % over 529 experiments. Cause established from the curriculum itself: a generated behaviour is never repeated across families, so later seeds are forced into deeper pipelines (share of depth-2 tasks 29 % in seeds 1-100, 3 % in seeds 501-529; depth-4 21 % to 47 %). The drop is mostly rising difficulty, not a regression.
- Every action in the experiment record now carries `family` (`gen_d<depth>` for generated tasks), so success can be read per depth. Older entries have none; the depth is derivable from the task name through `benchmarks.task_families.generated.lookup`.
- Open (not changed): 43 % of budget failures stop after at most 3 oracle queries, so the enumeration budget (20 000 / 60 000 candidates) is spent before the oracle is asked; a guided search would be a learner change and needs its own plan.
- Log archiver: 500 downloads per pass (was 200).
- Unchanged: gates, limits, ledger format version, finalizer rules.

## 0.33.4 - Everything in English

- Owner request 2026-12-13 (fewer tokens, one language). The owner quotes left in Russian in `CONTRIBUTING.md` and this changelog are translated; meaning unchanged. No Russian text remains in the repository.

## 0.33.3 - Owner region and language rules recorded

- Owner request 2026-12-13. `CONTRIBUTING.md` states that the owner is in Zurich, Switzerland (times are given to the owner in Zurich time, stored timestamps stay UTC) and that the application, documentation and all files are English while chat is Russian or English.

## 0.33.2 - A superseded experiment is not a failure

- Owner report 2026-12-13 (e-mails about errors). Run 49089108106 of `ACE Finalize Ledger` was red with "the ledger changed since the experiment started": two experiments started from the same ledger state, the second was correctly refused and nothing was written, but the red run counted towards the failure streak and sent an e-mail. `apply_delta` now raises `StaleExperiment` for that case, `ace finalize` exits with 3 and the finalizer ends with a notice instead of a failure. Every other refusal stays an error (exit 2). Tests in `tests/integration/test_cli.py`.

## 0.33.1 - Health check no longer blocks itself

- The first hourly checks stayed red after the problem was fixed because the check counted its own earlier failed run as a red workflow. It now ignores its own workflow in that rule (its real findings are listed separately). Test added. Unchanged: everything else.

## 0.33.0 - Hourly health check with e-mail alert

- Owner request 2026-12-13. `health-check.yml` + `scripts/health_check.py` (same engine in the three repositories) confirm every hour that the loop runs: a successful Experiment, Finalize, Conductor and Watchdog run within the limits of `.github/health-check.json`, a fresh `ace-ledger`, `ace validate-state` on the real ledger, no red workflow, the log archive branch fresh (the check starts the archive when it is stale), the other repositories' checks alive. A problem opens one issue labelled `health` that mentions the owner (GitHub e-mails it), repeats at most every 12 hours and closes on recovery; the job is red too. The conductor starts the check when the last run is older than 50 minutes because the cron rarely fires. `tests/unit/test_conductor.py` allows exactly one new dispatch target, `health-check.yml`. Tests: `tests/unit/test_health_check.py`.

## 0.32.1 - Infrastructure documentation matches the code

- Audit finding (2026-12-13): `docs/ACE_GITHUB_INFRASTRUCTURE.md` still said the workflows had never run, did not mention the conductor, the watchdog, the transactional writes, compaction in one transaction, or the finalizer waiting for the producer, and the README quoted a test count of 143. The document is rewritten from the workflow files and `.github/ace-conductor.json`; the README no longer carries a test count. `tests/unit/test_version_sync.py` fails when a workflow file is not described.

## 0.32.0 - Stored state is checked against the chain

- Audit findings P1 and P2 (2026-12-13). Skills and the world model were loaded without comparing them with what the ledger recorded, and a missing or malformed `head.json` passed `verify_chain()`.
- Every finalization now records `world_model_digest` in the entry payload (skill digests were already recorded). `Ledger.verify_skills()` requires each stored skill to be declared by the chain with the same SHA-256, no unrecorded skill file and no recorded skill missing; `verify_world_model()` compares the file with the head entry digest (entries from before 0.32 carry none, so only that check is skipped until the next finalization).
- Checks run on `load_registry()` and `load_world_model()` (a mismatch raises `LedgerError`), in `apply_delta`, after every recovery that changed anything (`Ledger.recover()`), and in `validate-state`.
- `verify_chain()` reports a missing `head.json` when entries exist and a head file that is unreadable or not exactly `{seq, hash}`.
- Checked against the real `ace-ledger` branch: `validate-state` passes. Tests: `tests/security/test_state_integrity.py`.

## 0.31.0 - Compaction is atomic too

- Owner request 2026-12-13: `snapshots.compact` wrote the snapshot and then deleted the folded entry files one by one, so a crash in between left the snapshot and loose entries both visible (duplicate sequence numbers). It now uses the ledger transaction: the transaction also carries deletions, applied after every new file is in place (`manifest.json` lists `deletes`), `Ledger.recover()` runs first and finishes an interrupted compaction by rolling forward (a missing file to delete is not an error). Tests kill the compaction at the commit point, before the snapshot is in place and in the middle of the deletions; after recovery the chain verifies, there are no duplicate sequence numbers and a second compaction finds nothing to fold.

## 0.30.0 - The finalizer records only completed, successful experiments

- Audit finding P1 (owner): `ace_finalize_ledger.yml` accepted a producer in state `in_progress` or `queued`, so an experiment cancelled after it had dispatched the finalizer could still reach the permanent ledger. The finalizer now waits until the producer run is completed (`gh run watch`, no `sleep` in the file) and requires `completed success`; the state is read again immediately before the ledger is touched and again before the push. Job timeout 10→25 minutes for the wait. Test `test_finalizer_trusts_code_from_main_and_checks_the_producer` pins it.

## 0.29.0 - Atomic ledger writes with crash recovery; one source for the version

- Audit finding (owner, high priority): `apply_delta` wrote the skills, the world model, the chain entry and `head.json` one after another, so a crash between two writes left skills or a world model without the chain entry that justifies them. New `ace/memory/transaction.py`: every file is staged under `.tx/files/`, `.tx/manifest.json` (paths and sha256) is renamed into place as the commit point, then the files are moved with atomic renames and `head.json` last. `Ledger.recover()` (called first by `apply_delta`) finishes a transaction that has a manifest (roll forward, hashes checked) and discards one without (roll back); `verify_chain` reports an unfinished transaction. `Ledger.append` uses the same transaction. Tests `tests/security/test_ledger_transaction.py` kill the write at every step. Not covered: compaction (`snapshots.compact`) still deletes entries after writing the snapshot; it runs in its own workflow and is a candidate for the same treatment.
- Audit finding (owner): README and `docs/ACE_ROADMAP.md` said 0.24.0 while the project was 0.28.0. The version now has one source, `ace.__version__`; `pyproject.toml` reads it (`dynamic`), `python -m ace.versioning` checks the documents and `--write` rewrites them; test `tests/unit/test_version_sync.py` fails when a document or the newest changelog entry lags.
- Correction: the 0.28.0 entry below was lost when it was committed (a faulty edit script), so 0.28.0 had no changelog entry until now.

## 0.28.0 - A watchdog keeps the ACE loop alive

- Owner approval 2026-12-13 ("I allow it"): `ace_watchdog.yml` (dispatch-only, trusted `main` code, `contents: read`, no secrets, one at a time) waits 20 minutes, asks the conductor to decide with `recover=true` and arms its next run; the conductor arms one whenever none is waiting. It stops re-arming when ACE is switched off, stopped by the owner, out of ledger budget, or after 12 failures in a row. The loop no longer depends on GitHub running the cron.
- Policy change, owner-approved: `test_no_sleep_loops_or_credentials` allows exactly one bounded `sleep` in `ace_watchdog.yml` and no `while`/`until`; every other workflow keeps the ban.

## 0.27.0 - The ACE loop survives a failed finalization

- Owner request 2026-12-13: keep the experiments running without failures. Before, the finalizer handed off to the conductor only after a success, so one failed finalization ended the chain until the late 6-hour cron. Now it hands off after every finalization; the conductor counts failed finalizations in the failure streak (a run that records nothing is a failure) and a scheduled run uses `recover`: after a streak of 3 it may start one probe experiment per 20-minute cooldown, and gives up at 12 failures in a row until `force=true`. A manual stop, the switches and the budgets are never overridden.
- Limits raised (owner: experiments run for weeks, limits are not a concern): `max_runs_per_24h` 240→700 (bound 1000; at one experiment every ~2 minutes 240 would have paused the loop after about 8 hours), `max_ledger_entries` 1500→3000 (bound 5000), JSON size guard 20→50 MB (3000 entries are about 23 MB of world model).
- Not done, owner decision pending: a watchdog workflow (as in Evolution_Lab 4.86) needs one bounded `sleep 1200`, which `test_no_sleep_loops_or_credentials` forbids; the policy is not weakened without the owner. Tests in `tests/unit/test_conductor.py`.

## 0.26.0 - The size guard no longer stops the ledger

- `ACE Finalize Ledger` refused every run from 2026-12-13 00:58 UTC with `world_model.json is too large`: the world model (stored with `indent=2`) reached 1 999 761 bytes against `MAX_JSON_BYTES = 2_000_000`, so no experiment could be recorded. The guard exists against a corrupt or hostile file, so it is raised to 20 000 000 bytes (about 2500 more entries at the current growth, beyond `max_ledger_entries` 1500). Acceptance policy, finalizer rules and conductor limits are not changed. Test `tests/unit/test_size_guard.py`.
- Open: the world model has no pruning (counterexample states and prediction records only grow). Bounding it changes calibration data, so it is left to the owner.

## 0.25.0 - Workflow logs are kept without a time limit

- Owner request 2026-12-13, quoted: "we need to keep the logs in the repository without a time limit. A folder must be created in each repo, with nested folders for each workflow". New `archive_workflow_logs.yml` (hourly, manual) runs `.github/scripts/archive_workflow_logs.py` from `main`: every completed run attempt's full log goes to branch `workflow-logs`, `workflow-logs/<workflow>/<YYYY-MM-DD>/<run_id>-a<attempt>-<conclusion>.log.gz`, with `_index/<day>.tsv` and a `_state.json` cursor. A separate branch keeps `main` small and starts no workflows. Expired logs are recorded as unavailable; the first pass backfills 90 days, at most 200 downloads per pass. The same mechanism is added to `Aether_Reverse` and `Evolution_Lab` at the owner's request.
- Repository policy: the archiver is the third workflow allowed `contents: write` (writes only `workflow-logs`; owner granted the permission 2026-12-13). Tests `tests/unit/test_archive_workflow_logs.py`.

## 0.24.0 - What was useful in the ACAW prototype; prototype removed

- Owner request 2026-12-13: keep from `acaw_core/` only what is useful, delete the rest. Review: a toy world with hand-written matrices, `main.py` did not compile, flat imports, an undeclared `numpy` dependency, no tests; the Markov "thought" text chose actions by keywords; its causal module compared its own model's predictions, not real interventions. It also failed the Lint step (38 ruff errors) since its upload.
- Taken: (1) expected free energy. `expected_information_gain` (exact mutual information of one Beta-Bernoulli outcome, own digamma, no dependency) and planner `efe` = P(success) x gap - cost + epistemic value; schema and `PLANNERS` list it. (2) Every action record keeps `considered`: the first-step score of up to 8 permitted actions, so the ledger shows why the winner won (block F1 idea). First comparison: `experiments/reports/planner_efe_v0.24.md` (efe uses 13% fewer candidates than utility on experience_v2; fixed rules still cheaper).
- Not taken: the Markov/Hebbian text generator, the forward-model "agency" score, episode-distance novelty (the generated curriculum already rejects duplicates). `acaw_core/` deleted; it remains in git history (commit b3d9b03).
- Not changed: the conducted experiment keeps `utility`; acceptance policy, finalizer, limits.

## 0.23.0 - The conducted experiment states its hypothesis; VGG counts manual runs

- Owner approval 2026-12-12 (specification "Evolutionary Autonomous Improvement", sections 3.2 and 6; audit 6 block D). The experiment configuration schema gains optional `hypothesis` {claim, control, metric, falsified_if, stop_if}; `curriculum_v1.json` (the conducted experiment) states it: library reuse should lower search cost on new generated families, compared with no library and `largest_first` (plan E5, E6). A test requires the conductor's experiment to state one.
- `python -m ace.vgg --runs-json <saved /actions/runs pages>` adds `interventions`: runs a person started, per UTC day and workflow. Measurement only.
- Not changed: acceptance policy, finalizer, conductor limits.

## 0.22.0 - Predictions pool outcomes of the same kind and tier

- Signal (owner, 2026-12-12): predictions were 0.5 and Brier 0.25. Cause: action keys name their task (`learn:<task>:<tier>`), so the family-level prior of a new task never matched a stored cell; with the generated curriculum every task is new.
- `Transitions.predict`: prior chain pooled `<kind>:<tier>` over all families (other tasks only) -> the same within the task's family -> the task's own record, each level worth `PRIOR_STRENGTH` pseudo-observations. Computed from the stored counts, so no schema change or migration; action keys without a task part pool by the key itself.
- Replay of the 154 ledger records (`experiments/reports/calibration_pooled_v0.22.md`): Brier 0.25 -> 0.198 (a hindsight constant rate gives 0.228); 132 distinct predictions instead of 1. The utility planner now sees these probabilities, so it tries likely tasks first.
- Tests: the hierarchy test now expects a stranger family to borrow the pooled record (between 0.5 and the sibling's value); new `test_new_tasks_borrow_outcomes_of_the_same_kind_and_tier`. Not changed: acceptance policy, finalizer, limits.

## 0.21.0 - Finalizer re-verifies skills in dependency order

- Failure: experiment `49007900056` succeeded, finalizer `49007925522` refused the delta ("skill g24_3: unknown skill @g24_4"): within one run the curriculum learned `g24_4`, then `g24_3` as `(@g24_4 (reverse x))`, and `apply_delta` re-verified skills sorted by dependency count and name, so the caller came first. The refusal was correct but lost the run and stopped the unattended chain (no hand-back after a refusal). Reproduced locally on a copy of `ace-ledger` seq 23: refused with the old code, recorded (seq 24) with the fix.
- `ace.memory.ledger.dependency_order`: skills of a delta are re-verified after the delta skills they call; a cycle is refused; a dependency that is neither in the ledger nor in the delta is still refused by re-verification. Every skill is still re-verified under the trusted policy; nothing is accepted that was refused before for another reason.
- A refused delta still stops the chain on purpose: the next run would start from the same ledger head and repeat the same experiment. Tests: `tests/regression/test_delta_dependency_order.py` (order and cycle; three curriculum runs finalized in a row).

## 0.20.0 - Conductor budget 240 runs per day, ledger ceiling 1500

- Owner answer 2026-12-12 ("yes" to 240 runs per day and 1500 entries). Conductor bounds and configuration: `max_runs_per_24h` 48 → 240, `max_ledger_entries` 500 → 1500. Reason: ACE uses no model quota, each run takes 1-2 minutes, and the generated curriculum gives new tasks every run; at 48 the chain idled most of the day. Tests: the bad-configuration test refuses 241 runs and 1501 entries. Not changed: learner, policy, per-run limits.

## 0.19.0 - Unattended curriculum: generated families, conductor chain, larger budgets

- Owner decision 2026-12-12 ("do everything you proposed": 48-hour data plan). Audit-5 item E4 pulled forward.
- `benchmarks/task_families/generated.py`: family `g<seed>_0..5` from typed DSL pipelines (1-3 list operations, a reducer half of the time); kept only if error-free on 124 probe inputs, not constant, not the identity, and unlike every named task and every earlier generated task. The checker is the generating program; the learner sees examples only. `BY_NAME` resolves `g<seed>_<i>` lazily and deterministically, so the trusted finalizer re-verifies generated skills like named ones.
- `experiments/configs/curriculum_v1.json` (schema: optional boolean `curriculum`): `run-experiment` replaces the placeholder task list with the family of ledger seq + 1, so every run meets new tasks. Local run on a copy of `ace-ledger` seq 10: 5 of 6 learned, one by reusing a skill of the same family; finalize accepted.
- Conductor: config and defaults point to `curriculum_v1.json`; budget 48 runs per 24 h (was 12) and 500 ledger entries (was 50), both inside the existing bounds. `ace_finalize_ledger.yml` ends by dispatching `ace_conductor.yml` with `force=false` (needs `actions: write`), so runs continue without the rarely firing cron; every conductor limit applies.
- Tests: `test_curriculum.py` (4), conductor tests use the configured budgets, the finalizer policy test asserts the hand-back without force. Not changed: learner, acceptance policy, limits per run, planner.

## 0.18.0 - Analysis on request; VGG v0

- Owner rule of 2026-12-12 (audit 5 follow-up) in `CONTRIBUTING.md`: runs work unattended; assistants record run ids, do not poll, analyse only on request.
- `python -m ace.vgg --ledger-dir <checkout of ace-ledger>`: Verified Generalization Growth v0 (tasks learned per entry, how many by reusing a stored skill, candidates per learned task). On `ace-ledger` seq 10: 35 tasks learned, 19 by reuse (0.54). A measurement, not a gate. Test `test_vgg.py`.

## 0.17.0 - B2 drill complete; the finalizer is dispatched again

- 0.15.0 started the finalizer on `workflow_run`, but GitHub does not fire `workflow_run` for a run that the workflow token started (the conductor starts experiments that way): experiment `48991244641` (resumed by the conductor with `force=true`, `48991215126`) succeeded and nothing finalized it. It was finalized by a manual dispatch with the same producer check (seq 10: `count_distinct_mod3`, `top3_mod3_desc` via `abs_top3` from `fresh_v4`).
- Restored: the experiment dispatches the finalizer as its last step (`actions: write` again). Kept from the drill: the finalizer refuses a producer that already ended without success (cancelled or failed); a producer still in progress is accepted, because nothing may wait in a workflow. Remaining window, recorded: a cancel that arrives during the producer's final dispatch step can still be recorded; the finalizer re-verifies every skill, so the ledger stays valid.
- B2 drill record: broken experiment `48990136561` failed and recorded nothing; manual cancel `48990239637` (in its last step) was recorded as seq 9; conductor `48990935601` then skipped with "the last experiment run was cancelled (manual stop)"; conductor `48991215126` with `force=true` resumed. Tests: the producer-check test asserts the refusal text.

## 0.16.0 - Fifth family `fresh_v5`; fix the red check of 0.15.0

- 0.15.0 pointed `.github/ace-conductor.json` at `fresh_v3` while the conductor default stayed `fresh_v4`; the test that keeps the file equal to the defaults failed (ACE CI on `f69b408`). Both now name the new family `fresh_v5`, which has open goals for the stop-and-resume drill and for further runs.
- `fresh5` (`mod3_values`, `count_mod3_zero`, `sum_mod3`, `count_distinct_mod3`, `top3_mod3_desc`, `sum_top3_mod3`), fixed before results; four tasks name prerequisites; `max_actions` 2. Local simulation on a copy of `ace-ledger` seq 9: 2 + 1 + 2 + 1 tasks in four runs; `top3_mod3_desc` reused `abs_top3`, learned in `fresh_v4`.
- Tests: 1 new (`test_fresh5_is_a_disjoint_ladder_with_correct_references`); the conductor test expects `fresh_v5`. Not changed: learner, planner, limits, policy.

## 0.15.0 - B2 drill finding: only successful experiments are recorded

- B1 on GitHub: three conductor-started experiments on `fresh_v4` learned 2 + 2 + 2 tasks (`48989809946` seq 7: `abs_span`, `abs_top3`; `48989987649` seq 8: `abs_top3_span`, `sum_abs_top3` from the seq-7 skills; `48990239637` seq 9: `sum_abs_top3_distinct`, `abs_sorted`), matching the local simulation.
- B2 drill, part 1: a broken experiment (`48990136561`, missing config) failed in its experiment step and recorded nothing. A run cancelled by hand (`48990239637`) was still recorded (seq 9), because it had already dispatched the finalizer (`48990259779`) when the cancel arrived; the skills were re-verified by the trusted finalizer, so the ledger stays valid, but a manual stop must record nothing.
- Fix: the experiment no longer dispatches the finalizer and loses `actions: write`; `ace_finalize_ledger.yml` starts on `workflow_run` of `ACE Experiment` on main, runs only when it concluded with success, and its producer check requires `completed success` (manual dispatch keeps the same check). Test: the producer test asserts the success check.
- `.github/ace-conductor.json` pointed to `fresh_v3` for the stop-and-resume part of the drill, which broke a test (fixed in 0.16.0).

## 0.14.0 - B3 reuse boundary, B4 shadow calibration against Aether

- B3: `docs/ACE_REUSE_BOUNDARY.md` maps ACE's prediction, planner and fact kinds onto Aether's `prediction.py`, `planner.py` and `evidence.py` (read only at `Aether_Reverse` `13962cc`); nothing is shared or wired.
- B4 (H5, shadow): `python -m ace.shadow.aether_calibration --archive <copy of test_evolution_trial.json> --out <file>` scores ACE's `Transitions` walk-forward on Aether's attempt archive, on the same scored set as `outcome_predictor.walk_forward`. Result on 42 scored attempts (`experiments/reports/aether_calibration_v0.14.md`): Brier ACE 0.0961, Aether predictor 0.1332, base 0.5489; 36 of 42 attempts share one pair, one archive only. Any use needs the owner's approval.
- Tests: 2 new (`test_aether_calibration.py`). Not changed: learner, planner, limits, conductor.

## 0.13.0 - B1: ladder family `fresh_v4`, conductor switched to it

- New family `fresh4` (`abs_sorted`, `abs_top3`, `abs_span`, `sum_abs_top3`, `sum_abs_top3_distinct`, `abs_top3_span`), fixed before results; five tasks name prerequisites (earlier ledger skills or a lower rung). `experiments/configs/fresh_v4.json` keeps `max_actions` 2, so the family needs three conductor runs and each later run depends on skills the earlier ones stored. `.github/ace-conductor.json` and the conductor default now point to it (`fresh_v3` keeps one unlearnable task, so it only repeated failures).
- Measured (`experiments/reports/transfer_fresh4_v0.13.md`, 8 seeds, `max_actions` 12 for the comparison): experienced 5.5 of 6, fresh 1.0, false acceptance 0; the gap is by construction (prerequisites), stated in the report. Local three-run simulation on a copy of `ace-ledger` seq 6: 2 + 2 + 2 tasks, against 1 task on an empty ledger.
- Tests: 1 new (`test_fresh4_is_a_disjoint_ladder_with_correct_references`); the conductor test now expects `fresh_v4`. Not changed: learner, planner, limits, policy.

## 0.12.0 - Launch plan pointer

- Documentation only: `docs/ACE_ROADMAP.md` points to the launch plan (tasks B1-B4).

## 0.11.0 - Owner report format rule

- Documentation only: `CONTRIBUTING.md` records the owner report format (very short; only "all planned work is done" when nothing needs remarks).

## 0.10.0 - The conductor runs a third family, `fresh_v3` (owner request)

- Real-ledger result of 0.9.0 (before this change): `fresh_v2` was learned in full in one conductor run (experiment `48979185670`, finalize `48979206535`, `ace-ledger` seq 5, 22 skills), after which the conductor would only skip.
- New family `fresh3` fixed before any result (`count_even`, `odds_desc`, `sum_distinct_odds`, `count_distinct_odds`, `span_of_odds`, `second_smallest_distinct`): three tasks name ledger skills as prerequisites, `second_smallest_distinct` is the mirror of a held-out task that no run has learned and may stay unlearned. `experiments/configs/fresh_v3.json`; `.github/ace-conductor.json` and the conductor default now point to it. No offline transfer measurement was made for it: the evidence is the real ledger.
- Tests: 1 new. Not changed: learner, limits, policy, planner. Not verified on GitHub at the time of writing.

## 0.9.0 - ACE-3 calibration on separate seeds, second fresh family (plan steps 4-5)

- New optional configuration key `weights` (utility weights; schema + `CycleConfig`) and `python -m ace calibrate`: a 24-point grid (information, growth, cost, risk) scored on TRAIN seeds 100-105 only, then the chosen weights compared with the defaults and both fixed rules on disjoint seeds 0-7 (overlap is refused).
- Result on the new tight-budget set `tight_v1` (small tier 3000, large 40000, where the small tier often fails; `calibration_tight_v0.9.md`): the grid is flat (every weight setting gives 9.33 actions on train seeds), the calibrated weights give the same 9.0 actions as the defaults on evaluation seeds, `largest_first` needs 6.0. So the weights are not what limits the utility planner: it picks the cheap tier first and wastes an action when it fails. The planner is still not better than the fixed rules; no weights were changed. On evaluation seeds only half of the runs learn all six tasks at these budgets, for every planner.
- New family `fresh2` (`count_odd`, `count_distinct_negatives`, `evens_asc`, `sum_distinct_positives`, `span_of_positives`, `sum_of_odds`; the last-but-two tasks name prerequisite skills), configs `fresh_v2.json`, `experience_v2.json` (demonstrator + held-out + fresh_v1 tasks, 18 in all), fixed before results. Result (`transfer_fresh2_v0.9.md`, 8 seeds): fresh learns 4.0 of 6, experienced 5.75; candidates 22.9k to 9.0k (-61%). Caveat: the two prerequisite tasks cannot start from scratch by construction (hard constraint), so +2 is partly by design; the real search result is `span_of_positives` learned in 6 of 8 experienced runs (reuse of `value_span` in 5, `span_of_negatives` in 1) and `sum_distinct_positives` in 8 of 8. 0 false acceptance.
- Tests: 3 new (`test_calibration.py`). Not changed: learner, acceptance policy, limits, default planner.

## 0.8.0 - Record of the first conductor series on the real ledger (documentation only)

- After 0.7.0 four forced conductor dispatches ran on GitHub: the first started `ACE Experiment` `48976063115` (CI `48975745264` was green on the same commit), finalized by `48976091235`; `ace-ledger` is at seq 4, `validate-state` valid, 16 skills. All six `fresh_v1` tasks were learned into the real ledger, three of them by reusing earlier ledger skills (`count_distinct_evens` from `count_distinct`, `sum_distinct_negatives` from `sum_negatives`, `span_of_negatives` from `value_span`). The other three dispatches correctly decided `skip: every task of the configured set already has a verified skill`.
- This is one real run, not a series of improvements: nothing is left to learn on `fresh_v1`, so further runs need a new family. Not changed: code, limits.

## 0.7.0 - Strict oracle-query limit, fresh family, conductor on it (audit 4)

- Audit 4 noted that the oracle-query limit was only checked at CEGIS iteration boundaries. Now every checker call (labelling, pool check, search, shrinking) is counted by `counterexamples.tick` and refused BEFORE it happens when it would pass the limit, so a learner never makes more queries than `max_oracle_queries` (new test over several caps). Shrinking calls are now counted too, so reported query totals rise about 3% (utility 1572.9 to 1616.4 per run); candidates, actions and conclusions are unchanged (`planner_comparison_v0.7.*`, `transfer_v0.7.*`).
- New family `fresh` (`count_negatives`, `sum_positives`, `odds_asc`, `count_distinct_evens`, `sum_distinct_negatives`, `span_of_negatives`), fixed before any result; configs `fresh_v1.json` and `experience_v1.json` (demonstrator plus held-out tasks, disjoint from it). `_heldout_run` now records which skill each new skill depends on.
- Result (`transfer_fresh_v0.7.md`, 8 seeds): fresh learns 5.0 of 6, experienced 5.125 (only seed 2 also learns `span_of_negatives`); candidates 112k to 78k (-30%); in all 8 runs TWO earlier skills transfer (`count_distinct` into `count_distinct_evens`, `sum_negatives` into `sum_distinct_negatives`; `value_span` into `span_of_negatives` on seed 2). So reuse of more than one skill is shown, but it saves search cost, it does not unlock tasks; seeds are not independent evidence (results nearly identical). 0 false acceptance.
- The conductor now runs `fresh_v1` (`.github/ace-conductor.json`), so the real ledger gets a family that builds on the held-out skills.
- Tests: 2 new. Not verified on GitHub at the time of writing.

## 0.6.0 - Unattended continuation of experiments (audit 3, P1) and ledger protection note (P2)

- `ace/conductor.py` and `.github/workflows/ace_conductor.yml`: every 6 hours, and after ACE CI, one decision. It dispatches at most ONE bounded `ACE Experiment` run (seed = ledger sequence) when no run is active, goals remain for the configured task set, and the limits in `.github/ace-conductor.json` allow it: 12 runs per 24 h, 50 ledger entries, a pause after 3 failed runs in a row or a manual stop (`force=true` resumes; budgets are never bypassed). Switch off with the repository variable `ACE_CONDUCTOR_DISABLED=true`. No loop inside a runner, no secrets, no write access to the repository (a policy test allows only the finalization workflows to write); the experiment's trusted finalization still validates every result. The decision and status are printed in the job log.
- The configured task set is the held-out family `heldout_v1`, so the real ledger now accumulates experience on it after the demonstrator skills; this gives the multi-run evidence that ACE-4 still lacks. That family is consumed for development: later held-out claims need a new family.
- `docs/ACE_LEDGER_PROTECTION.md`: the ruleset for `ace-ledger` (no deletion, no force push). The assistant could not create it (the API proxy refuses writes to repository settings); the owner applies it once.
- Tests: 9 new (`test_conductor.py`). Not verified on GitHub at the time of writing.

## 0.5.0 - One cycle-wide compute budget (audit 3, P1)

- Found by the owner's third audit and confirmed in the code: the cycle gave every action its own `Budget` and never added them up, so `max_candidates` (60 000 in the demonstrator) did not bound the run (mean 91 000, peak 115 636 candidates) and `max_oracle_queries` was never enforced (`spend_queries` had no caller).
- Now the cycle budget is charged after every action and checked before the next one (`check_totals`); an action may spend at most the smaller of its own budget and what remains of the cycle budget, and the learner stops at an iteration boundary when the oracle-query budget is used up (one iteration may overshoot it). A refused candidate is no longer counted, so totals never exceed the limit (previously the count could be one above). Stop reasons: `candidate limit`, `oracle query limit`.
- Configurations were raised to the measured need, not left to fail: demonstrator `max_candidates` 60 000 to 150 000 (peak 115 636), held-out family 400 000 (peak 244 496). The oracle-query limit of 5 000 was already above the peak of 1 596. Config digests changed; `baseline_v0.1` and the v0.3/v0.4 reports stay as historical records, re-measured as `planner_comparison_v0.5` and `transfer_v0.5` with the same conclusions (utility 7.38 actions against largest_first 6.0; experience adds one of six held-out tasks).
- README milestone corrected (it still said ACE-0). Tests: 4 new (`test_cycle_budget.py`).

## 0.4.0 - ACE-4: transfer to a held-out family

- New family `heldout` (`benchmarks/task_families`: `count_distinct`, `sum_negatives`, `second_largest_distinct`, `sum_top2_unique`, `span_of_evens`, `evens_desc`) and `experiments/configs/heldout_v1.json`. The tasks were written before any result and are disjoint from the demonstrator; they have no hard prerequisites, so a fresh start is a fair control. Disclosure: before the first measurement I ran the fresh condition on seeds 0 and 1 once to check that the family loads and is not trivial; no task, budget or learner setting was changed afterwards. `goals.py` now reads all registered tasks.
- `python -m ace transfer`: `fresh` (empty library and world model) against `experienced` (skills and transition statistics of the demonstrator run with the same seed). The two task sets must be disjoint or the command refuses.
- Result (`experiments/reports/transfer_v0.4.md`, 8 seeds): fresh learns 3 of 6 (`count_distinct`, `evens_desc`, `sum_negatives`), experienced learns 4 of 6 (adds `span_of_evens`, which reuses the skill `value_span`); candidates 244k against 167k; false acceptance 0 in both. The result is the same on every seed, so the seeds add no independent evidence: it is one task that benefits from one reused skill. `second_largest_distinct` and `sum_top2_unique` stay unlearned in both conditions.
- Tests: 4 new. Not changed: learner, acceptance policy, default planner.

## 0.3.0 - ACE-3: comparison with fixed-rule planners

- `ace/planner/heuristic.py`: `cheapest_first` and `largest_first` planners (configured goal order, same hard constraints, no world model). `planner` is a new optional configuration key (schema enum, default `utility`); an unknown planner stops the cycle.
- `python -m ace compare-planners` runs all three planners on the same tasks, learner and seeds; report in `experiments/reports/planner_comparison_v0.3.{md,json}` (8 seeds, reproducible byte for byte).
- Result, reported as measured: the utility planner is **not better** than the fixed rules on the six-task demonstrator. Mean actions to all learned: utility 7.38, cheapest_first 7.25, largest_first 6.00; candidates per run 91k, 86k, 61k; every planner learned all six tasks on every seed. Spending the large budget at once beat the cheap-then-retry order and the utility ranking, because failures at the small budget cost a repeated action. The utility weights are uncalibrated defaults; nothing was tuned after looking at this result.
- Tests: 3 new (heuristic constraints, schema, deterministic comparison, unknown planner). Not changed: the cycle, the learner and the acceptance policy for the default planner.

## 0.2.0 - First GitHub run of ACE CI

- ACE CI run `48950695535` (on `2e9b45f`) failed at the type check: two mypy 1.13 errors in `benchmarks/baselines/__init__.py` (a lambda returning `int` for a list type, an optional default). Fixed; local ruff 0.8.4, mypy 1.13.0 and pytest 8.3.4 (the CI pins) now pass. Earlier local runs used newer tools.

## 0.1.0 - ACE-0 vertical slice

- DSL (25 typed operations, hard limits), synthesizer, CEGIS loop with shrunk counterexamples.
- World model (facts with promotion rules, hierarchical Beta transition statistics, calibration, constraints).
- Bounded planner with explicit utility terms; hard constraints (including no repeat of an exhausted budget) before ranking.
- Skill library with preconditions and independent re-verification; acceptance policy (100-case holdout, accuracy 1.0).
- Hash-chained ledger, trusted `apply_delta`, compaction; JSON schemas; CLI.
- Benchmarks: six task families, leak-free splits, baselines and ablations; baseline report in `experiments/reports/`.
- Six workflows (CI, experiment, finalize, evaluation, compaction, reproducibility), pinned and least-privilege. Not yet run on GitHub.
- Removed an empty `.github/workflows/main.yml` (blank file added through the web UI; an empty workflow is invalid).
- 143 tests (unit, integration, security, regression).
- Found by the benchmark and fixed with a regression test: skill signatures depended on alphabetical order. Found while writing
  security tests and fixed: `apply_delta` did not refuse a stale input head, a repeated run id or unexpected files.
