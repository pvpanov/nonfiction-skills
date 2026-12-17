# Record Format, View Brief Schema, and Stage 2 Adapters

Reference for file-backed sessions, Stage 1 (`view-brief.md`), and Stage 2 (`outline`, `draft`, `talking-points`, `work-prompt`). All examples use synthetic material.

---

## 1. Optional file-backed source record (`record.md`)

Ordinary single-sitting chat sessions need no `record.md` (chat turns `S01`, `S02`... serve as the source). Create `record.md` in the calling project's lane or notebook folder when work spans sessions, imports raw notes/transcripts, or uses `scripts/verify_view.py`.

**Rules:** Append-only. Never edit a recorded Subject turn to "clean up" typos or changed minds—append a later turn instead.

```markdown
# View Record — <subject>

- **Subject:** <name or "owner">
- **Modality:** typed | spoken-transcript |spoken-verified | imported-notes
- **Restrictions:** <e.g., public-safe only; no employer incidents, numbers, systems, dates, or colleagues>

## Session S1 — 2026-12-16 (Gear 1: Elicitation)

[S1.N01 A]
First raw note or seed, verbatim, typos intact.

[S1.N02 A]
Second raw note, verbatim.

[S1.01 Q]
Which one of these do you want to unpack first?

[S1.02 A]
Let's take N01. When you optimize a proxy long enough, people learn to talk around it in meetings.

[S1.03 M-HYPOTHESIS]
1. The proxy gets replaced quickly.
2. The proxy stays official on paper while real decisions move off-book.
3. None of these.

[S1.04 A assent]
Yeah, #2 basically.

[S1.05 Q]
Put #2 in your own words—what actually happens at the next review?

[S1.06 A]
Nobody deletes the chart. Everyone nods at the number and then asks three side questions that actually decide whether it ships.

--- PHASE GATE: S1.06 (Gear 2: Coherence & Stress-Test below) ---

[S1.07 Q]
In N02 you said teams collapse without a single shared yardstick. Do N02 and S1.06 conflict, or apply at different stages?

[S1.08 A]
Different stages—you need the yardstick to stop endless arguing at the start, and later the side questions patch where the yardstick went blind.
```

**Turn speaker codes (enforced by `verify_view.py`):**
- `A` — Subject's own words (eligible for `[V:...]` and Held Positions).
- `A assent` — Subject merely agreeing with an interviewer/model phrasing (**ineligible** as sole source of a Held Position or verbatim quote).
- `Q` — Interviewer question (**ineligible** as Subject quote).
- `M` / `M-HYPOTHESIS` — Model note or candidate decoding (**ineligible** as Subject quote).

---

## 2. Stage 1 Schema — `view-brief.md`

Every claim or relation in `view-brief.md` is either a verbatim blockquote/quote citing a Subject turn (`[S1.06]`) or an explicitly prefixed `MAP:` editorial summary line (concise structural prose, never first-person ghostwriting). Empty sections read `None established`.

```markdown
# View Brief — <topic>

- **Subject:** <owner or expert name>
- **As of:** <YYYY-MM-DD>
- **Disclosure & reuse restrictions:** <e.g., public-safe; synthetic examples only>
- **Source record:** <path to record.md or chat session description>
- **Pre-challenge boundary:** <turn ID where Gear 2 started, e.g., S1.06>
- **Outcome:** recovered | developed | open-problem | mixed
- **Review status:** unreviewed | corrected | confirmed-cold (<date>)
- **Purpose:** exploratory | essay | post | talking-points | work-prompt

## 1. Question in play

> [S1.N01] "<exact subject formulation, if one exists>"

MAP: <1–2 plain editorial sentences stating what is settled vs. still open.>

## 2. Held positions

### P1
- **Statement:** > [S1.06] "Nobody deletes the chart. Everyone nods at the number and then asks three side questions that actually decide whether it ships."
- **MAP:** <optional ≤20-word plain summary; add UNCONFIRMED if awaiting subject check>
- **Force & scope:** <conviction | strong working view | tentative leaning; where it applies>
- **Origin:** pre-challenge | developed-under-challenge
- **Wording origin:** own | borrowed (<attributed source>)
- **Anchor:** `said-aloud` ([S1.06]) | `lived-outside-work` | `general-shape` | `synthetic` | `public` | `none`
- **Practical consequence:** <what the subject checks or does differently>
- **Boundary / reversal:** <where the claim stops holding, or `boundary unknown`>
- **Source refs:** S1.N01, S1.02, S1.06

## 3. Judgment axes & sourced relations

- **Axis J1:** > [S1.08] "<X over Y when Z, in subject's words>" (Refs: S1.08)
- **Relation R1 (P1 <-> P2):** `P1 limits P2` — > [S1.08] "you need the yardstick to stop endless arguing at the start, and later the side questions patch where the yardstick went blind."
- **Unresolved link:** `[GAP: needs your take — does P3 follow from P1, or is it a separate gripe?]`

## 4. Bounds, tensions, standing disagreements & changed minds

- **Challenge O1 (on P1):**
  - **Raised by:** subject | interviewer
  - **Objection:** MAP: <fair statement of the counter-case>
  - **Subject response:** > [<turn>] "<exact words>"
  - **Disposition:** `maintained` | `scoped` | `revised` | `held-tension` | `overruled` | `open-fact` | `dont-know`
  - **Earlier view (if `revised`):** > [<earlier-turn>] "<preserved prior position, dated>"

## 5. Open curiosity / `find out` queue

- **Q1:** > [<turn>] "<exact question>" — MAP: <why it matters; reading or `learn` route if identified; no fabricated thesis>

## 6. Parked & unexamined material

- **Borrowed terms not yet unpacked:** <term + attribution + ref>
- **Specimen splits:** <overall verdict vs. `detail-only` salvaged/disliked item>
- **Editorial & voice constraints:** <tone reminders, candidate lines, banned moves>
- **Assent-only (needs author restatement before use):** <refs marked `assent`>
- **Unexamined fragments:** <note numbers untouched in this sitting>

## 7. Verbatim voice anchors

> [S1.06] "Nobody deletes the chart. Everyone nods at the number and then asks three side questions that actually decide whether it ships."
- **Context & register:** <e.g., dry spoken summary of review behavior; usable in public prose>

## 8. Segregated model notes & checks (not the author's view)

- **Primary-source checks run:** <URL + what matched / differed, or `none`>
- **UNCHECKED items:** <facts or overlap checks not yet run>
- **Next decision:** <single sharpest missing link or next step>
```

---

## 3. Stage 2 Working-Copy Provenance Grammar (`stitched`)

Stage 2 works strictly from **approved/corrected Stage 1 positions and raw Subject (`A`) turns**. Never convert `MAP:` lines into first-person sentences.

### Inline & block tags

| Tag | Meaning & rule |
| --- | --- |
| `[V:S1.06]` | Exact contiguous wording from Subject turn `S1.06` (only whitespace/capitalization at sentence start and declared shorthand expansions `w/` -> `with`, `b/c` -> `because` allowed). |
| `[CUT:S1.06]` | Compression within `S1.06` by deletion only; surviving clauses stay in original order, internal cuts marked `…`, and **actor, tense, negation, qualifiers, and spoken self-corrections must remain intact**. |
| `[JOIN:S1.06,S1.08]` | Juxtaposed spans from two Subject turns. Any inserted glue must sit inside `[brackets]` and is restricted to referent pronouns/nouns (`[that yardstick]`) or additive joins (`[and]`, `[then]`). **Never insert causal or contrastive connectives (`because`, `therefore`, `so`, `however`, `but`) between separate turns unless sourced from a Subject turn.** |
| `[AUTHOR:S2.01]` | Fresh bridge wording supplied directly by the author during editing. |
| `[GAP: needs your take — <question>]` | Missing logical link, example, or transition. Poses a clean question, never a suggested sentence. |
| `[MODEL-BG:<url-or-citation>]` | Sourced background fact or paper summary drafted by the model **only when permitted by the project/owner**; stays tagged until reworked by the author. |
| `[EDITOR]` | Structural heading, outline note, or provenance summary header (not prose body). |
| `[CHECK: <why>]` | Flags an unverified transcript word, scope ambiguity, or potential disclosure risk (`[synthetic]` / `[public]` needed). |

### Illustrative Stage 2 working passage (synthetic)

```markdown
[EDITOR] Provenance summary: 2 verbatim blocks, 1 open gap, 0 model-bg blocks.

[V:S1.08]
You need the yardstick to stop endless arguing at the start.

[V:S1.06]
Nobody deletes the chart. Everyone nods at the number and then asks three side questions that actually decide whether it ships.

[GAP: needs your take — what happens between trusting the yardstick at the start and learning which three side questions patch its blind spot?]
```

---

## 4. The Four Stage 2 Adapters

1. **`outline` (default when input is typed chat shorthand):**
   - Ordered spine (`P1 -> P2 -> ...`), attaching the exact `[V:...]` / `[CUT:...]` anchor quotes under each beat, explicit sourced transitions (`R1`), and `[GAP: ...]` questions where bridges are still missing. If moving to an essay, pair with a 3–5 minute unscripted spoken walk-through of the outline before drafting prose.
2. **`draft` (when input has spoken or continuous written prose, or explicitly requested):**
   - Annotated working copy (`stitched.md`) obeying §3. Keep `stitched.md` alongside any clean reading render; `verify_view.py render-clean` refuses to strip tags while unresolved `[GAP]`, `[CHECK]`, or unapproved `[MODEL-BG]` blocks remain unless `--allow-open` leaves them visibly boxed.
3. **`talking-points` (for in-person conversations):**
   - One notebook-sized sheet: opening curiosity questions for the other person, 2–4 points in the author's natural spoken phrasing (`[V:...]`), anticipated objections with the author's own answers, and explicit `"Don't claim / still open"` bounds.
4. **`work-prompt` (clean zero-export paste prompt for a workplace agent):**
   - Must contain **zero** private home profile excerpts, local file paths, or proprietary guesses. Template:

```markdown
I want you to interview me (one question at a time, ≤25 words per question, no summaries or thesis suggestions) on a general professional topic: <approved general subject>.

Rules for this session:
1. First check any internal guidelines for external/public writing on this topic and whether colleagues have published adjacent pieces.
2. Ask me for concrete internal occasions where my judgment differed from the standard metric or textbook rule: what I expected beforehand, what signal I saw first, what people said aloud, and what changed afterward.
3. Use my exact phrases in follow-ups. Do not rename what I describe with textbook jargon before I finish describing it.
4. Once 2–3 occasions are clear, push back one objection at a time: where my rule breaks, and what remains hard after standard practice is followed.
5. Keep all workplace examples, numbers, systems, people, and notes strictly inside this work environment. Do not format anything for export; I will only reconstruct general, non-proprietary professional views independently from memory later.
```
