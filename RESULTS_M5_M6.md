# PRISM APEX — M5/M6 Results

## M5 — online experience memory

### Setup
- 60 heterogeneous instances
- deterministic shuffle, seed 42
- first 30 = warm-up
- final 30 = held-out evaluation
- kNN memory, k=5
- partial feedback: only the executed policy's result is stored

### Result

| Metric | M5 held-out | Cold PRISM on same held-out stream |
|---|---:|---:|
| Mean expanded-node regret | **0.0** | ~60.1 |
| Mean decision overhead | ~0.000246 s | ~0.000? |
| Mean wall-clock regret | ~0.000102 s | ~0.000492 s |

M5 dramatically improves decision quality and reduces time regret, but still does not produce a positive wall-clock net advantage.

### Interpretation

The result supports a narrower hypothesis:

> **Historical experience can make PRISM's decisions substantially better under strict partial feedback.**

It does not support the stronger hypothesis:

> **Historical experience makes PRISM faster overall.**

The second statement remains unproven.

## M6 — constant-time regime memory

The compressed regime-memory experiment attempted to eliminate kNN cost by mapping observations into a small quantized signature.

Held-out results:
- mean expansion regret ≈ 60.1
- policy agreement ≈ 73.3%

The compressed representation lost too much information and was rejected.

## Scientific lesson

PRISM's current problem has shifted from **decision quality** to **decision economics**. We should not add more algorithms merely to make the controller look sophisticated.
