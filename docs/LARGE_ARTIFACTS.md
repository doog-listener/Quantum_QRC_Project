# Large benchmark artifact restoration

Four upstream files exceed the per-request file-upload limit used during this repository import. Their bytes have been preserved as ordered base64-encoded parts under `data-shards/`; no numeric results have been edited or regenerated.

From the repository root:

```bash
python scripts/restore_large_artifacts.py --verify-only
python scripts/restore_large_artifacts.py
```

The first command verifies each concatenated file without writing it. The second reconstructs the original paths. The helper concatenates the parts, base64-decodes the original bytes, and checks both the original byte count and original Git blob SHA-1 before writing. It stops if a destination exists with different content; use `--force` only when you intentionally want to replace such a file with the verified source bytes.

| Restored path | Expected size | Parts | Original Git blob SHA-1 |
|---|---:|---:|---|
| `results/aggregate/fair_benchmark_runs.csv` | 9,570,055 bytes | 15 | `89cd4d9a4f4097ebbc78a6c08ad0ea5b8d485972` |
| `results/feature_cache.tar.gz` | 17,851,008 bytes | 27 | `c816f058867fd6532aa3b12b74427a13809e3966` |
| `results/pairwise_4_12/fair_benchmark_runs.csv` | 3,171,877 bytes | 5 | `d0db1cefbf27ce31937a02736cb74a7473b90442` |
| `results/pairwise_6_10/fair_benchmark_runs.csv` | 3,195,750 bytes | 5 | `3091bbb5c42bcad0df8b22e0e924b6abd027f01c` |

You do not need to restore these files to read the benchmark summaries and markdown reports. Restore them before using scripts or analyses that expect the full raw run CSVs or feature-cache archive.
