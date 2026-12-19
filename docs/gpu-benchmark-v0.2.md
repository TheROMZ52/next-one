

## GitHub Actions CPU option

For users without access to a cloud GPU, the repository includes a manual workflow at [`.github/workflows/cpu-benchmark.yml`](../.github/workflows/cpu-benchmark.yml).

1. Open the repository's **Actions** tab.
2. Select **One Next CPU Benchmark** and choose **Run workflow**.
3. Choose one candidate model or all three.
4. Choose 4, 20, or 100 evaluation conversations. Start with 4 to estimate runtime before requesting a larger run.
5. When complete, open each successful job and download its `one-next-*-cpu` artifact. It contains JSONL predictions and a CSV scoring sheet.

This workflow uses CPU-only PyTorch; it does not use a GPU and does not fine-tune any model. The 100-item run may take a long time. Failed or partial artifacts must not be treated as a completed benchmark. Artifact retention is 14 days. The evaluation set is still draft, so results are exploratory until the prompts are human-reviewed.
