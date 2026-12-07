#!/usr/bin/env python3
"""
C5: Embeddings — nomic-embed-text (768-dim) via Ollama on vps4.

Populates:
  - album.search_document + album.embedding
  - person.search_document + person.embedding

Builds HNSW indexes after (they exist already; this just ensures up-to-date stats).

Run via the repo venv (connects via JAZZCANON_APP_DB_URL / .env.local):
  .venv/bin/python3 scripts/embed.py [--dry-run]

Idempotent: skips records where embedding IS NOT NULL (unless --force).
Note: ANALYZE at the end is a harmless no-op under _jazzcanon_app (table owner
is _jazzcanon_role); Postgres autovacuum updates stats automatically, or the
table owner/postgres user can run ANALYZE manually.

Targeted regeneration:
  .venv/bin/python3 scripts/embed.py --only-ids <album-id> [<album-id> ...]

  Re-embeds exactly those albums regardless of null-ness, and skips persons
  entirely. Use this after a content change to a handful of albums — --force
  would push all 121 albums and 629 persons back through Ollama for it. This
  is also why the search_document / embedding columns are never nulled by
  hand to "trigger" a refresh: --only-ids is the supported way in.

The album document includes the council's case_for / case_against prose
(migrate-4a, 2026-07-26), so John's deliberation is semantically searchable
alongside the musical identity. Note that _jazzcanon.v_album_search_source
builds a DIFFERENT document (adds label and notes, omits description) and
this script does not read it — see docs/follow-ups.md.
"""

import json
import os
import sys
import time
import urllib.request
import urllib.error
from pathlib import Path
import psycopg2

DRY_RUN = "--dry-run" in sys.argv
FORCE = "--force" in sys.argv

# --only-ids consumes every remaining non-flag argument
ONLY_IDS = []
if "--only-ids" in sys.argv:
    ONLY_IDS = [a for a in sys.argv[sys.argv.index("--only-ids") + 1:]
                if not a.startswith("--")]
    if not ONLY_IDS:
        print("✗ --only-ids given with no album ids", file=sys.stderr)
        sys.exit(1)
    if FORCE:
        print("✗ --only-ids and --force are mutually exclusive", file=sys.stderr)
        sys.exit(1)

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://vps4-storage:11434/api/embeddings")
MODEL = "nomic-embed-text"


def db_url():
    url = os.environ.get("JAZZCANON_APP_DB_URL")
    if url:
        return url
    env = Path(__file__).resolve().parent.parent / ".env.local"
    if env.exists():
        for line in env.read_text().splitlines():
            if line.startswith("JAZZCANON_APP_DB_URL="):
                return line.split("=", 1)[1].strip().strip("'\"")
    sys.exit("JAZZCANON_APP_DB_URL not set and .env.local not found")


conn = psycopg2.connect(db_url())
cur = conn.cursor()


def get_embedding(text, retries=3):
    """Call Ollama API and return 768-dim embedding list."""
    payload = json.dumps({"model": MODEL, "prompt": text}).encode()
    req = urllib.request.Request(
        OLLAMA_URL,
        data=payload,
        headers={"Content-Type": "application/json"}
    )
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode())
                return data["embedding"]
        except Exception as e:
            if attempt < retries - 1:
                time.sleep(2 * (attempt + 1))
            else:
                raise RuntimeError(f"Ollama error: {e}")


def vec_to_pg(embedding):
    """Convert embedding list to Postgres vector literal."""
    return '[' + ','.join(f'{x:.8f}' for x in embedding) + ']'


# ── Album embeddings ──────────────────────────────────────────────────────────

if ONLY_IDS:
    where_clause, album_params = "WHERE a.id = ANY(%s)", (ONLY_IDS,)
elif FORCE:
    where_clause, album_params = "WHERE true", ()
else:
    where_clause, album_params = "WHERE a.embedding IS NULL", ()

cur.execute(f"""
    SELECT a.id, a.title, a.artist_name, a.year,
           s.display_name as style,
           a.description,
           STRING_AGG(DISTINCT p.canonical_name || ' (' || inst.name || ')', ', ') as performers,
           a.case_for, a.case_against
    FROM _jazzcanon.album a
    JOIN _jazzcanon.style s ON s.id = a.style_primary_id
    LEFT JOIN _jazzcanon.performance perf ON perf.album_id = a.id
    LEFT JOIN _jazzcanon.person p ON p.id = perf.person_id
    LEFT JOIN _jazzcanon.instrument inst ON inst.id = perf.instrument_id
    {where_clause}
    GROUP BY a.id, a.title, a.artist_name, a.year, s.display_name, a.description,
             a.case_for, a.case_against
    ORDER BY a.artist_name, a.year
""", album_params)
albums = cur.fetchall()
print(f"Albums to embed: {len(albums)}")

if ONLY_IDS:
    found = {row[0] for row in albums}
    for missing in sorted(set(ONLY_IDS) - found):
        print(f"  ! --only-ids: no album row for {missing!r} — skipped")

album_ok, album_err = 0, 0
for (album_id, title, artist, year, style, description, performers,
     case_for, case_against) in albums:
    parts = [f"{title} by {artist}, {year}", f"Style: {style}"]
    if performers:
        parts.append(f"Performers: {performers}")
    if description:
        parts.append(description)
    # Council deliberation — searchable alongside the musical identity (4a)
    if case_for:
        parts.append(f"Case for inclusion: {case_for}")
    if case_against:
        parts.append(f"Case against inclusion: {case_against}")
    doc = ". ".join(parts) + "."

    if DRY_RUN:
        print(f"  [album] {artist} — {title}: {doc[:80]}...")
        continue

    try:
        embedding = get_embedding(doc)
        vec = vec_to_pg(embedding)
        cur.execute("""
            UPDATE _jazzcanon.album
            SET search_document = %s, embedding = %s::vector
            WHERE id = %s
        """, (doc, vec, album_id))
        album_ok += 1
        if album_ok % 10 == 0:
            conn.commit()
            print(f"  {album_ok}/{len(albums)} albums done")
    except Exception as e:
        print(f"  ✗ {artist} — {title}: {e}")
        album_err += 1

if not DRY_RUN:
    conn.commit()
    print(f"Albums: {album_ok} ok, {album_err} errors")

# ── Person embeddings ─────────────────────────────────────────────────────────

persons = []
person_ok, person_err = 0, 0
if ONLY_IDS:
    print("\nPersons: skipped (--only-ids targets albums only)")
else:
    where_clause_p = "WHERE p.embedding IS NULL" if not FORCE else "WHERE true"
    cur.execute(f"""
    SELECT p.id, p.canonical_name,
           STRING_AGG(DISTINCT inst.name, ', ') as instruments,
           STRING_AGG(DISTINCT a.artist_name || ' — ' || a.title || ' (' || a.year::text || ')', '; '
                      ORDER BY a.artist_name || ' — ' || a.title || ' (' || a.year::text || ')') as album_list
    FROM _jazzcanon.person p
    LEFT JOIN _jazzcanon.performance perf ON perf.person_id = p.id
    LEFT JOIN _jazzcanon.instrument inst ON inst.id = perf.instrument_id
    LEFT JOIN _jazzcanon.album a ON a.id = perf.album_id
    {where_clause_p}
    GROUP BY p.id, p.canonical_name
    ORDER BY p.canonical_name
""")
    persons = cur.fetchall()
    print(f"\nPersons to embed: {len(persons)}")

for person_id, name, instruments, album_list in persons:
    parts = [name]
    if instruments:
        parts.append(f"Plays: {instruments}")
    if album_list:
        parts.append(f"Albums: {album_list}")
    doc = ". ".join(parts) + "."

    if DRY_RUN:
        print(f"  [person] {name}: {doc[:80]}...")
        continue

    try:
        embedding = get_embedding(doc)
        vec = vec_to_pg(embedding)
        cur.execute("""
            UPDATE _jazzcanon.person
            SET search_document = %s, embedding = %s::vector
            WHERE id = %s
        """, (doc, vec, person_id))
        person_ok += 1
        if person_ok % 25 == 0:
            conn.commit()
            print(f"  {person_ok}/{len(persons)} persons done")
    except Exception as e:
        print(f"  ✗ {name}: {e}")
        person_err += 1

if not DRY_RUN and not ONLY_IDS:
    conn.commit()
    print(f"Persons: {person_ok} ok, {person_err} errors")

# ── Refresh HNSW indexes ──────────────────────────────────────────────────────
if not DRY_RUN and (album_ok > 0 or person_ok > 0):
    print("\nAnalyzing tables for HNSW index stats...")
    cur.execute("ANALYZE _jazzcanon.album")
    cur.execute("ANALYZE _jazzcanon.person")
    conn.commit()
    for notice in conn.notices:
        print(f"  [pg] {notice.strip()}")
    print("Done.")

if DRY_RUN:
    print("\n[DRY RUN — no DB writes]")

cur.close()
conn.close()
print("\nDone.")
