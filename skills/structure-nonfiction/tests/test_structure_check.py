#!/usr/bin/env python3
"""Unit and cross-skill interoperability tests for structure-nonfiction/scripts/structure_check.py."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
SCRIPT = SKILL_DIR / "scripts" / "structure_check.py"
VERIFY_VIEW_SCRIPT = SKILL_DIR.parent / "extract-view" / "scripts" / "verify_view.py"

SAMPLE_RECORD = """# View Record — synthetic-metrics

- **Subject:** owner
- **Modality:** typed
- **Restrictions:** public-safe; synthetic dimensionless examples only

## Session S1 — 2026-12-16 (Gear 1)

[S1.N01 A]
Why do research teams keep reporting one summary metric long after everyone stopped trusting it?

[S1.01 Q]
Which note do you want to unpack first?

[S1.02 A]
When you optimize a proxy long enough, people learn to talk around it in meetings.

[S1.03 M-HYPOTHESIS]
1. The proxy gets deleted quickly once people notice drift.
2. The proxy stays official on paper while real decisions move off-book.
3. None of these.

[S1.04 A assent]
Yeah, #2 basically.

[S1.06 A]
Nobody deletes the chart. Everyone nods at the number and then asks three side questions that actually decide whether it ships.

--- PHASE GATE: S1.06 ---

[S1.07 Q]
How does that fit with needing a single shared yardstick early on?

[S1.08 A]
Different stages—you need the yardstick to stop endless arguing at the start, and later the side questions patch where the yardstick went blind.

[S1.09 A]
New hires also copy last year's evaluation script when setting up their first experiment.
"""

SAMPLE_BRIEF = """# View Brief — metrics

- **Subject:** owner
- **As of:** 2026-12-16
- **Review status:** corrected

## 1. Question in play

> [S1.N01] "Why do research teams keep reporting one summary metric long after everyone stopped trusting it?"

MAP: Examines how official headline metrics persist as coordination rituals after operational decisions move to side checks.

## 2. Held positions

### P1
- **Statement:** > [S1.06] "Nobody deletes the chart. Everyone nods at the number and then asks three side questions that actually decide whether it ships."
- **Boundary / reversal:** Fails at project launch before a shared baseline exists.
- **Source refs:** S1.02, S1.06

### P2
- **Statement:** > [S1.08] "Different stages—you need the yardstick to stop endless arguing at the start, and later the side questions patch where the yardstick went blind."
- **Boundary / reversal:** none
- **Source refs:** S1.08

### P3
- **Statement:** > [S1.09] "New hires also copy last year's evaluation script when setting up their first experiment."
- **Boundary / reversal:** none
- **Source refs:** S1.09

## 3. Judgment axes & sourced relations

- **Relation R1 (P1 <-> P2):** `P2 scopes P1` — > [S1.08] "you need the yardstick to stop endless arguing at the start, and later the side questions patch where the yardstick went blind."

## 4. Bounds, tensions, standing disagreements & changed minds

- **Challenge O1 (on P1):**
  - **Raised by:** interviewer
  - **Objection:** MAP: Removing the single headline chart early causes teams to relitigate definitions every week.
  - **Subject response:** > [S1.08] "Different stages—you need the yardstick to stop endless arguing at the start, and later the side questions patch where the yardstick went blind."
  - **Disposition:** `scoped`
"""

VALID_OUTLINE = """# Outline — When Headline Metrics Go Off-Book

[EDITOR]
Reader: technical readers (BSc/MSc/PhD)
Posture: inquiry
Governing question: [S1.N01] "Why do research teams keep reporting one summary metric long after everyone stopped trusting it?"
Destination: P1, P2
Source brief: view-brief.md (corrected 2026-12-16)

[EDITOR]
B01 | case
Answers: opens governing question
Job: Show the review-meeting anomaly before naming any theory
Uses: P1, S1.06
Requires: none
Leaves open: Why not delete the chart once side questions take over?
Next: LINK -> B02 | R1, S1.08

[V:S1.06]
Nobody deletes the chart. Everyone nods at the number and then asks three side questions that actually decide whether it ships.

[EDITOR]
B02 | turn
Answers: Why keep the single yardstick at all?
Job: Bound P1 by project stage using O1
Uses: P2, R1, O1, S1.08
Requires: B01
Leaves open: What happens when people optimize around the mature proxy?
Next: GAP -> B03 | ask A1

[V:S1.08]
Different stages—you need the yardstick to stop endless arguing at the start, and later the side questions patch where the yardstick went blind.

[GAP: needs your take — A1 (B02->B03): Does talking around the proxy start gradually or after one visible miss [synthetic]?]

[EDITOR]
B03 | close
Answers: What remains visible in meetings once the proxy matures?
Job: Plain landing without aphorism
Uses: P1, S1.02
Requires: B01, B02
Next: END

[V:S1.02]
When you optimize a proxy long enough, people learn to talk around it in meetings.

[EDITOR]
Accounted for (Parked & Waived):
- P3: PARKED — onboarding script habit is off-spine for this question
"""


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


class StructureCheckTests(unittest.TestCase):
    def test_valid_outline_passes_and_interoperates_with_verify_view(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            rec = root / "record.md"
            brief = root / "view-brief.md"
            outline = root / "outline.md"
            rec.write_text(SAMPLE_RECORD, encoding="utf-8")
            brief.write_text(SAMPLE_BRIEF, encoding="utf-8")
            outline.write_text(VALID_OUTLINE, encoding="utf-8")

            proc = run_cli("check-outline", str(outline), "--brief", str(brief), "--record", str(rec), "--strict", "--json")
            self.assertEqual(proc.returncode, 0, msg=proc.stdout + proc.stderr)
            report = json.loads(proc.stdout)
            self.assertTrue(report["ok"])
            self.assertEqual(report["stats"]["beats"], 3)
            self.assertEqual(report["stats"]["open_gaps"], 1)

            # Verify 100% compatibility with extract-view/scripts/verify_view.py
            v_proc = subprocess.run(
                [sys.executable, str(VERIFY_VIEW_SCRIPT), "verify", str(outline), "--record", str(rec), "--mode", "stitched"],
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertEqual(v_proc.returncode, 0, msg=v_proc.stdout + v_proc.stderr)

            # Verify render-clean refuses while GAP is open (proving blank-line separation preserved GAP)
            rc_proc = subprocess.run(
                [sys.executable, str(VERIFY_VIEW_SCRIPT), "render-clean", str(outline)],
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertEqual(rc_proc.returncode, 2)
            self.assertIn("GAP", rc_proc.stderr)

    def test_merged_editor_and_gap_without_blank_line_fails(self) -> None:
        bad = VALID_OUTLINE.replace(
            "Next: GAP -> B03 | ask A1\n\n[V:S1.08]",
            "Next: GAP -> B03 | ask A1\n[GAP: merged inside editor]\n\n[V:S1.08]",
        )
        with tempfile.TemporaryDirectory() as td:
            outline = Path(td) / "outline.md"
            outline.write_text(bad, encoding="utf-8")
            proc = run_cli("check-outline", str(outline), "--json")
            self.assertEqual(proc.returncode, 2)
            rep = json.loads(proc.stdout)
            self.assertTrue(any("merges directly" in e for e in rep["errors"]))

    def test_unsourced_governing_question_and_forward_dependency_fail(self) -> None:
        bad = VALID_OUTLINE.replace(
            'Governing question: [S1.N01] "Why do research teams keep reporting one summary metric long after everyone stopped trusting it?"',
            "Governing question: How culture and metrics co-evolve across modern research organizations",
        ).replace("Requires: none", "Requires: B03")
        with tempfile.TemporaryDirectory() as td:
            outline = Path(td) / "outline.md"
            outline.write_text(bad, encoding="utf-8")
            proc = run_cli("check-outline", str(outline), "--json")
            self.assertEqual(proc.returncode, 2)
            rep = json.loads(proc.stdout)
            self.assertTrue(any("Governing question must cite" in e for e in rep["errors"]))
            self.assertTrue(any("forward/self dependency" in e for e in rep["errors"]))

    def test_unaccounted_position_and_dropped_bound_fail(self) -> None:
        bad = VALID_OUTLINE.replace("Uses: P2, R1, O1, S1.08", "Uses: P2, R1, S1.08").replace(
            "- P3: PARKED — onboarding script habit is off-spine for this question", ""
        )
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            brief = root / "view-brief.md"
            outline = root / "outline.md"
            brief.write_text(SAMPLE_BRIEF, encoding="utf-8")
            outline.write_text(bad, encoding="utf-8")
            proc = run_cli("check-outline", str(outline), "--brief", str(brief), "--json")
            self.assertEqual(proc.returncode, 2)
            rep = json.loads(proc.stdout)
            self.assertTrue(any("Held position 'P3'" in e for e in rep["errors"]))
            self.assertTrue(any("Bound/challenge 'O1'" in e for e in rep["errors"]))

    def test_model_bg_cannot_carry_link_seam_and_gap_cap_enforced(self) -> None:
        bad = """# Outline — Model BG Seam Trap

[EDITOR]
Governing question: [S1.N01] "Why do research teams keep reporting one summary metric long after everyone stopped trusting it?"

[EDITOR]
B01 | case
Uses: P1
Requires: none
Next: CONTINUE -> B02

[V:S1.06]
Nobody deletes the chart. Everyone nods at the number and then asks three side questions that actually decide whether it ships.

[EDITOR]
B02 | background
Uses: paper
Requires: B01
Next: LINK -> B03 | R1

[MODEL-BG:https://example.org/paper]
Standard literature defines metric persistence via institutional inertia.

[EDITOR]
B03 | claim
Uses: P2
Requires: B02
Next: END

[V:S1.08]
Different stages—you need the yardstick to stop endless arguing at the start, and later the side questions patch where the yardstick went blind.

[GAP: g1]

[GAP: g2]

[GAP: g3]

[GAP: g4]
"""
        with tempfile.TemporaryDirectory() as td:
            outline = Path(td) / "outline.md"
            outline.write_text(bad, encoding="utf-8")
            proc = run_cli("check-outline", str(outline), "--json")
            self.assertEqual(proc.returncode, 2)
            rep = json.loads(proc.stdout)
            self.assertTrue(any("cannot carry a substantive LINK seam" in e for e in rep["errors"]))
            self.assertTrue(any("depends solely on [MODEL-BG]/background" in e for e in rep["errors"]))
            self.assertTrue(any("open [GAP] blocks (> max 3)" in e for e in rep["errors"]))

    def test_walkthrough_hides_editor_machinery(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            outline = Path(td) / "outline.md"
            outline.write_text(VALID_OUTLINE, encoding="utf-8")
            proc = run_cli("walkthrough", str(outline))
            self.assertEqual(proc.returncode, 0)
            self.assertIn("Walkthrough Cues", proc.stdout)
            self.assertIn("Nobody deletes the chart", proc.stdout)
            self.assertIn("Open bridge to answer aloud", proc.stdout)
            self.assertNotIn("Requires:", proc.stdout)
            self.assertNotIn("Next: LINK", proc.stdout)

    def test_seams_and_reveal_progressive_stops(self) -> None:
        draft = """# Draft Title

First opening paragraph sets up a puzzle. It ends on an unexpected discrepancy.

Second paragraph shows what a sensible researcher guesses first. That guess fails on synthetic data.

## The Mechanism

Third paragraph introduces the stage split. Yardsticks stop arguments early.

Fourth paragraph shows how side questions patch blind spots later.

## Where It Breaks

Furthermore, fifth paragraph tests an objection using a signpost opener.

Sixth paragraph lands plainly on what changes in review meetings.
"""
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            dpath = root / "draft.md"
            dpath.write_text(draft, encoding="utf-8")

            s_proc = run_cli("seams", str(dpath), "--json")
            self.assertEqual(s_proc.returncode, 0)
            s_data = json.loads(s_proc.stdout)
            self.assertEqual(s_data["total_paragraphs"], 6)
            self.assertGreater(s_data["opening_before_first_h2_pct"], 0)
            self.assertTrue(s_data["paragraphs"][4]["signpost_opener"])
            self.assertFalse(s_data["paragraphs"][0]["signpost_opener"])

            stops_dir = root / "stops"
            r_proc = run_cli("reveal", str(dpath), "--stops", "3", "--out-dir", str(stops_dir), "--json")
            self.assertEqual(r_proc.returncode, 0)
            r_data = json.loads(r_proc.stdout)
            self.assertEqual(len(r_data["stops"]), 3)
            stop1_txt = (stops_dir / "stop-1.md").read_text(encoding="utf-8")
            stop3_txt = (stops_dir / "stop-3.md").read_text(encoding="utf-8")
            self.assertIn("[¶1]", stop1_txt)
            self.assertNotIn("Sixth paragraph lands plainly", stop1_txt)
            self.assertIn("Sixth paragraph lands plainly", stop3_txt)

    def test_check_review_allows_authentic_point_and_blocks_ghostwriting(self) -> None:
        draft = "Nobody deletes the chart. Everyone nods at the number.\n\nNew hires copy scripts."
        good_review = """# Structure Review — Draft

- **Verdict:** NEEDS-STRUCTURAL-REPAIR

## Priority Findings

### 1. [HIGH] SEAM-COLD — ¶1 -> ¶2 ("New hires copy scripts")
- **Move:** `POINT` — unused turn `[S1.08]` in `record.md` ("you need the yardstick to stop endless arguing at the start") supplies your stage boundary.
"""
        bad_ghost_review = good_review + "\nYou could write: 'While charts persist at launch, new hires copy old scripts.'\n"
        bad_point_review = """# Structure Review — Draft

### 1. [HIGH] SEAM-COLD — ¶1 -> ¶2
- **Move:** `POINT` — use your earlier line "metrics inexorably decay under institutional entropy" here.
"""
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            dpath = root / "draft.md"
            rec = root / "record.md"
            rev_ok = root / "rev_ok.md"
            rev_ghost = root / "rev_ghost.md"
            rev_fake_point = root / "rev_fake.md"
            dpath.write_text(draft, encoding="utf-8")
            rec.write_text(SAMPLE_RECORD, encoding="utf-8")
            rev_ok.write_text(good_review, encoding="utf-8")
            rev_ghost.write_text(bad_ghost_review, encoding="utf-8")
            rev_fake_point.write_text(bad_point_review, encoding="utf-8")

            p_ok = run_cli("check-review", str(rev_ok), "--draft", str(dpath), "--record", str(rec))
            self.assertEqual(p_ok.returncode, 0, msg=p_ok.stdout + p_ok.stderr)

            p_ghost = run_cli("check-review", str(rev_ghost), "--draft", str(dpath), "--record", str(rec), "--json")
            self.assertEqual(p_ghost.returncode, 2)
            self.assertTrue(any("ghostwritten wording suggestion" in e for e in json.loads(p_ghost.stdout)["errors"]))

            p_fake = run_cli("check-review", str(rev_fake_point), "--draft", str(dpath), "--record", str(rec), "--json")
            self.assertEqual(p_fake.returncode, 2)
            self.assertTrue(any("POINT move quotes" in e for e in json.loads(p_fake.stdout)["errors"]))

    def test_check_leaks_catches_unmarked_model_strings_in_freehand_rewrite(self) -> None:
        clean_rewrite = """# Freehand Rewrite

Nobody deletes the chart in review meetings, and I realized recently that a quick synthetic score check catches the drift early.

[MODEL-BG:https://example.org/study]
Official headline metrics persist as coordination rituals after operational decisions move to side checks.
"""
        leaked_rewrite = """# Freehand Rewrite

Nobody deletes the chart in review meetings.

Official headline metrics persist as coordination rituals after operational decisions move to side checks.
"""
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            rec = root / "record.md"
            brief = root / "view-brief.md"
            outline = root / "outline.md"
            d_clean = root / "clean.md"
            d_leak = root / "leak.md"
            rec.write_text(SAMPLE_RECORD, encoding="utf-8")
            brief.write_text(SAMPLE_BRIEF, encoding="utf-8")
            outline.write_text(VALID_OUTLINE, encoding="utf-8")
            d_clean.write_text(clean_rewrite, encoding="utf-8")
            d_leak.write_text(leaked_rewrite, encoding="utf-8")

            p_clean = run_cli(
                "check-leaks", str(d_clean), "--record", str(rec), "--brief", str(brief), "--outline", str(outline), "--json"
            )
            self.assertEqual(p_clean.returncode, 0, msg=p_clean.stdout + p_clean.stderr)
            self.assertEqual(json.loads(p_clean.stdout)["stats"]["marked_model_bg_blocks"], 1)

            p_leak = run_cli(
                "check-leaks", str(d_leak), "--record", str(rec), "--brief", str(brief), "--outline", str(outline), "--json"
            )
            self.assertEqual(p_leak.returncode, 2)
            err_list = json.loads(p_leak.stdout)["errors"]
            self.assertTrue(any("view-brief.md" in e for e in err_list))


if __name__ == "__main__":
    unittest.main()
