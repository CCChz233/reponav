# Reproducing LocBench Experiments

This repository provides code and configuration for four paper-facing settings:

- `bash`
- `snippet_search`
- `snippet_listsym`
- `reponav`

Full LocBench data, repository snapshots, model weights, indexes, and trajectories are not included.

## Required Local Inputs

Place local inputs in the following paths or override them on the command line:

- Dataset: `data/Loc-Bench_V1_dataset.jsonl`
- Repositories: `data/repos/`
- Embedding model: `artifacts/models/CodeRankEmbed/`
- Index directory: `artifacts/indexes/`

## Commands

```bash
scripts/run_locbench_bash.sh --output-model-name MODEL_NAME
scripts/run_locbench_snippet_search.sh --output-model-name MODEL_NAME
scripts/run_locbench_snippet_listsym.sh --output-model-name MODEL_NAME
scripts/run_locbench_reponav.sh --output-model-name MODEL_NAME
```

Use `--slice 0:5` for a smoke test before running the full benchmark.

## Output Layout

Outputs are written under:

```text
results/locbench/<model>/<setting>/
```

where `<setting>` is one of `bash`, `snippet_search`, `snippet_listsym`, or `reponav`.

