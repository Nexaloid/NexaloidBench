"""NexaloidBench: a reproducible segmentation benchmark across tokenizer families.

The package is import-only: `bench.gold` reads frozen spans, `bench.runner` drives
adapters, `bench.metrics` scores them. Tools under `tools/` are the command line.
"""

__all__ = ["gold", "metrics", "runner", "adapters"]
