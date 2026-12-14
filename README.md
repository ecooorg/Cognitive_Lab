# Cognitive_Lab: Aether Cognitive Engine (ACE)

> **Frozen from 2026-12-15 15:42 UTC (owner decision 2026-12-14); archived afterwards.** ACE continues in [ecooorg/Aether_Lab](https://github.com/ecooorg/Aether_Lab): the code with its full history in `cognitive/`, and the experiment loop, which starts there from a copy of this repository's `ace-ledger` (library, world model, sequence) right after the freeze. Data kept here, nothing deleted: `ace-ledger` (every experiment), `workflow-logs` (every workflow log).

ACE is a compact, CPU-only research system that **learns reusable skills from experience, verifies them, stores them and
reuses them**, without an external LLM anywhere in its learning or evaluation loop. It is a separate research line next to
[`Aether_Reverse`](https://github.com/ecooorg/Aether_Reverse) (production Aether) and
[`Evolution_Lab`](https://github.com/ecooorg/Evolution_Lab) (isolated lab for evolving Aether's code). The full proposal is in
[`Aether_Cognitive_Engine_Project_Proposal.md`](Aether_Cognitive_Engine_Project_Proposal.md).

> The proposal names the repository `Aether_Cognitive_Lab`; the repository that exists is `Cognitive_Lab`. Nothing depends on the name.

## What is here (version 0.33.11, milestone ACE-4 (measured, small))

| Part | What it does |
|---|---|
| `ace/program_learning/` | Typed s-expression DSL (25 operations, hard limits), bottom-up synthesizer, counterexample-guided loop (CEGIS) |
| `ace/world_model/` | Explicit facts (observed / inferred / hypothesis / prediction / counterexample), learned transition statistics, constraints |
| `ace/planner/` | Bounded search over learn actions; utility = progress + information gain + growth - cost - risk; hard constraints first |
| `ace/skill_library/`, `ace/verification/` | Skills with preconditions and evidence; acceptance on a 100-case holdout; independent re-verification |
| `ace/memory/` | Hash-chained ledger, trusted `apply_delta`, snapshots and compaction |
| `benchmarks/` | Six task families (one is a composition that needs an earlier skill), leak-free splits, baselines, scoring |
| `.github/workflows/` | CI, conductor and watchdog (unattended loop), experiment, trusted ledger finalizer, evaluation, atomic compaction, reproducibility, log archive |

Demonstrator result (seed 0): all six tasks learned and verified in 7 planned actions, about 1.3 s on one CPU core. The composition
task fails at the small budget, the planner does not repeat that budget, and it succeeds at the large budget by reusing the stored
skill `top3_desc`.

Baseline comparison over 5 seeds (committed in [`experiments/reports/`](experiments/reports/baseline_v0.1.md)):

| system | task success | false acceptance |
|---|---|---|
| ace | 1.000 | 0.000 |
| ace without skill library | 0.833 | 0.000 |
| ace without counterexample refinement | 0.600 | 0.000 |
| random search (20000 samples) | 0.667 | n/a |
| handwritten / memorizer / learning disabled | 0.000 | n/a |

These numbers come from six small, synthetic task families. They show the mechanism works and that each part contributes; they do
not show general ability.

## Run it

```bash
python -m pip install pytest ruff mypy        # dev tools only; ACE has no runtime dependencies
python -m pytest -q tests                     # the whole suite (the count is not kept in this file)
python -m ace run-experiment --config experiments/configs/demonstrator.json \
    --ledger-dir /tmp/ledger --out-dir /tmp/delta --seed 0 --run-id 1
python -m ace finalize --delta /tmp/delta --ledger-dir /tmp/ledger --run-id 1
python -m ace validate-state --dir /tmp/ledger
python -m ace evaluate --config experiments/configs/demonstrator.json --seeds 0,1,2 --out /tmp/report
```

## Relation to the other projects

ACE does not modify, import or call `Aether_Reverse` or `Evolution_Lab`. The connection is by concept and by a future shadow-only
interface: see [docs/ACE_ARCHITECTURE.md](docs/ACE_ARCHITECTURE.md) (section "Relation to Aether") and
[docs/ACE_ROADMAP.md](docs/ACE_ROADMAP.md). ACE must never be able to change production autonomy; `evolution_enabled=false` in
production is outside this repository's reach by design.

## Documents

[Architecture](docs/ACE_ARCHITECTURE.md) · [Learning protocol](docs/ACE_LEARNING_PROTOCOL.md) · [World model](docs/ACE_WORLD_MODEL.md) ·
[Benchmarks](docs/ACE_BENCHMARKS.md) · [GitHub infrastructure](docs/ACE_GITHUB_INFRASTRUCTURE.md) · [Roadmap](docs/ACE_ROADMAP.md) · [Reuse boundary](docs/ACE_REUSE_BOUNDARY.md) ·
[Security](SECURITY.md) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)

## License

MIT, the same license as Aether_Reverse (owner decision 2026-12-14); see [LICENSE](LICENSE).
