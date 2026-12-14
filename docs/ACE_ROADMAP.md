# Roadmap

Version convention: 0.33.11 now; each documentation or code change bumps by 0.1.

| Stage | State | Evidence in this repository |
|---|---|---|
| ACE-0 Foundation | done locally | DSL, limits, schemas, CI definition, end-to-end demonstrator, rejection of invalid programs, independence test |
| ACE-1 World model | first version | facts with kinds and promotion rules, transition statistics, recorded prediction error |
| ACE-2 Program learning | first version | CEGIS, shrunk counterexamples, skills with holdout evidence |
| ACE-3 Predictive planning | measured, not yet better | explainable utility, hard constraints before ranking. On the six-task demonstrator the utility planner does **not** beat fixed rules (`largest_first` needs 6.0 actions, utility 7.4; `experiments/reports/planner_comparison_v0.3.md`). Re-measured under the cycle-wide budget in 0.6.0 with the same result (`planner_comparison_v0.5.md`). Weight calibration on separate seeds (`calibration_tight_v0.9.md`, tight budgets) is flat and changes nothing: the limit is the choice of the cheap tier first, not the weights. **Missing:** a planner term that learns per-task failure of the small tier, or a different action space |
| ACE-4 Autonomous loop | transfer measured, small; unattended continuation since 0.6.0 | cycle, ledger, reuse, composition. On a held-out family experience adds one task of six (`span_of_evens` through the reused skill `value_span`) and saves about 30% of candidates, identical on all 8 seeds (`experiments/reports/transfer_v0.4.md`). A second family (`fresh_v1`) shows two earlier skills reused in every run and -30% candidates but no extra learned tasks (`transfer_fresh_v0.7.md`). **Missing:** improvement across several consecutive ledger runs, failure recovery drills |
| ACE-5 Shadow integration | not started | read-only export format and mapping to Aether structures, risk assessment, owner approval |

## Next tasks

The single plan to the evolution launch is `Aether_Reverse/docs/EVOLUTION_LAUNCH_PLAN.md`; ACE tasks there are B1-B4 (shadow only).


1. **First GitHub runs: done** (CI, Evaluation, Experiment, Finalize, Compact Ledger, Reproducibility all succeeded; reproduction matched the recorded digest).
2. **ACE-3 follow-up:** a task set where small budgets often fail so that prediction can matter; calibrate the utility weights on separate seeds and re-compare on held-out seeds.
3. **ACE-4 follow-up (the conductor of 0.6.0 now runs `heldout_v1` into the real ledger; read `ace-ledger` after several runs):** the two held-out tasks that stay unlearned (`second_largest_distinct`, `sum_top2_unique`) show where search, not reuse, is the limit; measure improvement over several consecutive ledger runs (the conductor ran `fresh_v1`: all six tasks learned into the real ledger in one run, seq 4, reuse of three earlier skills; the conductor then skipped correctly; the next family must be new). `fresh_v2` (two prerequisite tasks; `transfer_fresh2_v0.9.md`): experience gives 5.75 of 6 against 4.0 and -61% candidates; the prerequisite tasks cannot start without experience by design. `fresh_v3` was run into the ledger (seq 6, five of six). `fresh_v4` (B1 ladder, `max_actions` 2) was learned in three conductor runs (seq 7-9; `transfer_fresh4_v0.13.md`). `fresh_v5` followed. Since 0.19 the conductor runs the self-generated curriculum (`curriculum_v1.json`, one new generated family per ledger entry) and hands back to itself after each finalize.
4. **Reuse boundary check** with `Aether_Reverse`: read `prediction.py`, `planner.py`, `evidence.py` interfaces and write the real field mapping (read-only, no integration).

## Stop conditions

Do not start ACE-5 until ACE-4 shows improvement from accumulated experience on a held-out family without leakage. Do not integrate
with production without explicit owner approval; production autonomy settings are never changed from this repository.
