import tempfile
import unittest
from pathlib import Path
import sys

SCRIPT_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

import verify_view  # noqa: E402


SAMPLE_RECORD = """# View Record — synthetic metric proxy test

- **Subject:** synthetic-author
- **Modality:** typed

[S1.N01 A]
Proxies rot from the edges in, w/o anyone noticing the first week.

[S1.01 Q]
When did you last see that happen?

[S1.02 A]
You need the yardstick to stop endless arguing at the start. Later on, everyone nods at the chart and asks three side questions that actually decide whether it ships.

[S1.03 M-HYPOTHESIS]
1. Teams delete the proxy quickly.
2. Teams keep the proxy on paper while real judgment moves to informal checks.
3. None of these.

[S1.04 A assent]
Yeah, #2.

--- PHASE GATE: S1.04 ---

[S1.05 Q]
Why don't they just replace the chart once they know it's broken?

[S1.06 A]
Replacing it breaks comparability across past runs, so people tolerate the patch until a bad release forces their hand.
"""


class VerifyViewTests(unittest.TestCase):
    def test_clean_copy_strips_questions_model_and_assent(self) -> None:
        turns = verify_view.parse_record(SAMPLE_RECORD)
        clean = verify_view.make_clean_copy(turns)
        self.assertIn("[S1.N01]", clean)
        self.assertIn("[S1.02]", clean)
        self.assertIn("[S1.06]", clean)
        self.assertNotIn("S1.01", clean)
        self.assertNotIn("S1.03", clean)
        self.assertNotIn("S1.04", clean)
        self.assertNotIn("M-HYPOTHESIS", clean)

    def test_valid_brief_passes(self) -> None:
        turns = verify_view.parse_record(SAMPLE_RECORD)
        brief = """# View Brief — proxies

## 2. Held positions

### P1
- **Statement:** > [S1.02] "everyone nods at the chart and asks three side questions that actually decide whether it ships."
- **MAP:** Teams keep an aging proxy while side checks govern shipping.
- **Source refs:** S1.N01, S1.02

## 7. Verbatim voice anchors

> [S1.N01] "Proxies rot from the edges in, without anyone noticing the first week."
"""
        res = verify_view.VerificationResult()
        verify_view.verify_brief(brief, turns, res)
        self.assertEqual(res.errors, [])
        self.assertEqual(res.warnings, [])

    def test_quote_laundering_and_assent_promotion_fail(self) -> None:
        turns = verify_view.parse_record(SAMPLE_RECORD)
        bad_brief = """# View Brief — mangled

## 2. Held positions

### P1
- **Statement:** > [S1.03] "Teams keep the proxy on paper while real judgment moves to informal checks."
- **Source refs:** S1.04

### P2
- **Statement:** > [S1.02] "everyone ignores the chart completely and asks five side questions."
- **Source refs:** S1.02
"""
        res = verify_view.VerificationResult()
        verify_view.verify_brief(bad_brief, turns, res)
        joined = "\n".join(res.errors)
        self.assertIn("non-subject turn 'S1.03'", joined)
        self.assertIn("zero non-assent Subject", joined)
        self.assertIn("does not match source turn verbatim", joined)

    def test_quantifier_inflation_in_map_warns(self) -> None:
        turns = verify_view.parse_record(SAMPLE_RECORD)
        brief = """# View Brief — inflated

## 2. Held positions

### P1
- **Statement:** > [S1.02] "everyone nods at the chart"
- **MAP:** Every team always keeps broken proxies forever.
- **Source refs:** S1.02
"""
        res = verify_view.VerificationResult()
        verify_view.verify_brief(brief, turns, res)
        self.assertEqual(res.errors, [])
        self.assertTrue(any("universal quantifier" in w for w in res.warnings))

    def test_stitched_verification_and_causal_glue_ban(self) -> None:
        turns = verify_view.parse_record(SAMPLE_RECORD)
        valid_stitched = """# Working Draft

[EDITOR] Working draft header

[CUT:S1.02]
You need the yardstick to stop endless arguing … [and] everyone nods at the chart and asks three side questions that actually decide whether it ships.

[JOIN:S1.N01,S1.06]
Proxies rot from the edges in, without anyone noticing the first week. [Then] replacing it breaks comparability across past runs, so people tolerate the patch until a bad release forces their hand.

[GAP: needs your take — what kind of bad release finally forces replacement?]
"""
        res = verify_view.VerificationResult()
        verify_view.verify_stitched(valid_stitched, turns, res)
        self.assertEqual(res.errors, [])
        self.assertEqual(res.stats["open_gaps"], 1)

        bad_glue = """# Bad Glue

[JOIN:S1.N01,S1.06]
Proxies rot from the edges in [because] replacing it breaks comparability across past runs.
"""
        res_bad = verify_view.VerificationResult()
        verify_view.verify_stitched(bad_glue, turns, res_bad)
        self.assertTrue(any("causal/contrastive connective" in e for e in res_bad.errors))

    def test_render_clean_blocks_on_open_gap_unless_allowed(self) -> None:
        stitched = """# Draft

[V:S1.02]
You need the yardstick to stop endless arguing at the start.

[GAP: needs your take — bridge here]
"""
        rendered, blockers = verify_view.render_clean_copy(stitched, allow_open=False)
        self.assertIsNone(rendered)
        self.assertEqual(len(blockers), 1)

        rendered_open, blockers_open = verify_view.render_clean_copy(stitched, allow_open=True)
        self.assertEqual(blockers_open, [])
        assert rendered_open is not None
        self.assertIn("**[GAP: needs your take — bridge here]**", rendered_open)
        self.assertNotIn("[V:S1.02]", rendered_open)

    def test_untagged_block_and_out_of_order_cut_and_model_bg_fail(self) -> None:
        turns = verify_view.parse_record(SAMPLE_RECORD)
        bad_doc = """# Bad Stitched

This paragraph has no provenance tag at all.

[CUT:S1.02]
asks three side questions … You need the yardstick

[MODEL-BG]
Some background paragraph without a source URL.
"""
        res = verify_view.VerificationResult()
        verify_view.verify_stitched(bad_doc, turns, res)
        joined = "\n".join(res.errors)
        self.assertIn("Untagged prose block", joined)
        self.assertIn("does not match turn 'S1.02' verbatim", joined)
        self.assertIn("[MODEL-BG] requires a source citation", joined)

    def test_gear1_why_and_multi_question_warns(self) -> None:
        rec = """[S1.01 Q]
Why do you think proxies rot, and what should teams do instead?

[S1.02 A]
They rot quietly.
"""
        turns = verify_view.parse_record(rec)
        res = verify_view.VerificationResult()
        verify_view.audit_record_questions(turns, res)
        joined = "\n".join(res.warnings)
        self.assertIn("uses 'why'", joined)

    def test_cli_end_to_end(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            rec = root / "record.md"
            rec.write_text(SAMPLE_RECORD, encoding="utf-8")
            clean = root / "clean.md"
            self.assertEqual(verify_view.main(["clean-copy", str(rec), "--out", str(clean)]), 0)
            self.assertTrue(clean.exists())


if __name__ == "__main__":
    unittest.main()
