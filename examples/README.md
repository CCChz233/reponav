# Examples

This directory contains one real LocBench instance for schema inspection:

- `locbench_one_instance.jsonl`

This file is a single-instance example, not a benchmark subset. It is included
to show the expected JSONL schema and target format. Repository snapshots,
model weights, generated indexes, trajectories, and result files are not part
of this source release.

For a smoke test, prepare your local LocBench dataset and run a small slice:

```bash
python -m reponav.run_locbench --setting reponav \
  --dataset-root examples/locbench_one_instance.jsonl \
  --repos-root data/repos \
  --model-root artifacts/models/CodeRankEmbed \
  --indexes-root artifacts/indexes \
  --output-model-name local-model \
  --slice 0:5
```
