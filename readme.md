# SWM — Recursive Semantic Spaces Engine

**SWM is to semantic worlds what a physics engine is to physical worlds.**

SWM is a reference implementation of **recursive semantic spaces (S∞)**. It is a lightweight, declarative engine for simulating and classifying any domain that can be represented as a recursive state space `(WHO, WHERE, WHEN)`.

> **Note:** The first test universe is Homer's *Odyssey* (see `universes/odyssey_micro.yaml`), but the engine itself is domain-agnostic.

---

## Project Status

**Version:** `v0.1.0-alpha`  
**Status:** Core engine is stable; integration test passes.  
**Next step:** Scaling to the full 24 books of the "Odyssey".

---

## Core Principles

1.  **State is a Recursive Tree** — Each coordinate (`WHO`, `WHERE`, `WHEN`) is itself a tree (`S∞ = νX. (X × X × X)`), allowing infinite detail.
2.  **Declarative Transitions** — Rules are defined in YAML (not code) with `preconditions`, `effects`, and **optional** `codomain` (states are computed, not teleported).
3.  **Trajectory-first Ω** — Classification (`STABLE`, `CYCLIC`, `METASTABLE`, `CHAOTIC`) is a function of the **entire path**, not a single node, matching the mathematical model.
4.  **Math → API → Code** — The public API mirrors the mathematical notation (e.g., `Omega.compute(Trajectory)`).

---

## Quick Start

### Installation

```bash
git clone https://github.com/sciganec/subit-odyssey.git
cd subit-odyssey
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -e .
pip install pytest
```

### Run the Test

```bash
pytest tests/test_cyclops.py -v -s
```

**Expected output:**

```
=== TRAJECTORIES ===
  0: s0_cave_entry
  1: s0_cave_entry → state_nobody_cave_autumn_883fa00c
  2: s0_cave_entry → state_nobody_cave_autumn_883fa00c → state_odysseus_cave_autumn_17194b63
  3: s0_cave_entry → state_nobody_cave_autumn_883fa00c → state_nobody_aegean_sea_autumn_83ccb183

Hubris: CHAOTIC (conf: 0.95)
Escape: METASTABLE (conf: 0.85)

✅ TEST PASSED!
```

### Your First Simulation

```python
from swm import load_universe, UniversalInterpreter, Omega

# 1. Load a universe
data = load_universe("universes/odyssey_micro.yaml")
start = data["states"][data["start_id"]]

# 2. Simulate (build the reachability graph)
engine = UniversalInterpreter(max_depth=5)
result = engine.simulate(start, data["specs"], data["entities"])

# 3. Classify trajectories (Math → API)
for traj in result["trajectories"]:
    omega = Omega.compute(traj, result["graph"])
    print(f"{' → '.join(traj.states)}: {omega.label} ({omega.confidence:.2f})")
```

---

## Project Structure

```text
subit-odissey/
├── swm/                    # Core engine
│   ├── models.py           # State, Coordinate, Trajectory (immutable)
│   ├── specs.py            # TransitionSpec, Patch (DSL, separate from runtime)
│   ├── engine.py           # Executor, Search, UniversalInterpreter
│   ├── omega.py            # Omega.compute(Trajectory) -> OmegaResult
│   └── loader.py           # Parser, Resolver, Builder (YAML → objects)
├── universes/              # Declarative universe definitions
│   └── odyssey_micro.yaml  # First test: Cyclops scene (5 states, 3 transitions)
├── tests/
│   └── test_cyclops.py     # Integration test
├── MATH_FOUNDATION.md      # Formal mathematical specification
├── pyproject.toml          # Package configuration
└── README.md               # This file
```

---

## Mathematical Foundation

The engine is built on the formal framework defined in [`MATH_FOUNDATION.md`](MATH_FOUNDATION.md).

**Key definitions:**

- **S∞** = νX. (X × X × X) — the recursive state space.
- **Ω** : Trajectory → {STABLE, CYCLIC, METASTABLE, CHAOTIC} — invariant classification.
- **dΩ** : Morphism × Morphism → ℝ⁺ — semantic ultrametric (candidate).

The code directly reflects these definitions. For example:

```python
# Math:
# Ω : Trajectory → Invariant

# API:
Omega.compute(trajectory, graph)  # Returns OmegaResult
```

---

## Example: Cyclops Scene (MVP)

In `odyssey_micro.yaml`, we define:

- **State**: `s0_cave_entry` (Odysseus enters the cave)
- **Transitions**:
  - `t_metis`: Odysseus calls himself "Nobody" → `who: nobody`
  - `t_hubris`: Odysseus shouts his name → `who: odysseus` (dead end → CHAOTIC)
  - `t_escape`: Odysseus escapes to the ship → `where: aegean_sea` (METASTABLE)

**Ω Classification:**
- **CHAOTIC** — Hubris leads to a dead end (no way out).
- **METASTABLE** — Escape gives a chance, but does not guarantee return home.

This demonstrates how the engine models alternative narratives.

---

## Next Steps

- **Full "Odyssey"** — 24 books, 300+ scenes.
- **New universes** — "Iliad", "Bible", "Tolkien".
- **Probabilistic transitions** — stochastic simulations.
- **Observer (epistemic slice)** — different perceptions of the same event.
- **Semantic metric dΩ** — comparing interpretations.
- **Counterfactual analyzer** — generating alternative paths.
- **Visualization** — interactive graphs (Neo4j, Jupyter).
- **CLI tool** — research from the command line.

---

## License

MIT