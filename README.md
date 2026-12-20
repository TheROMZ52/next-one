

## GitHub Actions CPU benchmark

A manual CPU workflow is available at [`.github/workflows/cpu-benchmark.yml`](.github/workflows/cpu-benchmark.yml). Open the repository's **Actions** tab, choose **One Next CPU Benchmark**, run all three models in parallel, choose 4, 20, or 100 evaluation conversations, then run the workflow. Each model job uploads predictions and a human-scoring CSV as a downloadable artifact (kept for 14 days).

GitHub-hosted runners do not provide a CUDA GPU in this workflow. CPU inference can be slow, especially for 100 conversations; start with 4. This workflow only evaluates existing base models: it does not fine-tune or train One Next. The evaluation set remains draft, so outputs are exploratory until the prompts are reviewed.

## One Next chat demo

A runnable Persian chat interface with a FastAPI backend is available in [`demo/`](demo/). It connects to an OpenAI-compatible chat-completions provider; no model is bundled and no fine-tuning happens in this demo. See [`demo/README.md`](demo/README.md) for local setup and server-side environment configuration. Never commit API keys.
