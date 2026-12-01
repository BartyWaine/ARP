# STEM Myanmar — Grade 10–11 development scope

## Product intent
Build a complete learner-facing Myanmar Grade 10–11 Integrated STEM learning platform on the existing Flask + SQLite + Kolibri-oriented ARP repository. Preserve the original `main` branch. Development takes place on `feature/stem-myanmar-grade10-11`.

## Platform-wide product goal
The platform development goal is to develop the **complete five-project library**, not merely reserve five catalogue slots:

A. **Smart Water Guardians** — water use, conservation, data interpretation and a practical water-saving design.
B. **Smart Irrigation System** — efficient irrigation planning, water needs and an applied irrigation design.
C. **Earthquake-Resistant Building** — structural stability, model construction and safer-building design.
D. **Electricity Detective** — electrical systems, energy use and efficiency investigation.
E. **Waste-to-Energy Challenge** — organic waste, energy concepts and responsible resource-use exploration.

Each project is to be developed as a complete learning pathway with: grade/subject/chapter mapping; learning outcomes; bilingual theory and vocabulary; worked examples or demonstrations; guided investigation; GeoGebra/PhET or other suitable digital activity where pedagogically appropriate; practical design task; learner worksheet and answer guidance; assessment rubric; teacher/facilitator notes; offline resource package; and STEM Quest missions/rewards.

The five project titles are the current approved concept library. Their exact Grade 10/11 allocations and textbook chapter links must be verified against the uploaded Myanmar textbooks and teacher guides and reviewed by teachers. Do not invent official chapter names or claim alignment before verification.

## Additional Grade 11 pilot learning unit
**Gas Lab Challenge** is the selected Grade 11 ARP pilot learning unit. It is separate from the five-project A–E library. It should be developed as a curriculum-aligned learning unit around the verified Grade 11 Chemistry treatment of gas behaviour, with appropriate mathematical modelling and a suitable offline simulation if verified.

## STEM Quest
Develop a coherent game-style experience across the platform: mission sequences, XP/points, achievement badges, learner progress and completion recognition. Rewards should recognise effort, reasoning, investigation, collaboration and improvement rather than speed alone. Prototype browser-local XP is not production learner tracking; durable records require authentication, database design, teacher controls, privacy safeguards and testing.

## Research pilot boundary
The ARP research pilot is limited to **two selected cohorts and two curriculum-aligned learning units**:
1. Grade 10 cohort — Smart Water Guardians.
2. Grade 11 cohort — Gas Lab Challenge.

The pilot does not evaluate all five library projects. Both units remain subject to final Myanmar textbook/curriculum verification, teacher review, site permission, consent/assent, ethics requirements, device testing and readiness gates. Do not report a pilot outcome or classroom implementation until it has actually occurred.

## Architecture direction
- Flask remains the application/API backend.
- SQLite remains the local prototype database until schema migration and backup/restore are tested.
- Kolibri remains a separate service; do not claim automatic progress synchronisation until a supported integration is implemented and validated.
- GeoGebra and PhET are learning tools; package or link resources only after offline licensing, compatibility and curriculum checks.
- Learner gamification progress is not research data by default. Research collection must be separately designed, consented, access-controlled and documented.
- Keep learner learning experience, teacher/facilitator management and staff-only ARP research dashboard as distinct interfaces with appropriate role permissions.

## Development milestones
1. Complete a five-project catalogue and project-page template; verify the homepage presents all five named projects.
2. Audit the existing Flask routes, missing dashboard/artifact files, database schema and dependencies; add route and regression tests.
3. Verify Grade 10/11 chapter and learning-outcome mapping for each project with source page references and teacher review.
4. Develop all five project pathways, including bilingual content, practical activities, assessments and offline resources.
5. Develop the separate Grade 11 Gas Lab Challenge pilot unit.
6. Build the STEM Quest mission/XP/badge experience and connect it to a durable data model only after privacy and safeguarding design.
7. Validate Kolibri content import and offline playback; validate GeoGebra/PhET resources on target devices.
8. Complete role permissions, database migrations, backup/restore, accessibility, consent/assent, withdrawal/export filtering and audit logging.
9. Complete classroom dry runs and readiness gates before the two-cohort research pilot.

## Acceptance criteria for the five-project library
- All five named projects A–E have a learner-facing project page, not placeholder cards.
- Every project page identifies its intended grade, subject, verified textbook chapter/page references and learning outcomes.
- Every project contains a lesson sequence, theory, worked examples/demonstrations, practical investigation/design task, learner exercises, answer guidance, assessment rubric and teacher notes.
- Every project has an appropriate offline resource plan and STEM Quest mission sequence.
- Unverified curriculum mappings are visibly marked pending and are not described as official alignment.
- Project completion in the library is not confused with participation in the ARP research pilot.

## Current implementation status
The initial learner homepage and a browser-local STEM Quest demonstration have been committed to this branch. The catalogue now names the five projects and records Gas Lab Challenge separately as the Grade 11 pilot unit. These are early implementation steps; the full project pathways, database-backed Quest, Kolibri/GeoGebra/PhET integration and teacher/research interfaces remain to be developed and tested.
