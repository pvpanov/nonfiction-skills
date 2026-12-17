---
name: structure-nonfiction
description: "Plan or review the argument structure and connectedness of a nonfiction essay, post, article, or decision memo—governing question, material selection and cuts, unit ordering, and section/paragraph handovers—without ghostwriting or inventing transition filler. Starts after extract-view (from view-brief.md + record.md) or audits an existing outline or draft."
family: writing
harness: any
---

# Structure Nonfiction

Design or audit the reader's path through a nonfiction piece—**whether one question carries it, what belongs in vs. gets parked, what order earns each step, and how units hand over across boundaries**—without writing body prose or inventing claims.

**Core invariant:** At every step, keep separate **(1) what the author actually said**, **(2) what the arrangement implies**, and **(3) what a cold reader can recover from the page**.

## Routing & ownership

| Job | Owner |
| --- | --- |
| *"Help me work out what I think / interview me on my notes"* (no established view yet) | `extract-view` (Stage 1 -> `view-brief.md` + `record.md`) |
| *"Turn my View Brief into a connected outline; decide what to cut and what comes first"* | **This skill (`plan` mode)** |
| *"Assemble verbatim working prose (`stitched.md`) or check turn-level quote lineage"* | `extract-view` (Stage 2 + `verify_view.py`) |
| *"Does this outline or draft hang together? Why does it read like a list? Where does a reader lose the thread?"* | **This skill (`review` mode)** |
| *"Draft or structurally review fiction scenes and story bibles"* | A fiction-writing skill (not included) |

**Boundaries:**
- **Never run an elicitation interview here.** If more than 3 substantive links are missing from the author's material, stop and return the exact missing pairs to `extract-view` (Gear 2 relationship check).
- **Plain language with the author.** Keep discourse-theory jargon out of user-facing notes; state concrete reader effects.
- **Data boundary:** Keep calling-project confidentiality rules intact (no workplace numbers, systems, instruments, dates, people, or perturbed internal incidents; synthetic examples use dimensionless scores/probabilities marked `[synthetic]`). Never send an unpublished or private draft to an external model provider just to obtain a cold read—use a fresh same-harness subagent.

| Reference | When to load |
| --- | --- |
| `references/templates-and-taxonomy.md` | Writing file-backed `outline.md`, Walkthrough Strips, `structure-review.md`, looking up defect codes, or checking discourse-research grounding |
| `references/regression-cases.md` | Auditing weak-model structural failures or testing changes to this skill |

An ordinary 15–20 minute `plan` or `review` pass runs end-to-end from `SKILL.md` alone with **zero mandatory script calls**.

---

## Reading Postures (lock from project rules or author intent—never guess silently)

| Posture | Default for | Opening test | Definitions & background | Counterarguments & bounds |
| --- | --- | --- | --- | --- |
| **`inquiry`** | Practitioner / research essays | Opens a real difficulty or failed default expectation; **does not extinguish the reader's reason to keep reading** (even when the venue prints a summary standfirst—tension then rests on *why a competent person expected otherwise* or *where the rule breaks*). Reader can state the governing question by beat 2. | Introduced only *after* the reader meets the ambiguity or failure they resolve. | Placed at the exact beat where a skeptical peer starts doubting—not dumped at the end. |
| **`general-door`** | Public essays for smart non-specialists (personal blog posts, unless marked `niche`) | Beat 1 uses zero specialist apparatus; earns interest through a general human or conceptual puzzle before specialist tools appear. | Just before first need, or omitted if the example carries the point. | Same as `inquiry`; bounds stated once without defensive hedge-stacking. |
| **`explanation`** | Technical walkthroughs, postmortems, tutorials | Names a concrete phenomenon or anomaly worth understanding and builds the model step by step. | Prerequisite concepts placed immediately before first dependent step. | Scope limits attached directly to the mechanism they bound. |
| **`decision-memo`** | Advisory notes, workplace recommendations | **Answer-first.** Reader knows the recommendation, decision, or bounded choice after beat 1. | Skipped if shared by decision-makers; otherwise brief and upfront. | Material risks, alternatives, and reversal conditions immediately follow the core reasons. |

---

## Mode 1 — `plan` (from `view-brief.md` + `record.md` to `outline.md`, ~15 min)

Requires a `corrected` or `confirmed-cold` View Brief (if `unreviewed` or missing in forward mode, mark any structural map provisional or route to `extract-view` first). Plan at **beat / unit level** (one movement of thought, ~1–3 paragraphs)—never pre-script sentence-by-sentence paragraph transitions before prose exists.

1. **Select the Governing Question (authorship belongs to the author):**
   - Pull candidates verbatim with turn IDs from `view-brief.md` (§1 *Question in play* or §2–4 tensions). If two genuinely different essays sit inside the brief and the author has not picked a thread, present the 2–3 verbatim author questions and pause for a one-line choice—never invent an umbrella thesis to force unrelated notes together.
   - Check four conditions: **Ownership** (in author material, or marked `[EDITOR] PENDING CONFIRMATION`), **Discrimination** (excludes some valid notes), **Progress** (recorded material advances it), and **Destination** (lands on an answer, narrower bound, or sharpened open problem). *Question revision* mid-piece is valid when an earlier beat demonstrates why the initial question was wrong.
2. **Select & Park Material (`CORE` | `NEEDED` | `PARK` | `GAP`):**
   - Run the **Removal Test** on every position: *"If this beat is removed, what later step becomes unintelligible, unjustified, or misleading?"*
   - Cap ~1,300–2,000-word essays at **≤9 beats**. Everything valid that nothing downstream depends on goes into `Parked` at the bottom of `outline.md` (preserving its `Held` status in `view-brief.md`—parking is piece selection, not retraction).
   - **Bounds travel with claims:** If `Pk` is in, every recorded scope bound or `O` on `Pk` (`scoped`, `held-tension`, `overruled`) stays attached/proximate unless explicitly waived by the author. Never turn an `overruled` interviewer objection into a concession, or smooth a `held-tension` into resolution.
   - **Changed-mind engine:** When `view-brief.md` records an `[Earlier -> Now]` revision, consider proposing it as an `inquiry` spine (*plausible prior -> what broke it -> revised judgment*), preserving both states and the real trigger.
3. **Order by Reader Dependency, Not Discovery History:**
   - Distinguish **Comprehension** (*reader needs A to understand B* — hard order constraint), **Justification** (*A is the ground for B* — order follows posture), and **Presentation** (pacing choice).
   - Keep demonstrations concrete before abstractions; preserve the author's prediction before revealing a `[synthetic]` or public case outcome; attach `[MODEL-BG:<source>]` (only when project rules permit!) as subordinate support—**a `[MODEL-BG]` block may never carry the seam between two author beats**.
4. **Verify Beat Handovers & Implied Claims:**
   - Every boundary (`B01 -> B02`) declares one handover type:
     - `CONTINUE` — deepens the same object or question;
     - `RETURN` — closes a necessary detour and names which parent question resumes;
     - `SIBLING` — independent parallel reason answering the *same* active question (legitimate list when declared; topical-only neighbors without a shared question are a catalogue);
     - `LINK` — substantive causal, contrastive, or scoping step (**must cite an author relation `Rk` or Subject turn `S...`**);
     - `GAP` — missing substantive link -> emit `[GAP: needs your take — <closed question>]` (cap at **≤3 gaps**; >3 returns to `extract-view`).
   - **Ghostwriting-by-order check:** Even with zero added connectives, check whether placing `B(k+1)` right after `Bk` (or under a heading) implies an unrecorded causal explanation. If so, require a sourced `LINK`, reorder, or mark `[GAP]`.
5. **Emit Single Working `outline.md` + Clean Walkthrough Strip:**
   - Write one `outline.md` using blank-line-separated `[EDITOR]` blocks, `[V:...]`/`[CUT:...]` anchors, and `[GAP:...]` blocks (`references/templates-and-taxonomy.md`), keeping 100% compatibility with `extract-view/scripts/verify_view.py`.
   - For the author's 5–15 minute unscripted spoken walkthrough, provide the **Walkthrough Strip** (`structure_check.py walkthrough` or inline cue list) with `[EDITOR]` machinery hidden. **If the author naturally speaks the piece in a different order, compare both orders on reader prerequisites—the outline is allowed to lose.**

---

## Mode 2 — `review` (Audit an `outline.md`, `stitched.md`, or freehand `draft.md`, ~15–20 min)

Works with or without `view-brief.md`. Never edits the draft file; cap at **2 review rounds** per draft version.

**Freehand rewrite rule:** Once an author rewrites freely (`draft.md`), **typing is authorship**. Never re-tag freehand prose with `[V:...]` markers or push sentences back toward raw chat notes. Review `draft.md` as the authoritative text; use `view-brief.md` and `record.md` (when present) strictly for Pass C reconciliation, finding existing author lines (`POINT`), and checking that untouched `[MODEL-BG]` stayed marked.

### Pass A — Isolated Cold-Reader Pass (block the Curse of Knowledge)
1. **Isolate context:** Run the cold read in a fresh same-harness subagent given **only** the reader-facing text (or `reveal --stops 3` prefix slices) + audience + posture. Withhold `view-brief.md`, `record.md`, intended thesis, and prior outlines. *(If you have already read the brief in the current context and cannot spawn a subagent, label the report `context-informed` and freeze Pass A in writing before consulting the brief.)*
2. **Three progressive stops (no lookahead—do not read the ending first):**
   - **Stop 1 (after ~20% / beat 2):** State the governing question (or recommendation, in `decision-memo`) and what you expect next.
   - **Stop 2 (midpoint):** State the claim built so far and the sharpest objection you currently hold.
   - **Stop 3 (end):** State the question actually answered, what changed in your understanding, and which paragraphs could be deleted without breaking anything.
3. **Functional reverse outline:** Number paragraphs `¶1..¶N` (`structure_check.py seams` gives exact first/last sentences and word shares). Record: `¶ | Says (≤12 words) | Does (function) | Reader shift | Open question / unknown terms`.

### Pass B — Five Structural Tests
1. **Removal:** Deleting `¶k` breaks nothing later and leaves no live objection exposed -> `DRIFT` / `REPEAT`.
2. **Permutation:** Neighboring units swap freely -> check whether they are declared `SIBLING` pillars for one question or an unorganized catalogue (`FLAT-LIST`).
3. **Prerequisite & Timing:** Term/condition used before grounded (`PREREQ`), answer/definition arrives before the difficulty that earns it (`PREMATURE`), or mid-essay objection left unanswered for >2 units (`OBJECTION-LATE`).
4. **Seam & Return:** Paragraph opens with nothing carried over from prior close or section question (`SEAM-COLD`), relies on empty meta-signposts like *"Moving on to..."* (`SEAM-GLUE`), hides its handover mid-paragraph (`BURIED-TURN`), or fails to return from a detour (`RETURN`). *Leave productive inferences intact when a knowledgeable reader already has the premises on the page.*
5. **Anticipation (for worked cases/simulations):** Before the result drops, did the setup give enough constraint for a reader to form a prediction without giving away the punchline?

### Pass C — Reconcile With `view-brief.md` / `record.md` (when available)

| Cold reader recovers link | Author established link in record/brief | Verdict & Action |
| --- | --- | --- |
| **Yes** | **Yes** | **Retain.** |
| **No** | **Yes** | **Presentation gap.** Reposition or **`POINT`** to the author's existing line in `draft.md` or `record.md` that already carries it. |
| **Yes** | **No** | **`IMPLIED` (ghostwriting by arrangement/heading) — or new author step in a freehand rewrite.** Flag for author confirmation or separate the juxtaposed blocks. |
| **No** | **No** | **Missing substance.** `PARK`/`CUT`, `ASK` (≤3 closed questions), or `RETURN to extract-view`. |

Also check **Scope & Fidelity (`SCOPE`, `FIDELITY`, `MODEL-BG-SEAM`):** whether a claim reads wider than its recorded bound, whether a `held-tension` or `overruled` disagreement was flattened, or whether `[MODEL-BG]` is carrying an argument seam.

### Pass D — Prioritized Non-Ghostwriting Report
- **Return `CLEAN` if no defect materially harms reader comprehension or author fidelity.** Never invent 5 critiques to look thorough.
- Otherwise report **at most 3–5 load-bearing findings**, **macro-structure (`SPINE`, `DRIFT`, `PREREQ`, `IMPLIED`, `SCOPE`) before local seams** (never polish seams on a unit that may move or be cut).
- Every finding cites `Code + ¶ location (quoting first 5 words)`, **cold-reader consequence**, and **one closed repair move**:
  - `MOVE ¶a–b before ¶c` | `CUT ¶k` / `PARK ¶k` | `SPLIT ¶k at "<5 words>"` | `MERGE ¶a, ¶b`
  - `POINT` — quote the author's *own* existing sentence in `draft.md` or `record.md` (`[turn-id]`) that belongs at this seam
  - `ASK` — one bounded question (any example request must specify `[synthetic | public]`)
  - `RETURN to extract-view: (Px, Py)`
- **Hard ban:** Zero rewritten paragraphs, zero sample transition sentences, zero `"you could say..."`.

---

## Optional deterministic helper (`scripts/structure_check.py`)

Zero-dependency stdlib mechanical views and structural linters (no readability, keyword-overlap, or style scoring):

```powershell
python <skills>/structure-nonfiction/scripts/structure_check.py seams <draft.md>
python <skills>/structure-nonfiction/scripts/structure_check.py reveal <draft.md> --stops 3 --out-dir <dir>
python <skills>/structure-nonfiction/scripts/structure_check.py walkthrough <outline.md> --out <walkthrough.md>
python <skills>/structure-nonfiction/scripts/structure_check.py check-outline <outline.md> --brief <view-brief.md> --record <record.md>
python <skills>/structure-nonfiction/scripts/structure_check.py check-review <review.md> --draft <draft.md> --record <record.md>
python <skills>/structure-nonfiction/scripts/structure_check.py check-leaks <draft.md> --record <record.md> --brief <view-brief.md> --outline <outline.md>
```
