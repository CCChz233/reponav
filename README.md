# RepoNav

RepoNav is a post-retrieval navigation interface for repository-level code localization. It uses the same dense chunk retrieval backend as Snippet Search, then reorganizes retrieved evidence into file-level candidates with lightweight structure.

The public settings match the paper terminology:

- `bash`: shell-only localization baseline.
- `snippet_search`: dense snippet retrieval baseline.
- `snippet_listsym`: Snippet Search plus access to `list_symbols`.
- `reponav`: RepoNav tree-structured navigation.

The released LocBench configs use a prompt-neutral comparison: the settings
share the same localization workflow and final-output rules, while differing
only in the retrieval/navigation tools exposed to the agent.

This repository intentionally does not include benchmark data, repository checkouts, embedding models, indexes, trajectories, or paper result files.
The public release covers the paper-facing LocBench code-localization settings.
The SWE-QA-Bench transfer study and controlled scaffold ablation outputs are
not included in this source artifact.

## Install

```bash
pip install -e ".[retrieval]"
```

For API-based agents, configure your model provider through environment variables or a local config file. Do not commit local credentials.

## Run LocBench

Prepare these local artifacts first:

- `data/Loc-Bench_V1_dataset.jsonl`
- `data/repos/` with benchmark repositories
- `artifacts/models/CodeRankEmbed/` with the embedding model

The `examples/` directory contains one real LocBench instance for inspecting
the expected JSONL schema. It is not a full benchmark subset.

Then run one setting:

```bash
python -m reponav.run_locbench --setting reponav \
  --dataset-root data/Loc-Bench_V1_dataset.jsonl \
  --repos-root data/repos \
  --model-root artifacts/models/CodeRankEmbed \
  --indexes-root artifacts/indexes \
  --output-model-name Qwen3-Next-80B-A3B-Instruct
```

Equivalent scripts are provided under `scripts/`.

## Evaluate

```bash
python scripts/evaluate_locbench.py \
  --dataset data/Loc-Bench_V1_dataset.jsonl \
  --predictions results/locbench/Qwen3-Next-80B-A3B-Instruct/reponav/loc_outputs.jsonl
```

## Artifact Policy

The following are excluded by design: benchmark data, model weights, generated indexes, worktrees, trajectories, and full result outputs. This keeps the repository small and prevents accidental release of local or heavyweight artifacts.
