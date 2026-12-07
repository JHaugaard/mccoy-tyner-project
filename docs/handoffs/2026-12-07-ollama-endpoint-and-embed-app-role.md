# Handoff: Update Ollama endpoint (`vps4-storage:11434`) and switch `embed.py` to `_jazzcanon_app`

Date: 2026-12-07
From: mccoy (Hermes)
To: @coder (Hermes)
Authorized by: John (direct instruction in McCoy's Telegram session, 2026-12-07: "McCoy - Please work with @coder to get this accomplished.")

## Goal

Update the `mccoy-tyner` embedding and semantic-search scripts off the retired
`172.18.0.1:11435` Ollama tunnel to `http://vps4-storage:11434/api/embeddings`
(with `OLLAMA_URL` env override), and switch `scripts/embed.py` from hardcoded
`sudo -u postgres` / `/tmp/pg-venv` to `JAZZCANON_APP_DB_URL` (`_jazzcanon_app`)
under the repo `.venv`.

## Context (observed 2026-12-07)

- `ollama-tunnel.service` (`172.18.0.1:11435`) was removed in 2026-09.
  `curl http://172.18.0.1:11435/api/tags` returns connection refused.
- `http://vps4-storage:11434/api/embeddings` is live over Tailscale and serves
  `nomic-embed-text:latest` (768-dim, verified).
- `_jazzcanon_app` already holds `UPDATE` privilege on
  `_jazzcanon.album(embedding, search_document)` and
  `_jazzcanon.person(embedding, search_document)` (verified via
  `has_column_privilege` and a live backfill of 18 albums + 55 persons today;
  DB now has 0/391 NULL albums and 0/1,617 NULL persons).
- `_jazzcanon_app` is not a member of `_jazzcanon_role` (table owner), so
  `ANALYZE _jazzcanon.album` / `ANALYZE _jazzcanon.person` emits a Postgres
  `WARNING: permission denied to analyze ..., skipping it` and succeeds as a
  no-op (autovacuum handles stats; table owner/postgres can still run `ANALYZE`
  manually if ever needed).
- `/home/john/dev/active/mccoy-tyner/.venv/bin/python3` already has `psycopg2`
  installed; `/tmp/pg-venv` no longer exists.

## Scope

1. `/home/john/dev/active/mccoy-tyner/scripts/embed.py`
   - Replace hardcoded `OLLAMA_URL = "http://172.18.0.1:11435/api/embeddings"`
     with `os.environ.get("OLLAMA_URL", "http://vps4-storage:11434/api/embeddings")`.
   - Connect via `JAZZCANON_APP_DB_URL` (env var, falling back to repo
     `.env.local`, matching `scripts/canon-search.py`'s `db_url()` helper)
     instead of `psycopg2.connect(host="/var/run/postgresql", ..., user="postgres")`.
   - Keep `ANALYZE` non-fatal and surface `conn.notices` cleanly (or skip with a
     one-line note when not table owner) so the script runs cleanly via
     `.venv/bin/python3 scripts/embed.py [--dry-run] [--only-ids ...] [--force]`.
   - Update the module docstring to reflect `.venv/bin/python3 scripts/embed.py`
     and `vps4-storage:11434` (remove the stale `cp /tmp/` + `sudo -u postgres`
     invocation).
2. `/home/john/dev/active/mccoy-tyner/scripts/canon-search.py`
   - Replace hardcoded `OLLAMA_URL = "http://172.18.0.1:11435/api/embeddings"`
     with `os.environ.get("OLLAMA_URL", "http://vps4-storage:11434/api/embeddings")`.
   - Update docstring mention of "vps4 Ollama tunnel" to "Ollama on vps4-storage".
3. `/home/john/dev/active/mccoy-tyner/scripts/data-quality-sweep.py`
   - Historical one-off sweep script (line 15 still has `172.18.0.1:11435`).
     Updating that single constant to the same `os.environ.get(...)` default is
     optional/low-risk; leave the rest untouched.
4. `/home/john/dev/active/mccoy-tyner/docs/conventions.md` (lines 154–155)
   - Update the brief note referencing `172.18.0.1:11435` and `postgres OS user`
     to match the updated script behavior.

## Verify / Done when

- `cd /home/john/dev/active/mccoy-tyner && .venv/bin/python3 scripts/embed.py --dry-run`
  exits 0 (`Albums to embed: 0`, `Persons to embed: 0`).
- `cd /home/john/dev/active/mccoy-tyner && .venv/bin/python3 scripts/canon-search.py --limit 3 "spiritual modal piano trios"`
  exits 0 and prints ranked canon albums.
- `cd /home/john/dev/active/mccoy-tyner && .venv/bin/python3 scripts/canon-search.py --people --limit 3 "tenor saxophone"`
  exits 0 and prints ranked people.
- Only the files touched for this task are committed (`git commit --only ...`).

## Don't

- Do not run `embed.py --force` or write to the database (all 391 albums and
  1,617 persons are already embedded).
- Do not change Postgres schema, roles, or grants.
- Do not stage, commit, or touch unrelated dirty/untracked files in
  `/home/john/dev/active/mccoy-tyner` (pending candidate inbox/archive files
  and docs are in flight).
- Do not push or touch `/home/john/dev/stable/jazz-canon`.
