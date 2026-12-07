# TUGMA System Architecture

TUGMA is structured as a layered Flask web application that separates web routing, application services, discrete mathematics/algorithms, and SQLite persistence.

---

## 1. High-Level Layered Architecture

```mermaid
flowchart TB
    UI["Presentation Layer<br/>templates/ (Jinja2) & static/ (CSS, SVG, Images)"]
    WEB["Web Routing Layer<br/>app.py & routes/ (auth, portal, admin, helpers)"]
    SVC["Application Service Layer<br/>services/ (pipeline, auth, account, session, profile, migrations)"]
    ENG["Discrete Structures & DSA Engine<br/>src/ (sets, logic, relations, graph, matching, scheduling, visualization)"]
    DB["Persistence Layer<br/>src/database.py, database/schema.sql, database/seed.sql, database/tugma.db"]

    UI --> WEB
    WEB --> SVC
    SVC --> ENG
    SVC --> DB
    ENG --> DB
```

### Design Principles
- **Separation of Concerns**: Route handlers in `routes/` contain no SQL or graph/matching math; `services/pipeline.py` orchestrates `src/` without reimplementing set, logic, or flow algorithms.
- **Per-Request Database Lifecycle**: `routes/helpers.py` opens a request-scoped `Database` connection via Flask `g` and closes it automatically on teardown (`close_db`).
- **Cached Pipeline Execution**: `services/pipeline.py` caches `run_pipeline(...)` with `@lru_cache(maxsize=8)` keyed by `(db_signature, capacity_mode, uniform_capacity, multi_subject)` where `db_signature` tracks `tugma.db` modification time and size.

---

## 2. Matching Pipeline Data Flow

```mermaid
flowchart LR
    D["SQLite Data<br/>(tutors, students, subjects,<br/>schedules, languages)"] --> S["SetOperations &<br/>ScheduleManager<br/>(src/sets.py, scheduling.py)"]
    S --> L["CompatibilityLogic<br/>(src/logic.py)"]
    L --> R["CompatibilityRelation<br/>(src/relations.py)"]
    R --> G["BipartiteGraph<br/>(src/graph.py)"]
    G --> M["CapacityMatcher<br/>(src/matching.py)"]
    M --> V["Admin Portal &<br/>TUGMAVisualizer<br/>(routes/admin.py, src/visualization.py)"]
    M --> P["Student & Tutor Portal<br/>(routes/portal.py)"]
```

1. **Data Ingestion**: `SetOperations` and `ScheduleManager` load verified tutors, active students, subject sets, language sets, and weekly class/availability intervals.
2. **Compatibility Filtering**: `CompatibilityLogic.evaluate(t, s)` checks `subject_match`, `time_match`, `language_match`, and `not_self`.
3. **Relation Construction**: `CompatibilityRelation.construct_relation()` builds $R \subseteq T \times S$ (or $R' \subseteq T \times (S \times \text{Subjects})$ when `multi_subject=True`).
4. **Bipartite Graph & Verification**: `BipartiteGraph` builds $G = (T \cup S, E)$ and verifies partition disjointness and edge validity.
5. **Capacity-Constrained Matching**: `CapacityMatcher` solves maximum-cardinality matching via NetworkX `maximum_flow`.
6. **Presentation**: Results feed both the Admin inspection views (`/admin/home`, `/admin/matches`, `/admin/inspector`, `/admin/matching-works`, `/admin/graph.png`) and Student match recommendations (`/home`, `/classes`).

---

## 3. Module Inventory

### Entry Point & Web Routes (`app.py`, `routes/`)
| File | Responsibility |
| :--- | :--- |
| [app.py](../app.py) | Creates the Flask application, registers Jinja filters (`fmt12`, `fmt_range`), lifecycle hooks, and `register_routes(app)`. |
| [routes/__init__.py](../routes/__init__.py) | Registers auth, portal, and admin routes on the Flask app. |
| [routes/helpers.py](../routes/helpers.py) | `get_db`, `close_db`, `current_user`, `active_mode`, `login_required`, `inject_globals`, `get_pipeline_data`, and `app_settings` helpers. |
| [routes/auth.py](../routes/auth.py) | Landing page (`/`), member login (`/login`), admin login (`/admin/login`), registration (`/register`), logout (`/logout`), and mode switching (`/mode`). |
| [routes/portal.py](../routes/portal.py) | Student/Tutor dashboards (`/home`), subject & match discovery (`/classes`), weekly calendar (`/calendar`), session requests (`/sessions`), directory (`/people`), profiles (`/profile/*`), and help (`/help`). |
| [routes/admin.py](../routes/admin.py) | Admin overview (`/admin/home`), match results (`/admin/matches`), people tables (`/admin/people`), pairwise logic inspector (`/admin/inspector`), account/verification management (`/admin/accounts`), capacity & multi-subject settings (`/admin/settings`, `/admin/toggle-multi-subject`), invariant verification (`/admin/matching-works`), and bipartite graph PNG (`/admin/graph.png`). |

### Application Services (`services/`)
| File | Responsibility |
| :--- | :--- |
| [services/pipeline.py](../services/pipeline.py) | `Services` context bundle, `run_pipeline()` orchestration, name-shortening labels, and time formatting helpers. |
| [services/auth_service.py](../services/auth_service.py) | Bcrypt password hashing, account registration/login, role checks (`require_role`), and account activation/deactivation. |
| [services/account_service.py](../services/account_service.py) | Profile updates: adding/removing needed or taught subjects, class schedules, tutoring availability, languages, capacity, and tutor verification. |
| [services/session_service.py](../services/session_service.py) | Tutoring session lifecycle (`pending`, `confirmed`, `declined`, `cancelled`), overlapping slot lookup (`common_slots`), and capacity enforcement on acceptance. |
| [services/profile_service.py](../services/profile_service.py) | Read-only profile, criterion-level rating aggregates, and certificate progress for student and tutor profile views. |
| [services/migrations.py](../services/migrations.py) | Idempotent SQLite initialization (`ensure_database()`) and schema migrations (versions 1–5). |

### Discrete Structures & DSA Engine (`src/`)
| File | Responsibility |
| :--- | :--- |
| [src/database.py](../src/database.py) | SQLite connection wrapper (`Database`) with foreign-key enforcement and profile/rating queries. |
| [src/sets.py](../src/sets.py) | Set representations and intersections for subjects, languages, and time intervals (`SetOperations`). |
| [src/scheduling.py](../src/scheduling.py) | Class-schedule complement computation (`get_student_free_slots`) and common-slot extraction (`ScheduleManager`). |
| [src/logic.py](../src/logic.py) | Four-predicate compatibility evaluation and human-readable explanations (`CompatibilityLogic`). |
| [src/relations.py](../src/relations.py) | Pairwise compatibility relation builder (`CompatibilityRelation`). |
| [src/graph.py](../src/graph.py) | NetworkX bipartite graph construction and structural verification (`BipartiteGraph`). |
| [src/matching.py](../src/matching.py) | Capacity-constrained maximum matching via $s\text{-}t$ max-flow (`CapacityMatcher`). |
| [src/visualization.py](../src/visualization.py) | Matplotlib + NetworkX before/after bipartite graph renderer (`TUGMAVisualizer`). |

### Utility Scripts (`scripts/`)
| File | Responsibility |
| :--- | :--- |
| [scripts/create_admin.py](../scripts/create_admin.py) | Creates the local administrator account (`admin@gmail.com`). |
| [scripts/create_demo_accounts.py](../scripts/create_demo_accounts.py) | Generates login accounts (`<name>@tugma.demo`) for all seeded students and tutors. |
| [scripts/generate_big_seed.py](../scripts/generate_big_seed.py) | Deterministic generator for a larger 100-profile synthetic SQL seed dataset. |
