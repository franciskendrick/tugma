# TUGMA Mathematical Model

TUGMA (**Tutor-Student Unified Graph-based Matching Approach**) models peer-tutor matching as a discrete mathematical pipeline:

$$\text{Sets} \longrightarrow \text{Predicate Logic} \longrightarrow \text{Relations} \longrightarrow \text{Bipartite Graph} \longrightarrow \text{Capacity-Constrained Matching}$$

Every mathematical step is implemented in [`src/`](../src/) and orchestrated without duplicating logic in [`services/pipeline.py`](../services/pipeline.py).

---

## 1. Sets

Implemented in [`src/sets.py`](../src/sets.py) (`SetOperations`) and [`src/scheduling.py`](../src/scheduling.py) (`ScheduleManager`).

Let:
- $T$ be the set of verified peer tutors (`tutors.verified = 1`).
- $S$ be the set of students requesting at least one subject (`student_subjects`).
- $\mathcal{C}$ be the catalog of subjects (`subjects`).

For each tutor $t \in T$ and student $s \in S$:

| Set / Function | Definition | Source |
| :--- | :--- | :--- |
| $\text{Subjects}(t) \subseteq \mathcal{C}$ | Set of subject codes tutor $t$ can teach | `SetOperations.get_tutor_subjects(t)` |
| $\text{Needs}(s) \subseteq \mathcal{C}$ | Set of subject codes student $s$ needs help with | `SetOperations.get_student_needs(s)` |
| $\text{Language}_T(t)$ | Set of instructional languages spoken by tutor $t$ | `SetOperations.get_tutor_languages(t)` |
| $\text{Language}_S(s)$ | Set of preferred instructional languages for student $s$ | `SetOperations.get_student_languages(s)` |
| $\text{Available}(t)$ | Weekly availability intervals declared by tutor $t$ (Mon–Sat) | `ScheduleManager.get_tutor_available_slots(t)` |
| $\text{Busy}(s)$ | Weekly class schedule blocks for student $s$ | `ScheduleManager.get_student_schedule(s)` |
| $\text{Free}(s)$ | Complement of $\text{Busy}(s)$ over 07:00–18:00 (Mon–Sat), rounded to 15-min boundaries | `ScheduleManager.get_student_free_slots(s)` |
| $c(t) \in \mathbb{Z}^+$ | Maximum weekly student capacity of tutor $t$ | `tutors.capacity` |

Set intersections used in compatibility evaluation:
- **Shared Subjects**: $\text{Subjects}(t) \cap \text{Needs}(s)$
- **Shared Languages**: $\text{Language}_T(t) \cap \text{Language}_S(s)$
- **Overlapping Free Time**: $\text{Available}(t) \cap_{\text{interval}} \text{Free}(s)$, computed by finding all overlapping intervals on the same day with duration $> 0$ (`SetOperations.availability_intersection`).

---

## 2. Predicate Logic

Implemented in [`src/logic.py`](../src/logic.py) (`CompatibilityLogic`).

For any candidate pair $(t, s) \in T \times S$, four predicates are evaluated:

1. **Subject Condition**:
   $$\text{SubjectMatch}(t, s) \iff \text{Subjects}(t) \cap \text{Needs}(s) \neq \emptyset$$
2. **Schedule Condition**:
   $$\text{TimeMatch}(t, s) \iff \text{Available}(t) \cap_{\text{interval}} \text{Free}(s) \neq \emptyset$$
3. **Language Condition**:
   $$\text{LanguageMatch}(t, s) \iff \text{Language}_T(t) \cap \text{Language}_S(s) \neq \emptyset$$
4. **Distinct-Individual Condition**:
   $$\text{NotSelf}(t, s) \iff \text{user}(t) \neq \text{user}(s)$$
   Because a single user account can hold both a student profile and a tutor profile, `CompatibilityLogic.not_self` checks both profile IDs and linked `users.user_id` records so a member can never be matched with themselves.

A pair is compatible if and only if all four predicates hold simultaneously:

$$\text{Compatible}(t, s) \iff \text{SubjectMatch}(t, s) \land \text{TimeMatch}(t, s) \land \text{LanguageMatch}(t, s) \land \text{NotSelf}(t, s)$$

---

## 3. Relations

Implemented in [`src/relations.py`](../src/relations.py) (`CompatibilityRelation`) and [`services/pipeline.py`](../services/pipeline.py).

- **Standard (1-to-1 Student) Mode**:
  $$R = \{ (t, s) \in T \times S \mid \text{Compatible}(t, s) \}$$
- **Multi-Subject Mode** (`multi_subject=True` in `run_pipeline`):
  Each student $s \in S$ is expanded into student-subject demand pairs $(s, u) \in S'$ where $u \in \text{Needs}(s)$, and:
  $$R' = \{ (t, (s, u)) \in T \times S' \mid (t, s) \in R \land u \in \text{Subjects}(t) \land \text{Available}_u(t) \cap_{\text{interval}} \text{Free}(s) \neq \emptyset \}$$

---

## 4. Bipartite Graph

Implemented in [`src/graph.py`](../src/graph.py) (`BipartiteGraph`).

Using $R$ (or $R'$), TUGMA constructs an undirected bipartite graph:

$$G = (V, E), \quad V = V_T \cup V_R, \quad V_T \cap V_R = \emptyset$$

- $V_T = \{ (\text{"tutor"}, t) \mid t \in T \}$ with attribute `bipartite = 0`
- $V_R = \{ (\text{"student"}, r) \mid r \in R_{\text{right}} \}$ with attribute `bipartite = 1`
- $E = \{ \{(\text{"tutor"}, t), (\text{"student"}, r)\} \mid (t, r) \in R \}$

`BipartiteGraph.verify_graph()` checks two structural invariants:
1. `partitions_valid`: all nodes in $V_T$ have `bipartite == 0`, all nodes in $V_R$ have `bipartite == 1`, and $V_T \cap V_R = \emptyset$.
2. `edges_valid`: every edge connects a `bipartite == 0` node to a `bipartite == 1` node, with $|E| = |R|$.

---

## 5. Capacity-Constrained Matching & Optimization Objective

Implemented in [`src/matching.py`](../src/matching.py) (`CapacityMatcher`).

### Problem Formulation
Find a subset of edges $M \subseteq E$ that **maximizes** the number of accommodated student requests:

$$\max_{M \subseteq E} |M|$$

subject to:
1. **Student Demand Constraint**: $\deg_M(r) \le 1$ for every $r \in V_R$ (at most one tutor per student, or per `(student, subject)` in multi-subject mode).
2. **Tutor Capacity Constraint**: $\deg_M(t) \le c(t)$ for every $t \in V_T$, where $c(t) \ge 1$.
3. **Compatibility Constraint**: $M \subseteq E$ (every selected pair satisfies $\text{Compatible}(t, r)$).

### Maximum-Flow Reduction
`CapacityMatcher.find_matching()` reduces the bipartite capacity-constrained matching problem to a directed $s\text{-}t$ flow network $N = (V_N, A)$:
- Add source node $s_{\text{src}}$ and sink node $s_{\text{sink}}$.
- For each tutor $t \in V_T$: directed edge $(s_{\text{src}}, t)$ with capacity $c(t)$.
- For each compatible pair $(t, r) \in E$: directed edge $(t, r)$ with capacity $1$.
- For each right-side node $r \in V_R$: directed edge $(r, s_{\text{sink}})$ with capacity $d(r)$ (default $1$).

Nodes and edges are sorted canonically before building $N$ so equal-cardinality matchings are deterministic across runs. NetworkX computes `nx.maximum_flow(N, source, sink)` using **Highest-Label Preflow-Push**, and edges $(t, r)$ carrying flow $f(t, r) = 1$ form the selected matching $M$.

---

## 6. Asymptotic Complexity Analysis

Let $|T|$ be the number of tutors, $|S|$ be the number of students (or $|S'|$ in multi-subject mode), $|E|$ be the number of compatible pairs, and $K$ be the maximum number of subject, language, and schedule attributes per participant.

| Operation | Time Complexity | Space Complexity | Module |
| :--- | :--- | :--- | :--- |
| **Compatibility Evaluation** | $O(\|T\| \cdot \|S\| \cdot K)$ | $O(\|T\| + \|S\| + \|E\|)$ | `CompatibilityLogic`, `CompatibilityRelation` |
| **Bipartite Graph Construction** | $O(\|T\| + \|S\| + \|E\|)$ | $O(\|T\| + \|S\| + \|E\|)$ | `BipartiteGraph` |
| **Capacity-Constrained Matching** | $O(n^2 \sqrt{m})$ | $O(n + m)$ | `CapacityMatcher` |

where $n = |T| + |S| + 2$ vertices and $m = |T| + |S| + |E|$ directed edges in the flow network.

---

## 7. Runtime Safety Invariants

The administrator verification view (`/admin/matching-works` in [`routes/admin.py`](../routes/admin.py)) evaluates six mathematical invariants on every pipeline run:

1. **Subset Validity**: $M \subseteq R$ (every assigned pair is compatible).
2. **Student Degree Bound**: $\deg_M(r) \le 1$ for all $r \in V_R$.
3. **Tutor Capacity Bound**: $\deg_M(t) \le c(t)$ for all $t \in V_T$.
4. **Cardinality Upper Bound**: $|M| \le \min\left(|V_R|, \sum_{t \in T} c(t)\right)$.
5. **Bipartite Partitioning**: $V_T$ and $V_R$ are disjoint (`partitions_valid == True`).
6. **Edge Correspondence**: $|E| = |R|$ (`edges_valid == True`).
