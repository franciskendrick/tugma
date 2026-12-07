# TUGMA Human-Computer Interaction (HCI) Design & Evaluation

This document summarizes the human-centered design, Figma design system, accessibility refinements, and usability evaluation conducted for **S-ITCS215: Human-Computer Interaction (Lecture and Laboratory)** at De La Salle University–Dasmariñas (Section BCS21).

---

## 1. User Research & Personas

### Research Methods
1. **Online Student Survey** (October 20–24, 2026; $n = 44$ DLSU-D students: 33 CICS, 7 CEAT, 4 other departments).
2. **Semi-Structured Interviews** ($n = 5$ second-year BS Computer Science students, `P1`–`P5`, BCS21; conducted in English and Filipino with signed recording consent).
3. **Review of Existing Solutions**: DLSU-D SHS *Repasuri* fixed review schedule, DLSU-D Freedom Wall tutor requests (`#FW28955`, `#FW6105`), and faculty consultation hours.

### Key Research Findings (`F1`–`F8`)
| Code | Finding | Evidence |
| :--- | :--- | :--- |
| **F1** | Students cannot get help because schedules do not match. | 45.5% (20/44) named scheduling conflicts the #1 barrier; 63.6% (28/44) found shared free time hard to find; 54.5% (24/44) reported faculty consultation clashes; 29.2% (7/24) of DLSU-D SHS alumni missed *Repasuri* due to schedule conflicts. |
| **F2** | Students do not know where to find a peer who knows their specific topic. | 31.8% (14/44) named lesson fit the top barrier; 65.9% rated filtering by course code important. |
| **F3** | Students trust peer tutors based on visible proof. | 65.9% (29/44) chose peer reviews + student ID/enrollment verification as the top trust indicator; 5/5 interviewees cited ratings, comments, or grades. |
| **F4** | Students worry about ghosting and no-shows. | 11/44 named ghosting as friction in current channels; 2/5 interviewees asked for no-show reporting. |
| **F5** | Students want a fast, familiar interface with one-click navigation. | 3/5 interviewees compared TUGMA favorably to DLSU-D Schoolbook / NEO LMS. |
| **F6** | Students are willing to tutor, but only within their free time and limits. | 72.7% (32/44) are open to tutoring (29.5% yes, 43.2% time-dependent). |
| **F7** | Students want to see booked sessions clearly and coordinate details. | 10/44 cited messy comment threads; interviewees requested non-overlapping session views and clear response statuses. |
| **F8** | Students want matching automated, especially during exam weeks. | 77.3% (34/44) rated automated constraint matching helpful; 75.0% (33/44) are likely to use the platform. |

### Personas
- **Primary Persona — Carlo Mendoza (19, 2nd-year BSCS, Tutee)**: Needs help in Number Theory between classes; frustrated by late replies on Messenger and generic YouTube videos.
- **Secondary Persona — Andrea Villanueva (20, 3rd-year BSCS, Peer Tutor)**: Willing to tutor Discrete Structures and DSA during free time without overloading her schedule, and wants verifiable proof of teaching quality.

---

## 2. Requirements Specification

- **Functional (`FR1`–`FR10`)**: Institutional sign-in (`FR1`), subject/topic needs (`FR2`), COR schedule upload/review (`FR3`), weekly free-time blocks (`FR4`), 4-rule match cards + "Almost a match" breakdown (`FR5`), session request status tracking (`FR6`), tutor subject/availability/request management (`FR7`), 5-criterion session ratings & certificates (`FR8`), people directory filtering (`FR9`), and no-show reporting (`FR10`).
- **Usability (`UR1`–`UR4`)**:
  - `UR1`: First-time student finds a 4/4 matched tutor and sends a request in **< 2 minutes**.
  - `UR2`: Every main section (`Home`, `Match with Tutor`, `Calendar`, `Sessions`, `People`, `Help`) reachable in **one click** from the persistent sidebar.
  - `UR3`: Add and correct a COR class schedule in **< 3 minutes**.
  - `UR4`: At least **4 of 5** test participants accurately explain why a tutor matched using only the match card.
- **Accessibility (`AR1`–`AR4`, WCAG 2.2 AA)**:
  - `AR1`: Text contrast $\ge 4.5:1$ (SC 1.4.3).
  - `AR2`: Status never conveyed by color alone — paired with text pills and ✓/✕ icons (SC 1.4.1).
  - `AR3`: Visible text labels/instructions on all inputs (SC 3.3.2).
  - `AR4`: Clickable targets $\ge 24 \times 24\text{ px}$ (SC 2.5.8) and primary actions $\ge 40\text{ px}$ tall.
- **Non-Functional (`NFR1`–`NFR2`)**: Progress indicators + Undo confirmation (`NFR1`) and DLSU-D account restriction + anonymous rating display (`NFR2`).

---

## 3. Wireframe Exploration & Design System

### Layout Decision: Option A vs. Option B
Two low-fidelity layouts were explored in Figma:
- **Option A (Top Navigation Bar)**: Horizontal header with a 3-step tutor discovery wizard.
- **Option B (Fixed Left Sidebar — Chosen)**: Persistent dark-green left sidebar (`201 px`) modeled after **DLSU-D Schoolbook / NEO LMS**, paired with a `72 px` top header, a `"Viewing as"` role indicator, and a contextual right rail (`300–340 px`). Option B minimized the learning curve (`F5`), kept all core views one click away (`UR2`), and kept calendar/availability visible in the right rail (`F1`).

### Visual Design System (Figma)
- **Color Palette (Lasallian Green & Neutrals)**:
  - Forest sidebar `#05301F`, Brand green `#00482A`, Primary `#007041`, Accent `#1F8A57`, Mint `#D4E9DD`, Surface `#F2F6F4`, Ink `#111814` (`18.0:1` on white), Body `#4D5751` (`7.5:1` on white).
  - WCAG 2.2 AA contrast refinements: Amber tag text darkened from `#B76E00` (`3.67:1`) to `#925A00` (`5.22:1`); muted/placeholder labels darkened to `#6B756F` (`4.77:1`).
- **Typography**: `Plus Jakarta Sans` (primary UI hierarchy, 3,868 of 3,877 Figma text layers), `Montserrat` (landing acronym & metadata), `Podkova` (Sign In / Admin Login headings).
- **Nielsen's Usability Heuristics Applied**:
  - *Visibility of System Status*: Overview counters, `"Viewing as"` mode card, mode-switch colors/toast, and plain-language session status pills.
  - *Help Users Recognize, Diagnose, and Recover from Errors*: `"Almost a match"` cards showing the exact failing rule (`3/4 Compatibility`), inline form validation, and cancellation reason prompts.
  - *Recognition Rather Than Recall*: Color-coded calendar legend, filterable People table, and `"How I tutor"` profile metadata.
  - *Error Prevention*: Editable COR schedule review table before saving; confirmation dialog for session cancellation.
  - *Match Between System and the Real World*: Teaching ratings, Trust Signals, and Bronze/Silver/Gold certificates.
  - *Consistency and Standards*: Identical sidebar geometry across Student and Tutor modes (`Match with Tutor` ↔ `Match with Tutee`).

---

## 4. Usability Evaluation & Iteration Log

### Moderated Think-Aloud Test (`U1`–`U5`)
Five DLSU-D undergraduates (`U1`–`U5`, distinct from interviewees) completed six tasks (`T1`–`T6`: Sign in, Find & request 4/4 tutor, Upload & fix COR, Accept rescheduled time, Switch to Tutor mode, Rate session) followed by the **System Usability Scale (SUS)**:

| Metric | Target | Result |
| :--- | :--- | :--- |
| **Overall Task Success Rate** | — | **96.7%** (29 of 30 attempts without hints) |
| **T2: Find & Request 4/4 Tutor** | `< 2 min` (`UR1`) | **1 min 24 s** mean |
| **T3: Upload & Correct COR** | `< 3 min` (`UR3`) | **2 min 12 s** mean |
| **Match Reason Comprehension** | `>= 4/5` (`UR4`) | **5 / 5** participants |
| **Mean SUS Score** | `>= 68` | **81.5** (Grade A / "Excellent") |

### Key Design Iterations (Table 10 of HCI Paper)
1. **Student vs. Tutor Mode Clarity**: Added the `"Viewing as"` sidebar card, distinct Tutor-mode header/sidebar colors, and a mode-switch toast (non-color-only indicator per WCAG 2.2 SC 1.4.1).
2. **Tutor Availability & Setup Visibility**: Added `"How I tutor"` (languages, online/face-to-face setup, free time, student limit) to tutor profiles.
3. **Profile Tab Organization**: Separated Reviews into its own tab distinct from Certificates.
4. **WCAG 2.2 AA Contrast & Target Size Fixes**: Updated amber tag text (`#925A00`), muted labels (`#6B756F`), standardized `40 px` primary button heights, and expanded modal close hit areas to `24 × 24 px`.
5. **Reschedule Confirmation Clarity**: Added `"Accepting adds this session to your Calendar"` subtext to the `"New time offered"` action row.

---

## 5. Figma Prototype vs. Implemented Flask Scope

The Figma prototype (`39` frames at `1440 × 1024 px`) validated the full end-to-end UX specification. The implemented Flask web application in this repository realizes the core Student, Tutor, and Administrator matching workflows while keeping certain Figma-only flows scoped as future enhancements:
- **Implemented in Flask**: Landing, Registration/Login/Admin Login, Student/Tutor mode switching with `"Viewing as"` indicator and theme shift, 4/4 and partial match cards, weekly calendar (`student_schedule` & `tutor_availability`), session request/accept/decline/cancel lifecycle, People directory, Student/Tutor profiles with criterion ratings & certificates, Help Center, and the full Administrator Discrete Structures inspection portal.
- **Figma-Specified / Future Scope**: Microsoft 365 SSO, automated COR PDF parsing, in-app post-session rating submission modal, and no-show reporting workflow.
