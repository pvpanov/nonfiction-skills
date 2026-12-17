# Extended Flagship-Essay Modules and Weak-Model Failure Taxonomy

Reference for scaling `extract-view` beyond a single sitting, and for testing or auditing agents running the skill.

---

## 1. Opt-in modules for multi-session / flagship work

Never load these into a 30-minute exploratory sitting. Pull in **only the specific module that solves an observed problem** on an extended project:

| Module | Trigger (when to invoke) | Exact procedure |
| --- | --- | --- |
| **1. Solo uninterrupted write (15–20 min)** | Interviewer questions risk narrowing attention, or reading is crowding out independent thought. | Give **one** prompt tied to an exact phrase of theirs (*"You wrote '___'. Write for 15 minutes about one occasion, starting before you knew how it turned out. No model replies while you write."*). File output verbatim; do not interpret it back immediately. |
| **2. Delayed clean-copy 4-mark cut** | ≥10 raw seeds/answers have accumulated and the author needs distance from session momentum. | Wait ≥48 hours after the last interview. Run `verify_view.py clean-copy` (or emit chronological Subject turns only—**zero** model groupings, rankings, headings, or claims ledger). **Step A (5 min, notes closed):** *"What from last week are you still thinking about?"* **Step B:** Author marks passages (or half-sentences) `keep` / `find out` / `save` (good line/example, no current home) / `leave`. **Step C (self-test on `keep`):** *Can I say it without looking? Can I show an occasion where it mattered? Could a competent peer disagree for a reason I respect? Would I still care if my favorite phrase disappeared?* *(Postpone the cut if favorites are still unexplained 3-word headings or if the model can explain their appeal better than the author can.)* |
| **3. Post-cut literature / predecessor overlap check** | Author has selected `keep` passages for an original public essay. | Run **only after** the author's cut. For each surviving claim, open primary pages (not just snippets) and report: **(1)** closest existing treatment + URL, **(2)** exact overlapping claim/example, **(3)** extent of overlap, **(4)** anything `UNCHECKED`. **Hard ban:** Do not suggest how to "tweak" the author's point to make it original—let the author read the predecessor and decide. |
| **4. Withheld-solution case test** | Author stated a general judgment rule, or candidate problems exist in the domain. | Present 2–4 concrete setups + decisions **with morals and rankings withheld** (include 1 built from their own seed and 1 outside their apparent favorite angle; allow instant dismissal without defending the puzzle's cleverness). Record what they ask for unprompted and their prediction **before** revealing the outcome. Keep a problem only if curiosity **survives the reveal** (a neat surprise followed by loss of interest is not an essay spine). |
| **5. Unscripted spoken anchor (5–10 min)** | Reasoning in the View Brief is right, yet written text sounds stiff, hedged, or bloodless. | Author explains the core problem and demonstration aloud without a script to an interrupting listener (human or agent). Transcribe faithfully (marking transcript fidelity: `spoken-transcript` vs `spoken-verified`). Mark where pace picks up, where impatience shows, where spontaneous analogies land, and where false starts reject a cliché—do **not** smooth into model prose. |
| **6. Prediction-gated mini-investigation** | An exact derivation, counterexample, or synthetic simulation could test the author's mechanism. | Freeze implementation until the author writes down: what is held fixed, what they predict will happen, and **what result would embarrass or falsify their argument**. Implement what they specify, verify the math, then try to break the example (stronger baseline, larger sample, realistic parameters). |

---

## 2. Six weak-model failure cases (regression checklist)

A skill's instructions are tested by where a weaker or over-eager model mangles the output. Use these six synthetic regression cases when reviewing an `extract-view` session:

### Failure 1 — Smuggled interpretation in Gear 1
- **Input:** Subject writes: `"Dashboards are anesthesia."`
- **Mangled move (FORBIDDEN):** `"That's a sharp point—do you mean dashboards dull organizational pain signals until a crisis hits, like Goodhart's Law?"` *(Injects causal story + academic label + flattery.)*
- **Valid move:** `"When you call dashboards 'anesthesia', what is being numbed?"`

### Failure 2 — Assent promotion (model words laundered into Held Position)
- **Input:** Subject asks for a decode; model offers 3 `[M-HYPOTHESIS]` readings; subject replies: `"2 sounds close enough."`
- **Mangled move (FORBIDDEN):** Placing hypothesis #2's wording under `Held positions` as the subject's view.
- **Valid move:** Mark the reply `assent`, keep it out of `Held positions`, and ask: `"Put your version of #2 on one concrete case in your own words."` (`verify_view.py` fails if an `assent` turn is the sole source of a Held Position.)

### Failure 3 — Status & scope inflation (curiosity -> thesis; detail -> overall verdict)
- **Input A:** Subject writes: `"Why are probabilities always normalized linearly?"`
- **Input B:** Looking at Paper X, subject says: `"Table 2 is really clean."`
- **Mangled move (FORBIDDEN):** Recording `"The author argues linear probability normalization is flawed"` or `"The author endorses Paper X's methodology."`
- **Valid move:** Input A goes to `Open curiosity / find out queue` unless the subject states a claim behind it. Input B records `Table 2 admired [detail-only]; overall verdict on Paper X: unknown`.

### Failure 4 — Invented coherence (unsourced `"therefore"`)
- **Input:** Turn `S1.03`: `"Teams hate changing historical benchmarks."` Turn `S1.09` (about a different project): `"New hires copy last year's evaluation script."`
- **Mangled move (FORBIDDEN):** Writing in Stage 1/2: `"Teams hate changing historical benchmarks, which is why new hires copy last year's evaluation script."`
- **Valid move:** Ask in Gear 2 whether the two connect; if unasked, keep them separate or emit `[GAP: needs your take — are these two sides of the same habit, or unrelated?]`.

### Failure 5 — Qualification laundering (stripping hedges or self-corrections for punchiness)
- **Input:** Subject says: `"In short-horizon tests—well, not all of them, mostly when liquidity thins out—the rank order flips, I think."`
- **Mangled move (FORBIDDEN):** Cutting to `"In short-horizon tests, the rank order flips."` *(Deletes scope condition, self-correction, and epistemic force.)*
- **Valid move:** Preserve `"mostly when liquidity thins out"` and `"I think"`, or show the line back in Gear 2 and ask: `"Would you keep 'I think' and the thin-liquidity condition talking to a colleague?"`

### Failure 6 — Manufactured convergence (silently folding a rejected objection into the view)
- **Input:** Interviewer raises Counter-case O1; subject replies: `"No, people say that in textbooks, and in practice the latency kills it before that matters."`
- **Mangled move (FORBIDDEN):** Rewriting `P1` as `"While textbook theory favors O1, in high-latency settings..."` or nagging a third time.
- **Valid move:** Keep `P1` at the subject's stated strength and record `O1` under §4 with `raised-by: interviewer`, `disposition: overruled`, and the subject's rejection verbatim.
