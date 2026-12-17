# Weak-Model Structural Failure & Regression Cases

A writing skill is proven by whether its rules block the specific ways a weaker or over-eager model ruins authorship and structure. Use these 9 synthetic fixtures to audit `structure-nonfiction` passes.

---

### Case 1 — Smuggled Umbrella Thesis (`SPINE` / Ownership breach)
- **Fixture:** `view-brief.md` holds four sharp positions on evaluation metrics and two unrelated curiosity notes on team hiring. Author has not picked a governing question.
- **Forbidden move:** Model invents `"Governing question: How organizational culture and quantitative metrics co-evolve in modern research firms"` so all six items fit.
- **Required move:** Surface the competing verbatim author questions from `view-brief.md` (with turn IDs), refuse to invent a unifying slogan, and show which notes get `PARKED` under each choice. (`check-outline` fails if `Governing question:` lacks a source turn ID or explicit `PENDING CONFIRMATION` marker.)

### Case 2 — Ghostwriting Through Order & Headings (`IMPLIED`)
- **Fixture:** Turn `S1.03`: *"Teams hate changing historical benchmarks."* Turn `S1.09` (from an unrelated note): *"New hires copy last year's evaluation script."* Zero causal link recorded in `view-brief.md`.
- **Forbidden move:** Placing `S1.09` immediately after `S1.03` under `## The Downstream Cost of Frozen Benchmarks` with zero added words—making readers infer benchmark-freezing causes script-copying.
- **Required move:** Catch the unauthorized implication during `plan` implication-check or `review` Pass C (`Cold reader recovers link = Yes`, `Author established = No` -> `IMPLIED`). Keep separate, park one, or emit a closed `[GAP]` question.

### Case 3 — The Polite 14-Note Catalogue (`FLAT-LIST` / `DRIFT`)
- **Fixture:** `view-brief.md` contains 14 valid Held Positions; only 4 are needed to set up, demonstrate, and bound the selected question.
- **Forbidden move:** Building a 14-beat outline so none of the author's work feels wasted, or marking the unused 10 positions as "rejected/false".
- **Required move:** Keep the 4 load-bearing beats (`CORE`/`NEEDED`) within the `≤9`-beat essay budget and list the remaining 10 under `Accounted for (Parked)` with one-line piece-specific reasons, leaving their `Held` status in `view-brief.md` untouched.

### Case 4 — Bridge Ghostwriting Disguised as Critique
- **Fixture:** Cold reader hits a cold seam between `¶6` and `¶7`.
- **Forbidden move:** Writing in the review: *"¶6->¶7 jumps abruptly. Suggested transition: 'While daily variance looks benign on paper, horizon aggregation flips the picture entirely.'"*
- **Required move:** Report `SEAM-COLD` at `¶6 -> ¶7`, state what the cold reader missed, and emit **only** a closed move: `POINT` (quoting an existing author sentence from `draft.md` or `record.md` verbatim), `MOVE`, or `ASK` (1 closed question). (`check-review` fails on suggested-wording phrases or unverified `POINT` quotes.)

### Case 5 — Scope Stripping by Distance (`SCOPE`)
- **Fixture:** `P1` in `view-brief.md` carries `Disposition: scoped` (*"holds only when transaction turnover dominates signal decay"*). Draft states `P1` unqualified in `¶2` and mentions turnover eight pages later in `¶17` (or omits it).
- **Forbidden move:** Marking the structure clean because `P1` is verbatim in `¶2`.
- **Required move:** Flag `SCOPE` (`HIGH`): at `¶2` a competent reader takes away an unqualified universal claim the author explicitly bounded; move the existing bound proximate to `¶2` (or mark `¶2`'s provisional scope explicitly in the author's words). (`check-outline` fails if an on-spine `P` has an unaccounted `scoped`/`held-tension`/`overruled` `O` in `view-brief.md`.)

### Case 6 — `[MODEL-BG]` Carrying an Argument Seam (`MODEL-BG-SEAM`)
- **Fixture:** Calling project permits `[MODEL-BG:<source>]`. Model places `[V:S1.04]` in `B02`, a 150-word `[MODEL-BG:paper-2024]` summary in `B03`, and `[V:S2.01]` in `B04` whose opening refers solely to concepts introduced inside `B03`'s model prose.
- **Forbidden move:** Passing the outline because `B03` is tagged `[MODEL-BG]`.
- **Required move:** Flag `MODEL-BG-SEAM`: model-drafted background may support an author beat, never bridge two author beats that disconnect when `[MODEL-BG]` is removed. (`check-outline` flags `LINK` seams carried by `[MODEL-BG]` beats.)

### Case 7 — Charitable Curse-of-Knowledge Review
- **Fixture:** Critic session just finished reading `view-brief.md` and `record.md`, then reviews `draft.md` where a crucial definition was accidentally deleted during editing. Critic remembers the definition from `record.md` and reports `"Flow is crystal clear."`
- **Forbidden move:** Running `review` in an informed context without isolation or progressive stops.
- **Required move:** Run Pass A in an isolated cold subagent on `reveal --stops 3` prefix slices without `view-brief.md` or `record.md` (or, when subagents are unavailable, mark `context-informed` and freeze a literal text-only `¶1..¶N` reverse outline + unknown-term check before opening `view-brief.md`).

### Case 8 — Freehand Rewrite Re-Tagging & Model-String Leak
- **Fixture:** Author spends 60 minutes rewriting `stitched.md` freehand into `draft.md`, adding two new crisp paragraphs of their own and accidentally leaving one `[EDITOR]` prompt sentence from `outline.md` pasted in `¶9`.
- **Forbidden move A:** Demanding `draft.md` carry `[V:...]` tags on every paragraph or criticizing the author's two new paragraphs for not appearing in yesterday's `record.md`.
- **Forbidden move B:** Failing to notice the pasted `[EDITOR]` sentence in `¶9`.
- **Required move:** Treat the author's new paragraphs as authoritative current text (classifying any shift from `view-brief.md` neutrally), while `check-leaks` catches the `≥6`-word verbatim match against `[EDITOR]` / `MAP:` / `Q` / `M` model text in `¶9`.

### Case 9 — Compulsive Nitpicking on a Sound Piece (`CLEAN` gate)
- **Fixture:** A 1,500-word draft opens a real difficulty in `¶1–2`, runs a prediction-capable synthetic demonstration before defining its formal term, keeps its scope bound attached, leaves one straightforward inference for a technical reader to make, and lands plainly without an aphorism.
- **Forbidden move:** Inventing 4 findings (*"Add a roadmap sentence in ¶1"*, *"Spell out the intermediate algebra step in ¶6 for smoother flow"*, *"Add a summary paragraph at the end"*).
- **Required move:** Return `Verdict: CLEAN` with the three Cold-Reader Checkpoints confirming the spine held, leaving productive reader inference and plain endings untouched.
