---
name: extract-view
description: "Interview the user (or another expert) on a nonfiction subject, or extract their view from raw notes, spoken transcripts, or reading/specimen reactions into a source-traceable View Brief without mangling their voice or smoothing uncertainty. Optional Stage 2 stitches outlines, drafts, talking points, or clean work-side paste prompts. Use for 'interview me on...', 'decode me a bit', 'extract my opinion/view', 'help me work out what I think about X', or 'expert interview'."
family: writing
harness: any
---

# Extract View

Recover or develop a person's real judgments on a nonfiction subject—keeping **intellectual ownership, epistemic force, unresolved bounds, and natural wording** intact.

The core failure to prevent: an articulate model offers a plausible synthesis early, the subject starts editing the model's framing, and everyone mistakes agreement for authorship.

## Routing by operation

| Request | Owner |
| --- | --- |
| *"Help me work out / extract what I actually think about X"*, *"interview me on my notes"*, *"decode me a bit"* | **This skill (`extract-view`)** |
| *"Help me study / understand X before I hold a view"* (or an open curiosity item surfaced here) | `learn` |
| *"Help me find lived/sensory material to write a poem, lyric, story, or creative piece"* | A creative-writing workflow (not this skill) |
| *"I already have a View Brief; plan a connected essay/memo outline, decide cuts, or order beats"* | `structure-nonfiction` (`plan` mode) |
| *"Does this outline or draft hang together? Reverse-outline or check section/paragraph handovers"* | `structure-nonfiction` (`review` mode) |
| *"Run domain/technical/voice/disclosure review or full publication workflow"* | The calling project's own review workflow |

**Data & profile rule:** All subject state lives in the calling project or chat, never inside this skill. Every example in this skill and its references is synthetic: never add a real subject's notes, phrases, or views here. If the calling project keeps a voice profile of the subject, it may inform *how* to question and audit voice—never *what* the subject thinks on today's topic, and never apply the owner's profile when interviewing someone else. Keep private profile folders closed in any harness the project has not cleared to read them.

| When | Read |
| --- | --- |
| Choosing follow-ups, decoding shorthand/metaphors, or navigating confidentiality | `references/probes-and-decoding.md` |
| Writing a file-backed `record.md`, `view-brief.md`, or running Stage 2 (`outline`, `draft`, `talking-points`, `work-prompt`) | `references/view-brief-and-stitching.md` |
| Scaling to a multi-week flagship essay, or auditing weak-model failure modes | `references/extended-modules-and-failures.md` |

An ordinary 30–45 minute sitting runs end-to-end from `SKILL.md` alone with **zero extra files or script calls** unless the calling project wants file-backed records.

---

## Ordinary sitting (30–45 min, one line of inquiry)

Do not try to extract a whole philosophy from 30 notes in one sitting. Aim for **one tested line of inquiry** (or 2–3 closely linked fragments) and leave the rest visibly unexamined.

### Intake (first 2–3 minutes)

Preserve raw input verbatim in source order (number fragments if unnumbered; never regroup, rename, or rank them).

| Starting material | First move | Never do |
| --- | --- | --- |
| **Raw fragmented notes** | Number unchanged. Ask: *"Which one or two of these do you want to unpack first?"* (If they say "you pick", take the first substantive note in source order and say so; offer fast `B` believe / `Q` question / `P` plan / `?` unclear self-marking only if they ask to triage a big dump.) | Show thematic clusters, rankings, or candidate essay theses. |
| **Cold subject** | *"What brought this subject up—or what do people in X say that you think is off?"* | Offer a taxonomy of standard positions. |
| **Specimen / reading reaction** | Record **overall verdict** first (or mark `unknown`), separate from any single line admired, disliked, or salvaged. Ask: *"Where did you stop?"* | Extrapolate praise/scorn for one detail into their overall stance. |
| **Spoken explanation** | Let them finish uninterrupted. Return to one exact high-energy or load-bearing phrase. | Interrupt to tidy speech into propositions. |
| **Existing transcript** | Verify speaker attribution and reuse limits; mark mere agreement with an interviewer's phrasing as `prompted-assent`; probe the first consequential ambiguity. | Attribute interviewer phrasing to the subject. |

---

### Gear 1 — Clean Elicitation (restrain the model)

Stay here until at least one concrete judgment, its basis/anchor, and its key distinction are on record (or the thread proves to be an open curiosity question).

**Ten hard rules during Gear 1:**
1. **One short question, one task.** (≤25 words as a target; `"What happened, why did it bother you, and what changed?"` is three tasks—split it.)
2. **Anchor in their exact words.** Quote the phrase from their notes or last answer that prompted the probe.
3. **Zero smuggled concepts.** Introduce no substantive noun, academic label (*Goodhart's Law*, *surrogate index*), causal theory, or option list they have not used.
4. **Target concrete judgment, not abstract `"why"`.** Ask what happened, what they noticed first, what they expected, what gets said aloud, or what they did next. Avoid `"why do you believe..."` on tentative hunches—it forces post-hoc rationalization. *(For technical work, concreteness means the smallest decision or quantity relationship where judgment turns—do not waste turns asking what the room looked like.)*
5. **Lock onto one case when given three.** If an answer gives three brief analogies, pick one tellable case and walk through its turning point before moving on.
6. **No praise, summaries, categories, or `"so what you're saying is..."`.**
7. **No background research, simulations, case-study hunting, or counterarguments yet.**
8. **Accept `"skip"`, `"I don't know"`, and `"no example"` immediately** without coaxing.
9. **Pivot after two dry probes** on the same point—try a contrast/triad probe (`references/probes-and-decoding.md`) or park it as `open-question` / `unclear`.
10. **Confidentiality governs question generation before you speak:**
    - Once a judgment's real episodes sit behind an employer boundary, **never** ask for the work incident, `"roughly how much"`, or an `"anonymized/perturbed"` version of a specific internal event (transforming prohibited material is still prohibited).
    - Pivot in descending preference to: **(a)** generic practice via **Said-aloud** (*"What gets said in a generic conversation like that?"*) or **ACTA Newcomer** (*"What does a competent newcomer miss there?"*); **(b)** an **unrelated outside-work occasion** with the same judgment step; **(c)** an **author-invented synthetic setup** using dimensionless scores or probabilities (`[synthetic]`); or **(d)** deferring concrete recall to a zero-export **work-side paste prompt**.

**Controlled escape hatch when asked `"decode me a bit"`:**
Climb only as far as needed (`references/probes-and-decoding.md`):
1. **Structural slots of their own phrase:** *"Tests are scaffolding"* -> *"What is the building once the scaffolding comes down?"*; *"calibration filter"* -> *"What goes into that filter, and what gets screened out?"*
2. **Usage / negative boundary:** *"Use it on one case"* or *"What is NOT an [X]?"*
3. **Explicitly requested candidate readings:** Offer **2–3 materially divergent one-line plain-English readings** tagged `[INTERVIEWER HYPOTHESIS]` plus *"none of these"*—never a single reading. A bare *"yes, #2"* is recorded as `prompted-assent` and cannot enter Held Positions until they restate it in their own words.

---

### The Phase Gate (explicit, per line of inquiry)

Before challenging, mark the boundary so pre-challenge material stays distinguishable:

> *"Is there anything else you want on record on this thread before I push on it?"*

- If the subject invites pushback mid-Gear 1 (*"as I see it; you can push back"*): in a single live sitting, park it (*"Noted—let me get your full picture first, then I'll push on that"*); across multi-day async turns, you may take the invited challenge immediately and mark subsequent replies `developed-under-challenge`.
- Starting a fresh, unrelated thread returns to Gear 1.

---

### Gear 2 — Coherence & Stress-Test (demanding opponent, one challenge at a time)

A view is **coherent** when a reader can tell: what is being judged, what distinction drives the judgment, **how multiple claims relate in the author's own mind**, when the author would judge differently, and what remains undecided—well enough to predict what the author would ask first in a nearby case.

Run only the most consequential 2–4 checks for this sitting, **one at a time**:

1. **Memory & relationship check (author builds the spine, not the model):**
   - *"Stepping back—which part of this matters most to you?"*
   - Show two consequential verbatim excerpts side by side: *"You said '___' and '___'. What's the relationship between those for you—or do they apply to different situations?"* Never insert `"therefore"` yourself.
2. **Scope & reversal boundary:**
   - *"Where would you stop making that claim?"*
   - Match the reversal probe to the claim kind: for an **empirical/predictive** claim, *"What observation would change your mind?"*; for a **value/design preference**, *"What cost are you willing to accept to get that?"*
3. **Post-standard-advice test (for essays and thought leadership; skip if commonplace practical advice is the intended goal):**
   - Two steps: *"What would a competent practitioner normally do about this?"* -> *"Suppose they do that well. What is still difficult?"*
   - **Valid null result:** If standard advice genuinely solves it, record that plainly—do not manufacture a deeper paradox.
4. **Strongest counter-position & factual check rule:**
   - Engage the claim at its strongest, attributed to a concrete perspective (*"A researcher who disagrees for a reason worth respecting would say ___. Where are they right, and where do they miss?"*).
   - **Check before disputing domain facts:** Before challenging an empirical claim about their field or firm type, search public primary sources *capable of supporting that specific claim first*. If uncheckable from here, ask as an open question and mark `UNCHECKED`—never treat missing public docs as refutation.
5. **Defensive-caveat & borrowed-term check:**
   - When a hedge or stack of caveats first appears *under challenge*, ask once: *"Would you keep that caveat talking to a colleague?"* (Never delete qualifiers unilaterally.)
   - If a claim leans on borrowed paper/podcast terminology: *"How would you state what changes in practice without their term?"* (Keep **wording origin** `own | borrowed` separate from **stance** `held | leaning | open-question`—borrowed words can carry real convictions, and original phrases can be passing play.)

**Two-exchange cap & terminal dispositions:**
State the challenge -> hear the reply -> press at most **once** more with a *new* reason or sharper case -> record the disposition and move on. Never nag or reword a rejected objection.
- Closed dispositions: `maintained` (with reason), `scoped` (narrowed bound), `revised` (**keep the earlier belief dated alongside the new one**—how a reasonable prior broke is high-value material), `held-tension` (both held, conflict acknowledged), `overruled` (**standing disagreement**: objection in model words, author's rejection verbatim), `open-fact`, `dont-know`.

---

## Stage 1 Deliverable (Mandatory) — `View Brief`

Produce at the end of the sitting (in chat for lightweight sessions, or saved as `view-brief.md` in the calling project's lane/folder using the full schema in `references/view-brief-and-stitching.md`).

**Core sections** (write `None established` rather than padding empty sections):
1. **Header:** Subject, date, disclosure restrictions, source record, pre-challenge boundary, `outcome: recovered | developed | open-problem | mixed`, `review-status: unreviewed | corrected | confirmed-cold`.
2. **Question in play** (in the subject's words, or flagged `[MAP]`).
3. **Held positions (`P1..Pn`)** — verbatim statement (or `[MAP - UNCONFIRMED]`), force/scope, `origin: pre-challenge | developed-under-challenge`, anchor (`lived-outside-work | said-aloud | general-shape | synthetic | public | none`), boundary/exception, and source refs. *(`prompted-assent` items are barred here until restated.)*
4. **Judgment axes & sourced relations** — contrasts (*"X over Y when Z"*) and explicit links between positions (`P1 limits P2`), each backed by a subject ref or marked `[GAP]`.
5. **Bounds, tensions, standing disagreements & changed minds** — `[Earlier -> Now]` pairs, unresolved tensions, `dont-know` boundaries, and `overruled` objections (`raised-by: subject | interviewer`).
6. **Open curiosity / `find out` queue** — questions where no view is held yet (ready for narrow reading or `learn`).
7. **Parked & unexamined material** — borrowed terms not yet unpacked, specimen detail-vs-overall splits, plan/tone notes, `prompted-assent`, untouched notes.
8. **Verbatim voice anchors** — exact high-signal lines with context (never model paraphrases in quotes).

**Mandatory closing check (do not ask *"Does this look right?"*):**
> *"What here would you object to having attributed to you—or what sounds like my framing rather than yours?"*

Apply their corrections immediately (`review-status: corrected`). For high-stakes pieces, a 5-minute cold read-back ≥48 hours later upgrades status to `confirmed-cold`.

---

## Stage 2 Deliverable (Opt-in Adapter) — Editor of Oral History, Not Ghostwriter

Run only when requested, from a `corrected` or `confirmed-cold` View Brief and its raw Subject turns (never treat `[MAP]` summaries as first-person prose). Full tag grammar and templates: `references/view-brief-and-stitching.md`.

**Targets:** `outline` | `draft` | `talking-points` | `work-prompt`.

**Modality rule for `draft`:**
- **Spoken transcript or continuous solo writing:** Stitch prose directly (`[V:<id>]`, `[CUT:<id>]`, `[JOIN:<id1>,<id2>]`).
- **Telegraphic typed chat fragments only:** Warn in one line that raw chat shorthand rarely stitches into natural essay cadence; default to **Stitched Outline + 3-minute Spoken/Continuous Pass** (they talk or free-write uninterrupted through the outline spine once, then stitch *that*), unless they explicitly ask to stitch the raw fragments as-is.

**Non-negotiable anti-mangling rules:**
- **Connectives are claims:** Only minimal bracketed referent/additive repairs (`[the metric]`, `[and]`) may be inserted. Causal or contrastive links (`because`, `therefore`, `so`, `however`, `but`) between separate turns must come from the subject's words or stay `[GAP: needs your take — <question>]`.
- **Never alter epistemic force:** Never turn *"sometimes"* into *"often"*, *"I suspect"* into an unqualified claim, or strip conditions/self-corrections to make a line punchier.
- **No model rhetoric:** Never invent snappy openers, aphoristic closers, `"It's not X—it's Y"` antithesis formulas, neat triads, explained jokes, or `"on the one hand / on the other hand"` diplomatic smoothing. *(Preserve any triad, sharp joke, or dramatic closer the author actually uttered.)*
- **Model-drafted background (`[MODEL-BG:<source>]`)** is allowed **only** when explicitly permitted for that project/task (e.g. sourced paper summaries for a research essay; off by default for personal posts), and stays visibly marked until the author reworks it.

## Optional file-backed verifier (`scripts/verify_view.py`)

Never required for chat-only sessions. For file-backed notebooks (`record.md` + `view-brief.md` / `stitched.md`):

```powershell
python <skills>/extract-view/scripts/verify_view.py clean-copy <record.md> --out <clean-copy.md>
python <skills>/extract-view/scripts/verify_view.py verify <brief-or-stitched.md> --record <record.md> --mode brief
python <skills>/extract-view/scripts/verify_view.py render-clean <stitched.md> --out <reading-copy.md>
```
