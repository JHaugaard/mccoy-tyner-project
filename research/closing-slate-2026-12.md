# Closing Drip Slate — December 23–31, 2026 (9 Drips, 18 Albums)

Directed by John on 2026-12-22 ahead of the post-Dec 31 drip pause (~400 live
albums on jazzcanon.com). All 18 primary picks and 3 bench alternates passed
`scripts/check-candidate.py` on 2026-12-22.

## How the nightly drip uses this slate

- On each run (Dec 23–31, 06:00), pick the FIRST TWO albums below that are NOT
  already in the precheck's `[A]` DB exclusion list (and not already staged).
- Run the FULL normal pipeline for both: `check-candidate.py`, real web-source
  gather (`docs/personnel-contract.md` + recording sites + iTunes lookup),
  `canon-council.py`, and `stage-candidate.py --ballot-inline`. No shortcuts.
- If a primary pick hits an unresolvable gate or source problem, draw the next
  unused album from the Bench Alternates section below.
- Do not advance `canon_status` beyond `candidate` — John holds every verdict.

## Primary Slate (18 albums = 1 Miles, 6 Coltrane, 2 Rollins, 5 Legendary Rhythm Sections, 4 Surprises)

### Day 1 — Dec 23
1. **Miles Davis — Live at the Plugged Nickel (1965, Columbia)** [Miles — 1/1]
   - Second Great Quintet live in Chicago (Dec 22–23, 1965). Use recording year
     1965; document the later release history (1976 Japan / 1982 US / 1995 Complete)
     honestly in notes/sources.
2. **Cedar Walton — Eastern Rebellion (1975, Timeless)** [Surprise Rhythm Section — 1/4]
   - Cedar Walton / Sam Jones / Billy Higgins (+ George Coleman): the defining
     1970s cooperative working rhythm section. 1973+ continuity check applies.

### Day 2 — Dec 24
3. **John Coltrane — Soultrane (1958, Prestige)** [Coltrane — 1/6; also Garland Trio]
   - Coltrane with the Red Garland Trio (Red Garland, Paul Chambers, Art Taylor).
4. **Bill Evans Trio — Explorations (1961, Riverside)** [Legendary Rhythm Section — 1/5]
   - Bill Evans / Scott LaFaro / Paul Motian — the studio bridge between
     *Portrait in Jazz* and the Village Vanguard dates.

### Day 3 — Dec 25
5. **John Coltrane — Africa/Brass (1961, Impulse!)** [Coltrane — 2/6]
   - Coltrane's Impulse! debut; Eric Dolphy arrangements over McCoy Tyner /
     Reggie Workman / Elvin Jones.
6. **Red Garland Trio — Groovy (1957, Prestige)** [Legendary Rhythm Section — 2/5]
   - Red Garland / Paul Chambers / Art Taylor at peak Prestige trio form.

### Day 4 — Dec 26
7. **John Coltrane — "Live" at the Village Vanguard (1961, Impulse!)** [Coltrane — 3/6]
   - Classic quartet live at the Vanguard with Eric Dolphy.
8. **Paul Bley — Turning Point (1964, Improvising Artists)** [Surprise Rhythm Section — 2/4]
   - Paul Bley / Gary Peacock / Paul Motian (plus John Gilmore on select tracks):
     an independent interactive trio language parallel to Evans/LaFaro/Motian.

### Day 5 — Dec 27
9. **John Coltrane — Coltrane (1962, Impulse!)** [Coltrane — 4/6]
   - First full studio manifesto of the classic quartet (Tyner / Garrison / Elvin).
10. **Wynton Kelly Trio — Kelly at Midnight (1960, Vee-Jay)** [Legendary Rhythm Section — 3/5]
    - Wynton Kelly / Paul Chambers / Philly Joe Jones — Miles's rhythm section
      working as a trio on its own terms.

### Day 6 — Dec 28
11. **John Coltrane — Ballads (1962, Impulse!)** [Coltrane — 5/6]
    - Classic quartet restraint and ballad architecture.
12. **Tommy Flanagan Trio — Overseas (1957, Prestige)** [Surprise Rhythm Section — 3/4]
    - Tommy Flanagan / Wilbur Little / Elvin Jones (recorded in Stockholm):
      early Elvin Jones locked into a tight, driving trio unit.

### Day 7 — Dec 29
13. **John Coltrane — Crescent (1964, Impulse!)** [Coltrane — 6/6]
    - Classic quartet at full maturity, recorded months before *A Love Supreme*.
14. **Oscar Peterson Trio — We Get Requests (1964, Verve)** [Legendary Rhythm Section — 4/5]
    - Oscar Peterson / Ray Brown / Ed Thigpen — iconic working trio precision.

### Day 8 — Dec 30
15. **Sonny Rollins — Work Time (1955, Prestige)** [Rollins — 1/2]
    - Ray Bryant, George Morrow, Max Roach — the direct warm-up to *Saxophone Colossus*.
16. **Elvin Jones — Puttin' It Together (1968, Blue Note)** [Legendary Rhythm Section — 5/5]
    - Elvin Jones / Jimmy Garrison / Joe Farrell — the Coltrane rhythm axis
      reimagined as a piano-less trio.

### Day 9 — Dec 31 (Final Run Before Pause)
17. **Sonny Rollins — Sonny Rollins Plays for Bird (1956, Prestige)** [Rollins — 2/2]
    - Kenny Dorham, Wade Legge, George Morrow, Max Roach — Rollins's Parker tribute.
18. **Jack DeJohnette — Special Edition (1979, ECM)** [Surprise Rhythm Section — 4/4]
    - Jack DeJohnette / Peter Warren (+ David Murray, Arthur Blythe) — a distinct
      late-70s rhythmic architecture. Per rubric: ECM is a label tag, never
      `style_primary`; 1973+ / ECM arrivals lean `scope_call`/`contested`.

## Bench Alternates (only if a primary pick fails a gate or source check)

- **Sonny Rollins — Tour de Force (1956, Prestige)**
- **The Three Sounds — Bottoms Up! (1959, Blue Note)** (Gene Harris / Andy Simpkins / Bill Dowdy)
- **Philly Joe Jones — Blues for Dracula (1958, Riverside)**
