# STEM Myanmar — Grade 10–11 development scope

## Product intent
Build on the existing Flask + SQLite + Kolibri-oriented ARP repository. Preserve the original `main` branch. Development takes place on `feature/stem-myanmar-grade10-11`.

## Product scope
- A complete learner-facing Grade 10–11 STEM learning experience.
- A five-project library, with project 3–5 titles and briefs to be confirmed through textbook and teacher review rather than invented.
- STEM Quest: missions, points/XP, badges and learner progress.
- Offline-first delivery, with Kolibri as the LMS/content distribution layer and locally packaged learning resources.
- Separate teacher/facilitator tools and a staff-only ARP research dashboard.

## Research pilot boundary
The action-research pilot is limited to two selected cohorts and two units:
1. Grade 10 — Smart Water Guardians.
2. Grade 11 — Gas Lab Challenge.

Both remain subject to final Myanmar textbook/curriculum verification, teacher review, site permission, consent/assent, ethics requirements, device testing and readiness gates. The five-project product library must not be represented as five pilot interventions.

## Architecture direction
- Flask remains the application/API backend.
- SQLite remains the local prototype database until schema migration and backup/restore are tested.
- Kolibri remains a separate service; do not claim automatic progress synchronisation until a supported integration is implemented and validated.
- GeoGebra and PhET are optional learning tools, packaged or linked only after offline licensing, compatibility and curriculum checks.
- Learner gamification progress is not research data by default. Any research collection must be separately designed, consented, access-controlled and documented.

## Current milestone
Milestone 1 adds a self-contained learner landing page at `dashboard/learning-home.html`, which matches the existing Flask route. The STEM Quest is a browser-local demonstration only; it is not yet connected to the database, Kolibri, teacher analytics or research records.

## Next engineering milestones
1. Inventory and restore/verify the missing dashboard, artifacts and schema files; add automated checks for route targets.
2. Confirm Grade 10 and Grade 11 textbook chapter/learning-outcome mapping with teachers.
3. Author and review the two pilot units in English and Myanmar.
4. Implement learner accounts or pseudonymous class access only after privacy and safeguarding design.
5. Implement durable, validated Quest data model and teacher controls; separate learning analytics from research exports.
6. Validate Kolibri import, offline playback, supported GeoGebra/PhET packages and device compatibility.
7. Complete migrations, role permissions, consent/assent, withdrawal/export filtering, audit logging and backups.
8. Complete classroom dry run and all readiness gates before any live pilot.

## Acceptance criteria for Milestone 1
- Flask `/` route resolves to the learner home page.
- Page loads without external CDN, font, image or JavaScript dependencies.
- Five project slots are visible; only the two confirmed pilot units have named content.
- Quest checkboxes award demo XP and persist locally in the same browser.
- Page clearly states the pilot boundary and prototype limitations.
