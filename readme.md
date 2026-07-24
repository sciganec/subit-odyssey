 SUBIT-ODYSSEY SWM — Recursive Semantic Spaces Engine for Homer's Odyssey

**SWM is to semantic worlds what a physics engine is to physical worlds.**

This repository contains a reference implementation of **recursive semantic spaces (S∞)** tailored for the study of Homer's *Odyssey*. It provides:

- A lightweight, declarative engine for simulating and classifying narrative states `(WHO, WHERE, WHEN)`.
- A comprehensive **reception database** of 300+ cultural adaptations of the *Odyssey*, covering all 22 episodes.
- Interactive visualizations (Collatz trees, bipartite graphs, timelines) to explore how the *Odyssey* has generated cultural trajectories over millennia.
- A formal mathematical foundation (SUBIT) for analysing semantic stability and transformation.

> The engine is domain-agnostic; the *Odyssey* serves as the primary test universe. However, the tools can be applied to any narrative corpus.

---

## Project Status

**Version:** `v0.4.0`  
**Status:** Core engine stable; research database expanded to **300 records**; all 22 episodes fully mapped; Ω-classification finalised.

**Research Milestones:**
- ✅ Full reception database of the *Odyssey* — **300 records**, **22 episodes** (100% coverage).
- ✅ Ω-classification of all episodes — **STABLE (9)**, **METASTABLE (9)**, **CHAOTIC (5)**.
- ✅ Interactive visualizations — **Collatz tree**, **bipartite graph**, **timeline**.
- ✅ Formal specification v3.0 and final research report published.
- ✅ Peer-reviewed academic paper: *The Odyssey as a Generator of Cultural Trajectories: A Collatz Model*.

**Next steps:** Expand to other epics (*Iliad*, *Aeneid*, *Gilgamesh*) and integrate probabilistic transitions.

---

## Core Principles

1.  **State is a Recursive Tree** — Each coordinate (`WHO`, `WHERE`, `WHEN`) is itself a tree (`S∞ = νX. (X × X × X)`), allowing infinite detail.
2.  **Declarative Transitions** — Rules are defined in YAML with `preconditions`, `effects`, and **optional** `codomain` (states are computed, not teleported).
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

### Run the Core Engine Test

```bash
pytest tests/test_cyclops.py -v -s
```

**Expected output:**

```
=== TRAJECTORIES ===
  0: s0_cave_entry → s1_nobody → s2_hubris_shout
  1: s0_cave_entry → s1_nobody → s3_escape_ship

Hubris: CHAOTIC (conf: 0.95)
Escape: METASTABLE (conf: 0.85)

✅ TEST PASSED!
```

### Analyse the Reception Database

```bash
python experiments/collatz/analyze_reception.py
```

This will load the 300‑record database and output the Ω‑distribution and episode summaries.

### Generate Visualizations

```bash
python experiments/collatz/collatz_tree.py
# Produces collatz_tree_odyssey.html (interactive)
```

---

## Research: The Odyssey as a Generator of Cultural Trajectories

We have built the largest empirical database of the *Odyssey*'s cultural reception, comprising **300 records** that trace how each of the **22 episodes** has been adapted, referenced, or transformed in later culture — from antiquity to the present, across literature, film, opera, painting, video games, music, and behavioural economics.

### Key Findings

- **Ω‑Classification of all 22 episodes:**

| Ω‑class | Episodes | Share | Examples |
|---------|----------|-------|----------|
| **STABLE** | 9 | 39.1% | Polyphemus, Sirens, Circe, Penelope's Recognition, Calypso, whole Odyssey |
| **METASTABLE** | 9 | 39.1% | Nekyia, Scylla/Charybdis, Lotus‑Eaters, Bow‑Test, Telemachy, Eumaeus, etc. |
| **CHAOTIC** | 5 | 21.7% | Cicones, Penelope's Dream, Scar, Revenge, Reconciliation |

- **Top cultural "generators":**
  - **Polyphemus** — 26 records (from Euripides to Joyce to video games).
  - **Sirens** — 23 records (from Joyce to behavioural economics to pop music).
  - **Nekyia** — 23 records (from Virgil to Dante to the *Hades* video game).

- **Key transformation operations:**
  - **Elaboration** — expanding the original episode (e.g., Dante’s *Inferno*).
  - **Distillation** — reducing it to a core function or idiom (e.g., “Ulysses pact”).
  - **Inversion** — reversing its moral or perspective (e.g., Atwood’s *The Penelopiad*).
  - **Contamination** — blending multiple episodes (e.g., Cavafy’s *Ithaca*).

- **Reverse connections (R‑type):** The *Odyssey* itself received motifs from older Near Eastern traditions (Gilgamesh → Calypso/Circe/Nekyia), confirming that the *Odyssey* is a node in a broader narrative graph, not a root.

### The Collatz Model

We have developed a novel heuristic model that maps the cultural reception of each episode to the Collatz conjecture. Episodes are treated as starting numbers; cultural adaptations are steps in the trajectory; operations (elaboration, distillation, inversion, contamination) act as Collatz rules; and the trajectories converge to five archetypal “attractor basins” — stable semantic cores that persist across millennia.

The interactive **Collatz tree** visualisation shows the complete hierarchy from Homer through episodes to adaptations and finally to the attractor basins.

---

## Interactive Visualizations

1. **Collatz Tree** — full hierarchical tree of cultural adaptations, colour‑coded by Ω‑class and link type.
2. **Bipartite Graph** — network of episodes ↔ derivative works, with interactive filters.
3. **Timeline** — chronological distribution of works by year, with toggles for link types.

All visualisations are generated as self‑contained HTML files and can be opened in any browser.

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
  - `t_metis`: Odysseus calls himself “Nobody” → `who: nobody`
  - `t_hubris`: Odysseus shouts his name → `who: odysseus` (dead end → CHAOTIC)
  - `t_escape`: Odysseus escapes to the ship → `where: aegean_sea` (METASTABLE)

**Ω Classification:**
- **CHAOTIC** — Hubris leads to a dead end (no way out).
- **METASTABLE** — Escape gives a chance, but does not guarantee return home.

This demonstrates how the engine models alternative narratives.

---

## License

MIT
```