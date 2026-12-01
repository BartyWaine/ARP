# Resource links and facilitator login

## Resource linkage: do not use one Telegram destination

A Telegram channel may be an optional announcement or supplementary community link, but it must never be the only destination for all learning resources.

Each project must have its own resource collection. Resource entries should be independently linked and labelled by type:

1. Official Myanmar textbook and verified chapter/page reference.
2. Kolibri lesson or locally imported channel resource.
3. GeoGebra activity, when appropriate to the learning outcome.
4. PhET simulation, when appropriate and tested for offline use.
5. Downloadable learner worksheet, worked examples and answer guidance.
6. Teacher/facilitator guide, lesson plan and assessment rubric.
7. Optional supplementary video or external reading.

Use local/offline resources first. External links should point to the actual resource page, not a generic channel landing page. Do not invent a URL or mark an item as available until the resource has been checked. The five projects and the separate Gas Lab pilot unit each need their own resource records. Telegram can appear only as an optional additional source when a specific relevant post or file is identified.

## Current resource-link status

The current development branch does not contain a Telegram URL in the learner homepage, project template, project catalogue or Kolibri package builder. The project pages currently list recommended tools, but they do not yet have verified per-resource URLs or imported Kolibri content IDs. These must be added as individual resources after verification. Do not display one generic Telegram link as a substitute.

## Facilitator password: why it is unknown

There is no default facilitator password in the source code. The login checks the local environment variable `ARP_FACILITATOR_PASSWORD`. A password is intentionally not committed to GitHub.

### Windows setup (recommended)

1. Open the repository folder on the computer where STEM Myanmar is installed.
2. Open Command Prompt in that folder.
3. Run:

   ```bat
   python scripts\setup_facilitator_login.py
   ```

4. Enter and confirm a new password of at least 12 characters. The script saves it in a local `.env` file and creates an application secret if one is not already present.
5. Restart the application using `start.bat`.
6. Open `http://127.0.0.1:5001/login`, choose **facilitator**, and enter the password you just created.

The password is not printed, stored in GitHub, or shared with learners. If the script says Python is unavailable, install Python 3.10+ and use `py scripts\setup_facilitator_login.py`.

### Manual alternative

Copy `.env.example` to `.env`, set `ARP_SECRET_KEY` and `ARP_FACILITATOR_PASSWORD`, then restart the server. Never commit `.env`.

### If login still fails

- Confirm the role dropdown is set to `facilitator`.
- Confirm the password in `.env` has no extra spaces.
- Restart the server after changing `.env`.
- Check that another environment variable named `ARP_FACILITATOR_PASSWORD` is not overriding the local file. Real operating-system environment variables take precedence.
- Do not send the password through Telegram, GitHub issues, or this chat.

## Security note

Use a unique password. Do not use a shared public or classroom password for staff access. For a real deployment, use separate credentials for each staff member and review access controls before collecting research data.
