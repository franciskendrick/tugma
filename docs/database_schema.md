# TUGMA Database Schema

TUGMA uses **SQLite** with foreign-key enforcement (`PRAGMA foreign_keys = ON`). The base schema is defined in [`database/schema.sql`](../database/schema.sql), populated by [`database/seed.sql`](../database/seed.sql), and extended idempotently through versioned migrations in [`services/migrations.py`](../services/migrations.py).

---

## Entity Relationship Diagram

```mermaid
%%{init: {'theme': 'base', 'themeVariables': { 'primaryColor': '#ffffff'}}}%%
erDiagram
    STUDENTS {
        INTEGER student_id PK
        TEXT name
        INTEGER grade_level
        TEXT course
        TEXT bio
        TEXT study_notes
        TEXT interests
        TEXT learning_style
        TEXT preferred_setup
        TEXT free_time
    }

    TUTORS {
        INTEGER tutor_id PK
        TEXT name
        INTEGER grade_level
        TEXT course
        INTEGER verified
        INTEGER capacity
    }

    SUBJECTS {
        INTEGER subject_id PK
        TEXT subject_code UK
        TEXT subject_name
    }

    USERS {
        INTEGER user_id PK
        TEXT email UK
        TEXT password_hash
        TEXT role
        INTEGER student_id FK
        INTEGER tutor_id FK
        TEXT display_name
        INTEGER is_active
        TEXT created_at
    }

    STUDENT_SUBJECTS {
        INTEGER student_id PK, FK
        INTEGER subject_id PK, FK
        TEXT note
    }

    TUTOR_SUBJECTS {
        INTEGER tutor_id PK, FK
        INTEGER subject_id PK, FK
    }

    STUDENT_LANGUAGES {
        INTEGER student_id PK, FK
        TEXT language PK
    }

    TUTOR_LANGUAGES {
        INTEGER tutor_id PK, FK
        TEXT language PK
    }

    STUDENT_SCHEDULE {
        INTEGER schedule_id PK
        INTEGER student_id FK
        INTEGER subject_id FK
        TEXT day
        TEXT start_time
        TEXT end_time
    }

    TUTOR_AVAILABILITY {
        INTEGER availability_id PK
        INTEGER tutor_id FK
        INTEGER subject_id FK
        TEXT day
        TEXT start_time
        TEXT end_time
    }

    SESSIONS {
        INTEGER session_id PK
        INTEGER student_id FK
        INTEGER tutor_id FK
        INTEGER subject_id FK
        TEXT session_date
        TEXT start_time
        TEXT end_time
        TEXT note
        TEXT status
        TEXT created_at
    }

    TUTOR_REVIEWS {
        INTEGER review_id PK
        INTEGER tutor_id FK
        INTEGER student_id FK
        TEXT session_reference
        TEXT review_date
        INTEGER is_demo
    }

    TUTOR_REVIEW_SCORES {
        INTEGER review_id PK, FK
        TEXT criterion PK
        INTEGER score
    }

    CERTIFICATES {
        INTEGER certificate_id PK
        TEXT certificate_code UK
        TEXT title
        TEXT category
        TEXT tier
        TEXT description
        TEXT requirement_label
        INTEGER target_value
    }

    TUTOR_CERTIFICATES {
        INTEGER tutor_id PK, FK
        INTEGER certificate_id PK, FK
        TEXT status
        INTEGER progress_value
        TEXT earned_date
    }

    STUDENTS ||--o| USERS : "linked to"
    TUTORS ||--o| USERS : "linked to"
    STUDENTS ||--o{ STUDENT_LANGUAGES : "speaks"
    STUDENTS ||--o{ STUDENT_SUBJECTS : "requests"
    SUBJECTS ||--o{ STUDENT_SUBJECTS : "needed by"
    STUDENTS ||--o{ STUDENT_SCHEDULE : "has class"
    SUBJECTS ||--o{ STUDENT_SCHEDULE : "scheduled for"
    TUTORS ||--o{ TUTOR_LANGUAGES : "speaks"
    TUTORS ||--o{ TUTOR_SUBJECTS : "teaches"
    SUBJECTS ||--o{ TUTOR_SUBJECTS : "taught by"
    TUTORS ||--o{ TUTOR_AVAILABILITY : "available at"
    SUBJECTS ||--o{ TUTOR_AVAILABILITY : "scoped to"
    STUDENTS ||--o{ SESSIONS : "requests"
    TUTORS ||--o{ SESSIONS : "hosts"
    SUBJECTS ||--o{ SESSIONS : "covers"
    STUDENTS ||--o{ TUTOR_REVIEWS : "submits"
    TUTORS ||--o{ TUTOR_REVIEWS : "receives"
    TUTOR_REVIEWS ||--o{ TUTOR_REVIEW_SCORES : "graded by"
    TUTORS ||--o{ TUTOR_CERTIFICATES : "tracks"
    CERTIFICATES ||--o{ TUTOR_CERTIFICATES : "defines"
```

---

## Tables

### Core Profiles & Subjects
- **`students`**: Learner profiles (`student_id`, `name`, `grade_level > 0`, `course`, and optional profile metadata `bio`, `study_notes`, `interests`, `learning_style`, `preferred_setup`, `free_time`).
- **`tutors`**: Peer tutor profiles (`tutor_id`, `name`, `grade_level > 0`, `course`, `verified` in `{0, 1}`, `capacity > 0`).
- **`subjects`**: Course catalog (`subject_id`, unique `subject_code`, `subject_name`).

### Matching Attributes & Schedules
- **`student_subjects`** / **`tutor_subjects`**: Many-to-many subject needs and teaching competencies. Migration 3 adds `note` to `student_subjects` for specific topics a student is stuck on.
- **`student_languages`** / **`tutor_languages`**: Preferred instructional languages (`Filipino`, `English`).
- **`student_schedule`**: Busy weekly class blocks (`Monday`–`Saturday`, `HH:MM` with `start_time < end_time`). `ScheduleManager` computes a student's free time as the complement of these blocks within 07:00–18:00.
- **`tutor_availability`**: Weekly tutoring availability windows (`Monday`–`Saturday`, `start_time < end_time`), optionally scoped to a specific `subject_id` (or `NULL` for general availability).

### Authentication, Sessions & Settings (`services/migrations.py`)
- **`users`**: Authentication accounts (`email` `COLLATE NOCASE` unique, bcrypt `password_hash`, `role` in `{'member', 'admin'}`, optional unique `student_id` / `tutor_id`, `is_active`). Members can hold a student profile, a tutor profile, or both.
- **`sessions`**: Booked and requested tutoring sessions linking `student_id`, `tutor_id`, and `subject_id` with `session_date` (`YYYY-MM-DD`), `start_time < end_time`, `note`, and `status` (`pending`, `confirmed`, `declined`, `cancelled`).
- **`app_settings`**: Key-value table created at runtime by `routes/helpers.py` (stores `multi_subject` toggle `'1'`/`'0'`).

### Tutor Ratings & Certificates (Display-Only)
- **`tutor_reviews`**: Session review headers (`UNIQUE (tutor_id, session_reference)`, `is_demo` flag marking seeded demonstration data).
- **`tutor_review_scores`**: Per-criterion 1–5 scores (`clarity`, `patience`, `preparation`, `examples`, `punctuality`).
- **`certificates`** & **`tutor_certificates`**: Achievement catalog (`teaching`, `subject`, `milestone` categories; `Bronze`, `Silver`, `Gold` tiers) and per-tutor progress (`earned` / `in_progress`).

> [!NOTE]
> Rating aggregates and certificates are strictly display-only profile metadata; they do not affect compatibility predicates, the bipartite graph, tutor capacity, or matching output.

---

## Primary Keys, Foreign Keys & Integrity Constraints

- **Composite Primary Keys**: Junction and multi-valued attribute tables (`student_subjects`, `tutor_subjects`, `student_languages`, `tutor_languages`, `tutor_review_scores`, `tutor_certificates`) use composite primary keys to prevent duplicate associations.
- **Referential Actions**:
  - Deleting a `students` or `tutors` record cascades (`ON DELETE CASCADE`) to their subjects, languages, schedules, availability, sessions, reviews, certificates, and `users` link.
  - `subjects` referenced by `student_schedule` or `sessions` use `ON DELETE RESTRICT` to preserve schedule/session integrity, while `tutor_availability.subject_id` uses `ON DELETE SET NULL`.
- **Domain `CHECK` Constraints**: Enforce valid days (`Monday`–`Saturday`), `HH:MM` and `YYYY-MM-DD` formats, `start_time < end_time`, `score BETWEEN 1 AND 5`, `capacity > 0`, and consistent `users` role-to-profile links.

---

## Normalization & Migration History

All tables are normalized to **Third Normal Form (3NF)**:
- Repeating groups (subjects, languages, schedules, availability, review criteria) are separated into child tables.
- Non-key attributes depend solely on the full primary key (e.g., `tutor_review_scores.score` depends on `(review_id, criterion)`).

Schema evolution is tracked via SQLite `PRAGMA user_version` in [`services/migrations.py`](../services/migrations.py):
1. **Version 1 (`MIGRATION_1_USERS`)**: Adds `users` table for authentication.
2. **Version 2 (`MIGRATION_2_DUAL_ROLE`)**: Rebuilds `users` so a single `member` account can hold both student and tutor profiles.
3. **Version 3 (`MIGRATION_3_SESSIONS`)**: Adds `student_subjects.note` and the `sessions` table.
4. **Version 4 (`_migration_4_profiles`)**: Idempotently ensures student profile columns and tutor review/certificate tables exist on older databases.
5. **Version 5 (`_migration_5_student_profile_details`)**: Populates demonstration `bio`, `study_notes`, and `interests` for seeded students.
