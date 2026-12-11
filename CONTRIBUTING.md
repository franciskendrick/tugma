# Contributing to TUGMA

This guide outlines the development workflow, coding standards, and testing checklist for the **TUGMA** (*Tutor-Student Unified Graph-based Matching Approach*) repository.

---

## Development Workflow

1. **Branching & Pull Requests**:
   - Create a feature or fix branch from `main` (e.g., `feat/schedule-grid`, `fix/slot-overlap`).
   - Keep changes focused and well-tested.
   - Every merge to `main` requires code review by the Head Developer ([Francis Kendrick Maddumba](https://github.com/franciskendrick)).
2. **Local Environment**:
   - **Development**: Local SQLite (`database/tugma.db`) and Flask dev server (`python app.py`).

---

## Coding & Quality Standards

- **Separation of Concerns**:
  - Keep pure Discrete Structures & DSA matching logic inside `src/` (`sets.py`, `scheduling.py`, `logic.py`, `relations.py`, `graph.py`, `matching.py`, `visualization.py`).
  - Keep business rules, authorization, and persistence inside `services/`.
  - Keep `routes/` and `app.py` focused on HTTP routing, request parsing, and template rendering.
- **Database Migrations**:
  - Never modify existing historical migrations in `services/migrations.py`. Add a new idempotent versioned migration and increment `PRAGMA user_version`.
  - Ensure `PRAGMA foreign_keys = ON` is respected in all new tables and queries.
- **Security & Privacy**:
  - Never store plaintext passwords (use `bcrypt` via `services/auth_service.py`).
  - Never expose sensitive tutor/student credentials.

---

## Pre-PR Checklist

Before opening a pull request, verify:

1. All automated tests pass locally:
   ```bash
   pytest -v
   ```
2. New features or bug fixes include corresponding unit or route tests in `tests/`.
3. Documentation in `docs/` (`mathematical_model.md`, `architecture.md`, `database_schema.md`, `hci_design.md`) is updated if you changed routes, tables, matching logic, or UI/HCI design.
