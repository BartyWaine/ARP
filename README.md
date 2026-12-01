# STEM Myanmar — Offline-first learning platform

This repository contains an early Flask/SQLite prototype for the MGT590 action-research project. It is not pilot-ready. The Grade 9 lessons and Myanmar content are drafts; no site permission, educator review, consent process, or classroom device validation is evidenced. Do not use it for recruitment or a live learner pilot until every gate in [the readiness checklist](docs/PILOT_READINESS_CHECKLIST.md) is complete.

## Current prototype

- Learner homepage: `/` (port 5001 by default)
- Water calculator: `/tools/water-calculator`
- Staff sign-in: `/login`
- Research dashboard: `/research` (staff session required)
- Pilot readiness status: `/pilot-readiness` (staff session required; all gates open)
- Kolibri: separate local service, commonly port 8080

The platform binds to `127.0.0.1` by default. For a controlled classroom LAN, configure `ARP_HOST` to the host interface address and firewall access to the trusted classroom network. Learners should use only the homepage and learner activities. Staff routes contain research functions and require sign-in.

## Start

Python 3.10+ and Flask are required. Run `start.bat` on Windows or:

```sh
python -m pip install -r requirements.txt
python server.py
```

Configure `ARP_SECRET_KEY` and at least one staff role password before use. Supported password variables are `ARP_ADMIN_PASSWORD`, `ARP_RESEARCHER_PASSWORD`, `ARP_TEACHER_PASSWORD`, and `ARP_FACILITATOR_PASSWORD`. In `ARP_MODE=pilot`, startup requires `ARP_SECRET_KEY`. Other settings: `ARP_HOST`, `ARP_PORT`, `ARP_DB_PATH`, and `KOLIBRI_URL`. The prototype server does not provide TLS; `ARP_HTTPS=1` is only for deployment behind a correctly configured TLS proxy.

The existing database at `data-layer/arp.db` is preserved. Startup does not currently migrate an existing database. Do not delete or replace it. A clean offline installation bundle, stop script, Linux launcher, and backup/restore automation have not yet been delivered.

## Kolibri

Kolibri runs separately. The repository includes draft ZIP packages, but they have not been validated on pilot devices. Uploading/publishing a Kolibri Studio channel requires internet during preparation; site import and classroom playback must be tested locally. Do not assume that this portal reads Kolibri completion data. See [the facilitator runbook](docs/FACILITATOR_RUNBOOK.md).

## Research and privacy

The dashboard still contains a legacy rubric and an unsynchronized localStorage fallback. Do not enter actual participant or research records. No identity key should be stored in this repository. The participant withdrawal route marks a participant withdrawn, but export filtering and the broader consent/audit workflow are not complete. Review [privacy and ethics](docs/PRIVACY_AND_ETHICS.md) and [the audit](docs/AUDIT.md).

## Validation

Run `python -m pytest -q` for the current access-control checks and `python scripts/check_remote_urls.py` for the offline calculator URL scan. These checks do not establish offline operation on real learner devices, complete API correctness, accessibility, or pilot readiness.
