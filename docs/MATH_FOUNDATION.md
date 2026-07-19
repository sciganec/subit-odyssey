## Mathematical Foundation of SUBIT∞

**Version:** 3.1 (Categorical)  
**Status:** Formal specification + research program  
**Language:** English

---

## 1. Introduction

SUBIT∞ defines a new class of mathematical objects — **recursive semantic spaces** — denoted by `S∞`. These spaces are built as the greatest fixed point of a functor that combines atomic labels and ternary products. The framework is designed to model any domain that can be represented as a recursive state space with coordinates `(WHO, WHERE, WHEN)`. Category theory is used as a natural language to describe these spaces, but the novelty lies in the definition of `S∞` itself, not in the application of categorical machinery.

This document presents the formal specification of SUBIT∞, from definitions and axioms to open conjectures and implementation notes. It serves as the mathematical backbone for the **SWM (Semantic World Model)** engine.

---

## 2. Preliminary Definitions

### 2.1 Alphabet of Primitives

Let `𝒜` be a finite set of atomic markers, structured as a product of three disjoint finite sets:

```
𝒜 = 𝒜_WHO × 𝒜_WHERE × 𝒜_WHEN
```

with `|𝒜_WHO|, |𝒜_WHERE|, |𝒜_WHEN| ≥ 2`. For the test universe "Odyssey": `|𝒜| = 4³ = 64`.

---

## 3. State Space `S∞` (Main Contribution)

### 3.1 The Functor Φ

Define the endofunctor `Φ: 𝐒𝐞𝐭 → 𝐒𝐞𝐭` as:

```
Φ(X) = 𝒜 ⊔ (X × X × X)
```

where `⊔` denotes disjoint union (coproduct). On morphisms `f: X → Y`, `Φ(f)` acts as identity on `𝒜` and as `f × f × f` on `X³`.

### 3.2 Definition of `S∞`

`S∞` is the **greatest fixed point** (coinductive) of `Φ`:

```
S∞ = νΦ. (𝒜 ⊔ (X × X × X))
```

Intuitively, an element of `S∞` is either a leaf from `𝒜` or an ordered triple `(s₁, s₂, s₃)` where each `sᵢ ∈ S∞`. Thus, `S∞` is the set of all finite and infinite trees where every internal node has exactly three children, corresponding to the coordinates `WHO`, `WHERE`, `WHEN`. Equivalence is defined by bisimulation (Aczel, 1988).

---

## 4. Category `𝐒𝐮𝐛`

### 4.1 Objects

The objects of the category `𝐒𝐮𝐛` are the elements of `S∞`.

### 4.2 Morphisms (Transitions)

A morphism `ρ: A → B` is an abstract arrow denoting an admissible transition from state `A` to state `B`. In the concrete implementation, morphisms are specified declaratively via `TransitionSpec` (see Implementation Notes).

### 4.3 Composition and Identity

For `ρ₁: A → B` and `ρ₂: B → C`, there exists a composite `ρ₂ ∘ ρ₁: A → C`. For every object `A`, there is an identity morphism `id_A: A → A` that is neutral with respect to composition.

---

## 5. Axioms

**Axiom 1 (Associativity).** For all `ρ₁, ρ₂, ρ₃`:

```
(ρ₃ ∘ ρ₂) ∘ ρ₁ = ρ₃ ∘ (ρ₂ ∘ ρ₁)
```

**Axiom 2 (Identity Law).** For all `ρ: A → B`:

```
id_B ∘ ρ = ρ = ρ ∘ id_A
```

**Axiom 3 (Closure).** For any morphism `ρ: A → B`, both `A` and `B` are objects in `𝐒𝐮𝐛`.

---

## 6. Trajectories

A **trajectory** `τ` is a finite or countably infinite sequence of morphisms:

```
τ = (ρ₁, ρ₂, …, ρₙ),  such that Cod(ρᵢ) = Dom(ρᵢ₊₁)
```

The resulting morphism of the trajectory is the composition `ρₙ ∘ … ∘ ρ₁: S₀ → Sₙ`.

In the implementation, a trajectory is represented as an ordered list of state IDs.

---

## 7. Ω — Invariant Classifier

### 7.1 Definition

The classifier `Ω` is a function that assigns to each trajectory an invariant label from a four-element set:

```
Ω: Trajectory → {STABLE, CYCLIC, METASTABLE, CHAOTIC}
```

### 7.2 Interpretation

- **STABLE**: The trajectory ends in a state that is invariant under further evolution (e.g., a fixed point).
- **CYCLIC**: The trajectory revisits a previous state, indicating a cycle.
- **METASTABLE**: The trajectory has an outgoing transition but does not return to its start; it may still evolve further.
- **CHAOTIC**: The trajectory reaches a dead end (no outgoing transitions) and cannot continue.

In the implementation, `Ω` is computed at runtime based on the structure of the reachability graph and the terminality of states.

---

## 8. Propositions

### 8.1 Category `𝐒𝐮𝐛` is a Category

This follows directly from Definitions 4.1–4.3 and Axioms 1–3.

### 8.2 Isomorphism of Coordinates

For any state `S = (w, x, y) ∈ S∞`, its coordinates `w, x, y` are themselves objects in `S∞`. Hence:

```
S∞ ≅ S∞ × S∞ × S∞
```

in the sense of the greatest fixed point.

### 8.3 Ultrametric Candidate

Let `Ω₀: Hom_𝐒𝐮𝐛 → {α, β, γ, δ}` be any classification function. Define for morphisms `f, g: A → B`:

```
d(f, g) = Σ_{n=0}∞ 2⁻ⁿ · δ(Ω₀(fⁿ), Ω₀(gⁿ))
```

where `fⁿ` denotes the n-fold composition of `f` with itself (if defined), and `δ(x, y) = 0` if `x = y`, else `1`. This function is a candidate for an ultrametric, satisfying the strong triangle inequality if `Ω₀` is invariant under equivalence classes of morphisms.

---

## 9. Theorems

### 9.1 Existence of Finite Limits

The category `𝐒𝐮𝐛` has a terminal object `𝟏`, corresponding to an "absolute stillness" state, and binary products `A × B`.

*Proof sketch*: The terminal object is the state for which the only morphism from any other state is the identity. Products are constructed componentwise.

### 9.2 Computability of Trajectories

For a finite set of morphisms `R ⊂ Hom_𝐒𝐮𝐛` and a start object `A ∈ S∞`, the set of all objects reachable in finitely many steps is computable.

*Proof*: Since `𝒜` is finite and trees are bounded by depth `n`, the search space is finite (by brute force enumeration).

---

## 10. Conjectures & Research Problems

### H1: Observation as a Functor

Let `O: 𝐒𝐮𝐛 → 𝐒𝐮𝐛` be a mapping that transforms states according to an observer's perspective. Is `O` a strict endofunctor? That is, do we have:

```
O(id_A) = id_O(A)
O(ρ₂ ∘ ρ₁) = O(ρ₂) ∘ O(ρ₁)
```

*Status*: Open. Counterexamples are sought.

### H2: Ω as a Covariant Functor

Is there a functor `Ω: 𝐒𝐮𝐛 → 𝐒𝐞𝐭` (or to a poset category) that maps objects to their Ω-classes and morphisms to order-preserving maps? Alternatively, is Ω path-dependent? If it depends on the trajectory, then it is not a functor but a model (Hintikka-style).

*Status*: Open research question.

### H3: Adjointness of the Universal Interpreter

Let `U` be the universal interpreter (the algorithm that, given `A`, `R`, constructs all reachable states). Is `U` left adjoint to the diagonal functor `Δ: 𝐒𝐮𝐛 → 𝐒𝐮𝐛 × 𝐒𝐮𝐛`? If so, `U` is a cocartesian product, allowing counterfactual simulation as a universal construction.

*Status*: Speculative.

### H4: Existence of an Initial Object

Does `𝐒𝐮𝐛` have an initial object `𝟎` such that for every object `A` there is a unique morphism `𝟎 → A`? Intuitively, this would represent "Chaos" or the "Beginning of Time".

*Status*: Open. Depends on whether we can define an empty state in the recursive structure.

---

## 11. Implementation Notes

The mathematical constructs described above are realized in the SWM engine as follows:

- **Objects (States)**: The Python class `State` implements objects in `S∞` via recursive dictionaries (`children`). It is immutable (`frozen=True`) and hashable.
- **Morphisms (Transitions)**: Instead of procedural functions, `TransitionSpec` is a declarative specification (YAML) containing `preconditions` and `effects`. Composition is realized as a search chain in the BFS/DFS algorithms of the interpreter.
- **Identity Morphism**: Implemented as a `TransitionSpec` with empty effects, applied to any state that satisfies a condition of immutability.
- **Observation**: Not yet implemented in the core; it remains a candidate for future versions (v0.2).
- **Ω Classifier**: Implemented as a function that takes a graph (`networkx.DiGraph`) and iteratively computes classes for each trajectory. It is **not stored** in the database but computed at runtime, in full accordance with the mathematical model.
- **Universal Interpreter**: The `UniversalInterpreter` class in `engine.py` builds the reachability graph using BFS and then extracts all trajectories via DFS. This corresponds to the constructive procedure for exploring the state space.

---

## 12. References

- Aczel, P. (1988). *Non-Well-Founded Sets*. CSLI Lecture Notes.
- Lawvere, F. W., & Schanuel, S. H. (2009). *Conceptual Mathematics: A First Introduction to Categories*. Cambridge University Press.
- Homer. (c. 8th century BCE). *Odyssey*.

---
