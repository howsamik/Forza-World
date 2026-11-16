# Archive: scripts that were run once

These built or reshaped the database in September 2026. They are kept as a
record of what was done to the data and how. **None of them is needed to run
IFMA, and none should be run against `ifma.db` again.**

Each one refuses to start unless it is given `--run-archived` and the path
of a database file to work on, which should be a copy:

    python archive/<script> --run-archived path\to\a-copy.db

| Script | What it did | What running it again would do |
|---|---|---|
| `mark_existing_as_seed.py` | 2026-09-02. Flagged every row then in the database as test data, at the moment the `is_seed` column arrived and the whole database was an invented fill. | Flag today's real history as test data. Settings → Remove test data would then delete it. It only refuses if something is ALREADY flagged, and today nothing is. |
| `seed_testfill.py` | 2026-09-02. Filled the database with an invented world to develop against. | Nothing: it refuses once the database holds a real row. Kept for an empty development database. |
| `rework_franchises.py` | 2026-09-08. Collapsed the split franchise rows into lineages and wired up successions, from the lists in the teams history document. | Its merges name row ids as they were that day. On today's data it can revert renames and corrections made since. Its own header calls it idempotent; the review of 2026-10-04 (item 43) showed it is not. |
| `import_teams_docx.py` | 2026-09-08. Loaded season 20, each season's car and engine models, the recorded constructors' positions and the written histories from `docs_data/`. | Overwrite car models, positions and histories edited since with the documents' versions. Same false "idempotent" claim. |
| `seed_channels.py` | 2026-09-09. Created the five newsroom mastheads and filed the unfiled stories under them. | Little: it only touches stories with no masthead. Archived because its job is done. |

Still in the project root, because they are tools and not one-offs:
`codex.py` (reads the codex), `import_codex.py` (the import that built both
championships; `verify_codex.py` uses its functions, and it refuses a database
with real rows unless forced), `verify_codex.py` (checks a database against
the codex) and `clear_arbitrary.py` (removes the invented values the app has
logged).
