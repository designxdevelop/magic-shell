# Magic Shell benchmarks

Blood (native binaries) vs the legacy Bun/TypeScript CLI on the same machine and config.

## Run

```bash
make build
python3 benchmarks/bench.py --iterations 25 --e2e-iterations 15
```

The script builds `legacy/src/index.ts` with Bun into a temporary folder, starts a local OpenAI-compatible stub, runs both CLIs against the same temporary HOME and `config.json`, and writes `benchmarks/results.json`.

## What is measured

- `msh --version`, `--help`, `--themes`, `--models` — startup plus local work (the model catalog has 176 entries).
- `msh "list files"`, `msh -n "list files"`, `msh -x "list files"` — full local translation, safety dry-run and translate-and-run against the stub.

Every timing is a fresh process. The reported number is the median wall-clock time; results also include mean, min and p95. Updated results are published on <https://designxdevelop.com/tools/magic-shell/#benchmark>.

## Latest results

See [`results.json`](results.json) for the machine-readable run. On Darwin arm64 (Blood 0.0.24, Bun 1.4.5):

| Command | Legacy Bun | Blood | Speedup |
| --- | ---: | ---: | ---: |
| `msh --version` | 87.05 ms | 10.69 ms | 8.14× |
| `msh --help` | 86.87 ms | 8.64 ms | 10.05× |
| `msh --themes` | 87.99 ms | 7.95 ms | 11.07× |
| `msh --models` (176 models) | 115.90 ms | 7.42 ms | 15.62× |
| `msh "list files"` (local model) | 134.01 ms | 21.82 ms | 6.14× |
| `msh -n "list files"` (safety analysis) | 103.17 ms | 20.46 ms | 5.04× |
| `msh -x "list files"` (translate + run) | 202.33 ms | 69.23 ms | 2.92× |

Artifact size: Blood CLI 2,677 KB; legacy JS bundle 1,785 KB and requires Bun installed.

Numbers vary with machine load; rerun the script for your own hardware.
