# GPU candidate pilot

This workflow compares the new Qwen3 1.7B and Qwen3 4B candidates on the held-out v0.2 evaluation set.

## Runner requirement

The workflow intentionally targets a self-hosted GitHub Actions runner with these labels:

- `self-hosted`
- `linux`
- `x64`
- `gpu`

The machine must have a working NVIDIA driver and CUDA-compatible PyTorch environment. The workflow verifies CUDA before downloading/loading either model. A standard GitHub-hosted `ubuntu-latest` runner is not suitable because it does not provide a CUDA GPU.

Qwen3 4B needs substantially more GPU memory than Qwen3 1.7B. Use a GPU with enough free VRAM for the model weights, activations, and generation context; 16 GB or more is a sensible starting point for this unquantized evaluation, but actual needs vary with runtime and context length.

## Run

1. Open the repository's **Actions** tab.
2. Select **One Next GPU Candidate Pilot**.
3. Choose **Run workflow**.
4. Start with 5 samples (one per evaluation category) to validate the runner and model loading. Choose 20 for four per category or 100 for the full held-out set. The workflow uses deterministic category-balanced sampling.
5. Download both model artifacts after successful completion.

The two models run sequentially (`max-parallel: 1`) to avoid competing for the same GPU memory. Each artifact contains JSONL predictions and a CSV scoring sheet.

## Reproducibility

Both candidates use the same v0.2 held-out dataset and generation settings:

- seed: 42
- max new tokens: 160
- temperature: 0.7
- top-p: 0.8
- top-k: 20
- thinking: disabled by the evaluation script

This is inference-only benchmarking. It does not fine-tune either model. The evaluation records are still marked draft, so results are exploratory until the prompts and references are human-reviewed. Do not select a final base model from the five-sample smoke test alone.
