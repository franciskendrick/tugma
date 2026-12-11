# TUGMA

> A peer-tutoring matching platform for **De La Salle University–Dasmariñas (DLSU-D)** students, built as an integrated final project for *Discrete Structures 1 (`S-CSPC212`)*, *Data Structures and Algorithms (`S-ITCS214`)*, and *Human-Computer Interaction (`S-ITCS215`)*.

*TUGMA* (**T**utor-Student **U**nified **G**raph-Based **M**atching **A**pproach) pairs students and peer tutors across exact course codes and availability slots using a **Highest-Label Preflow-Push** maximum flow network engine.

---

## Overview

**TUGMA** pairs college students seeking academic help (**tutees**) with qualified peer tutors (**tutors**) by evaluating subject competencies, weekly schedule overlaps, instructional language preferences, and tutor capacity limits. Rather than relying on fixed review timetables or informal social media posts, TUGMA models compatibility using set theory, predicate logic, relations, bipartite graphs, and capacity-constrained maximum-flow matching.

---

## Problem Statement

At DLSU-D, existing academic support channels face two major structural barriers:
1. **Fixed Single-Slot Schedules (*Repasuri* & Faculty Consultations)**: Senior High School *Repasuri* review sessions allocate one fixed time slot per subject, excluding students with overlapping classes. In a survey of **44 DLSU-D students**, **45.5%** (20/44) identified scheduling conflicts as their #1 barrier to peer tutoring, **54.5%** (24/44) reported faculty consultation schedule clashes, and **29.2%** (7/24) of DLSU-D SHS alumni missed *Repasuri* sessions due to conflicts.
2. **No Centralized College Peer-Tutoring Channel**: College departments lack a structured peer-tutoring platform, forcing students to post uncoordinated requests on the DLSU-D Freedom Wall (`#FW28955`, `#FW6105`) with no visibility into tutor availability, competence, or reliability.

---

## Objectives

1. **Discrete Structures 1 (`S-CSPC212`)**: Formalize tutor–student compatibility using **Sets**, **Propositional & Predicate Logic**, **Relations**, and **Bipartite Graph Theory**, and verify structural invariants at runtime.
2. **Data Structures and Algorithms (`S-ITCS214`)**: Apply hash-based sets, dictionaries, chronological interval sorting, and **NetworkX** $s\text{-}t$ maximum-flow (**Highest-Label Preflow-Push**) to compute capacity-constrained matchings efficiently.
3. **Human-Computer Interaction (`S-ITCS215`)**: Design and evaluate an accessible, DLSU-D Schoolbook-inspired dual-mode web interface grounded in user research ($n = 44$ survey, $n = 5$ interviews), WCAG 2.2 AA contrast standards, Nielsen's heuristics, and usability testing.

---

## Documentation Index

| Document | Focus |
| :--- | :--- |
| [Mathematical Model](docs/mathematical_model.md) | Sets, predicate logic, relations, bipartite graph, max-flow reduction, complexity ($O(\|T\|\|S\|K)$, $O(n^2\sqrt{m})$), and safety invariants |
| [System Architecture](docs/architecture.md) | Layered Flask architecture, pipeline data flow, and module-by-module inventory |
| [Database Schema](docs/database_schema.md) | 15-table SQLite ERD, constraints, 3NF normalization, and schema migrations (v1–v5) |
| [HCI Design & Evaluation](docs/hci_design.md) | Survey/interview findings (`F1`–`F8`), personas, Figma design system, WCAG 2.2 AA audit, and usability/SUS results (`81.5` mean SUS) |
| [Contributing Guide](CONTRIBUTING.md) | Branching workflow, coding standards, database migration rules, and pre-PR testing checklist |

---

## Core Concepts Applied

- **Set Theory & Interval Scheduling** ([`src/sets.py`](src/sets.py), [`src/scheduling.py`](src/scheduling.py)): Represents $\text{Subjects}(t)$, $\text{Needs}(s)$, $\text{Language}_T(t)$, $\text{Language}_S(s)$, tutor availability $\text{Available}(t)$, and student free time $\text{Free}(s)$ (complement of busy class blocks from 07:00 to 18:00, rounded to 15-minute intervals).
- **Predicate Logic** ([`src/logic.py`](src/logic.py)): Evaluates $\text{Compatible}(t, s) \iff \text{SubjectMatch}(t, s) \land \text{TimeMatch}(t, s) \land \text{LanguageMatch}(t, s) \land \text{NotSelf}(t, s)$.
- **Relations** ([`src/relations.py`](src/relations.py)): Builds $R \subseteq T \times S$ (1-to-1 student matching) and $R' \subseteq T \times (S \times \text{Subjects})$ (multi-subject matching).
- **Bipartite Graph & Max-Flow Matching** ([`src/graph.py`](src/graph.py), [`src/matching.py`](src/matching.py)): Constructs $G = (T \cup S, E)$ and solves $\max |M|$ subject to $\deg_M(s) \le 1$ and $\deg_M(t) \le c(t)$ via NetworkX `maximum_flow`.

---

## Features

- **Dual-Mode Member Portal (`Learning` & `Tutoring`)**: One account can act as a student, a peer tutor, or both, with a persistent sidebar, `"Viewing as"` mode card, and distinct Student/Tutor themes.
- **Rule-by-Rule Match Discovery**: Displays full `4/4` matches and partial `2–3/4` ("Almost a match") tutors with explicit pass/fail explanations for Subject, Schedule, Language, and Capacity.
- **Weekly Schedule & Conflict Calendar**: Students record busy class blocks (remaining 07:00–18:00 hours become free time); tutors declare weekly availability windows.
- **Session Booking Lifecycle**: Request tutoring in overlapping free slots; tutors accept, decline, or cancel with capacity enforced upon confirmation.
- **Profiles, Ratings & Certificates**: Student academic/study profiles and tutor profiles displaying criterion-level teaching ratings and Bronze/Silver/Gold certificates (seeded demonstration data; display-only).
- **Administrator & Discrete Math Inspector**: System-wide match summaries, pairwise predicate logic inspector (`/admin/inspector`), tutor verification & account management, capacity/multi-subject configuration, runtime safety checks (`/admin/matching-works`), and before/after bipartite graph visualizations (`/admin/graph.png`).

---

## Technology Stack

- **Backend**: Python 3.12+, Flask
- **Graph & Matching**: NetworkX, Matplotlib, Pandas
- **Database & Auth**: SQLite (`PRAGMA foreign_keys = ON`), `bcrypt`
- **Frontend**: HTML5, CSS3, Jinja2 Templates
- **Testing**: `pytest`

---

## Project Structure

```text
TUGMA/
├── app.py                      # Flask application entry point
├── pytest.ini                  # Pytest configuration
├── requirements.txt            # Python dependencies
├── LICENSE                     # MIT License
├── CONTRIBUTING.md             # Development workflow & coding standards
├── README.md
│
├── routes/                     # Modular Flask route handlers
│   ├── __init__.py             # Registers auth, portal, and admin routes
│   ├── helpers.py              # Request DB lifecycle, session/mode, pipeline cache
│   ├── auth.py                 # Landing, login, admin login, registration, mode switch
│   ├── portal.py               # Student & tutor portal (home, classes, calendar, sessions, people, profile)
│   └── admin.py                # Admin dashboard, logic inspector, invariant checks, graph PNG
│
├── services/                   # Application services & migrations
│   ├── pipeline.py             # Coordinates src/ (Data -> Sets -> Logic -> Relation -> Graph -> Matching)
│   ├── auth_service.py         # Bcrypt auth, registration, role guards
│   ├── account_service.py      # Subjects, schedules, availability, languages, capacity
│   ├── session_service.py      # Session request/accept/decline/cancel & slot overlap
│   ├── profile_service.py      # Student & tutor profile, rating, and certificate reads
│   └── migrations.py           # Idempotent SQLite bootstrap & schema migrations (v1–v5)
│
├── src/                        # Discrete Structures & DSA engine
│   ├── database.py             # SQLite connection wrapper & queries
│   ├── sets.py                 # Set operations & interval intersections
│   ├── scheduling.py           # Free-slot complement & common-slot extraction
│   ├── logic.py                # Predicate logic compatibility evaluator
│   ├── relations.py            # Compatibility relation builder
│   ├── graph.py                # Bipartite graph construction & verification
│   ├── matching.py             # Capacity-constrained max-flow matcher
│   └── visualization.py        # Matplotlib + NetworkX bipartite graph renderer
│
├── database/
│   ├── schema.sql              # Base SQLite schema (13 tables)
│   └── seed.sql                # Controlled CICS demonstration dataset (7 students, 5 tutors, 18 subjects)
│
├── scripts/
│   ├── create_admin.py         # Creates local administrator account
│   ├── create_demo_accounts.py # Creates demo logins for seeded profiles
│   └── generate_big_seed.py    # Deterministic 100-profile synthetic seed generator
│
├── static/                     # Static CSS, images, and SVG icons
├── templates/                  # Jinja2 HTML templates (public, portal/, admin/)
├── docs/                       # Mathematical model, architecture, schema, and HCI docs
└── tests/                      # Automated unit & integration test suite (79 tests)
```

---

## Installation & Running

1. **Clone the repository and install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Initialize demo accounts & administrator login (optional, for local testing)**:
   The SQLite database (`database/tugma.db`) is automatically created and seeded from `database/schema.sql` and `database/seed.sql` on first run.
   ```bash
   python -m scripts.create_admin
   python -m scripts.create_demo_accounts
   ```
   - Default local admin: `admin@gmail.com` / `adminpassword` (via `/admin/login`).
   - Demo member accounts: `<firstname.lastname>@tugma.demo` / `demopassword` (e.g., `angelo.bautista@tugma.demo`).

3. **Start the Flask server**:
   ```bash
   python app.py
   ```
   Open `http://127.0.0.1:5000` in your browser.

---

## Testing

Run the full automated test suite (79 tests covering sets, scheduling, predicate logic, relations, bipartite graph invariants, max-flow matching, auth/portal/profile services, and Flask route edge cases):

```bash
pytest -v
```

---

## Database

TUGMA uses a 15-table normalized SQLite database (`database/schema.sql` + `services/migrations.py`). See [docs/database_schema.md](docs/database_schema.md) for the complete Entity Relationship Diagram, constraints, and migration history.

---

## Scope & Limitations

- **Synthetic CICS Dataset**: Populated with 18 subjects from the DLSU-D CICS BS Computer Science curriculum (`7` students, `5` verified tutors in the default seed).
- **Display-Only Trust Metadata**: Seeded tutor reviews and certificates inform student choice on profiles without altering the mathematical matching engine.
- **Prototype Boundaries**: Institutional SSO, automated COR parsing, and post-session academic outcome tracking are outside the current prototype scope.

---

## Recommendations

1. **Intuitive Schedule & Graph Interface**: Interactive drag-and-drop weekly schedule grid and interactive admin network graph.
2. **Institutional Integration**: Microsoft 365 / MyDLSU-D single sign-on and automated Certificate of Registration (COR) PDF parsing.
3. **Broader University-Wide Scope**: Expand the course catalog and participant pool beyond CICS.
4. **Learning Fit & Empirical Assurance**: In-app post-session rating submission, no-show reporting, and learning-outcome tracking.

---

## Authors & Acknowledgments

**TUGMA, Section BCS21, College of Information and Computer Studies (CICS), De La Salle University–Dasmariñas**:

| Contributor | Role | Contribution |
| :--- | :--- | :--- |
| **Francis Kendrick V. Maddumba** | Full Stack Developer | System architecture, Flask backend (`app.py`, `routes/`), `services/` business logic, `src/` Discrete Structures & DSA matching engine, SQLite schema/migrations, and `pytest` suite |
| **Chriswilter Alijandrew F. Priolo** | UX Designer | User research, UX wireframing and prototyping, usability testing, and feature validation |
| **Johnrhei Matthew De Leon** | UI Designer | Visual & interface design, WCAG 2.2 AA accessibility audit, and UI components |

Submitted in partial fulfillment of:
- S-CSPC212: **Discrete Structures 1** (*Marnelli Erquita*)
- S-ITCS214: **Data Structures and Algorithms** (*Orlando Zapanta*)
- S-ITCS215: **Human-Computer Interaction** (*Gerson T. De Ocampo & Emelyn D. Mayuga*)

## License

This project is open-sourced under the [MIT License](LICENSE).
