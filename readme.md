# SUBIT-ODYSSEY SWM — Recursive Semantic Spaces Engine

**SWM is to semantic worlds what a physics engine is to physical worlds.**

SWM is a reference implementation of **recursive semantic spaces (S∞)**. It is a lightweight, declarative engine for simulating and classifying any domain that can be represented as a recursive state space `(WHO, WHERE, WHEN)`.

> **Note:** The first test universe is Homer's *Odyssey* (see `universes/odyssey_micro.yaml`), but the engine itself is domain-agnostic.

---

## Project Status

**Version:** `v0.3.0`  
**Status:** Core engine is stable; integration test passes.  

**Recent Research Milestones:**
- ✅ Full reception database of the *Odyssey* — **200 records**, **22 episodes** (100% coverage).
- ✅ Ω-classification of all episodes — **STABLE (8)**, **METASTABLE (10)**, **CHAOTIC (5)**.
- ✅ Interactive visualizations — **Collatz tree**, **bipartite graph**, **timeline**.
- ✅ Formal specification v3.0 and final report published.

**Next step:** Scaling to the full 24 books of the *Odyssey* with advanced branching.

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

## Research: The Odyssey as a Generator of Cultural Trajectories

We have conducted a comprehensive reception study, building a database of **200 records** that trace how each of the **22 episodes** of the *Odyssey* has been adapted, referenced, or transformed in later culture.

### Key Findings

- **Ω Classification of all 22 episodes:**

| Ω-class | Episodes | Examples |
|---------|----------|----------|
| **STABLE** | 8 (34.8%) | Polyphemus, Sirens, Penelope's Recognition, Circe |
| **METASTABLE** | 10 (43.5%) | Nekyia, Calypso, Scylla/Charybdis, Lotus-Eaters |
| **CHAOTIC** | 5 (21.7%) | Cicones, Penelope's Dream, Scar, Revenge, Reconciliation |

- **Top cultural "generators":**
  - **Polyphemus** (15 records) — from Joyce to video games to paintings.
  - **Sirens** (15 records) — from Joyce to behavioral economics to pop music.
  - **Nekyia** (12 records) — from Virgil to Dante to *Hades* video game.

- **Key operations:**
  - **Elaboration** — expanding the original episode (e.g., Dante, *Inferno*).
  - **Distillation** — reducing it to a core function or idiom (e.g., "Ulysses pact").
  - **Inversion** — reversing its moral or perspective (e.g., Atwood, *The Penelopiad*).

- **Reverse connections (R-type):** The *Odyssey* itself is a recipient of even older Near Eastern traditions (Gilgamesh → Calypso/Circe/Nekyia).

### Interactive Visualizations

1. **Collatz Tree** — hierarchical tree of cultural adaptations, color-coded by Ω-class and link type.
2. **Bipartite Graph** — network of episodes ↔ derivative works, with filters and interactivity.
3. **Timeline** — chronological distribution of works by year.

Run the visualizations:
```bash
python experiments/collatz/collatz_tree.py
# Opens a self-contained HTML file in your browser.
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

1. **Expand the full Odyssey YAML** — add detailed branching for all 24 books.
2. **Integrate reception data into SWM** — model each cultural adaptation as a transition in the semantic space.
3. **Add probabilistic transitions** — stochastic simulations with weighted probabilities.
4. **Compare with other epics** — apply the same methodology to the *Iliad*, *Aeneid*, *Gilgamesh*.

---

## License

MIT