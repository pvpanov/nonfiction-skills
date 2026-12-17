# Probes, Shorthand Decoding, and Confidentiality-Safe Elicitation

Reference for **Gear 1 (Clean Elicitation)** in `extract-view`. All worked examples below are synthetic.

---

## 1. Choosing the next probe by what is missing

Pick **one** probe matching the gap in the subject's last turn. Never treat this table as a checklist to march through.

| Missing in the last turn | Probe form (use their exact phrase in `___`) | Methodological basis |
| --- | --- | --- |
| Unclear or compressed phrase | *"What does `'___'` mean here?"* | Clean Language (Grove); Sawatsky |
| Multiple vague examples instead of one | *"Let's stay with that second one—can you walk me through one specific time?"* | Critical Incident / CDM (Klein) |
| Timeline turning point | *"What happened right before `'___'`?"* / *"At what point did you realize `'___'`?"* | CDM; Micro-phenomenology |
| Cue / discriminating signal | *"What was the first thing you noticed that told you `'___'`?"* | CDM; ACTA (Militello & Hutton) |
| Prior expectation | *"Before you saw that, what had you expected to happen?"* | CDM (separates foresight from hindsight) |
| Practical action / consequence | *"What did you actually do next?"* / *"What do you do differently because of `'___'`?"* | ACTA knowledge audit |
| Confidentiality-safe practice | *"What gets said aloud in that kind of conversation?"* | Audio-documentary / oral history |
| Confidentiality-safe expertise | *"What would a competent newcomer do there—and what do they miss?"* | ACTA novice-expert contrast |
| Hidden judgment axis (when examples stall) | *"Between cases A, B, and C, which two are alike in a way that matters to you, and how is the third different?"* | Repertory Grid triadic elicitation (Kelly) |
| Implicit evaluation | *"What bothered you about `'___'`?"* | Cognitive interviewing |
| Scope edge | *"Where does `'___'` stop being true?"* | CDM boundary probe |
| Anticipated opposition (before model challenges) | *"Who disagrees with `'___'`, and what is their best reason?"* | Pre-contamination objection harvest |
| Term ownership | *"Where did the phrase `'___'` come from—yours or picked up?"* -> *"How would you put it without that term?"* | Separates `wording-origin` from `stance` |
| Natural spoken register | *"How would you explain `'___'` in three sentences to a colleague who genuinely asked?"* | Oral-history register recovery |

### What concreteness means in technical vs. experiential domains

Do **not** ask *"Where were you sitting and what did the room look like?"* when eliciting technical, mathematical, or research views. Sensory-room prompts waste turns on analytical subjects and risk eliciting prohibited workplace details.

Target **the smallest unit where expert judgment becomes legible**:
- a disagreement between two indicators or criteria;
- a point where a textbook procedure says *stop* (or *ship*) and the practitioner refuses;
- a sentence people actually say in a review meeting to talk around a formal rule;
- a compact synthetic table or two-case contrast where two reasonable people split.

---

## 2. The 3-rung `"decode me a bit"` procedure (synthetic examples)

Subjects often jot down compressed metaphors or shorthand notes and ask the interviewer to *"decode me a bit"*.
- **Trap A (pure refusal):** Repeating *"What do you mean?"* three times stalls the interview.
- **Trap B (eager completion):** Offering a polished paragraph (*"By 'maps are appetites', you mean representations encode utility functions..."*) overwrites their thought.

Climb this ladder **one rung at a time**, stopping as soon as the subject starts elaborating in their own words:

### Rung 1 — Expose the structural slots of their own expression (zero added concepts)

Use only the grammar implied by their words:

- **Synthetic fragment:** `"Tests are scaffolding, not load-bearing walls."`
  - *Bad (smuggles interpretation):* `"Do you mean unit tests should be deleted once integration tests pass?"`
  - *Good (Rung 1 slot probe):* `"In that comparison—what is the building once the scaffolding comes down?"` or `"When does someone mistake the scaffolding for a wall?"`
- **Synthetic fragment:** `"Calibration filter"`
  - *Bad:* `"Do you mean Platt scaling or epistemic humility?"`
  - *Good (Rung 1 slot probe):* `"What goes into that filter, and what gets screened out?"`

### Rung 2 — Usage or negative-boundary probe

If Rung 1 returns another abstraction:
- `"Use 'calibration filter' on one concrete case."`
- `"What looks like a 'calibration filter' at first glance, and isn't one?"`

### Rung 3 — Divergent plain-language candidate readings (explicit request only)

Use **only** when the subject explicitly asks for candidate interpretations after Rung 1–2, or says *"I forgot what I meant—give me possibilities"*:
1. Acknowledge the step outside clean elicitation.
2. Offer **2 or 3 materially divergent, one-line plain-English readings** marked `[INTERVIEWER HYPOTHESIS]`, always ending with **"or none of these"**. (Never offer a single reading—one reading anchors.)
3. Require their own words before promotion:
   - If they reply *"Yeah, #2"*, record that turn as `stance: prompted-assent`. It **cannot** enter Held Positions or Stage 2 prose until you ask *"Put your version of #2 on one example in your own words"* and they do.

---

## 3. Confidentiality-before-speaking protocol

When the subject works in a restricted domain (trading firm, clinical setting, proprietary R&D, legal/client work), post-hoc redaction is too late. Filter **the question before asking it**:

1. **Never ask to transform a real proprietary incident.**
   - Forbidden: *"Tell me the internal incident, just change the asset name and multiply the numbers by a constant."* (Perturbed proprietary events often preserve identifiable operational sequences and remain restricted.)
2. **Use the four clean routes in order:**
   - **Route 1 — Generic practice (`Said-aloud` / `Newcomer`):** Ask what people generally say when a rule misfires, or what a smart newcomer routinely misjudges. No single internal event is referenced.
   - **Route 2 — Unrelated outside-work episode:** *"Keep work completely out of this—can you recall an occasion in math, music, open-source, or everyday life where you made that exact same call?"* Afterward ask: *"Where does that analogy match the professional problem, and where does it fall short?"*
   - **Route 3 — Freshly invented synthetic setup:** *"Invent a toy setup from scratch—using plain probabilities or dimensionless scores (0 to 1, or points)—where the same difficulty shows up."* Tag `[synthetic]`; note that a synthetic case demonstrates a **mechanism or logical possibility**, never empirical frequency inside an industry.
   - **Route 4 — Zero-export work-side paste prompt:** Emit a standalone self-interview prompt (`references/view-brief-and-stitching.md` §4.4) for their internal work agent. Nothing is copied back; any general professional view they later write from memory at home enters as a fresh dated home-side statement (`anchor: general-shape`).
3. **Unit/number check before recording:** If the subject casually invents an illustrative figure with real-world units during a home session (e.g., *"say revenue dropped 4M in Q3"*), confirm once whether it is a casual hypothetical and tag it `[synthetic-illustration]` (or re-express in dimensionless units) so no later reader mistakes it for leaked operational data.

---

## 4. Separating `wording-origin` from `stance`

Do not collapse *where a phrase came from* and *whether the subject believes it* into a single label:

| `wording-origin` | `stance` | Example & handling |
| --- | --- | --- |
| `borrowed` (paper/podcast) | `held` | Subject heard a term in a lecture, can restate what changes in practice without the term, and acts on it -> Keep the judgment; attribute the term if kept. |
| `borrowed` | `open-question` / `unclear` | Subject wrote down a striking phrase from a talk; when asked *"say it without that term"*, nothing concrete remains -> Park under `Parked / Borrowed language` or `Open questions`. |
| `own` | `leaning` | Original metaphor the subject is testing out -> Keep in `Open / Leaning`, do not harden into a Held Position. |
| `own` | `editorial-note` | Tone or structure reminder (*"don't make it preachy"*, candidate opening line) -> Record under `Editorial & Voice Constraints`, never probe as a factual claim. |
| `interviewer-prompted` | `prompted-assent` | Subject agreed with `[INTERVIEWER HYPOTHESIS]` without restating -> Barred from Held Positions until restated independently. |
